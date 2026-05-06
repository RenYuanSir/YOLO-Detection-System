<template>
  <div class="card">
    <div class="card__header">
      <h3 class="card__title">
        <svg class="card__title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 2v20M2 12h20"/>
          <circle cx="12" cy="12" r="3"/>
        </svg>
        系统指标
      </h3>
    </div>

    <div class="metrics-grid">
      <!-- FPS -->
      <div class="metric-box">
        <div class="metric-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <circle cx="12" cy="12" r="4"/>
          </svg>
        </div>
        <div class="metric-data">
          <span class="metric-value font-mono" :class="{ 'metric-value--active': fps > 0 }">
            {{ fps > 0 ? fps : '--' }}
          </span>
          <span class="metric-label">FPS</span>
        </div>
        <div class="metric-sparkline">
          <Sparkline :data="fpsHistory" color="var(--primary)" />
        </div>
      </div>

      <!-- 推理时间 -->
      <div class="metric-box">
        <div class="metric-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/>
          </svg>
        </div>
        <div class="metric-data">
          <span class="metric-value font-mono" :class="{ 'metric-value--active': inferenceTime }">
            {{ inferenceTime ? inferenceTime.toFixed(1) : '--' }}
          </span>
          <span class="metric-label">ms</span>
        </div>
        <div class="metric-sparkline">
          <Sparkline :data="inferenceHistory" color="var(--accent-info)" />
        </div>
      </div>

      <!-- CPU使用率 -->
      <div class="metric-box">
        <div class="metric-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="4" y="4" width="16" height="16" rx="2"/>
            <path d="M8 8h8M8 12h8M8 16h5"/>
          </svg>
        </div>
        <div class="metric-data">
          <span class="metric-value font-mono" :class="getCpuClass">
            {{ cpuUsage > 0 ? cpuUsage.toFixed(0) : '--' }}
          </span>
          <span class="metric-label">% CPU</span>
        </div>
        <div class="metric-gauge">
          <div class="gauge-bar" :style="{ width: `${Math.min(cpuUsage, 100)}%`, background: getCpuColor }" />
        </div>
      </div>

      <!-- 内存使用 -->
      <div class="metric-box">
        <div class="metric-icon">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="2" y="7" width="20" height="10" rx="2"/>
            <path d="M6 7v10M10 7v10M14 7v10M18 7v10"/>
          </svg>
        </div>
        <div class="metric-data">
          <span class="metric-value font-mono">
            {{ memoryUsage > 0 ? memoryUsage.toFixed(0) : '--' }}
          </span>
          <span class="metric-label">% MEM</span>
        </div>
        <div class="metric-gauge">
          <div class="gauge-bar gauge-bar--memory" :style="{ width: `${Math.min(memoryUsage, 100)}%` }" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import Sparkline from './Sparkline.vue'

const props = defineProps({
  fps: { type: Number, default: 0 },
  inferenceTime: { type: Number, default: null },
  cpuUsage: { type: Number, default: 0 },
  memoryUsage: { type: Number, default: 0 }
})

const fpsHistory = ref(Array(20).fill(0))
const inferenceHistory = ref(Array(20).fill(0))

watch(() => props.fps, (newVal) => {
  fpsHistory.value.shift()
  fpsHistory.value.push(newVal || 0)
}, { immediate: true })

watch(() => props.inferenceTime, (newVal) => {
  inferenceHistory.value.shift()
  inferenceHistory.value.push(newVal || 0)
}, { immediate: true })

const getCpuClass = computed(() => {
  if (props.cpuUsage > 80) return 'metric-value--warning'
  if (props.cpuUsage > 90) return 'metric-value--danger'
  return ''
})

const getCpuColor = computed(() => {
  if (props.cpuUsage > 90) return 'var(--status-error)'
  if (props.cpuUsage > 70) return 'var(--status-warning)'
  return 'var(--primary)'
})
</script>

<style scoped>
.metrics-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-sm);
}

.metric-box {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  padding: var(--space-sm) var(--space-md);
  background: var(--bg-hover);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
  transition: border-color var(--transition-fast);
}

.metric-box:hover {
  border-color: var(--border-secondary);
}

.metric-icon {
  width: 18px;
  height: 18px;
  color: var(--text-muted);
  flex-shrink: 0;
}

.metric-icon svg {
  width: 100%;
  height: 100%;
}

.metric-data {
  display: flex;
  flex-direction: column;
  min-width: 40px;
}

.metric-value {
  font-size: 1.2rem;
  font-weight: 600;
  color: var(--text-muted);
  line-height: 1;
  transition: color var(--transition-fast);
}

.metric-value--active {
  color: var(--primary);
}

.metric-value--warning {
  color: var(--status-warning);
}

.metric-value--danger {
  color: var(--status-error);
}

.metric-label {
  font-size: 0.65rem;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-top: 2px;
}

.metric-sparkline {
  flex: 1;
  height: 24px;
  margin-left: var(--space-sm);
}

.metric-gauge {
  flex: 1;
  height: 3px;
  background: var(--bg-tertiary);
  border-radius: 2px;
  overflow: hidden;
  margin-left: var(--space-sm);
}

.gauge-bar {
  height: 100%;
  background: var(--primary);
  border-radius: 2px;
  transition: width 300ms ease, background 300ms ease;
}

.gauge-bar--memory {
  background: var(--accent-info);
}

@media (max-width: 400px) {
  .metrics-grid {
    grid-template-columns: 1fr;
  }
}
</style>