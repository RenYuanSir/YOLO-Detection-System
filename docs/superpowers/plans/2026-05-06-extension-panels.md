# Extension Panels Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement all 4 reserved extension modules (History, Alarm, Export, Model Config) in the Vue3 frontend with corresponding FastAPI backend endpoints.

**Architecture:** Each panel is an independent Vue 3 SFC with a tab bar in ExtensionSlot.vue for navigation. Three new backend endpoints provide alarm config, stats export, and model config read/write. The existing stats history endpoint is reused as-is. Alarm checking logic runs in the frontend via useSystemMetrics.js, leveraging the existing metrics polling interval.

**Tech Stack:** Vue 3.4 (Composition API, SFC), Vite 5, FastAPI (Python), psutil, pydantic

---

## File Structure

```
New files:
  web/src/components/HistoryPanel.vue          — Trend chart + data table
  web/src/components/AlarmPanel.vue            — Threshold sliders + save
  web/src/components/ExportPanel.vue           — Date-range picker + download
  web/src/components/ModelConfigPanel.vue      — Read/write model params
  app/schemas/alarm.py                         — Pydantic schema for alarm config
  app/schemas/model_config.py                  — Pydantic schema for model config

Modified files:
  web/src/components/ExtensionSlot.vue         — Tab bar router (total rewrite)
  web/src/composables/useDetectionApi.js       — Add 5 API methods
  web/src/composables/useSystemMetrics.js      — Add alarm checking logic
  app/api/v1/system.py                         — Add alarm + model config routes
  app/api/v1/stats.py                          — Add export route
  tests/test_api.py                            — Add endpoint tests

Config files (auto-created):
  logs/alarm_config.json     — Alarm thresholds (defaults on first access)
  logs/model_config.json     — Model configuration overrides
```

All files already exist for modification except the schemas which are simple pydantic models following the existing `DetectionStatus` pattern in `app/schemas/detection.py`.

---

### Task 1: Backend — Alarm config schema and endpoints

**Files:**
- Create: `app/schemas/alarm.py`
- Modify: `app/api/v1/system.py`

- [ ] **Step 1: Create alarm config schema**

```python
from pydantic import BaseModel, Field


class AlarmConfig(BaseModel):
    enabled: bool = True
    cpu_threshold: int = Field(default=80, ge=50, le=100)
    memory_threshold: int = Field(default=85, ge=50, le=100)
    fps_min_threshold: int = Field(default=5, ge=1, le=30)
    cooldown_seconds: int = Field(default=30, ge=10, le=300)
```

Write this file at `app/schemas/alarm.py`.

- [ ] **Step 2: Add alarm config routes to system.py**

Add these routes to `app/api/v1/system.py` (after the existing `get_system_metrics` route):

```python
import json
from pathlib import Path
from app.schemas.alarm import AlarmConfig

ALARM_CONFIG_PATH = Path("logs/alarm_config.json")


def _load_alarm_config() -> AlarmConfig:
    if ALARM_CONFIG_PATH.exists():
        with open(ALARM_CONFIG_PATH, "r", encoding="utf-8") as f:
            return AlarmConfig(**json.load(f))
    return AlarmConfig()


def _save_alarm_config(config: AlarmConfig) -> None:
    ALARM_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(ALARM_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config.model_dump(), f, indent=2)


@router.get("/alarm/config", response_model=AlarmConfig)
def get_alarm_config():
    return _load_alarm_config()


@router.post("/alarm/config", response_model=AlarmConfig)
def update_alarm_config(config: AlarmConfig):
    _save_alarm_config(config)
    return config
```

- [ ] **Step 3: Run backend to verify no import errors**

Run: `cd D:/yoloProject/yolo_detection_system && source activate yolov12 && python -c "from app.api.v1.system import router; print('OK')"`  
Expected: "OK" printed, no errors.

- [ ] **Step 4: Commit**

```bash
git add app/schemas/alarm.py app/api/v1/system.py
git commit -m "feat: add alarm config GET/POST endpoints with JSON persistence"
```

---

### Task 2: Backend — Stats export endpoint

**Files:**
- Modify: `app/api/v1/stats.py`

- [ ] **Step 1: Add export route to stats.py**

Add this import and route to `app/api/v1/stats.py`:

Add at top:
```python
from datetime import datetime, date
from typing import Optional
from fastapi.responses import Response, JSONResponse
import csv
import io
```

Add the route after the `get_history` function:
```python
@router.get("/export")
def export_stats(
    start: str,
    end: str,
    format: str = "csv",
):
    """Export detection stats for a date range as CSV or JSON."""
    try:
        start_date = datetime.strptime(start, "%Y-%m-%d").date()
        end_date = datetime.strptime(end, "%Y-%m-%d").date()
    except ValueError:
        return JSONResponse(status_code=400, content={"detail": "日期格式错误，使用 YYYY-MM-DD"})

    if start_date > end_date:
        return JSONResponse(status_code=400, content={"detail": "开始日期不能晚于结束日期"})

    # Collect records from daily log files
    all_records = []
    current = start_date
    while current <= end_date:
        log_file = settings.LOG_DIR / f"{current.isoformat()}.json"
        if log_file.exists():
            with open(log_file, "r", encoding="utf-8") as f:
                day_records = json.load(f)
                for r in day_records:
                    r["date"] = current.isoformat()
                    r["class"] = r.get("class", "unknown")
                    r["count"] = r.get("count", 0)
                all_records.extend(day_records)
        current = date(current.year, current.month, current.day)
        from datetime import timedelta
        current = current + timedelta(days=1)

    if format == "json":
        return JSONResponse(content=all_records)

    # CSV format
    output = io.StringIO()
    writer = csv.writer(output)
    # UTF-8 BOM for Excel
    output.write("﻿")
    writer.writerow(["日期", "时间", "类别", "数量"])
    for r in all_records:
        writer.writerow([r.get("date", ""), r.get("timestamp", ""), r.get("class", ""), r.get("count", 0)])

    return Response(
        content=output.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8-sig",
        headers={"Content-Disposition": f"attachment; filename=detection_stats_{start}_{end}.csv"},
    )
```

- [ ] **Step 2: Fix the timedelta import**

Note: The `from datetime import timedelta` inside the while loop is ugly but functional. Move it to the top-level import:

Change the top datetime import to: `from datetime import datetime, date, timedelta`

And remove the inline import from the while loop body.

- [ ] **Step 3: Verify the route loads**

Run: `cd D:/yoloProject/yolo_detection_system && source activate yolov12 && python -c "from app.api.v1.stats import router; print('OK')"`  
Expected: "OK"

- [ ] **Step 4: Commit**

```bash
git add app/api/v1/stats.py
git commit -m "feat: add stats export endpoint with CSV/JSON format support"
```

