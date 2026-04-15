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

  return {
    getStatus,
    getStats,
    start,
    upload,
    stop,
    reset
  }
}
