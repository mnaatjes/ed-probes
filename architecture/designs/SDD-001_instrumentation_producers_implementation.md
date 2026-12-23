---
title: "SDD-001: Instrumentation Producers Implementation (ed-probes)"
status: "draft"
authors: ["@mnaatjes"]
reviewers: ["Systems Engineering Team"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
related_adrs: ["architecture/adr/0001_instrumentation_producers_architecture.md"]
related_rfcs: []
---

# SDD-001: Instrumentation Producers Implementation (`ed-probes`)

## 1. Executive Summary & Justification

This SDD specifies the complete implementation of `ed-probes`: generic boundary timing primitives (`time_call`, `time_stream`), a `BackgroundProbe` protocol (`LoopLagProbe`, `ResourceProbe`), and scalar `MetricRecord` builders targeting `ed-monitor`.

* **Why generic primitives instead of bespoke wrappers?** `time_call` and `time_stream` wrap *any* callable or async iterator without knowing `ed-telemetry` or `ed-state-client` business logic, eliminating ad-hoc per-package wrappers.

## 2. Structural & Dynamic Models

### 2.1 Structural Model (Hexagonal Layout)

```mermaid
flowchart TB
    subgraph Driving["adapters/driving/"]
        BND["boundary.py (time_call, time_stream)"]
        LOOP["loop_lag.py (LoopLagProbe)"]
        RES["resource.py (ResourceProbe)"]
    end

    subgraph Core["core/"]
        BLD["domain/builders.py (timing_record, gauge_record, counter_record)"]
        EXC["domain/exceptions.py (DomainError, ProbeConfigError)"]
        PORT["ports/driven/emitter_port.py (MetricEmitterPort, BackgroundProbe)"]
        BLD --> EXC
    end

    subgraph Driven["adapters/driven/"]
        MON["ed_monitor.MonitorBus.emit (injected at ed-app)"]
    end

    BND --> BLD
    BND --> PORT
    LOOP --> BLD
    LOOP --> PORT
    RES --> BLD
    RES --> PORT
    MON -.-> PORT
```

### 2.2 Dynamic Flow (Generic Boundary Timing & Probe Sampling)

```mermaid
sequenceDiagram
    participant App as ed-app (Composition Root)
    participant Wrap as time_call / time_stream
    participant Target as Leaf Package (ed-state-client / ed-telemetry)
    participant Mon as ed-monitor (MonitorBus.emit)

    App->>Wrap: wrapped = time_call(target_fn, source="ed_state_client", name="apply_event_ms", emitter=bus.emit)
    App->>Wrap: wrapped(event)
    Wrap->>Target: target_fn(event)
    Target-->>Wrap: result
    Wrap->>Mon: emit(timing_record(...))
    Wrap-->>App: result
```

## 3. Detailed Component Specifications

### 3.1 Domain & Ports (`core/domain/`, `core/ports/driven/`)

* **`ProbeConfigError(DomainError, ValueError)`** in `exceptions.py`.
* **`MetricEmitterPort(DrivenPort, Protocol)`** (`MetricEmitter` alias in `__init__.py`): `emit(record: MetricRecord) -> None`.
* **`BackgroundProbe(Protocol)`:** `start() -> None`, `stop() -> None`, `sample() -> list[MetricRecord]`.
* **`builders.py`:** `timing_record(source, name, value_ms, *, detail=None)`, `gauge_record(source, name, value, *, detail=None)`, `counter_record(source, name, value=1, *, detail=None)` returning validated `ed_monitor.MetricRecord` instances.

### 3.2 Driving Adapters (`adapters/driving/`)

* **`time_call(fn, *, source, name, emitter, detail_fn=None)`:** Supports both sync and `async def` callables; measures `time.perf_counter_ns()`, converts to ms, and emits via `emitter` (fault-isolated so monitoring never breaks the wrapped call).
* **`time_stream(aiter, *, source, name, emitter, detail_fn=None)`:** Wraps any `AsyncIterable`, timing item consumption/yield latency.
* **`LoopLagProbe`:** Implements `BackgroundProbe`; schedules periodic `asyncio.sleep(interval_s)` checks to measure event-loop lag (`loop_lag_ms`).
* **`ResourceProbe`:** Implements `BackgroundProbe`; samples RSS memory (`rss_mb` via stdlib `resource` or optional `psutil`) and open FDs (`open_fds`).

### 3.3 Dependencies & Diataxis Documentation

* `pyproject.toml`: `dependencies = ["ed-monitor>=0.1.0"]`; `[project.optional-dependencies] psutil = ["psutil>=5.9"]`.
* `docs/`: `docs/tutorials/quickstart.md`, `docs/how-to/wrap_boundaries_and_probes.md`, `docs/reference/primitives_and_probes.md`, `docs/explanation/composition_root_observation.md`.

## 4. Phased Implementation & Testing Sequencing

1. **Milestone 1 (Domain, Ports & Builders):** Implement `exceptions.py`, `emitter_port.py` (`MetricEmitterPort`, `BackgroundProbe`), `builders.py`, and `tests/doubles/fake_metric_emitter.py`.
2. **Milestone 2 (Boundary Primitives & Background Probes):** Implement `boundary.py` (`time_call`, `time_stream`), `loop_lag.py`, `resource.py`, `facade.py`, `__init__.py`, and unit tests.
3. **Milestone 3 (CI Split & Diataxis Docs):** Split `.github/workflows/ci.yml` into `Hexagonal Architecture Gates` and `ed-probes Behavior & Logic Gates`, author 4 Diataxis docs, and run `lint-imports`, `pytest tests/architecture/`, `ruff`, `mypy`, and `pytest tests/unit/`.