---

### Task 3: Backend — Model config schema and endpoints

**Files:**
- Create: `app/schemas/model_config.py`
- Modify: `app/api/v1/system.py`

- [ ] **Step 1: Create model config schema**

Write `app/schemas/model_config.py`:

```python
from pathlib import Path
from typing import Optional, List
from pydantic import BaseModel, Field


class ModelConfig(BaseModel):
    model_path: str = "models/best.pt"
    inference_size: int = Field(default=640, ge=320, le=1280)
    cuda_device: str = "cuda:0"
    use_fp16: bool = True
    use_tensorrt: bool = False
    confidence_threshold: float = Field(default=0.5, ge=0.1, le=0.9)
    counting_region: Optional[List[List[int]]] = None


class ModelConfigResponse(BaseModel):
    config: ModelConfig
    needs_restart_fields: list[str] = ["model_path", "inference_size", "cuda_device", "use_fp16", "use_tensorrt"]
    hot_reload_fields: list[str] = ["confidence_threshold", "counting_region"]


class ModelConfigUpdate(BaseModel):
    model_path: Optional[str] = None
    inference_size: Optional[int] = None
    cuda_device: Optional[str] = None
    use_fp16: Optional[bool] = None
    use_tensorrt: Optional[bool] = None
    confidence_threshold: Optional[float] = None
    counting_region: Optional[List[List[int]]] = None
```

- [ ] **Step 2: Add model config routes to system.py**

Add to `app/api/v1/system.py`:

```python
import json
from app.schemas.model_config import ModelConfig, ModelConfigResponse, ModelConfigUpdate

MODEL_CONFIG_PATH = Path("logs/model_config.json")


def _load_model_config() -> ModelConfig:
    """Load from JSON file, falling back to pydantic-settings defaults for missing keys."""
    file_data = {}
    if MODEL_CONFIG_PATH.exists():
        with open(MODEL_CONFIG_PATH, "r", encoding="utf-8") as f:
            file_data = json.load(f)
    defaults = {
        "model_path": str(settings.MODEL_PATH),
        "inference_size": settings.INFERENCE_SIZE[0],
        "cuda_device": settings.CUDA_DEVICE,
        "use_fp16": settings.USE_FP16,
        "use_tensorrt": settings.USE_TENSORRT,
        "confidence_threshold": 0.5,
        "counting_region": settings.COUNTING_REGION,
    }
    merged = {**defaults, **{k: v for k, v in file_data.items() if v is not None}}
    return ModelConfig(**merged)


def _save_model_config(config_data: dict) -> None:
    MODEL_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(MODEL_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config_data, f, indent=2)


@router.get("/model/config", response_model=ModelConfigResponse)
def get_model_config():
    config = _load_model_config()
    return ModelConfigResponse(
        config=config,
        needs_restart_fields=["model_path", "inference_size", "cuda_device", "use_fp16", "use_tensorrt"],
        hot_reload_fields=["confidence_threshold", "counting_region"],
    )


@router.put("/model/config", response_model=ModelConfigResponse)
def update_model_config(update: ModelConfigUpdate):
    current = _load_model_config()
    update_data = update.model_dump(exclude_unset=True)
    needs_restart = False

    for field, value in update_data.items():
        if hasattr(current, field) and value is not None:
            setattr(current, field, value)

    restart_fields = {"model_path", "inference_size", "cuda_device", "use_fp16", "use_tensorrt"}
    if any(field in update_data for field in restart_fields):
        needs_restart = True

    _save_model_config(current.model_dump())

    return ModelConfigResponse(
        config=current,
        needs_restart_fields=list(restart_fields),
        hot_reload_fields=["confidence_threshold", "counting_region"],
    )
```

- [ ] **Step 3: Fix the `json` import duplication**

Since Task 1 already added `import json` to system.py, verify it's only imported once. If duplicate, remove it.

- [ ] **Step 4: Verify the route loads**

Run: `cd D:/yoloProject/yolo_detection_system && source activate yolov12 && python -c "from app.api.v1.system import router; print('OK')"`  
Expected: "OK"

- [ ] **Step 5: Commit**

```bash
git add app/schemas/model_config.py app/api/v1/system.py
git commit -m "feat: add model config GET/PUT endpoints with JSON persistence"
```

---

### Task 4: Frontend — Extend useDetectionApi.js

**Files:**
- Modify: `web/src/composables/useDetectionApi.js`

- [ ] **Step 1: Add 5 new API methods**

Add these methods inside the `useDetectionApi()` function return object, before the existing `return { getStatus, ... }`:

```javascript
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
```

And add them to the return statement: the existing return is `return { getStatus, getStats, start, stop, reset, upload }`. Change to:

```javascript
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
```

To view the current return statement: `web/src/composables/useDetectionApi.js:55-61`.

- [ ] **Step 2: Verify with Vite dev server**

Run: `cd D:/yoloProject/yolo_detection_system/web && npx vite build --emptyOutDir false 2>&1 | tail -5`  
Expected: Build succeeds, no errors related to useDetectionApi.js.

- [ ] **Step 3: Commit**

```bash
git add web/src/composables/useDetectionApi.js
git commit -m "feat: extend useDetectionApi with history, alarm, export, and model config methods"
```

---

### Task 5: Frontend — Rewrite ExtensionSlot.vue with tab bar

**Files:**
- Modify: `web/src/components/ExtensionSlot.vue`

- [ ] **Step 1: Rewrite ExtensionSlot.vue**

Replace the entire file contents with:

