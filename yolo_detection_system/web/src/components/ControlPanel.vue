<template>
  <div class="card">
    <div class="card__header">
      <h3 class="card__title">
        <span class="card__title-icon">🎮</span>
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
          <span class="radio-text">
            <span class="radio-icon">📷</span>
            DepthAI 摄像头
          </span>
        </label>
        <label class="radio-label">
          <input
            type="radio"
            value="video"
            :checked="sourceType === 'video'"
            @change="$emit('update:sourceType', 'video')"
          />
          <span class="radio-text">
            <span class="radio-icon">🎬</span>
            本地视频文件
          </span>
        </label>
      </div>
      
      <!-- 视频路径输入 -->
      <Transition name="slide">
        <div v-if="sourceType === 'video'" class="input-wrapper">
          <input
            type="text"
            class="input"
            placeholder="/path/to/video.mp4"
            :value="videoUrl"
            @input="$emit('update:videoUrl', $event.target.value)"
          />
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
          <span class="btn-icon">▶</span>
          开始检测
        </button>
        <button
          class="btn btn--secondary"
          :disabled="!isRunning"
          @click="$emit('stop')"
        >
          <span class="btn-icon">⏹</span>
          停止
        </button>
        <button
          class="btn btn--secondary btn--small"
          :disabled="!isRunning"
          @click="$emit('reset')"
        >
          <span class="btn-icon">🔄</span>
          重置
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  sourceType: { type: String, default: 'depthai' },
  videoUrl: { type: String, default: '' },
  isRunning: { type: Boolean, default: false }
})

defineEmits(['update:sourceType', 'update:videoUrl', 'start', 'stop', 'reset'])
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
  font-size: 0.75rem;
  font-weight: 500;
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

.radio-icon {
  font-size: 1.1em;
  opacity: 0.8;
}

.input-wrapper {
  margin-top: var(--space-sm);
  padding-left: 28px;
}

.button-group {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-sm);
}

.btn-icon {
  font-size: 0.85em;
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
