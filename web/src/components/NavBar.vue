<template>
  <header class="navbar">
    <div class="navbar__brand">
      <div class="navbar__logo">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 2L2 7l10 5 10-5-10-5z"/>
          <path d="M2 17l10 5 10-5"/>
          <path d="M2 12l10 5 10-5"/>
        </svg>
      </div>
      <h1 class="navbar__title">AI目标检测系统</h1>
      <span class="navbar__version">v2.0</span>
    </div>

    <div class="navbar__status">
      <!-- 运行状态 -->
      <div class="status-item">
        <span
          class="status-dot"
          :class="{ 'status-dot--running': status.running }"
        />
        <span class="status-text">{{ status.running ? '运行中' : '就绪' }}</span>
      </div>

      <!-- FPS显示 -->
      <div v-if="fps > 0" class="status-item">
        <svg class="status-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
        </svg>
        <span class="status-value font-mono">{{ fps }}</span>
        <span class="status-unit">FPS</span>
      </div>

      <!-- 设备信息 -->
      <div v-if="deviceName" class="status-item status-item--device">
        <svg class="status-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="2" y="3" width="20" height="14" rx="2"/>
          <line x1="8" y1="21" x2="16" y2="21"/>
          <line x1="12" y1="17" x2="12" y2="21"/>
        </svg>
        <span class="status-text">{{ deviceName }}</span>
        <span v-if="usbSpeed" class="badge badge--secondary">{{ usbSpeed }}</span>
      </div>
    </div>
  </header>
</template>

<script setup>
defineProps({
  status: { type: Object, required: true },
  fps: { type: Number, default: 0 },
  deviceName: { type: String, default: '' },
  usbSpeed: { type: String, default: '' }
})
</script>

<style scoped>
.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-sm) var(--space-lg);
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-primary);
}

.navbar__brand {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.navbar__logo {
  width: 28px;
  height: 28px;
  color: var(--primary);
}

.navbar__logo svg {
  width: 100%;
  height: 100%;
}

.navbar__title {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 0.3px;
}

.navbar__version {
  font-size: 0.65rem;
  font-weight: 500;
  color: var(--primary);
  background: var(--primary-glow);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
  border: 1px solid rgba(37, 99, 235, 0.2);
}

.navbar__status {
  display: flex;
  align-items: center;
  gap: var(--space-lg);
}

.status-item {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  font-size: 0.8rem;
}

.status-text {
  color: var(--text-secondary);
}

.status-icon {
  width: 14px;
  height: 14px;
  color: var(--text-muted);
}

.status-value {
  color: var(--primary);
  font-weight: 600;
  font-size: 1rem;
}

.status-unit {
  color: var(--text-muted);
  font-size: 0.7rem;
}

.status-item--device {
  padding-left: var(--space-md);
  border-left: 1px solid var(--border-primary);
}

@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    gap: var(--space-md);
    padding: var(--space-md);
  }

  .navbar__status {
    flex-wrap: wrap;
    justify-content: center;
    gap: var(--space-md);
  }

  .status-item--device {
    padding-left: 0;
    border-left: none;
  }
}
</style>