```vue
<template>
  <div class="card extension-card">
    <div class="card__header">
      <h3 class="card__title">
        <svg class="card__title-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
        </svg>
        扩展模块
      </h3>
    </div>

    <div class="tab-bar">
      <button
        v-for="tab in tabs"
        :key="tab.id"
        class="tab-btn"
        :class="{ 'tab-btn--active': activeTab === tab.id }"
        @click="activeTab = tab.id"
      >
        <component :is="tab.icon" class="tab-icon" />
        <span class="tab-label">{{ tab.label }}</span>
      </button>
    </div>

    <div class="tab-content">
      <Transition name="fade" mode="out-in">
        <component :is="activeComponent" :key="activeTab" />
      </Transition>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, markRaw, h } from 'vue'
import HistoryPanel from './HistoryPanel.vue'
import AlarmPanel from './AlarmPanel.vue'
import ExportPanel from './ExportPanel.vue'
import ModelConfigPanel from './ModelConfigPanel.vue'

const activeTab = ref('history')

const iconHistory = {
  render() {
    return h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('polyline', { points: '1,4 1,10 7,10' }),
      h('polyline', { points: '23,20 23,14 17,14' }),
      h('path', { d: 'M20.49 9A9 9 0 0 0 5.64 5.64L1 10m22 4l-4.64 4.36A9 9 0 0 1 3.51 15' })
    ])
  }
}

const iconAlarm = {
  render() {
    return h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9' }),
      h('path', { d: 'M13.73 21a2 2 0 0 1-3.46 0' })
    ])
  }
}

const iconExport = {
  render() {
    return h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('path', { d: 'M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4' }),
      h('polyline', { points: '17,8 12,3 7,8' }),
      h('line', { x1: '12', y1: '3', x2: '12', y2: '15' })
    ])
  }
}

const iconModel = {
  render() {
    return h('svg', { viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' }, [
      h('circle', { cx: '12', cy: '12', r: '3' }),
      h('path', { d: 'M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z' })
    ])
  }
}

const tabs = [
  { id: 'history', label: '历史记录', icon: markRaw(iconHistory), component: HistoryPanel },
  { id: 'alarm',   label: '报警设置', icon: markRaw(iconAlarm),   component: AlarmPanel },
  { id: 'export',  label: '数据导出', icon: markRaw(iconExport),  component: ExportPanel },
  { id: 'model',   label: '模型配置', icon: markRaw(iconModel),   component: ModelConfigPanel }
]

const activeComponent = computed(() => {
  const tab = tabs.find(t => t.id === activeTab.value)
  return tab ? tab.component : HistoryPanel
})
</script>

<style scoped>
.extension-card {
  border-style: solid;
  border-color: var(--border-primary);
  background: var(--bg-card);
}

.tab-bar {
  display: flex;
  gap: var(--space-xs);
  padding: var(--space-sm) 0;
  border-bottom: 1px solid var(--border-primary);
  margin-bottom: var(--space-md);
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
  padding: var(--space-xs) var(--space-sm);
  font-size: 0.7rem;
  font-family: inherit;
  font-weight: 500;
  color: var(--text-muted);
  background: transparent;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.tab-btn:hover {
  color: var(--text-secondary);
  background: var(--bg-hover);
}

.tab-btn--active {
  color: var(--primary);
  background: var(--primary-glow);
  border-color: rgba(37, 99, 235, 0.2);
}

.tab-icon {
  width: 14px;
  height: 14px;
}

.tab-content {
  min-height: 200px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 150ms ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
```

- [ ] **Step 2: Create stub panel files so the app doesn't crash**

Create 4 minimal stub files so the build works. These will be fleshed out in later tasks.

Write `web/src/components/HistoryPanel.vue`:
```vue
<template>
  <div class="panel-placeholder">历史记录面板 — 开发中</div>
</template>
```

Write `web/src/components/AlarmPanel.vue`:
```vue
<template>
  <div class="panel-placeholder">报警设置面板 — 开发中</div>
</template>
```

Write `web/src/components/ExportPanel.vue`:
```vue
<template>
  <div class="panel-placeholder">数据导出面板 — 开发中</div>
</template>
```

Write `web/src/components/ModelConfigPanel.vue`:
```vue
<template>
  <div class="panel-placeholder">模型配置面板 — 开发中</div>
</template>
```

Each stub needs `<style scoped>`:
```css
.panel-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-xl);
  color: var(--text-muted);
  font-size: 0.8rem;
  min-height: 200px;
}
```

- [ ] **Step 3: Remove stale `extension-full-width` class from App.vue**

In `web/src/App.vue`, find `<ExtensionSlot class="extension-full-width" />` (line ~55) and replace with just `<ExtensionSlot />`. The full-width styling will be handled in a cleaner way.

Also remove the `grid-column: span 2` related to `.extension-full-width` in App.vue's `<style scoped>` block, and the `:deep(.extension-card)` reference in the `.info-section > :deep(...)` rules if present.

The CSS change in App.vue: replace the block starting with `.info-section > :deep(.card),`:
```css
.info-section > :deep(.card),
.info-section > :deep(.log-card) {
  min-width: 0;
}
```

Remove the `.extension-full-width` rule. In its place, add to ExtensionSlot.vue's scoped style:
```css
.extension-card {
  grid-column: span 2;
}

@media (max-width: 640px) {
  .extension-card {
    grid-column: span 1;
  }
}
```

Wait — this won't work from scoped style because the grid container is the parent (App.vue's `.info-section`). The fix: keep the `class` on the slot and style it from App.vue.

Simplest approach: in App.vue, replace:
```html
<ExtensionSlot class="extension-full-width" />
```
with:
```html
<ExtensionSlot />
```

And keep the existing `.extension-full-width` CSS rule in App.vue, but also add `ExtensionSlot` to it:
```css
.info-section > :deep(.extension-card) {
  grid-column: span 2;
}
```

Actually, the cleanest approach: don't change App.vue at all for now. Just keep `<ExtensionSlot />` and let the Tab layout handle the rest. The existing `.extension-full-width` styles in App.vue can stay without the class being used — they just won't apply. Or better: keep the class:

```html
<ExtensionSlot class="extension-full-width" />
```

And keep the existing CSS in App.vue. This is the least invasive change.

- [ ] **Step 4: Verify build**

Run: `cd D:/yoloProject/yolo_detection_system/web && npx vite build --emptyOutDir false 2>&1 | tail -10`  
Expected: Build succeeds. If there are import errors for the SVG icon components, fix them.

- [ ] **Step 5: Commit**

```bash
git add web/src/components/ExtensionSlot.vue web/src/components/HistoryPanel.vue web/src/components/AlarmPanel.vue web/src/components/ExportPanel.vue web/src/components/ModelConfigPanel.vue
git commit -m "feat: rewrite ExtensionSlot with tab bar and stub panels"
```

---

### Task 6: Frontend — HistoryPanel.vue

**Files:**
- Overwrite: `web/src/components/HistoryPanel.vue`

- [ ] **Step 1: Write full HistoryPanel**

Replace the stub with the full implementation:

