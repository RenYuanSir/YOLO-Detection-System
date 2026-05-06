<template>
  <div class="history-panel">
    <!-- Date navigation -->
    <div class="history-bar">
      <button class="date-btn" @click="prevDay" :disabled="isToday">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon-svg">
          <polyline points="15,18 9,12 15,6"/>
        </svg>
      </button>
      <input
        type="date"
        class="date-input"
        :value="currentDate"
        :max="todayStr"
        @change="onDateChange"
      />
      <button class="date-btn" @click="nextDay" :disabled="isToday">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon-svg">
          <polyline points="9,18 15,12 9,6"/>
        </svg>
      </button>
    </div>

    <!-- Loading / Error / Empty states -->
    <div v-if="loading" class="panel-state">
      <svg class="spinner" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/>
      </svg>
      <span>加载中...</span>
    </div>

    <div v-else-if="error" class="panel-state panel-state--error">
      <span>{{ error }}</span>
      <button class="btn btn--secondary btn--small" @click="fetchData">重试</button>
    </div>

    <div v-else-if="hasNoData" class="panel-state">
      <span>该日期无检测数据</span>
    </div>

    <!-- Chart -->
    <template v-else>
      <div class="chart-wrapper">
        <canvas ref="chartCanvas" class="chart-canvas" @mousemove="onChartHover" @mouseleave="onChartLeave"></canvas>
        <div v-if="tooltip" class="chart-tooltip" :style="tooltipStyle">
          <div class="tooltip-time">{{ tooltip.time }}</div>
          <div v-for="item in tooltip.items" :key="item.class" class="tooltip-row">
            <span class="tooltip-dot" :style="{ background: item.color }"></span>
            <span class="tooltip-class">{{ item.class }}</span>
            <span class="tooltip-count">{{ item.count }}</span>
          </div>
        </div>
      </div>

      <!-- Class count table -->
      <div class="history-table-wrapper">
        <table class="history-table">
          <thead>
            <tr>
              <th>时间</th>
              <th v-for="cls in sortedClasses" :key="cls">{{ cls }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in tableData" :key="row.time">
              <td class="font-mono">{{ row.time }}</td>
              <td v-for="cls in sortedClasses" :key="cls" class="font-mono">
                {{ row.counts[cls] ?? '-' }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { useDetectionApi } from '../composables/useDetectionApi.js'

const api = useDetectionApi()

const COLORS = ['#2563eb', '#dc2626', '#16a34a', '#f59e0b', '#0891b2', '#9333ea', '#ea580c', '#4f46e5']

const currentDate = ref('')
const loading = ref(false)
const error = ref(null)
const records = ref([])
const chartCanvas = ref(null)
const tooltip = ref(null)
const tooltipStyle = ref({})

const todayStr = computed(() => new Date().toISOString().slice(0, 10))
const isToday = computed(() => currentDate.value === todayStr.value)
const hasNoData = computed(() => !loading.value && !error.value && records.value.length === 0)

const sortedClasses = computed(() => {
  const classSet = new Set()
  records.value.forEach(r => {
    if (r.counts) Object.keys(r.counts).forEach(c => classSet.add(c))
    else if (r.class) classSet.add(r.class)
  })
  return Array.from(classSet).sort()
})

const colorMap = computed(() => {
  const map = {}
  sortedClasses.value.forEach((cls, i) => { map[cls] = COLORS[i % COLORS.length] })
  return map
})

const tableData = computed(() => {
  if (records.value.length === 0) return []
  const step = Math.max(1, Math.floor(records.value.length / 20))
  const rows = []
  for (let i = 0; i < records.value.length; i += step) {
    const batch = records.value.slice(i, Math.min(i + step, records.value.length))
    const merged = {}
    batch.forEach(r => {
      const counts = r.counts || { [r.class || 'unknown']: r.count || 0 }
      Object.entries(counts).forEach(([k, v]) => { merged[k] = (merged[k] || 0) + (typeof v === 'number' ? v : 0) })
    })
    rows.push({ time: batch[0].timestamp?.slice(0, 8) || batch[0].time || '', counts: merged })
  }
  return rows
})

function prevDay() {
  const d = new Date(currentDate.value)
  d.setDate(d.getDate() - 1)
  currentDate.value = d.toISOString().slice(0, 10)
}

function nextDay() {
  if (isToday.value) return
  const d = new Date(currentDate.value)
  d.setDate(d.getDate() + 1)
  const max = new Date(todayStr.value)
  if (d > max) d.setTime(max.getTime())
  currentDate.value = d.toISOString().slice(0, 10)
}

function onDateChange(e) { currentDate.value = e.target.value }

async function fetchData() {
  loading.value = true; error.value = null
  try {
    records.value = await api.getHistory(currentDate.value)
  } catch (e) {
    error.value = e.message || '加载失败'; records.value = []
  } finally {
    loading.value = false; await nextTick(); drawChart()
  }
}

function drawChart() {
  const canvas = chartCanvas.value
  if (!canvas || records.value.length === 0) return
  const ctx = canvas.getContext('2d')
  const dpr = window.devicePixelRatio || 1
  const rect = canvas.getBoundingClientRect()
  canvas.width = rect.width * dpr; canvas.height = rect.height * dpr
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  const W = rect.width, H = rect.height
  const pad = { top: 8, right: 16, bottom: 20, left: 40 }
  ctx.clearRect(0, 0, W, H)

  let maxY = 1
  records.value.forEach(r => {
    const counts = r.counts || { [r.class || 'unknown']: r.count || 0 }
    Object.values(counts).forEach(v => { if (typeof v === 'number' && v > maxY) maxY = v })
  })

  const plotW = W - pad.left - pad.right, plotH = H - pad.top - pad.bottom
  const xScale = plotW / Math.max(records.value.length - 1, 1)

  ctx.strokeStyle = 'rgba(148, 163, 184, 0.15)'; ctx.lineWidth = 0.5
  for (let i = 0; i <= 4; i++) {
    const y = pad.top + (plotH / 4) * i
    ctx.beginPath(); ctx.moveTo(pad.left, y); ctx.lineTo(W - pad.right, y); ctx.stroke()
    ctx.fillStyle = '#94a3b8'; ctx.font = '9px Inter, sans-serif'; ctx.textAlign = 'right'
    ctx.fillText(Math.round(maxY * (1 - i / 4)), pad.left - 6, y + 3)
  }

  sortedClasses.value.forEach((cls, ci) => {
    const color = colorMap.value[cls]
    ctx.strokeStyle = color; ctx.lineWidth = 1.5; ctx.lineJoin = 'round'; ctx.beginPath()
    let first = true
    records.value.forEach((r, i) => {
      const counts = r.counts || { [r.class || 'unknown']: r.count || 0 }
      const val = counts[cls] || 0
      const x = pad.left + i * xScale
      const y = pad.top + plotH * (1 - val / maxY)
      if (first) { ctx.moveTo(x, y); first = false } else ctx.lineTo(x, y)
    })
    ctx.stroke()
  })

  ctx.fillStyle = '#94a3b8'; ctx.font = '9px Inter, sans-serif'; ctx.textAlign = 'center'
  const labelStep = Math.max(1, Math.floor(records.value.length / 5))
  for (let i = 0; i < records.value.length; i += labelStep) {
    const x = pad.left + i * xScale
    const ts = records.value[i].timestamp || records.value[i].time || ''
    ctx.fillText(ts.slice(0, 8), x, H - 4)
  }
}

function onChartHover(e) {
  if (records.value.length === 0) return
  const canvas = chartCanvas.value; if (!canvas) return
  const rect = canvas.getBoundingClientRect()
  const x = e.clientX - rect.left
  const W = rect.width
  const pad = { left: 40, right: 16 }
  const plotW = W - pad.left - pad.right
  const idx = Math.round((x - pad.left) / (plotW / Math.max(records.value.length - 1, 1)))
  const clamped = Math.max(0, Math.min(records.value.length - 1, idx))
  const r = records.value[clamped]; if (!r) return
  const items = []
  const counts = r.counts || { [r.class || 'unknown']: r.count || 0 }
  Object.entries(counts).forEach(([cls, count]) => {
    items.push({ class: cls, count, color: colorMap.value[cls] || '#94a3b8' })
  })
  if (!items.length) { tooltip.value = null; return }
  tooltip.value = { time: r.timestamp || r.time || '', items }
  tooltipStyle.value = { left: (pad.left + clamped * (plotW / Math.max(records.value.length - 1, 1))) + 'px', bottom: '100%' }
}

function onChartLeave() { tooltip.value = null }

watch(currentDate, fetchData, { immediate: true })
onMounted(() => { currentDate.value = todayStr.value })
</script>

<style scoped>
.history-panel { min-height: 200px; }
.history-bar { display: flex; align-items: center; justify-content: center; gap: var(--space-sm); margin-bottom: var(--space-md); }
.date-btn { display: flex; align-items: center; justify-content: center; width: 28px; height: 28px; border: 1px solid var(--border-primary); border-radius: var(--radius-sm); background: var(--bg-secondary); cursor: pointer; color: var(--text-secondary); transition: all var(--transition-fast); }
.date-btn:hover:not(:disabled) { border-color: var(--primary); color: var(--primary); }
.date-btn:disabled { opacity: 0.3; cursor: not-allowed; }
.btn-icon-svg { width: 14px; height: 14px; }
.date-input { padding: 4px 8px; font-size: 0.75rem; font-family: var(--font-mono); border: 1px solid var(--border-primary); border-radius: var(--radius-sm); background: var(--bg-secondary); color: var(--text-primary); }
.date-input:focus { outline: none; border-color: var(--primary); }
.panel-state { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: var(--space-sm); padding: var(--space-xl); color: var(--text-muted); font-size: 0.8rem; }
.panel-state--error { color: var(--status-error); }
.spinner { width: 24px; height: 24px; animation: spin 1s linear infinite; color: var(--primary); }
@keyframes spin { to { transform: rotate(360deg); } }
.chart-wrapper { position: relative; margin-bottom: var(--space-md); }
.chart-canvas { width: 100%; height: 180px; background: var(--bg-hover); border: 1px solid var(--border-primary); border-radius: var(--radius-sm); }
.chart-tooltip { position: absolute; transform: translateX(-50%); background: var(--bg-secondary); border: 1px solid var(--border-primary); border-radius: var(--radius-sm); padding: var(--space-sm); box-shadow: var(--shadow-md); font-size: 0.65rem; pointer-events: none; z-index: 10; min-width: 100px; }
.tooltip-time { font-weight: 600; color: var(--text-primary); margin-bottom: 4px; }
.tooltip-row { display: flex; align-items: center; gap: 4px; }
.tooltip-dot { width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0; }
.tooltip-class { color: var(--text-secondary); flex: 1; }
.tooltip-count { color: var(--text-primary); font-weight: 600; }
.history-table-wrapper { max-height: 180px; overflow-y: auto; border: 1px solid var(--border-primary); border-radius: var(--radius-sm); }
.history-table { width: 100%; border-collapse: collapse; font-size: 0.7rem; }
.history-table th { position: sticky; top: 0; background: var(--bg-hover); padding: 4px 8px; text-align: left; color: var(--text-muted); font-weight: 600; text-transform: uppercase; border-bottom: 1px solid var(--border-primary); }
.history-table td { padding: 3px 8px; color: var(--text-secondary); border-bottom: 1px solid var(--bg-tertiary); }
.history-table tr:hover td { background: var(--bg-hover); }
</style>
