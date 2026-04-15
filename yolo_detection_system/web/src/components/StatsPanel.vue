<template>
  <div class="card">
    <div class="card__header">
      <h3 class="card__title">
        <span class="card__title-icon">📊</span>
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
        <div class="empty-icon">📈</div>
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
  background: var(--bg-secondary);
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
  font-size: 0.875rem;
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
  height: 6px;
  border-radius: 3px;
  transition: width 300ms ease;
}

.stat-bar--current {
  background: linear-gradient(90deg, var(--primary-dark), var(--primary));
}

.stat-bar--total {
  background: var(--border-secondary);
  opacity: 0.5;
}

.stat-values {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-left: var(--space-md);
}

.stat-current {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--primary);
  min-width: 24px;
  text-align: right;
}

.stat-separator {
  color: var(--text-muted);
  font-size: 0.875rem;
}

.stat-total {
  font-size: 0.9rem;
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
  font-size: 2.5rem;
  margin-bottom: var(--space-sm);
  opacity: 0.5;
}

.empty-text {
  font-size: 0.95rem;
  color: var(--text-secondary);
  margin-bottom: var(--space-xs);
}

.empty-subtext {
  font-size: 0.8rem;
  color: var(--text-muted);
}
</style>
