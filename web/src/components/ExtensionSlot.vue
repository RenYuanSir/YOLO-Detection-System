<template>
  <div class="card extension-card">
    <div class="card__header">
      <h3 class="card__title">
        <svg class="card__title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
        </svg>
        扩展模块
      </h3>
    </div>

    <div class="tab-bar">
      <button
        v-for="tab in tabs"
        :key="tab.id"
        class="tab-btn"
        :class="{ 'tab-btn--active': activeTab === tab.id }"
        @click="activeTab = tab.id"
      >
        <svg class="tab-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <template v-if="tab.id === 'history'">
            <polyline points="1,4 1,10 7,10"/>
            <polyline points="23,20 23,14 17,14"/>
            <path d="M20.49 9A9 9 0 0 0 5.64 5.64L1 10m22 4l-4.64 4.36A9 9 0 0 1 3.51 15"/>
          </template>
          <template v-else-if="tab.id === 'alarm'">
            <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
            <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
          </template>
          <template v-else-if="tab.id === 'export'">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
            <polyline points="17,8 12,3 7,8"/>
            <line x1="12" y1="3" x2="12" y2="15"/>
          </template>
          <template v-else-if="tab.id === 'model'">
            <circle cx="12" cy="12" r="3"/>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
          </template>
        </svg>
        <span class="tab-label">{{ tab.label }}</span>
      </button>
    </div>

    <div class="tab-content">
      <Transition name="fade" mode="out-in">
        <HistoryPanel v-if="activeTab === 'history'" key="history" />
        <AlarmPanel v-else-if="activeTab === 'alarm'" key="alarm" />
        <ExportPanel v-else-if="activeTab === 'export'" key="export" />
        <ModelConfigPanel v-else-if="activeTab === 'model'" key="model" />
      </Transition>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import HistoryPanel from './HistoryPanel.vue'
import AlarmPanel from './AlarmPanel.vue'
import ExportPanel from './ExportPanel.vue'
import ModelConfigPanel from './ModelConfigPanel.vue'

const activeTab = ref('history')

const tabs = [
  { id: 'history', label: '历史记录' },
  { id: 'alarm',   label: '报警设置' },
  { id: 'export',  label: '数据导出' },
  { id: 'model',   label: '模型配置' }
]
</script>

<style scoped>
.extension-card {
  border-style: solid;
  border-color: var(--border-primary);
  background: var(--bg-card);
}

.tab-bar {
  display: flex;
  gap: var(--space-xs);
  padding: var(--space-sm) 0;
  border-bottom: 1px solid var(--border-primary);
  margin-bottom: var(--space-md);
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  padding: var(--space-xs) var(--space-sm);
  font-size: 0.7rem;
  font-family: inherit;
  font-weight: 500;
  color: var(--text-muted);
  background: transparent;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.tab-btn:hover {
  color: var(--text-secondary);
  background: var(--bg-hover);
}

.tab-btn--active {
  color: var(--primary);
  background: var(--primary-glow);
  border-color: rgba(37, 99, 235, 0.2);
}

.tab-icon {
  width: 14px;
  height: 14px;
}

.tab-content {
  min-height: 200px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 150ms ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
