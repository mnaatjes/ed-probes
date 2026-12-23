"""Driven port for emitting MetricRecords."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from ed_probes.core.ports.base import DrivenPort


@runtime_checkable
class MetricEmitterPort(DrivenPort, Protocol):
    """Port implemented by ed-monitor MonitorBus.emit."""

    def emit(self, record: Any) -> None: ...
