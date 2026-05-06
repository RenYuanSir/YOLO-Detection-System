<template>
  <div class="card log-card">
    <div class="card__header">
      <h3 class="card__title">
        <svg class="card__title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
          <polyline points="14,2 14,8 20,8"/>
          <line x1="16" y1="13" x2="8" y2="13"/>
          <line x1="16" y1="17" x2="8" y2="17"/>
          <polyline points="10,9 9,9 8,9"/>
        </svg>
        系统日志
      </h3>
      <div class="header-actions">
        <span class="log-count">{{ logs.length }} 条</span>
        <button class="btn-clear" @click="clearLogs" title="清空日志">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="3,6 5,6 21,6"/>
            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
          </svg>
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
        <svg class="empty-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>
          <rect x="8" y="2" width="8" height="4" rx="1"/>
        </svg>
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

const displayedLogs = computed(() => {
  return props.logs.map((log, index) => ({
    ...log,
    id: `${log.time}-${index}-${log.message}`
  }))
})

const clearLogs = () => {
  props.logs.length = 0
}

watch(() => props.logs.length, async () => {
  await nextTick()
  if (logContainer.value) {
    logContainer.value.scrollTop = 0
  }
})
</script>

<style scoped>
.log-card {
  min-height: 180px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.log-count {
  font-size: 0.7rem;
  color: var(--text-muted);
}

.btn-clear {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  border-radius: var(--radius-sm);
  transition: background var(--transition-fast);
  opacity: 0.6;
  width: 24px;
  height: 24px;
  color: var(--text-muted);
}

.btn-clear:hover {
  background: var(--bg-hover);
  opacity: 1;
  color: var(--status-error);
}

.btn-clear svg {
  width: 14px;
  height: 14px;
}

.log-container {
  flex: 1;
  max-height: 250px;
  overflow-y: auto;
  background: var(--bg-hover);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
  padding: var(--space-sm);
  font-family: var(--font-mono);
  font-size: 0.75rem;
}

.log-entry {
  display: flex;
  align-items: flex-start;
  gap: var(--space-sm);
  padding: 3px 6px;
  border-radius: var(--radius-sm);
  margin-bottom: 2px;
  transition: background var(--transition-fast);
}

.log-entry:hover {
  background: var(--bg-tertiary);
}

.log-time {
  color: var(--text-muted);
  font-size: 0.7rem;
  white-space: nowrap;
  flex-shrink: 0;
}

.log-level {
  font-size: 0.65rem;
  font-weight: 600;
  padding: 1px 4px;
  border-radius: 2px;
  flex-shrink: 0;
  min-width: 32px;
  text-align: center;
}

.level-info {
  background: rgba(8, 145, 178, 0.12);
  color: var(--accent-info);
}

.level-success {
  background: rgba(22, 163, 74, 0.12);
  color: var(--success);
}

.level-warning {
  background: rgba(245, 158, 11, 0.12);
  color: var(--status-warning);
}

.level-error {
  background: rgba(220, 38, 38, 0.12);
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
  width: 32px;
  height: 32px;
  margin-bottom: var(--space-sm);
  opacity: 0.4;
}

.empty-text {
  font-size: 0.75rem;
}

.log-enter-active {
  transition: all 200ms ease;
}

.log-enter-from {
  opacity: 0;
  transform: translateX(-10px);
}
</style>