```vue
<template>
  <div class="history-panel">
    <!-- Date navigation -->
    <div class="history-bar">
      <button class="date-btn" @click="prevDay" :disabled="isToday">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon-svg">
          <polyline points="15,18 9,12 15,6"/>
        </svg>
      </button>
      <input
        type="date"
        class="date-input"
        :value="currentDate"
        :max="todayStr"
        @change="onDateChange"
      />
      <button class="date-btn" @click="nextDay" :disabled="isToday">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="btn-icon-svg">
          <polyline points="9,18 15,12 9,6"/>
        </svg>
      </button>
    </div>

    <!-- Loading / Error / Empty states -->
    <div v-if="loading" class="panel-state">
      <svg class="spinner" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/>
      </svg>
      <span>加载中...</span>
    </div>

    <div v-else-if="error" class="panel-state panel-state--error">
      <span>{{ error }}</span>
      <button class="btn btn--secondary btn--small" @click="fetchData">重试</button>
    </div>

    <div v-else-if="hasNoData" class="panel-state">
      <span>该日期无检测数据</span>
    </div>

    <!-- Chart -->
    <template v-else>
      <div class="chart-wrapper">
        <canvas ref="chartCanvas" class="chart-canvas" @mousemove="onChartHover" @mouseleave="onChartLeave"></canvas>
        <div v-if="tooltip" class="chart-tooltip" :style="tooltipStyle">
          <div class="tooltip-time">{{ tooltip.time }}</div>
          <div v-for="item in tooltip.items" :key="item.class" class="tooltip-row">
            <span class="tooltip-dot" :style="{ background: item.color }"></span>
            <span class="tooltip-class">{{ item.class }}</span>
            <span class="tooltip-count">{{ item.count }}</span>
          </div>
        </div>
      </div>

      <!-- Class count table -->
      <div class="history-table-wrapper">
        <table class="history-table">
          <thead>
            <tr>
              <th>时间</th>
              <th v-for="cls in sortedClasses" :key="cls">{{ cls }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in tableData" :key="row.time">
              <td class="font-mono">{{ row.time }}</td>
              <td v-for="cls in sortedClasses" :key="cls" class="font-mono">
                {{ row.counts[cls] ?? '-' }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { useDetectionApi } from '../composables/useDetectionApi.js'

const api = useDetectionApi()

const COLORS = ['#2563eb', '#dc2626', '#16a34a', '#f59e0b', '#0891b2', '#9333ea', '#ea580c', '#4f46e5']

const currentDate = ref('')
const loading = ref(false)
const error = ref(null)
const records = ref([])
const chartCanvas = ref(null)
const tooltip = ref(null)
const tooltipStyle = ref({})

const todayStr = computed(() => new Date().toISOString().slice(0, 10))
const isToday = computed(() => currentDate.value === todayStr.value)

const hasNoData = computed(() => !loading.value && !error.value && records.value.length === 0)

// Build class list from records
const sortedClasses = computed(() => {
  const classSet = new Set()
  records.value.forEach(r => {
    if (r.counts) {
      Object.keys(r.counts).forEach(c => classSet.add(c))
    }
  })
  return Array.from(classSet).sort()
})

const colorMap = computed(() => {
  const map = {}
  sortedClasses.value.forEach((cls, i) => {
    map[cls] = COLORS[i % COLORS.length]
  })
  return map
})

// Build table data: group records into ~10s buckets to keep table compact
const tableData = computed(() => {
  if (records.value.length === 0) return []
  // Show at most 20 rows, aggregate as needed
  const step = Math.max(1, Math.floor(records.value.length / 20))
  const rows = []
  for (let i = 0; i < records.value.length; i += step) {
    const batch = records.value.slice(i, Math.min(i + step, records.value.length))
    const merged = {}
    batch.forEach(r => {
      if (r.counts) {
        Object.entries(r.counts).forEach(([k, v]) => {
          merged[k] = (merged[k] || 0) + (typeof v === 'number' ? v : 0)
        })
      }
    })
    rows.push({
      time: batch[0].timestamp?.slice(0, 8) || batch[0].time || '',
      counts: merged
    })
  }
  return rows
})

function prevDay() {
  const d = new Date(currentDate.value)
  d.setDate(d.getDate() - 1)
  currentDate.value = d.toISOString().slice(0, 10)
}

function nextDay() {
  if (isToday.value) return
  const d = new Date(currentDate.value)
  d.setDate(d.getDate() + 1)
  const max = new Date(todayStr.value)
  if (d > max) d.setTime(max.getTime())
  currentDate.value = d.toISOString().slice(0, 10)
}

function onDateChange(e) {
  currentDate.value = e.target.value
}

async function fetchData() {
  loading.value = true
  error.value = null
  try {
    records.value = await api.getHistory(currentDate.value)
  } catch (e) {
    error.value = e.message || '加载失败'
    records.value = []
  } finally {
    loading.value = false
    await nextTick()
    drawChart()
  }
}

function drawChart() {
  const canvas = chartCanvas.value
  if (!canvas || records.value.length === 0) return
  const ctx = canvas.getContext('2d')
  const dpr = window.devicePixelRatio || 1
  const rect = canvas.getBoundingClientRect()
  canvas.width = rect.width * dpr
  canvas.height = rect.height * dpr
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  const W = rect.width
  const H = rect.height
  const pad = { top: 8, right: 16, bottom: 20, left: 40 }

  ctx.clearRect(0, 0, W, H)

  // Find max Y
  let maxY = 1
  records.value.forEach(r => {
    if (r.counts) {
      Object.values(r.counts).forEach(v => {
        if (typeof v === 'number' && v > maxY) maxY = v
      })
    }
  })

  const plotW = W - pad.left - pad.right
  const plotH = H - pad.top - pad.bottom
  const xScale = plotW / Math.max(records.value.length - 1, 1)

  // Grid lines
  ctx.strokeStyle = 'rgba(148, 163, 184, 0.15)'
  ctx.lineWidth = 0.5
  for (let i = 0; i <= 4; i++) {
    const y = pad.top + (plotH / 4) * i
    ctx.beginPath()
    ctx.moveTo(pad.left, y)
    ctx.lineTo(W - pad.right, y)
    ctx.stroke()
    // Y label
    ctx.fillStyle = '#94a3b8'
    ctx.font = '9px Inter, sans-serif'
    ctx.textAlign = 'right'
    ctx.fillText(Math.round(maxY * (1 - i / 4)), pad.left - 6, y + 3)
  }

  // Draw line per class
  sortedClasses.value.forEach((cls, ci) => {
    const color = colorMap.value[cls]
    ctx.strokeStyle = color
    ctx.lineWidth = 1.5
    ctx.lineJoin = 'round'
    ctx.beginPath()
    let first = true
    records.value.forEach((r, i) => {
      const val = (r.counts && r.counts[cls]) ? r.counts[cls] : 0
      const x = pad.left + i * xScale
      const y = pad.top + plotH * (1 - val / maxY)
      if (first) { ctx.moveTo(x, y); first = false }
      else ctx.lineTo(x, y)
    })
    ctx.stroke()
  })

  // X axis time labels
  ctx.fillStyle = '#94a3b8'
  ctx.font = '9px Inter, sans-serif'
  ctx.textAlign = 'center'
  const labelStep = Math.max(1, Math.floor(records.value.length / 5))
  for (let i = 0; i < records.value.length; i += labelStep) {
    const x = pad.left + i * xScale
    const ts = records.value[i].timestamp || records.value[i].time || ''
    ctx.fillText(ts.slice(0, 8), x, H - 4)
  }
}

function onChartHover(e) {
  if (records.value.length === 0) return
  const canvas = chartCanvas.value
  if (!canvas) return
  const rect = canvas.getBoundingClientRect()
  const x = e.clientX - rect.left
  const W = rect.width
  const pad = { left: 40, right: 16 }
  const plotW = W - pad.left - pad.right
  const idx = Math.round((x - pad.left) / (plotW / Math.max(records.value.length - 1, 1)))
  const clamped = Math.max(0, Math.min(records.value.length - 1, idx))
  const r = records.value[clamped]
  if (!r) return

  const items = []
  if (r.counts) {
    Object.entries(r.counts).forEach(([cls, count]) => {
      items.push({ class: cls, count, color: colorMap.value[cls] || '#94a3b8' })
    })
  }
  if (!items.length) { tooltip.value = null; return }

  tooltip.value = {
    time: r.timestamp || r.time || '',
    items
  }
  tooltipStyle.value = {
    left: (pad.left + clamped * (plotW / Math.max(records.value.length - 1, 1))) + 'px',
    bottom: '100%'
  }
}

function onChartLeave() {
  tooltip.value = null
}

watch(currentDate, fetchData, { immediate: true })

onMounted(() => {
  currentDate.value = todayStr.value
})

onUnmounted(() => {
  // cleanup if needed
})
</script>

<style scoped>
.history-panel {
  min-height: 200px;
}

.history-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-sm);
  margin-bottom: var(--space-md);
}

.date-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  cursor: pointer;
  color: var(--text-secondary);
  transition: all var(--transition-fast);
}

.date-btn:hover:not(:disabled) {
  border-color: var(--primary);
  color: var(--primary);
}

.date-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.btn-icon-svg {
  width: 14px;
  height: 14px;
}

.date-input {
  padding: 4px 8px;
  font-size: 0.75rem;
  font-family: var(--font-mono);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-primary);
}

.date-input:focus {
  outline: none;
  border-color: var(--primary);
}

.panel-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-sm);
  padding: var(--space-xl);
  color: var(--text-muted);
  font-size: 0.8rem;
}

.panel-state--error {
  color: var(--status-error);
}

.spinner {
  width: 24px;
  height: 24px;
  animation: spin 1s linear infinite;
  color: var(--primary);
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.chart-wrapper {
  position: relative;
  margin-bottom: var(--space-md);
}

.chart-canvas {
  width: 100%;
  height: 180px;
  background: var(--bg-hover);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
}

.chart-tooltip {
  position: absolute;
  transform: translateX(-50%);
  background: var(--bg-secondary);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
  padding: var(--space-sm);
  box-shadow: var(--shadow-md);
  font-size: 0.65rem;
  pointer-events: none;
  z-index: 10;
  min-width: 100px;
}

.tooltip-time {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.tooltip-row {
  display: flex;
  align-items: center;
  gap: 4px;
}

.tooltip-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

.tooltip-class {
  color: var(--text-secondary);
  flex: 1;
}

.tooltip-count {
  color: var(--text-primary);
  font-weight: 600;
}

.history-table-wrapper {
  max-height: 180px;
  overflow-y: auto;
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
}

.history-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.7rem;
}

.history-table th {
  position: sticky;
  top: 0;
  background: var(--bg-hover);
  padding: 4px 8px;
  text-align: left;
  color: var(--text-muted);
  font-weight: 600;
  text-transform: uppercase;
  border-bottom: 1px solid var(--border-primary);
}

.history-table td {
  padding: 3px 8px;
  color: var(--text-secondary);
  border-bottom: 1px solid var(--bg-tertiary);
}

.history-table tr:hover td {
  background: var(--bg-hover);
}
</style>
```

