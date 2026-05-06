<template>
  <div class="model-config-panel">
    <div v-if="loading" class="panel-state"><span>加载中...</span></div>

    <template v-else>
      <div class="config-section">
        <div class="section-header">
          <span class="section-title">推理配置</span>
          <span class="badge badge--secondary">需重启</span>
        </div>

        <div class="config-row">
          <label class="config-label">模型路径</label>
          <input type="text" class="input" v-model="config.model_path" />
        </div>

        <div class="config-row">
          <label class="config-label">推理尺寸</label>
          <select class="input" v-model.number="config.inference_size">
            <option :value="320">320×320</option>
            <option :value="416">416×416</option>
            <option :value="512">512×512</option>
            <option :value="640">640×640</option>
          </select>
        </div>

        <div class="config-row">
          <label class="config-label">CUDA 设备</label>
          <input type="text" class="input" v-model="config.cuda_device" />
        </div>

        <div class="config-row config-row--toggle">
          <label class="config-label">FP16 半精度</label>
          <button class="toggle-switch" :class="{ 'toggle-switch--on': config.use_fp16 }" @click="config.use_fp16 = !config.use_fp16" role="switch" :aria-checked="config.use_fp16">
            <span class="toggle-thumb"></span>
          </button>
        </div>

        <div class="config-row config-row--toggle">
          <label class="config-label">TensorRT 加速</label>
          <button class="toggle-switch" :class="{ 'toggle-switch--on': config.use_tensorrt }" @click="config.use_tensorrt = !config.use_tensorrt" role="switch" :aria-checked="config.use_tensorrt">
            <span class="toggle-thumb"></span>
          </button>
        </div>
      </div>

      <div class="config-section">
        <div class="section-header">
          <span class="section-title">运行时参数</span>
          <span class="badge badge--primary">即时生效</span>
        </div>

        <div class="config-row">
          <div class="config-label-row">
            <label class="config-label">置信度阈值</label>
            <span class="config-value">{{ config.confidence_threshold.toFixed(2) }}</span>
          </div>
          <input type="range" class="config-slider" :min="0.1" :max="0.9" :step="0.05" v-model.number="config.confidence_threshold" />
        </div>

        <div class="config-row">
          <label class="config-label">计数区域 (JSON)</label>
          <textarea class="input config-textarea" rows="2" v-model="regionText" placeholder="例如: [[0, 360], [640, 360]]"></textarea>
        </div>
      </div>

      <div class="config-actions">
        <button class="btn btn--primary btn--small" @click="save" :disabled="saving">{{ saving ? '保存中...' : '保存配置' }}</button>
        <span v-if="saveMsg" :class="saveMsgClass">{{ saveMsg }}</span>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useDetectionApi } from '../composables/useDetectionApi.js'

const api = useDetectionApi()

const config = reactive({
  model_path: '', inference_size: 640, cuda_device: 'cuda:0',
  use_fp16: true, use_tensorrt: false, confidence_threshold: 0.5, counting_region: null
})

const loading = ref(true)
const saving = ref(false)
const saveMsg = ref('')
const saveMsgClass = ref('')
const needsRestartFields = ref([])
const regionText = ref('')

async function load() {
  loading.value = true
  try {
    const data = await api.getModelConfig()
    Object.assign(config, data.config)
    needsRestartFields.value = data.needs_restart_fields || []
    regionText.value = config.counting_region ? JSON.stringify(config.counting_region) : ''
  } catch (e) { /* use defaults */ }
  finally { loading.value = false }
}

async function save() {
  saving.value = true; saveMsg.value = ''
  try {
    let region = null
    if (regionText.value.trim()) {
      try { region = JSON.parse(regionText.value) }
      catch {
        saveMsg.value = '计数区域 JSON 格式错误'; saveMsgClass.value = 'save-msg--err'
        saving.value = false; return
      }
    }

    const payload = { ...config, counting_region: region }
    const data = await api.updateModelConfig(payload)
    saveMsg.value = '保存成功'; saveMsgClass.value = 'save-msg--ok'

    const restartFields = data.needs_restart_fields || []
    if (restartFields.some(f => payload[f] !== undefined && payload[f] !== null)) {
      saveMsg.value = '已保存。部分配置需重启检测后生效。'; saveMsgClass.value = 'save-msg--warn'
    }
  } catch (e) {
    saveMsg.value = e.message || '保存失败'; saveMsgClass.value = 'save-msg--err'
  } finally {
    saving.value = false
    setTimeout(() => { saveMsg.value = '' }, 5000)
  }
}

onMounted(load)
</script>

<style scoped>
.model-config-panel { min-height: 200px; }
.panel-state { display: flex; align-items: center; justify-content: center; padding: var(--space-xl); color: var(--text-muted); font-size: 0.8rem; }
.config-section { margin-bottom: var(--space-md); padding-bottom: var(--space-md); border-bottom: 1px solid var(--border-primary); }
.config-section:last-of-type { border-bottom: none; }
.section-header { display: flex; align-items: center; gap: var(--space-sm); margin-bottom: var(--space-sm); }
.section-title { font-size: 0.75rem; font-weight: 600; color: var(--text-primary); }
.config-row { margin-bottom: var(--space-sm); }
.config-row--toggle { display: flex; align-items: center; justify-content: space-between; }
.config-row:last-child { margin-bottom: 0; }
.config-label { display: block; font-size: 0.7rem; color: var(--text-muted); margin-bottom: var(--space-xs); }
.config-label-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: var(--space-xs); }
.config-value { font-size: 0.7rem; font-weight: 600; color: var(--primary); font-family: var(--font-mono); }
.config-slider { -webkit-appearance: none; appearance: none; width: 100%; height: 4px; border-radius: 2px; background: var(--bg-tertiary); outline: none; }
.config-slider::-webkit-slider-thumb { -webkit-appearance: none; width: 14px; height: 14px; border-radius: 50%; background: var(--primary); cursor: pointer; border: 2px solid var(--bg-secondary); box-shadow: 0 1px 3px rgba(0,0,0,0.15); }
.config-textarea { resize: vertical; min-height: 36px; font-family: var(--font-mono); font-size: 0.7rem; }
.toggle-switch { position: relative; width: 36px; height: 20px; border-radius: 10px; background: var(--bg-tertiary); border: 1px solid var(--border-primary); cursor: pointer; transition: all var(--transition-fast); flex-shrink: 0; }
.toggle-switch--on { background: var(--primary); border-color: var(--primary-dark); }
.toggle-thumb { position: absolute; top: 2px; left: 2px; width: 14px; height: 14px; border-radius: 50%; background: white; transition: transform var(--transition-fast); box-shadow: 0 1px 2px rgba(0,0,0,0.1); }
.toggle-switch--on .toggle-thumb { transform: translateX(16px); }
.config-actions { display: flex; align-items: center; gap: var(--space-sm); }
.save-msg--ok { font-size: 0.7rem; color: var(--success); }
.save-msg--err { font-size: 0.7rem; color: var(--status-error); }
.save-msg--warn { font-size: 0.7rem; color: var(--status-warning); }
</style>
