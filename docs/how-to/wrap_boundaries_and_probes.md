---
title: "How-To: Wrap Boundaries and Run Background Probes"
tags: ["how-to", "ed-probes", "probes"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
---

# How-To: Wrap Boundaries and Run Background Probes

## 1. Wrap an Async Stream

```python
from ed_probes import time_stream

async for event in time_stream(
    sse_stream,
    source="ed_telemetry.sse",
    name="sse_ingest_ms",
    emitter=bus.emit,
):
    ...
```

## 2. Start `LoopLagProbe` and `ResourceProbe`

```python
from ed_probes import LoopLagProbe, ResourceProbe

loop_probe = LoopLagProbe(bus.emit, interval_s=1.0)
res_probe = ResourceProbe(bus.emit, interval_s=5.0)
loop_probe.start()
res_probe.start()
```
