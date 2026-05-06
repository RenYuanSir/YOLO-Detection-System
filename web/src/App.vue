<template>
  <div class="app">
    <!-- 顶部导航栏 -->
    <NavBar
      :status="status"
      :fps="status.fps"
      :device-name="status.device_name"
      :usb-speed="status.usb_speed"
    />

    <!-- 主内容区 -->
    <main class="main-content">
      <!-- 左侧：视频流 -->
      <section class="video-section">
        <VideoPanel
          :stream-url="streamUrl"
          :is-running="status.running"
          :detection-count="stats.current_total"
        />
      </section>

      <!-- 右侧：信息面板 -->
      <aside class="info-section">
        <!-- 控制面板 -->
        <ControlPanel
          v-model:source-type="sourceType"
          :is-running="status.running"
          :selected-file-name="selectedFileName"
          @file-selected="handleFileSelected"
          @start="startDetection"
          @stop="stopDetection"
          @reset="resetCounter"
        />

        <!-- 实时统计 -->
        <StatsPanel
          :current-stats="stats.current_counts"
          :total-stats="stats.total_counts"
          :current-total="stats.current_total"
          :total-total="stats.total_total"
        />

        <!-- 系统指标 -->
        <MetricsPanel
          :fps="status.fps"
          :inference-time="status.inference_time"
          :cpu-usage="systemMetrics.cpu"
          :memory-usage="systemMetrics.memory"
        />

        <!-- 日志面板 -->
        <LogPanel :logs="logs" />

        <!-- 扩展板块 -->
        <ExtensionSlot class="extension-full-width" />
      </aside>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import NavBar from './components/NavBar.vue'
import VideoPanel from './components/VideoPanel.vue'
import ControlPanel from './components/ControlPanel.vue'
import StatsPanel from './components/StatsPanel.vue'
import MetricsPanel from './components/MetricsPanel.vue'
import LogPanel from './components/LogPanel.vue'
import ExtensionSlot from './components/ExtensionSlot.vue'
import { useDetectionApi } from './composables/useDetectionApi.js'
import { useSystemMetrics } from './composables/useSystemMetrics.js'

// 状态管理
const status = ref({
  running: false,
  source: null,
  fps: 0,
  device_name: null,
  usb_speed: null,
  inference_time: null
})

const stats = ref({
  current_counts: {},
  current_total: 0,
  total_counts: {},
  total_total: 0
})

const logs = ref([])
const sourceType = ref('depthai')
const videoUrl = ref('')
const selectedFile = ref(null)
const selectedFileName = ref('')
const isUploading = ref(false)

// 计算属性
const streamUrl = computed(() => {
  return status.value.running ? `/api/v1/stream/video_feed?t=${Date.now()}` : ''
})

//  composables
const { systemMetrics, startMonitoring, stopMonitoring } = useSystemMetrics()
const api = useDetectionApi()

let pollInterval = null
let statsInterval = null

// 方法
const addLog = (level, message) => {
  const time = new Date().toLocaleTimeString('zh-CN', { hour12: false })
  logs.value.unshift({ time, level, message })
  if (logs.value.length > 100) {
    logs.value.pop()
  }
}

const fetchStatus = async () => {
  try {
    const data = await api.getStatus()
    status.value = { ...status.value, ...data }
  } catch (e) {
    // 静默处理
  }
}

const fetchStats = async () => {
  if (!status.value.running) return
  try {
    const data = await api.getStats()
    stats.value = data
  } catch (e) {
    // 静默处理
  }
}

const handleFileSelected = async (file) => {
  selectedFile.value = file
  selectedFileName.value = file.name
  isUploading.value = true
  try {
    const data = await api.upload(file)
    videoUrl.value = data.path
    addLog('success', `视频已上传: ${data.filename}`)
  } catch (e) {
    addLog('error', e.message || '视频上传失败')
    selectedFile.value = null
    selectedFileName.value = ''
  } finally {
    isUploading.value = false
  }
}

const startDetection = async () => {
  let source
  if (sourceType.value === 'depthai') {
    source = 'depthai'
  } else {
    if (!videoUrl.value) {
      addLog('error', '请选择视频文件')
      return
    }
    source = videoUrl.value
  }

  try {
    const data = await api.start(source)
    addLog('success', `检测已启动: ${sourceType.value === 'depthai' ? 'DepthAI摄像头' : selectedFileName.value || '本地视频'}`)
    await fetchStatus()
  } catch (e) {
    addLog('error', e.message || '启动失败')
  }
}

const stopDetection = async () => {
  try {
    await api.stop()
    addLog('info', '检测已停止')
    await fetchStatus()
  } catch (e) {
    addLog('error', '停止失败')
  }
}

const resetCounter = async () => {
  try {
    await api.reset()
    addLog('info', '计数器已重置')
    await fetchStats()
  } catch (e) {
    addLog('error', '重置失败')
  }
}

// 生命周期
onMounted(() => {
  fetchStatus()
  startMonitoring(() => status.value.fps)

  pollInterval = setInterval(fetchStatus, 2000)
  statsInterval = setInterval(fetchStats, 1000)
})

onUnmounted(() => {
  clearInterval(pollInterval)
  clearInterval(statsInterval)
  stopMonitoring()
})
</script>

<style scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-primary);
}

.main-content {
  flex: 1;
  display: grid;
  grid-template-columns: 1fr minmax(520px, 600px);
  gap: var(--space-md);
  padding: var(--space-md);
  width: 100%;
}

.video-section {
  min-height: 0;
}

.info-section {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-md);
  align-content: start;
}

.info-section > :deep(.card),
.info-section > :deep(.log-card),
.info-section > :deep(.extension-card) {
  min-width: 0;
}

.extension-full-width {
  grid-column: span 2;
}

@media (max-width: 1100px) {
  .main-content {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .info-section {
    grid-template-columns: 1fr;
  }

  .extension-full-width {
    grid-column: span 1;
  }
}
</style>