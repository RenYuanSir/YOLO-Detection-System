<template>
  <div class="card extension-card">
    <div class="card__header">
      <h3 class="card__title">
        <span class="card__title-icon">🔌</span>
        扩展模块
      </h3>
      <span class="badge badge--secondary">预留</span>
    </div>
    
    <div class="extension-content">
      <div class="extension-placeholder">
        <div class="placeholder-grid">
          <div class="placeholder-item" title="可添加: 历史记录">
            <span class="item-icon">📜</span>
            <span class="item-label">历史记录</span>
          </div>
          <div class="placeholder-item" title="可添加: 报警设置">
            <span class="item-icon">🔔</span>
            <span class="item-label">报警设置</span>
          </div>
          <div class="placeholder-item" title="可添加: 数据导出">
            <span class="item-icon">📤</span>
            <span class="item-label">数据导出</span>
          </div>
          <div class="placeholder-item" title="可添加: 模型配置">
            <span class="item-icon">⚙️</span>
            <span class="item-label">模型配置</span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 扩展接口说明 -->
    <div class="extension-hint">
      <p class="hint-text">
        <span class="hint-icon">💡</span>
        此区域预留用于扩展功能模块
      </p>
    </div>
  </div>
</template>

<style scoped>
.extension-card {
  border-style: dashed;
  border-color: var(--border-secondary);
  background: transparent;
}

.extension-content {
  padding: var(--space-sm) 0;
}

.extension-placeholder {
  opacity: 0.6;
}

.placeholder-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-sm);
}

.placeholder-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-xs);
  padding: var(--space-md);
  background: var(--bg-card);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.placeholder-item:hover {
  border-color: var(--primary);
  background: var(--bg-hover);
  opacity: 1;
}

.item-icon {
  font-size: 1.5rem;
}

.item-label {
  font-size: 0.75rem;
  color: var(--text-muted);
}

.extension-hint {
  margin-top: var(--space-md);
  padding-top: var(--space-md);
  border-top: 1px solid var(--border-primary);
}

.hint-text {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-sm);
  font-size: 0.8rem;
  color: var(--text-muted);
}

.hint-icon {
  opacity: 0.7;
}
</style>
