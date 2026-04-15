import { ref, onMounted, onUnmounted } from 'vue'

export function useSystemMetrics() {
  const systemMetrics = ref({
    cpu: 0,
    memory: 0
  })
  
  let intervalId = null
  
  // 模拟系统指标（在真实环境中替换为实际API调用）
  const fetchMetrics = async () => {
    try {
      // 尝试从API获取真实数据
      const res = await fetch('/api/v1/system/metrics')
      if (res.ok) {
        const data = await res.json()
        systemMetrics.value = {
          cpu: data.cpu_usage || 0,
          memory: data.memory_usage || 0
        }
        return
      }
    } catch (e) {
      // API不可用，使用模拟数据
    }
    
    // 模拟数据（用于演示）
    systemMetrics.value = {
      cpu: Math.max(5, Math.min(95, systemMetrics.value.cpu + (Math.random() - 0.5) * 10)),
      memory: Math.max(20, Math.min(80, systemMetrics.value.memory + (Math.random() - 0.5) * 5))
    }
  }
  
  const startMonitoring = () => {
    fetchMetrics()
    intervalId = setInterval(fetchMetrics, 3000)
  }
  
  const stopMonitoring = () => {
    if (intervalId) {
      clearInterval(intervalId)
      intervalId = null
    }
  }
  
  return {
    systemMetrics,
    startMonitoring,
    stopMonitoring
  }
}
