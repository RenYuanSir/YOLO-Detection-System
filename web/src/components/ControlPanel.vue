<template>
  <div class="card">
    <div class="card__header">
      <h3 class="card__title">
        <svg class="card__title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="4" y="4" width="16" height="16" rx="2"/>
          <path d="M4 12h16M12 4v16"/>
        </svg>
        控制面板
      </h3>
    </div>

    <!-- 视频源选择 -->
    <div class="control-section">
      <label class="section-label">视频源</label>
      <div class="radio-group">
        <label class="radio-label">
          <input
            type="radio"
            value="depthai"
            :checked="sourceType === 'depthai'"
            @change="$emit('update:sourceType', 'depthai')"
          />
          <svg class="radio-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="4" width="18" height="12" rx="2"/>
            <circle cx="12" cy="10" r="3"/>
            <path d="M8 22l4-6 4 6"/>
          </svg>
          <span class="radio-text">DepthAI 摄像头</span>
        </label>
        <label class="radio-label">
          <input
            type="radio"
            value="video"
            :checked="sourceType === 'video'"
            @change="$emit('update:sourceType', 'video')"
          />
          <svg class="radio-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="2" y="6" width="20" height="12" rx="2"/>
            <polygon points="10,10 10,14 14,12 10,10"/>
          </svg>
          <span class="radio-text">本地视频文件</span>
        </label>
      </div>

      <!-- 视频文件选择 -->
      <Transition name="slide">
        <div v-if="sourceType === 'video'" class="file-wrapper">
          <input
            ref="fileInput"
            type="file"
            accept="video/*"
            class="file-input"
            @change="handleFileChange"
          />
          <button
            type="button"
            class="btn btn--secondary btn--small"
            @click="fileInput?.click()"
          >
            <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>
            </svg>
            选择视频文件
          </button>
          <div v-if="selectedFileName" class="file-name">
            {{ selectedFileName }}
          </div>
        </div>
      </Transition>
    </div>

    <div class="divider"></div>

    <!-- 控制按钮 -->
    <div class="control-section">
      <label class="section-label">操作</label>
      <div class="button-group">
        <button
          class="btn btn--primary"
          :disabled="isRunning"
          @click="$emit('start')"
        >
          <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="5,3 19,12 5,21 5,3"/>
          </svg>
          开始检测
        </button>
        <button
          class="btn btn--secondary"
          :disabled="!isRunning"
          @click="$emit('stop')"
        >
          <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="6" y="6" width="12" height="12" rx="1"/>
          </svg>
          停止
        </button>
        <button
          class="btn btn--secondary btn--small"
          :disabled="!isRunning"
          @click="$emit('reset')"
        >
          <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/>
            <path d="M3 3v5h5"/>
          </svg>
          重置
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  sourceType: { type: String, default: 'depthai' },
  isRunning: { type: Boolean, default: false },
  selectedFileName: { type: String, default: '' }
})

const emit = defineEmits(['update:sourceType', 'fileSelected', 'start', 'stop', 'reset'])

const fileInput = ref(null)

function handleFileChange(event) {
  const file = event.target.files?.[0]
  if (file) {
    emit('fileSelected', file)
  }
}
</script>

<style scoped>
.control-section {
  margin-bottom: var(--space-md);
}

.control-section:last-child {
  margin-bottom: 0;
}

.section-label {
  display: block;
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: var(--space-sm);
}

.radio-text {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.radio-icon-svg {
  width: 16px;
  height: 16px;
  color: var(--text-muted);
  flex-shrink: 0;
}

.file-wrapper {
  margin-top: var(--space-sm);
  padding-left: 28px;
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.file-input {
  display: none;
}

.file-name {
  font-size: 0.75rem;
  color: var(--text-secondary);
  word-break: break-all;
}

.button-group {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-sm);
}

.btn-icon {
  width: 12px;
  height: 12px;
}

/* 过渡动画 */
.slide-enter-active,
.slide-leave-active {
  transition: all 200ms ease;
}

.slide-enter-from,
.slide-leave-to {
  opacity: 0;
  transform: translateY(-8px);
  max-height: 0;
  margin-top: 0;
}

.slide-enter-to,
.slide-leave-from {
  opacity: 1;
  transform: translateY(0);
  max-height: 50px;
}
</style>