- [ ] **Step 2: Verify build**

Run: `cd D:/yoloProject/yolo_detection_system/web && npx vite build --emptyOutDir false 2>&1 | tail -10`  
Expected: Build succeeds.

- [ ] **Step 3: Commit**

```bash
git add web/src/components/HistoryPanel.vue
git commit -m "feat: implement HistoryPanel with canvas chart and data table"
```

---

### Task 7: Frontend — AlarmPanel.vue

**Files:**
- Overwrite: `web/src/components/AlarmPanel.vue`

- [ ] **Step 1: Write full AlarmPanel**

Replace the stub:

```vue
<template>
  <div class="alarm-panel">
    <!-- Enable toggle -->
    <div class="alarm-row alarm-row--toggle">
      <span class="alarm-label">启用报警</span>
      <button
        class="toggle-switch"
        :class="{ 'toggle-switch--on': config.enabled }"
        @click="config.enabled = !config.enabled"
        role="switch"
        :aria-checked="config.enabled"
      >
        <span class="toggle-thumb"></span>
      </button>
    </div>

    <!-- CPU threshold -->
    <div class="alarm-row">
      <div class="alarm-label-row">
        <span class="alarm-label">CPU 阈值</span>
        <span class="alarm-value">{{ config.cpu_threshold }}%</span>
      </div>
      <input
        type="range"
        class="alarm-slider"
        :min="50"
        :max="100"
        :step="5"
        :disabled="!config.enabled"
        v-model.number="config.cpu_threshold"
      />
    </div>

    <!-- Memory threshold -->
    <div class="alarm-row">
      <div class="alarm-label-row">
        <span class="alarm-label">内存阈值</span>
        <span class="alarm-value">{{ config.memory_threshold }}%</span>
      </div>
      <input
        type="range"
        class="alarm-slider"
        :min="50"
        :max="100"
        :step="5"
        :disabled="!config.enabled"
        v-model.number="config.memory_threshold"
      />
    </div>

    <!-- FPS min threshold -->
    <div class="alarm-row">
      <div class="alarm-label-row">
        <span class="alarm-label">最低 FPS</span>
        <span class="alarm-value">{{ config.fps_min_threshold }}</span>
      </div>
      <input
        type="range"
        class="alarm-slider"
        :min="1"
        :max="30"
        :step="1"
        :disabled="!config.enabled"
        v-model.number="config.fps_min_threshold"
      />
    </div>

    <!-- Cooldown -->
    <div class="alarm-row">
      <div class="alarm-label-row">
        <span class="alarm-label">冷却时间</span>
        <span class="alarm-value">{{ config.cooldown_seconds }}s</span>
      </div>
      <input
        type="range"
        class="alarm-slider"
        :min="10"
        :max="300"
        :step="10"
        :disabled="!config.enabled"
        v-model.number="config.cooldown_seconds"
      />
    </div>

    <!-- Save -->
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
  enabled: true,
  cpu_threshold: 80,
  memory_threshold: 85,
  fps_min_threshold: 5,
  cooldown_seconds: 30
})

const saving = ref(false)
const saveMsg = ref('')
const saveMsgClass = ref('')

async function load() {
  try {
    const data = await api.getAlarmConfig()
    Object.assign(config, data)
  } catch (e) {
    // use defaults
  }
}

async function save() {
  saving.value = true
  saveMsg.value = ''
  try {
    const data = await api.saveAlarmConfig({ ...config })
    Object.assign(config, data)
    saveMsg.value = '保存成功'
    saveMsgClass.value = 'save-msg--ok'
  } catch (e) {
    saveMsg.value = e.message || '保存失败'
    saveMsgClass.value = 'save-msg--err'
  } finally {
    saving.value = false
    setTimeout(() => { saveMsg.value = '' }, 3000)
  }
}

onMounted(load)
</script>

<style scoped>
.alarm-panel {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
}

.alarm-row {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.alarm-row--toggle {
  flex-direction: row;
  justify-content: space-between;
  align-items: center;
}

.alarm-label-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.alarm-label {
  font-size: 0.75rem;
  color: var(--text-secondary);
}

.alarm-value {
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--primary);
  font-family: var(--font-mono);
}

.alarm-slider {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 4px;
  border-radius: 2px;
  background: var(--bg-tertiary);
  outline: none;
}

.alarm-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--primary);
  cursor: pointer;
  border: 2px solid var(--bg-secondary);
  box-shadow: 0 1px 3px rgba(0,0,0,0.15);
}

.alarm-slider:disabled {
  opacity: 0.3;
}

.toggle-switch {
  position: relative;
  width: 36px;
  height: 20px;
  border-radius: 10px;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-primary);
  cursor: pointer;
  transition: all var(--transition-fast);
  flex-shrink: 0;
}

.toggle-switch--on {
  background: var(--primary);
  border-color: var(--primary-dark);
}

.toggle-thumb {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: white;
  transition: transform var(--transition-fast);
  box-shadow: 0 1px 2px rgba(0,0,0,0.1);
}

.toggle-switch--on .toggle-thumb {
  transform: translateX(16px);
}

.alarm-actions {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.save-msg {
  font-size: 0.7rem;
}

.save-msg--ok {
  color: var(--success);
}

.save-msg--err {
  color: var(--status-error);
}
</style>
```

