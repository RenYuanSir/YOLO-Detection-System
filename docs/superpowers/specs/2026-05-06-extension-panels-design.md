# Extension Panels Implementation Design

**Date**: 2026-05-06  
**Status**: Approved  
**Scope**: Full implementation of the 4 reserved extension modules in ExtensionSlot.vue

## Architecture

Each module is an independent Vue 3 component, routed by `ExtensionSlot.vue` via a tab bar. This matches the project's existing component pattern (ControlPanel, StatsPanel, MetricsPanel, LogPanel — each self-contained).

```
ExtensionSlot.vue (Tab router: 历史记录 | 报警设置 | 数据导出 | 模型配置)
├── HistoryPanel.vue       — History chart + table
├── AlarmPanel.vue         — Alarm threshold config + browser notification
├── ExportPanel.vue        — Date-range data export (CSV/JSON)
└── ModelConfigPanel.vue   — Model params read/write, hot-reload vs restart
```

### New backend endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/v1/system/alarm/config` | Read alarm thresholds |
| POST | `/api/v1/system/alarm/config` | Write alarm thresholds |
| GET | `/api/v1/stats/export?start=&end=&format=` | Export stats as CSV or JSON |
| GET | `/api/v1/system/model/config` | Read model configuration |
| PUT | `/api/v1/system/model/config` | Write model configuration |

Existing endpoints reused: `/api/v1/stats/history?date=`, `/api/v1/system/metrics`.

### Frontend API client

`useDetectionApi.js` gains: `getAlarmConfig`, `saveAlarmConfig`, `exportStats(start, end, format)`, `getModelConfig`, `updateModelConfig`. Follows the same pattern as existing methods.

---

## Component Designs

### 1. HistoryPanel — 历史记录

**Data source**: `/api/v1/stats/history?date=` (already exists)

**Layout** (vertical stack):
1. Date navigation bar: `<` (previous day) | date picker (default today) | `>` (next day), max=future-lock at today
2. Trend line chart: canvas-rendered, X=timestamp, Y=count per class. Each class gets a distinct color from a fixed palette. Hover shows tooltip with exact values.
3. Detail table (collapsible): columns = Time | Class A | Class B | ... | Total. Sorted chronologically.

**Chart**: Self-drawn `<canvas>`, lightweight. No charting library dependency. The dataset is at most ~3600 points/hour (1 point/sec), which a canvas line chart handles easily.

**States**: loading spinner, empty ("该日期无检测数据"), error with retry.

### 2. AlarmPanel — 报警设置

**Data source**: `GET/POST /api/v1/system/alarm/config`, persisted to `logs/alarm_config.json`.

**Config schema**:
```json
{
  "enabled": true,
  "cpu_threshold": 80,
  "memory_threshold": 85,
  "fps_min_threshold": 5,
  "cooldown_seconds": 30
}
```

**Layout**:
1. Enable toggle (switch) at top — when off, all sliders are disabled and no alerts fire
2. Threshold sliders: CPU (50-100%, step 5), Memory (50-100%, step 5), Min FPS (1-30, step 1)
3. Save button
4. Last-triggered timestamp display

**Alert mechanism**: `useSystemMetrics.js` already polls `/api/v1/system/metrics` every 3s. After each poll, compare values against thresholds. If any exceeds and cooldown has elapsed, trigger `new Notification(title, { body, icon })`. Browser notification permission requested on first threshold breach. Cooldown is per-metric, not global.

### 3. ExportPanel — 数据导出

**Data source**: `GET /api/v1/stats/export?start=YYYY-MM-DD&end=YYYY-MM-DD&format=csv|json`

**Layout**:
1. Date range: start date picker — end date picker (end ≥ start, end ≤ today)
2. Format toggle: CSV | JSON (button group)
3. Preview block: date range summary, record count, total detections (computed after a lightweight preview fetch or returned from the export endpoint as metadata)
4. Download button — fetches the file, creates a Blob, triggers download via an invisible `<a>` with programmatic click

**CSV format**: columns = date, time, class, count (one row per class per timestamp). UTF-8 BOM for Excel compatibility.  
**JSON format**: same structure as the daily history files, just spanning the date range.

**States**: validation error for invalid date range, loading on preview/download, empty result message.

### 4. ModelConfigPanel — 模型配置

**Data source**: `GET/PUT /api/v1/system/model/config`

**Config schema** (subset of backend `Settings`):
```json
{
  "model_path": "models/best.pt",
  "inference_size": [640, 640],
  "cuda_device": "cuda:0",
  "use_fp16": true,
  "use_tensorrt": false,
  "confidence_threshold": 0.5,
  "counting_region": null
}
```

**Layout** — two sections:

*Section "推理配置" (requires restart)*:
- model_path: text input
- inference_size: select (320, 416, 512, 640)
- cuda_device: text input
- use_fp16: toggle switch
- use_tensorrt: toggle switch

*Section "运行时参数" (instant)*:
- confidence_threshold: slider 0.1–0.9, step 0.05, with current value label
- counting_region: text area showing current region JSON (nullable)

Save button — if any restart-required fields changed, show a confirmation dialog: "部分配置需重启检测后生效。确定保存吗？". Fields that are hot-reloadable take effect immediately on save.

---

## Data Flow

```
[User action] → Vue component → useDetectionApi → HTTP → FastAPI router → StreamManager/config
                                                                           → file I/O (JSON logs, config files)
```

Backend alarm check runs in `useSystemMetrics.js` on the frontend side (not a backend daemon), since metrics are already polled in real-time and the thresholds are simple integer comparisons. This avoids adding a backend thread/worker.

---

## Error Handling

- All API calls wrapped in try/catch, errors surfaced as toast-style messages (reuse the existing `addLog` function in App.vue)
- Export: HTTP errors shown in the preview area instead of summary
- Model config: save failures show inline error message below the save button
- Alarm: backend failures don't trigger alerts (fail-silent, logged to console)

---

## Testing Strategy

- Each new backend endpoint: add a test in `tests/test_api.py`
- Each panel component: manual visual test (no existing frontend test framework)

---

## File Changes Summary

| File | Action |
|------|--------|
| `web/src/components/ExtensionSlot.vue` | Rewrite — replace placeholder with tab bar + slot routing |
| `web/src/components/HistoryPanel.vue` | New |
| `web/src/components/AlarmPanel.vue` | New |
| `web/src/components/ExportPanel.vue` | New |
| `web/src/components/ModelConfigPanel.vue` | New |
| `web/src/composables/useDetectionApi.js` | Add 5 methods |
| `web/src/composables/useSystemMetrics.js` | Add alarm checking logic |
| `app/api/v1/stats.py` | Add `/export` endpoint |
| `app/api/v1/system.py` | Add alarm config + model config endpoints |
| `tests/test_api.py` | Add tests |
