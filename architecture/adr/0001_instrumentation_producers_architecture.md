---
title: "ADR 0001: Instrumentation Producers Architecture (ed-probes)"
tags: ["adr", "architecture", "ed-probes", "instrumentation", "observability", "hexagonal"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
status: "accepted"
---

# ADR 0001: Instrumentation Producers Architecture (`ed-probes`)

* **Status:** Accepted
* **Date:** 2026-12-23
* **Deciders:** `@mnaatjes`
* **Upstream Reference:** `ed-integration-smoke` ADR 0033 & RFC 0013

## 1. Context and Problem Statement

`ed-*` applications need boundary latency measurements (SSE ingest, state hydration) and runtime efficiency probes (event-loop lag, RSS memory, CPU %, open FDs, queue depths) without bloating `ed-monitor`'s stdlib-only core or forcing leaf `ed-*` libraries to import monitoring code.

## 2. Decision Drivers

1. **Zero Leaf Coupling:** `ed-telemetry`, `ed-state-client`, `ed-event-client`, and `ed-connector` must never import `ed-probes` or `ed-monitor`.
2. **Keep `ed-monitor` Minimal:** Optional system libraries (`psutil`, profiler hooks) must live outside `ed-monitor` core.
3. **Common Data-Shape & Interface:** All probes must emit validated `MetricRecord`s via `ed-monitor`'s `emit(record: MetricRecord) -> None` contract.

## 3. Considered Options

1. **Bake probes directly into `ed-monitor` core** — Bloats `ed-monitor` with probe lifecycles and optional system dependencies.
2. **Create an `ed-producers` umbrella bundling `ed-rules` and `ed-probes`** — Rejected because it couples pure business-rule evaluation (`ed-rules`) to monitoring.
3. **Standalone `ed-probes` package targeting `ed-monitor.emit(MetricRecord)` (Chosen)** — Isolates instrumentation producers cleanly at the `ed-app` composition root.

## 4. Decision Outcome

`ed-probes` is implemented as a standalone hexagonal package depending on `ed-monitor`:

* **Core Port (`core/ports/`):** `MetricEmitter` protocol (`emit(record: MetricRecord) -> None`).
* **Core Builders (`core/domain/`):** Convenience builders (`timing_record`, `gauge_record`, `counter_record`) producing valid scalar `MetricRecord`s.
* **Driving Adapters (`adapters/driving/`):**
  * **Boundary Wrappers:** `time_call`, `wrap_sse_consumer`, `wrap_state_apply` (`sse_ingest_ms`, `apply_event_ms`).
  * **Background Probes:** `LoopLagProbe` (`loop_lag_ms`) and `ResourceProbe` (`rss_mb`, `cpu_pct`, `open_fds`, `queue_depth`, with optional `[psutil]` extra).

## 5. Validation & Touchpoints

* **End-User & Composition Root Placement:** `ed-probes` is invoked **exclusively** at the application composition root (`ed-app` startup or `ed-integration-smoke` test harness)—never inside leaf `ed-*` packages:
  1. Instantiate `MonitorBus` (`ed-monitor`).
  2. Wrap `ed-telemetry` / `ed-state-client` boundary calls with `wrap_sse_consumer(...)`, `wrap_state_apply(...)`, or `time_call(...)` passing `emitter=bus.emit`.
  3. Start `LoopLagProbe` and `ResourceProbe` on the app's `asyncio` loop at startup and stop them on shutdown.
* **Verification:** `ruff check .`, `mypy src/`, and `pytest` (including `tests/architecture/test_boundaries.py`).