- [ ] **Step 2: Verify build**

Run: `cd D:/yoloProject/yolo_detection_system/web && npx vite build --emptyOutDir false 2>&1 | tail -10`  
Expected: Build succeeds.

- [ ] **Step 3: Commit**

```bash
git add web/src/components/AlarmPanel.vue
git commit -m "feat: implement AlarmPanel with threshold sliders and toggle switch"
```

---

### Task 8: Frontend — ExportPanel.vue

**Files:**
- Overwrite: `web/src/components/ExportPanel.vue`

- [ ] **Step 1: Write full ExportPanel**

Replace the stub:

```vue
<template>
  <div class="export-panel">
    <!-- Date range -->
    <div class="export-dates">
      <div class="date-group">
        <label class="date-label">开始日期</label>
        <input type="date" class="date-input" v-model="startDate" :max="todayStr" />
      </div>
      <span class="date-sep">—</span>
      <div class="date-group">
        <label class="date-label">截止日期</label>
        <input type="date" class="date-input" v-model="endDate" :max="todayStr" />
      </div>
    </div>

    <div v-if="dateError" class="export-error">{{ dateError }}</div>

    <!-- Format toggle -->
    <div class="format-row">
      <span class="format-label">格式</span>
      <div class="format-btns">
        <button
          class="format-btn"
          :class="{ 'format-btn--active': format === 'csv' }"
          @click="format = 'csv'"
        >CSV</button>
        <button
          class="format-btn"
          :class="{ 'format-btn--active': format === 'json' }"
          @click="format = 'json'"
        >JSON</button>
      </div>
    </div>

    <!-- Download -->
    <button class="btn btn--primary" @click="download" :disabled="downloading">
      <svg class="btn-icon-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
        <polyline points="7,10 12,15 17,10"/>
        <line x1="12" y1="15" x2="12" y2="3"/>
      </svg>
      {{ downloading ? '下载中...' : `下载 ${format.toUpperCase()}` }}
    </button>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useDetectionApi } from '../composables/useDetectionApi.js'

const api = useDetectionApi()

const todayStr = new Date().toISOString().slice(0, 10)
const startDate = ref(todayStr)
const endDate = ref(todayStr)
const format = ref('csv')
const downloading = ref(false)

const dateError = computed(() => {
  if (startDate.value && endDate.value && startDate.value > endDate.value) {
    return '开始日期不能晚于截止日期'
  }
  return ''
})

async function download() {
  if (dateError.value) return
  downloading.value = true
  try {
    const res = await api.exportStats(startDate.value, endDate.value, format.value)
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = format.value === 'csv'
      ? `detection_stats_${startDate.value}_${endDate.value}.csv`
      : `detection_stats_${startDate.value}_${endDate.value}.json`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  } catch (e) {
    console.error('Export failed:', e)
  } finally {
    downloading.value = false
  }
}
</script>

<style scoped>
.export-panel {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
}

.export-dates {
  display: flex;
  align-items: flex-end;
  gap: var(--space-sm);
}

.date-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
  flex: 1;
}

.date-label {
  font-size: 0.65rem;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.date-sep {
  padding-bottom: 6px;
  color: var(--text-muted);
  font-size: 0.8rem;
}

.date-input {
  padding: 4px 8px;
  font-size: 0.75rem;
  font-family: var(--font-mono);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-primary);
}

.date-input:focus {
  outline: none;
  border-color: var(--primary);
}

.export-error {
  font-size: 0.7rem;
  color: var(--status-error);
}

.format-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.format-label {
  font-size: 0.75rem;
  color: var(--text-secondary);
}

.format-btns {
  display: flex;
  gap: 0;
}

.format-btn {
  padding: 4px 12px;
  font-size: 0.7rem;
  font-family: var(--font-mono);
  font-weight: 500;
  border: 1px solid var(--border-primary);
  background: var(--bg-secondary);
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.format-btn:first-child {
  border-radius: var(--radius-sm) 0 0 var(--radius-sm);
}

.format-btn:last-child {
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  border-left: none;
}

.format-btn--active {
  background: var(--primary);
  border-color: var(--primary-dark);
  color: var(--text-inverse);
}

.btn-icon-svg {
  width: 12px;
  height: 12px;
}
</style>
```

- [ ] **Step 2: Verify build**

Run: `cd D:/yoloProject/yolo_detection_system/web && npx vite build --emptyOutDir false 2>&1 | tail -10`  
Expected: Build succeeds.

- [ ] **Step 3: Commit**

```bash
git add web/src/components/ExportPanel.vue
git commit -m "feat: implement ExportPanel with date range and CSV/JSON download"
```

---

### Task 9: Frontend — ModelConfigPanel.vue

**Files:**
- Overwrite: `web/src/components/ModelConfigPanel.vue`

