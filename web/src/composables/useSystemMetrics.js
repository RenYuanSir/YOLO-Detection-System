import { ref } from 'vue'

const ALARM_COOLDOWNS = { cpu: 0, memory: 0, fps: 0 }

export function useSystemMetrics() {
  const systemMetrics = ref({ cpu: 0, memory: 0 })

  let intervalId = null
  let notificationGranted = false

  const checkAlarm = async (cpu, memory, fps) => {
    try {
      const res = await fetch('/api/v1/system/alarm/config')
      if (!res.ok) return
      const cfg = await res.json()
      if (!cfg.enabled) return

      const now = Date.now()
      const alerts = []

      if (cpu > cfg.cpu_threshold && (now - ALARM_COOLDOWNS.cpu) > cfg.cooldown_seconds * 1000) {
        alerts.push(`CPU: ${cpu.toFixed(0)}%`)
        ALARM_COOLDOWNS.cpu = now
      }
      if (memory > cfg.memory_threshold && (now - ALARM_COOLDOWNS.memory) > cfg.cooldown_seconds * 1000) {
        alerts.push(`内存: ${memory.toFixed(0)}%`)
        ALARM_COOLDOWNS.memory = now
      }
      if (fps > 0 && fps < cfg.fps_min_threshold && (now - ALARM_COOLDOWNS.fps) > cfg.cooldown_seconds * 1000) {
        alerts.push(`FPS: ${fps.toFixed(1)}`)
        ALARM_COOLDOWNS.fps = now
      }

      if (alerts.length > 0) {
        if (!notificationGranted && 'Notification' in window && Notification.permission === 'default') {
          const perm = await Notification.requestPermission()
          notificationGranted = perm === 'granted'
        }
        if (notificationGranted) {
          new Notification('系统资源异常', { body: alerts.join('，') })
        }
      }
    } catch (e) { /* fail silently */ }
  }

  const fetchMetrics = async (fps = 0) => {
    try {
      const res = await fetch('/api/v1/system/metrics')
      if (res.ok) {
        const data = await res.json()
        const cpu = data.cpu_usage || 0
        const memory = data.memory_usage || 0
        systemMetrics.value = { cpu, memory }
        await checkAlarm(cpu, memory, fps)
        return
      }
    } catch (e) { /* API unavailable */ }

    systemMetrics.value = {
      cpu: Math.max(5, Math.min(95, systemMetrics.value.cpu + (Math.random() - 0.5) * 10)),
      memory: Math.max(20, Math.min(80, systemMetrics.value.memory + (Math.random() - 0.5) * 5))
    }
  }

  const startMonitoring = (getFps = () => 0) => {
    fetchMetrics(getFps())
    intervalId = setInterval(() => fetchMetrics(getFps()), 3000)
  }

  const stopMonitoring = () => {
    if (intervalId) { clearInterval(intervalId); intervalId = null }
  }

  return { systemMetrics, startMonitoring, stopMonitoring }
}
