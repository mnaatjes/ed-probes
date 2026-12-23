---
title: "Reference: Primitives and Probes"
tags: ["reference", "ed-probes", "api"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
---

# Reference: Primitives and Probes

| Symbol | Role |
| :--- | :--- |
| **`time_call`** | Wraps sync/async callable, emits `timing` `MetricRecord` in ms. |
| **`time_stream`** | Wraps `AsyncIterable`, emits per-item `timing` `MetricRecord` in ms. |
| **`LoopLagProbe`** | `BackgroundProbe` emitting `loop_lag_ms` (`gauge`). |
| **`ResourceProbe`** | `BackgroundProbe` emitting `rss_mb` (`gauge`). |
| **`BackgroundProbe`** | `Protocol` (`start()`, `stop()`, `sample()`). |
| **`MetricEmitterPort`** | `Protocol` (`emit(MetricRecord)`). |
