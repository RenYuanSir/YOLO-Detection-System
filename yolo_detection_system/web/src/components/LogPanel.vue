<template>
  <div class="card log-card">
    <div class="card__header">
      <h3 class="card__title">
        <span class="card__title-icon">📝</span>
        系统日志
      </h3>
      <div class="header-actions">
        <span class="log-count">{{ logs.length }} 条</span>
        <button class="btn-clear" @click="clearLogs" title="清空日志">
          🗑️
        </button>
      </div>
    </div>
    
    <div ref="logContainer" class="log-container">
      <TransitionGroup name="log">
        <div
          v-for="log in displayedLogs"
          :key="log.id"
          class="log-entry"
          :class="`log-entry--${log.level}`"
        >
          <span class="log-time font-mono">{{ log.time }}</span>
          <span class="log-level" :class="`level-${log.level}`">
            {{ levelLabels[log.level] }}
          </span>
          <span class="log-message">{{ log.message }}</span>
        </div>
      </TransitionGroup>
      
      <div v-if="logs.length === 0" class="log-empty">
        <span class="empty-icon">📋</span>
        <span class="empty-text">暂无日志</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'

const props = defineProps({
  logs: { type: Array, default: () => [] }
})

const logContainer = ref(null)

const levelLabels = {
  info: 'INFO',
  success: 'OK',
  warning: 'WARN',
  error: 'ERR'
}

// 为日志添加唯一ID
const displayedLogs = computed(() => {
  return props.logs.map((log, index) => ({
    ...log,
    id: `${log.time}-${index}-${log.message}`
  }))
})

// 清空日志
const clearLogs = () => {
  props.logs.length = 0
}

// 自动滚动到底部
watch(() => props.logs.length, async () => {
  await nextTick()
  if (logContainer.value) {
    logContainer.value.scrollTop = 0
  }
})
</script>

<style scoped>
.log-card {
  flex: 1;
  min-height: 200px;
  display: flex;
  flex-direction: column;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.log-count {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.btn-clear {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 0.9rem;
  padding: 4px;
  border-radius: var(--radius-sm);
  transition: background var(--transition-fast);
  opacity: 0.7;
}

.btn-clear:hover {
  background: var(--bg-hover);
  opacity: 1;
}

.log-container {
  flex: 1;
  max-height: 250px;
  overflow-y: auto;
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  padding: var(--space-sm);
  font-family: var(--font-mono);
  font-size: 0.8rem;
}

.log-entry {
  display: flex;
  align-items: flex-start;
  gap: var(--space-sm);
  padding: 4px 6px;
  border-radius: var(--radius-sm);
  margin-bottom: 2px;
  transition: background var(--transition-fast);
}

.log-entry:hover {
  background: var(--bg-hover);
}

.log-time {
  color: var(--text-muted);
  font-size: 0.75rem;
  white-space: nowrap;
  flex-shrink: 0;
}

.log-level {
  font-size: 0.7rem;
  font-weight: 600;
  padding: 1px 5px;
  border-radius: 3px;
  flex-shrink: 0;
  min-width: 36px;
  text-align: center;
}

.level-info {
  background: rgba(78, 205, 196, 0.15);
  color: var(--accent-info);
}

.level-success {
  background: rgba(0, 212, 170, 0.15);
  color: var(--primary);
}

.level-warning {
  background: rgba(255, 217, 61, 0.15);
  color: var(--status-warning);
}

.level-error {
  background: rgba(255, 107, 107, 0.15);
  color: var(--status-error);
}

.log-message {
  color: var(--text-secondary);
  word-break: break-word;
  flex: 1;
}

.log-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-xl);
  color: var(--text-muted);
}

.empty-icon {
  font-size: 1.5rem;
  margin-bottom: var(--space-sm);
  opacity: 0.5;
}

.empty-text {
  font-size: 0.8rem;
}

/* 日志进入动画 */
.log-enter-active {
  transition: all 200ms ease;
}

.log-enter-from {
  opacity: 0;
  transform: translateX(-10px);
}
</style>
