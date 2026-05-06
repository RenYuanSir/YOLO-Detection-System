<template>
  <div class="card">
    <div class="card__header">
      <h3 class="card__title">
        <svg class="card__title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="3" y="3" width="18" height="18" rx="2"/>
          <line x1="8" y1="17" x2="8" y2="10"/>
          <line x1="12" y1="17" x2="12" y2="7"/>
          <line x1="16" y1="17" x2="16" y2="12"/>
        </svg>
        检测统计
      </h3>
      <div class="header-badges">
        <span class="badge badge--primary">实时: {{ currentTotal }}</span>
        <span class="badge badge--secondary">累计: {{ totalTotal }}</span>
      </div>
    </div>

    <!-- 统计列表 -->
    <div class="stats-content">
      <div v-if="hasData" class="stats-grid">
        <div
          v-for="(item, index) in mergedStats"
          :key="item.class"
          class="stat-item"
          :style="{ animationDelay: `${index * 50}ms` }"
        >
          <div class="stat-info">
            <span class="stat-class">{{ item.class }}</span>
            <div class="stat-bars">
              <div
                class="stat-bar stat-bar--current"
                :style="{ width: `${item.currentPercent}%` }"
              />
              <div
                class="stat-bar stat-bar--total"
                :style="{ width: `${item.totalPercent}%` }"
              />
            </div>
          </div>
          <div class="stat-values">
            <span class="stat-current font-mono">{{ item.current }}</span>
            <span class="stat-separator">/</span>
            <span class="stat-total font-mono">{{ item.total }}</span>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <svg class="empty-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <polyline points="22,12 18,12 15,21 9,3 6,12 2,12"/>
        </svg>
        <p class="empty-text">暂无检测数据</p>
        <p class="empty-subtext">开始检测后将显示统计信息</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  currentStats: { type: Object, default: () => ({}) },
  totalStats: { type: Object, default: () => ({}) },
  currentTotal: { type: Number, default: 0 },
  totalTotal: { type: Number, default: 0 }
})

const hasData = computed(() => {
  return Object.keys(props.currentStats).length > 0 ||
         Object.keys(props.totalStats).length > 0
})

const mergedStats = computed(() => {
  const allClasses = new Set([
    ...Object.keys(props.currentStats),
    ...Object.keys(props.totalStats)
  ])

  const maxCurrent = Math.max(...Object.values(props.currentStats), 1)
  const maxTotal = Math.max(...Object.values(props.totalStats), 1)

  return Array.from(allClasses).map(cls => {
    const current = props.currentStats[cls] || 0
    const total = props.totalStats[cls] || 0

    return {
      class: cls,
      current,
      total,
      currentPercent: (current / maxCurrent) * 100,
      totalPercent: (total / maxTotal) * 100
    }
  }).sort((a, b) => b.current - a.current)
})
</script>

<style scoped>
.header-badges {
  display: flex;
  gap: var(--space-sm);
}

.stats-content {
  min-height: 120px;
}

.stats-grid {
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.stat-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-sm) var(--space-md);
  background: var(--bg-hover);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
  animation: fadeInUp 300ms ease forwards;
  opacity: 0;
  transform: translateY(8px);
}

@keyframes fadeInUp {
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.stat-info {
  flex: 1;
  min-width: 0;
}

.stat-class {
  display: block;
  font-size: 0.8rem;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: var(--space-xs);
  text-transform: capitalize;
}

.stat-bars {
  display: flex;
  flex-direction: column;
  gap: 3px;
  height: 16px;
}

.stat-bar {
  height: 5px;
  border-radius: 2px;
  transition: width 300ms ease;
}

.stat-bar--current {
  background: var(--primary);
}

.stat-bar--total {
  background: var(--border-secondary);
  opacity: 0.4;
}

.stat-values {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-left: var(--space-md);
}

.stat-current {
  font-size: 1rem;
  font-weight: 600;
  color: var(--primary);
  min-width: 24px;
  text-align: right;
}

.stat-separator {
  color: var(--text-muted);
  font-size: 0.8rem;
}

.stat-total {
  font-size: 0.85rem;
  color: var(--text-secondary);
  min-width: 24px;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-xl);
  text-align: center;
}

.empty-icon {
  width: 40px;
  height: 40px;
  color: var(--text-muted);
  opacity: 0.5;
  margin-bottom: var(--space-sm);
}

.empty-text {
  font-size: 0.9rem;
  color: var(--text-secondary);
  margin-bottom: var(--space-xs);
}

.empty-subtext {
  font-size: 0.75rem;
  color: var(--text-muted);
}
</style>