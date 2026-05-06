const API_BASE = '/api/v1'

export function useDetectionApi() {
  async function getStatus() {
    const res = await fetch(`${API_BASE}/detection/status`)
    if (!res.ok) throw new Error('获取状态失败')
    return res.json()
  }

  async function getStats() {
    const res = await fetch(`${API_BASE}/stats/current`)
    if (!res.ok) throw new Error('获取统计失败')
    return res.json()
  }

  async function start(source) {
    const res = await fetch(`${API_BASE}/detection/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ source })
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || '启动失败')
    return data
  }

  async function stop() {
    const res = await fetch(`${API_BASE}/detection/stop`, {
      method: 'POST'
    })
    if (!res.ok) throw new Error('停止失败')
    return res.json()
  }

  async function reset() {
    const res = await fetch(`${API_BASE}/detection/reset`, {
      method: 'POST'
    })
    if (!res.ok) throw new Error('重置失败')
    return res.json()
  }

  async function upload(file) {
    const formData = new FormData()
    formData.append('file', file)
    const res = await fetch(`${API_BASE}/detection/upload`, {
      method: 'POST',
      body: formData
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.detail || '上传失败')
    return data
  }

  async function getHistory(date) {
    const res = await fetch(`${API_BASE}/stats/history?date=${date}`)
    if (!res.ok) throw new Error('获取历史记录失败')
    return res.json()
  }

  async function getAlarmConfig() {
    const res = await fetch(`${API_BASE}/system/alarm/config`)
    if (!res.ok) throw new Error('获取报警配置失败')
    return res.json()
  }

  async function saveAlarmConfig(config) {
    const res = await fetch(`${API_BASE}/system/alarm/config`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config)
    })
    if (!res.ok) throw new Error('保存报警配置失败')
    return res.json()
  }

  async function exportStats(start, end, format = 'csv') {
    const res = await fetch(`${API_BASE}/stats/export?start=${start}&end=${end}&format=${format}`)
    if (!res.ok) {
      const err = await res.json()
      throw new Error(err.detail || '导出失败')
    }
    return res
  }

  async function getModelConfig() {
    const res = await fetch(`${API_BASE}/system/model/config`)
    if (!res.ok) throw new Error('获取模型配置失败')
    return res.json()
  }

  async function updateModelConfig(config) {
    const res = await fetch(`${API_BASE}/system/model/config`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config)
    })
    if (!res.ok) throw new Error('保存模型配置失败')
    return res.json()
  }

  return {
    getStatus,
    getStats,
    start,
    stop,
    reset,
    upload,
    getHistory,
    getAlarmConfig,
    saveAlarmConfig,
    exportStats,
    getModelConfig,
    updateModelConfig
  }
}
