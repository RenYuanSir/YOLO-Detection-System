<template>
  <div class="export-panel">
    <div class="export-dates">
      <div class="date-group">
        <label class="date-label">开始日期</label>
        <input type="date" class="date-input" v-model="startDate" :max="todayStr" />
      </div>
      <span class="date-sep">—</span>
      <div class="date-group">
        <label class="date-label">截止日期</label>
        <input type="date" class="date-input" v-model="endDate" :max="todayStr" />
      </div>
    </div>

    <div v-if="dateError" class="export-error">{{ dateError }}</div>

    <div class="format-row">
      <span class="format-label">格式</span>
      <div class="format-btns">
        <button class="format-btn" :class="{ 'format-btn--active': format === 'csv' }" @click="format = 'csv'">CSV</button>
        <button class="format-btn" :class="{ 'format-btn--active': format === 'json' }" @click="format = 'json'">JSON</button>
      </div>
    </div>

    <button class="btn btn--primary" @click="download" :disabled="downloading">
      <svg class="btn-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
        <polyline points="7,10 12,15 17,10"/>
        <line x1="12" y1="15" x2="12" y2="3"/>
      </svg>
      {{ downloading ? '下载中...' : `下载 ${format.toUpperCase()}` }}
    </button>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useDetectionApi } from '../composables/useDetectionApi.js'

const api = useDetectionApi()

const todayStr = new Date().toISOString().slice(0, 10)
const startDate = ref(todayStr)
const endDate = ref(todayStr)
const format = ref('csv')
const downloading = ref(false)

const dateError = computed(() => {
  if (startDate.value && endDate.value && startDate.value > endDate.value) return '开始日期不能晚于截止日期'
  return ''
})

async function download() {
  if (dateError.value) return
  downloading.value = true
  try {
    const res = await api.exportStats(startDate.value, endDate.value, format.value)
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = format.value === 'csv'
      ? `detection_stats_${startDate.value}_${endDate.value}.csv`
      : `detection_stats_${startDate.value}_${endDate.value}.json`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  } catch (e) {
    console.error('Export failed:', e)
  } finally {
    downloading.value = false
  }
}
</script>

<style scoped>
.export-panel { display: flex; flex-direction: column; gap: var(--space-md); }
.export-dates { display: flex; align-items: flex-end; gap: var(--space-sm); }
.date-group { display: flex; flex-direction: column; gap: var(--space-xs); flex: 1; }
.date-label { font-size: 0.65rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.5px; }
.date-sep { padding-bottom: 6px; color: var(--text-muted); font-size: 0.8rem; }
.date-input { padding: 4px 8px; font-size: 0.75rem; font-family: var(--font-mono); border: 1px solid var(--border-primary); border-radius: var(--radius-sm); background: var(--bg-secondary); color: var(--text-primary); }
.date-input:focus { outline: none; border-color: var(--primary); }
.export-error { font-size: 0.7rem; color: var(--status-error); }
.format-row { display: flex; align-items: center; justify-content: space-between; }
.format-label { font-size: 0.75rem; color: var(--text-secondary); }
.format-btns { display: flex; gap: 0; }
.format-btn { padding: 4px 12px; font-size: 0.7rem; font-family: var(--font-mono); font-weight: 500; border: 1px solid var(--border-primary); background: var(--bg-secondary); color: var(--text-secondary); cursor: pointer; transition: all var(--transition-fast); }
.format-btn:first-child { border-radius: var(--radius-sm) 0 0 var(--radius-sm); }
.format-btn:last-child { border-radius: 0 var(--radius-sm) var(--radius-sm) 0; border-left: none; }
.format-btn--active { background: var(--primary); border-color: var(--primary-dark); color: var(--text-inverse); }
.btn-icon-svg { width: 12px; height: 12px; }
</style>
