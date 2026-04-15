<template>
  <div class="video-panel" :class="{ 'video-panel--active': isRunning }">
    <!-- 视频流 -->
    <div class="video-container">
      <img
        v-if="streamUrl"
        :src="streamUrl"
        alt="检测视频流"
        class="video-stream"
        @error="handleImageError"
      />
      <div v-else class="video-placeholder">
        <div class="placeholder-content">
          <div class="placeholder-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <rect x="3" y="3" width="18" height="18" rx="2"/>
              <circle cx="12" cy="12" r="4"/>
              <path d="M12 8v8M8 12h8"/>
            </svg>
          </div>
          <p class="placeholder-text">视频流未启动</p>
          <p class="placeholder-subtext">点击"开始检测"启动视频流</p>
        </div>
      </div>
      
      <!-- 检测框叠加层 -->
      <div v-if="isRunning" class="detection-overlay">
        <div class="overlay-corner overlay-corner--tl"></div>
        <div class="overlay-corner overlay-corner--tr"></div>
        <div class="overlay-corner overlay-corner--bl"></div>
        <div class="overlay-corner overlay-corner--br"></div>
      </div>
    </div>
    
    <!-- 底部信息栏 -->
    <div v-if="isRunning" class="video-info">
      <div class="info-item">
        <span class="info-label">检测目标</span>
        <span class="info-value font-mono">{{ detectionCount }}</span>
      </div>
      <div class="info-item">
        <span class="info-label">分辨率</span>
        <span class="info-value font-mono">1920×1080</span>
      </div>
      <div class="info-item">
        <span class="info-label">编码</span>
        <span class="info-value font-mono">MJPEG</span>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  streamUrl: { type: String, default: '' },
  isRunning: { type: Boolean, default: false },
  detectionCount: { type: Number, default: 0 }
})

const handleImageError = () => {
  console.warn('视频流加载失败')
}
</script>

<style scoped>
.video-panel {
  background: var(--bg-card);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-md);
  overflow: hidden;
  transition: border-color var(--transition-fast);
}

.video-panel--active {
  border-color: var(--border-glow);
  box-shadow: 0 0 30px rgba(0, 212, 170, 0.1);
}

.video-container {
  position: relative;
  aspect-ratio: 16 / 9;
  background: var(--bg-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.video-stream {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.video-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
}

.placeholder-content {
  text-align: center;
  padding: var(--space-xl);
}

.placeholder-icon {
  width: 64px;
  height: 64px;
  margin: 0 auto var(--space-md);
  color: var(--text-muted);
  opacity: 0.5;
}

.placeholder-icon svg {
  width: 100%;
  height: 100%;
}

.placeholder-text {
  font-size: 1.1rem;
  color: var(--text-secondary);
  margin-bottom: var(--space-xs);
}

.placeholder-subtext {
  font-size: 0.875rem;
  color: var(--text-muted);
}

/* 检测框叠加层 */
.detection-overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.overlay-corner {
  position: absolute;
  width: 24px;
  height: 24px;
  border-color: var(--primary);
  opacity: 0.6;
}

.overlay-corner--tl {
  top: 16px;
  left: 16px;
  border-top: 2px solid;
  border-left: 2px solid;
}

.overlay-corner--tr {
  top: 16px;
  right: 16px;
  border-top: 2px solid;
  border-right: 2px solid;
}

.overlay-corner--bl {
  bottom: 16px;
  left: 16px;
  border-bottom: 2px solid;
  border-left: 2px solid;
}

.overlay-corner--br {
  bottom: 16px;
  right: 16px;
  border-bottom: 2px solid;
  border-right: 2px solid;
}

/* 底部信息栏 */
.video-info {
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: var(--space-sm) var(--space-md);
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-primary);
}

.info-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.info-label {
  font-size: 0.7rem;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-value {
  font-size: 1rem;
  font-weight: 600;
  color: var(--primary);
}
</style>
