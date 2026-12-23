---
title: "Explanation: Composition Root Observation"
tags: ["explanation", "ed-probes", "architecture"]
created_at: "2026-12-23"
last_updated_at: "2026-12-23"
---

# Explanation: Composition Root Observation

`ed-probes` is wired **only** at the application composition root (`ed-app` or `ed-integration-smoke`), never inside leaf `ed-*` libraries.

* **Zero leaf coupling:** `ed-telemetry` and `ed-state-client` never import `ed-probes` or `ed-monitor`.
* **Generic primitives:** `time_call` and `time_stream` measure duration without knowing domain schemas.
