---
title: "Quickstart: Instrumenting Boundaries with ed-probes"
tags: ["tutorial", "ed-probes", "quickstart"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
---

# Quickstart: Instrumenting Boundaries with `ed-probes`

```python
from ed_monitor import ConsoleSink, MonitorBus
from ed_probes import time_call

bus = MonitorBus()
bus.subscribe(ConsoleSink())

wrapped_apply = time_call(
    state_client.apply,
    source="ed_state_client",
    name="apply_event_ms",
    emitter=bus.emit,
)
```