- [ ] **Step 1: Write full ModelConfigPanel**

Replace the stub:

```vue
<template>
  <div class="model-config-panel">
    <!-- Loading -->
    <div v-if="loading" class="panel-state">
      <span>加载中...</span>
    </div>

    <template v-else>
      <!-- Section: Restart required -->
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
          <button
            class="toggle-switch"
            :class="{ 'toggle-switch--on': config.use_fp16 }"
            @click="config.use_fp16 = !config.use_fp16"
            role="switch"
            :aria-checked="config.use_fp16"
          >
            <span class="toggle-thumb"></span>
          </button>
        </div>

        <div class="config-row config-row--toggle">
          <label class="config-label">TensorRT 加速</label>
          <button
            class="toggle-switch"
            :class="{ 'toggle-switch--on': config.use_tensorrt }"
            @click="config.use_tensorrt = !config.use_tensorrt"
            role="switch"
            :aria-checked="config.use_tensorrt"
          >
            <span class="toggle-thumb"></span>
          </button>
        </div>
      </div>

      <!-- Section: Hot reload -->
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
          <input
            type="range"
            class="config-slider"
            :min="0.1"
            :max="0.9"
            :step="0.05"
            v-model.number="config.confidence_threshold"
          />
        </div>

        <div class="config-row">
          <label class="config-label">计数区域 (JSON)</label>
          <textarea
            class="input config-textarea"
            rows="2"
            v-model="regionText"
            placeholder="例如: [[0, 360], [640, 360]]"
          ></textarea>
        </div>
      </div>

      <!-- Actions -->
      <div class="config-actions">
        <button class="btn btn--primary btn--small" @click="save" :disabled="saving">
          {{ saving ? '保存中...' : '保存配置' }}
        </button>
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
  model_path: '',
  inference_size: 640,
  cuda_device: 'cuda:0',
  use_fp16: true,
  use_tensorrt: false,
  confidence_threshold: 0.5,
  counting_region: null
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
    regionText.value = config.counting_region
      ? JSON.stringify(config.counting_region)
      : ''
  } catch (e) {
    // use defaults
  } finally {
    loading.value = false
  }
}

async function save() {
  saving.value = true
  saveMsg.value = ''
  try {
    // Parse region text if provided
    let region = null
    if (regionText.value.trim()) {
      try {
        region = JSON.parse(regionText.value)
      } catch {
        saveMsg.value = '计数区域 JSON 格式错误'
        saveMsgClass.value = 'save-msg--err'
        saving.value = false
        return
      }
    }

    const payload = { ...config, counting_region: region }
    const data = await api.updateModelConfig(payload)
    saveMsg.value = '保存成功'
    saveMsgClass.value = 'save-msg--ok'

    // Check if restart is needed
    const changedRestartField = needsRestartFields.value.some(
      f => payload[f] !== undefined
    )
    // Actually, the backend tells us needs_restart_fields — if the update touched
    // any of them, show a reminder
    const restartFields = data.needs_restart_fields || []
    if (restartFields.some(f => payload[f] !== undefined && payload[f] !== null)) {
      saveMsg.value = '已保存。部分配置需重启检测后生效。'
      saveMsgClass.value = 'save-msg--warn'
    }
  } catch (e) {
    saveMsg.value = e.message || '保存失败'
    saveMsgClass.value = 'save-msg--err'
  } finally {
    saving.value = false
    setTimeout(() => { saveMsg.value = '' }, 5000)
  }
}

onMounted(load)
</script>

<style scoped>
.model-config-panel {
  min-height: 200px;
}

.panel-state {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-xl);
  color: var(--text-muted);
  font-size: 0.8rem;
}

.config-section {
  margin-bottom: var(--space-md);
  padding-bottom: var(--space-md);
  border-bottom: 1px solid var(--border-primary);
}

.config-section:last-of-type {
  border-bottom: none;
}

.section-header {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  margin-bottom: var(--space-sm);
}

.section-title {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--text-primary);
}

.config-row {
  margin-bottom: var(--space-sm);
}

.config-row--toggle {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.config-row:last-child {
  margin-bottom: 0;
}

.config-label {
  display: block;
  font-size: 0.7rem;
  color: var(--text-muted);
  margin-bottom: var(--space-xs);
}

.config-label-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-xs);
}

.config-value {
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--primary);
  font-family: var(--font-mono);
}

.config-slider {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 4px;
  border-radius: 2px;
  background: var(--bg-tertiary);
  outline: none;
}

.config-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--primary);
  cursor: pointer;
  border: 2px solid var(--bg-secondary);
  box-shadow: 0 1px 3px rgba(0,0,0,0.15);
}

.config-textarea {
  resize: vertical;
  min-height: 36px;
  font-family: var(--font-mono);
  font-size: 0.7rem;
}

.toggle-switch {
  position: relative;
  width: 36px;
  height: 20px;
  border-radius: 10px;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-primary);
  cursor: pointer;
  transition: all var(--transition-fast);
  flex-shrink: 0;
}

.toggle-switch--on {
  background: var(--primary);
  border-color: var(--primary-dark);
}

.toggle-thumb {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: white;
  transition: transform var(--transition-fast);
  box-shadow: 0 1px 2px rgba(0,0,0,0.1);
}

.toggle-switch--on .toggle-thumb {
  transform: translateX(16px);
}

.config-actions {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.save-msg--ok {
  font-size: 0.7rem;
  color: var(--success);
}

.save-msg--err {
  font-size: 0.7rem;
  color: var(--status-error);
}

.save-msg--warn {
  font-size: 0.7rem;
  color: var(--status-warning);
}
</style>
```

- [ ] **Step 2: Verify build**

Run: `cd D:/yoloProject/yolo_detection_system/web && npx vite build --emptyOutDir false 2>&1 | tail -10`  
Expected: Build succeeds.

- [ ] **Step 3: Commit**

```bash
git add web/src/components/ModelConfigPanel.vue
git commit -m "feat: implement ModelConfigPanel with restart/hot-reload sections"
```

---

### Task 10: Frontend — Integrate alarm checking into useSystemMetrics.js

**Files:**
- Modify: `web/src/composables/useSystemMetrics.js`

- [ ] **Step 1: Add alarm checking logic**

Replace the fetchMetrics function to include alarm checking. The file already has `getAlarmConfig` available from `useDetectionApi`, but we should import it at the top.

Change `web/src/composables/useSystemMetrics.js`:

