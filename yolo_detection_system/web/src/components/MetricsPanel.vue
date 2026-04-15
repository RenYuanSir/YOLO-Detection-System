<template>
  <div class="card">
    <div class="card__header">
      <h3 class="card__title">
        <span class="card__title-icon">⚡</span>
        系统指标
      </h3>
    </div>
    
    <div class="metrics-grid">
      <!-- FPS -->
      <div class="metric-box">
        <div class="metric-icon">🎯</div>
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
        <div class="metric-icon">🧠</div>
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
        <div class="metric-icon">💻</div>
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
        <div class="metric-icon">💾</div>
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

// 历史数据
const fpsHistory = ref(Array(20).fill(0))
const inferenceHistory = ref(Array(20).fill(0))

// 更新历史数据
watch(() => props.fps, (newVal) => {
  fpsHistory.value.shift()
  fpsHistory.value.push(newVal || 0)
}, { immediate: true })

watch(() => props.inferenceTime, (newVal) => {
  inferenceHistory.value.shift()
  inferenceHistory.value.push(newVal || 0)
}, { immediate: true })

// CPU状态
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
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-md);
}

.metric-box {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  padding: var(--space-md);
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  border: 1px solid var(--border-primary);
  transition: border-color var(--transition-fast);
}

.metric-box:hover {
  border-color: var(--border-secondary);
}

.metric-icon {
  font-size: 1.25rem;
  opacity: 0.7;
}

.metric-data {
  display: flex;
  flex-direction: column;
  min-width: 50px;
}

.metric-value {
  font-size: 1.4rem;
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
  font-size: 0.7rem;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-top: 2px;
}

.metric-sparkline {
  flex: 1;
  height: 30px;
  margin-left: var(--space-sm);
}

.metric-gauge {
  flex: 1;
  height: 4px;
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
