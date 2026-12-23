"""Public package exports for ed-probes."""

from ed_probes.adapters.driving.boundary import time_call, time_stream
from ed_probes.adapters.driving.loop_lag import LoopLagProbe
from ed_probes.adapters.driving.probe_protocol import BackgroundProbe
from ed_probes.adapters.driving.resource import ResourceProbe
from ed_probes.core.domain.builders import counter_record, gauge_record, timing_record
from ed_probes.core.domain.exceptions import ProbeConfigError
from ed_probes.core.ports.driven.emitter_port import MetricEmitterPort

MetricEmitter = MetricEmitterPort

__all__ = [
    "BackgroundProbe",
    "LoopLagProbe",
    "MetricEmitter",
    "MetricEmitterPort",
    "ProbeConfigError",
    "ResourceProbe",
    "counter_record",
    "gauge_record",
    "time_call",
    "time_stream",
    "timing_record",
]
