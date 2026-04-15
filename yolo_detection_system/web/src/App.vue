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
          :selected-file-name="selectedFileName"
          :is-running="status.running"
          :is-uploading="isUploading"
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
        
        <!-- 系统指标 - 可扩展 -->
        <MetricsPanel
          :fps="status.fps"
          :inference-time="status.inference_time"
          :cpu-usage="systemMetrics.cpu"
          :memory-usage="systemMetrics.memory"
        />
        
        <!-- 日志面板 -->
        <LogPanel :logs="logs" />
        
        <!-- 预留扩展板块 -->
        <ExtensionSlot />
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
const selectedFileName = ref('')
const isUploading = ref(false)

// 计算属性
const streamUrl = computed(() => {
  return status.value.running ? '/api/v1/stream/video_feed' : ''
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
    // 静默处理，避免频繁错误日志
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
  isUploading.value = true
  try {
    const data = await api.upload(file)
    videoUrl.value = data.path
    selectedFileName.value = data.filename
    addLog('success', `视频已上传: ${data.filename}`)
  } catch (e) {
    addLog('error', e.message || '视频上传失败')
    videoUrl.value = ''
    selectedFileName.value = ''
  } finally {
    isUploading.value = false
  }
}

const startDetection = async () => {
  const source = sourceType.value === 'depthai' ? 'depthai' : videoUrl.value
  if (!source) {
    addLog('error', '请选择视频源')
    return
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
  startMonitoring()
  
  // 状态轮询 - 2秒
  pollInterval = setInterval(fetchStatus, 2000)
  
  // 统计轮询 - 1秒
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
  grid-template-columns: 1fr 380px;
  gap: var(--space-md);
  padding: var(--space-md);
  max-width: 1920px;
  margin: 0 auto;
  width: 100%;
}

.video-section {
  min-height: 0;
}

.info-section {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
  height: fit-content;
}

/* 响应式布局 */
@media (max-width: 1200px) {
  .main-content {
    grid-template-columns: 1fr 320px;
  }
}

@media (max-width: 992px) {
  .main-content {
    grid-template-columns: 1fr;
  }
  
  .info-section {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .info-section {
    grid-template-columns: 1fr;
  }
}
</style>
