"""In-memory test double for MetricEmitterPort."""

from __future__ import annotations

from ed_monitor import MetricRecord

from ed_probes.core.ports.driven.emitter_port import MetricEmitterPort


class FakeMetricEmitterAdapter(MetricEmitterPort):
    """In-memory test double recording emitted MetricRecords."""

    def __init__(self) -> None:
        self.records: list[MetricRecord] = []

    def emit(self, record: MetricRecord) -> None:
        self.records.append(record)