```javascript
import { ref, onMounted, onUnmounted } from 'vue'

const ALARM_COOLDOWNS = {
  cpu: 0,
  memory: 0,
  fps: 0
}

export function useSystemMetrics() {
  const systemMetrics = ref({
    cpu: 0,
    memory: 0
  })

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
          new Notification('系统资源异常', {
            body: alerts.join('，'),
            icon: '/static/favicon.ico'
          })
        }
      }
    } catch (e) {
      // fail silently — don't spam console
    }
  }

  // Original fetchMetrics extended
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
    } catch (e) {
      // API unavailable
    }

    // Fallback simulated data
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
    if (intervalId) {
      clearInterval(intervalId)
      intervalId = null
    }
  }

  return {
    systemMetrics,
    startMonitoring,
    stopMonitoring
  }
}
```

Note: The `startMonitoring` call in `App.vue` is `startMonitoring()` with no args. The FPS is available in `status.value.fps` in App.vue. We need to pass FPS into the check. Update `App.vue` to pass the fps getter:

In `web/src/App.vue:206` (`onMounted`):
```javascript
startMonitoring(() => status.value.fps)
```

This requires a small edit to App.vue. Change the `startMonitoring()` call on line ~206 to `startMonitoring(() => status.value.fps)`.

- [ ] **Step 2: Verify build**

Run: `cd D:/yoloProject/yolo_detection_system/web && npx vite build --emptyOutDir false 2>&1 | tail -10`  
Expected: Build succeeds.

- [ ] **Step 3: Commit**

```bash
git add web/src/composables/useSystemMetrics.js web/src/App.vue
git commit -m "feat: add alarm checking with browser notification to system metrics"
```

---

### Task 11: Backend — API integration tests

**Files:**
- Modify: `tests/test_api.py`

- [ ] **Step 1: Add tests for new endpoints**

Add these test functions to `tests/test_api.py`:

```python
import json
from app.schemas.alarm import AlarmConfig
from app.schemas.model_config import ModelConfigUpdate


def test_get_alarm_config():
    from app.main import app
    client = TestClient(app)
    response = client.get("/api/v1/system/alarm/config")
    assert response.status_code == 200
    data = response.json()
    assert "enabled" in data
    assert "cpu_threshold" in data


def test_update_alarm_config():
    from app.main import app
    client = TestClient(app)
    payload = {"enabled": True, "cpu_threshold": 90, "memory_threshold": 80, "fps_min_threshold": 10, "cooldown_seconds": 60}
    response = client.post("/api/v1/system/alarm/config", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["cpu_threshold"] == 90
    assert data["cooldown_seconds"] == 60


def test_alarm_config_validation():
    from app.main import app
    client = TestClient(app)
    payload = {"enabled": True, "cpu_threshold": 200, "memory_threshold": 80, "fps_min_threshold": 10, "cooldown_seconds": 60}
    response = client.post("/api/v1/system/alarm/config", json=payload)
    assert response.status_code == 422  # validation error


def test_get_model_config():
    from app.main import app
    client = TestClient(app)
    response = client.get("/api/v1/system/model/config")
    assert response.status_code == 200
    data = response.json()
    assert "config" in data
    assert "needs_restart_fields" in data
    assert "hot_reload_fields" in data


def test_update_model_config():
    from app.main import app
    client = TestClient(app)
    payload = {"confidence_threshold": 0.75}
    response = client.put("/api/v1/system/model/config", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["config"]["confidence_threshold"] == 0.75


def test_export_stats_csv():
    from app.main import app
    client = TestClient(app)
    today = __import__("datetime").datetime.now().strftime("%Y-%m-%d")
    response = client.get(f"/api/v1/stats/export?start={today}&end={today}&format=csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers.get("content-type", "")


def test_export_stats_json():
    from app.main import app
    client = TestClient(app)
    today = __import__("datetime").datetime.now().strftime("%Y-%m-%d")
    response = client.get(f"/api/v1/stats/export?start={today}&end={today}&format=json")
    assert response.status_code == 200


def test_export_invalid_date():
    from app.main import app
    client = TestClient(app)
    response = client.get("/api/v1/stats/export?start=bad&end=2024-01-01")
    assert response.status_code == 400


def test_export_date_range_invalid():
    from app.main import app
    client = TestClient(app)
    response = client.get("/api/v1/stats/export?start=2024-12-31&end=2024-01-01")
    assert response.status_code == 400
```

- [ ] **Step 2: Run tests**

Run: `cd D:/yoloProject/yolo_detection_system && source activate yolov12 && python -m pytest tests/test_api.py -v`  
Expected: All new tests pass (existing tests may fail due to missing model file, that's OK — focus on new test results).

Note: The export tests may fail if `KMP_DUPLICATE_LIB_OK` env var is needed. Set it: `KMP_DUPLICATE_LIB_OK=TRUE python -m pytest tests/test_api.py::test_export_stats_csv -v`

- [ ] **Step 3: Fix any failures and re-run**

If the `from app.main import app` pattern (used inside test functions) causes issues due to the torch import at module level, wrap with an environment var override or patch:

```python
def test_get_alarm_config():
    import os
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    from app.main import app
    client = TestClient(app)
    response = client.get("/api/v1/system/alarm/config")
    assert response.status_code == 200
    data = response.json()
    assert "enabled" in data
```

- [ ] **Step 4: Commit**

```bash
git add tests/test_api.py
git commit -m "test: add integration tests for alarm, model config, and export endpoints"
```

---

### Task 12: Integration verification

**Files:** All previously modified files.

- [ ] **Step 1: Full frontend build**

Run: `cd D:/yoloProject/yolo_detection_system/web && npx vite build 2>&1 | tail -15`  
Expected: Build succeeds with no errors.

- [ ] **Step 2: Start backend and verify endpoints**

Run: `cd D:/yoloProject/yolo_detection_system && source activate yolov12 && KMP_DUPLICATE_LIB_OK=TRUE python -m uvicorn app.main:app --host 0.0.0.0 --port 8000` (background or in another terminal)

Then test each endpoint:
- `curl http://localhost:8000/api/v1/system/alarm/config`
- `curl http://localhost:8000/api/v1/system/model/config`
- `curl "http://localhost:8000/api/v1/stats/export?start=$(date +%%Y-%%m-%%d)&end=$(date +%%Y-%%m-%%d)&format=csv"`

Expected: All return 200 with valid data.

- [ ] **Step 3: Open frontend and smoke test**

- Navigate to `http://localhost:3000` (Vite dev server)
- Click through each of the 4 tabs in the ExtensionSlot
- Verify: History loads data, Alarm sliders work and save, Export downloads a file, Model Config shows settings

- [ ] **Step 4: All backend tests**

Run: `cd D:/yoloProject/yolo_detection_system && source activate yolov12 && KMP_DUPLICATE_LIB_OK=TRUE python -m pytest tests/test_api.py -v`  
Expected: All tests pass.

- [ ] **Step 5: Final commit if any fixes were needed**

```bash
git add -A
git commit -m "chore: integration fixes and verification"
```
