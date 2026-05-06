<template>
  <div class="alarm-panel">
    <div class="alarm-row alarm-row--toggle">
      <span class="alarm-label">启用报警</span>
      <button
        class="toggle-switch" :class="{ 'toggle-switch--on': config.enabled }"
        @click="config.enabled = !config.enabled" role="switch" :aria-checked="config.enabled"
      >
        <span class="toggle-thumb"></span>
      </button>
    </div>

    <div class="alarm-row">
      <div class="alarm-label-row">
        <span class="alarm-label">CPU 阈值</span>
        <span class="alarm-value">{{ config.cpu_threshold }}%</span>
      </div>
      <input type="range" class="alarm-slider" :min="50" :max="100" :step="5" :disabled="!config.enabled" v-model.number="config.cpu_threshold" />
    </div>

    <div class="alarm-row">
      <div class="alarm-label-row">
        <span class="alarm-label">内存阈值</span>
        <span class="alarm-value">{{ config.memory_threshold }}%</span>
      </div>
      <input type="range" class="alarm-slider" :min="50" :max="100" :step="5" :disabled="!config.enabled" v-model.number="config.memory_threshold" />
    </div>

    <div class="alarm-row">
      <div class="alarm-label-row">
        <span class="alarm-label">最低 FPS</span>
        <span class="alarm-value">{{ config.fps_min_threshold }}</span>
      </div>
      <input type="range" class="alarm-slider" :min="1" :max="30" :step="1" :disabled="!config.enabled" v-model.number="config.fps_min_threshold" />
    </div>

    <div class="alarm-row">
      <div class="alarm-label-row">
        <span class="alarm-label">冷却时间</span>
        <span class="alarm-value">{{ config.cooldown_seconds }}s</span>
      </div>
      <input type="range" class="alarm-slider" :min="10" :max="300" :step="10" :disabled="!config.enabled" v-model.number="config.cooldown_seconds" />
    </div>

    <div class="alarm-actions">
      <button class="btn btn--primary btn--small" @click="save" :disabled="saving">
        {{ saving ? '保存中...' : '保存配置' }}
      </button>
      <span v-if="saveMsg" class="save-msg" :class="saveMsgClass">{{ saveMsg }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useDetectionApi } from '../composables/useDetectionApi.js'

const api = useDetectionApi()

const config = reactive({
  enabled: true, cpu_threshold: 80, memory_threshold: 85, fps_min_threshold: 5, cooldown_seconds: 30
})

const saving = ref(false)
const saveMsg = ref('')
const saveMsgClass = ref('')

async function load() {
  try {
    const data = await api.getAlarmConfig()
    Object.assign(config, data)
  } catch (e) { /* use defaults */ }
}

async function save() {
  saving.value = true; saveMsg.value = ''
  try {
    const data = await api.saveAlarmConfig({ ...config })
    Object.assign(config, data)
    saveMsg.value = '保存成功'; saveMsgClass.value = 'save-msg--ok'
  } catch (e) {
    saveMsg.value = e.message || '保存失败'; saveMsgClass.value = 'save-msg--err'
  } finally {
    saving.value = false
    setTimeout(() => { saveMsg.value = '' }, 3000)
  }
}

onMounted(load)
</script>

<style scoped>
.alarm-panel { display: flex; flex-direction: column; gap: var(--space-md); }
.alarm-row { display: flex; flex-direction: column; gap: var(--space-xs); }
.alarm-row--toggle { flex-direction: row; justify-content: space-between; align-items: center; }
.alarm-label-row { display: flex; justify-content: space-between; align-items: center; }
.alarm-label { font-size: 0.75rem; color: var(--text-secondary); }
.alarm-value { font-size: 0.7rem; font-weight: 600; color: var(--primary); font-family: var(--font-mono); }
.alarm-slider { -webkit-appearance: none; appearance: none; width: 100%; height: 4px; border-radius: 2px; background: var(--bg-tertiary); outline: none; }
.alarm-slider::-webkit-slider-thumb { -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%; background: var(--primary); cursor: pointer; border: 2px solid var(--bg-secondary); box-shadow: 0 1px 3px rgba(0,0,0,0.15); }
.alarm-slider:disabled { opacity: 0.3; }
.toggle-switch { position: relative; width: 36px; height: 20px; border-radius: 10px; background: var(--bg-tertiary); border: 1px solid var(--border-primary); cursor: pointer; transition: all var(--transition-fast); flex-shrink: 0; }
.toggle-switch--on { background: var(--primary); border-color: var(--primary-dark); }
.toggle-thumb { position: absolute; top: 2px; left: 2px; width: 14px; height: 14px; border-radius: 50%; background: white; transition: transform var(--transition-fast); box-shadow: 0 1px 2px rgba(0,0,0,0.1); }
.toggle-switch--on .toggle-thumb { transform: translateX(16px); }
.alarm-actions { display: flex; align-items: center; gap: var(--space-sm); }
.save-msg { font-size: 0.7rem; }
.save-msg--ok { color: var(--success); }
.save-msg--err { color: var(--status-error); }
</style>
