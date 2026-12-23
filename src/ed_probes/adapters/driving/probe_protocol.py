"""Protocol for periodic background instrumentation probes."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from ed_monitor import MetricRecord


@runtime_checkable
class BackgroundProbe(Protocol):
    """Protocol for periodic background instrumentation probes."""

    def start(self) -> None: ...

    def stop(self) -> None: ...

    def sample(self) -> list[MetricRecord]: ...
