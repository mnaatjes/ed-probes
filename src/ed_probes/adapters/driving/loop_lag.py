"""Event-loop lag background probe."""

from __future__ import annotations

import asyncio
import contextlib
import time
from collections.abc import Callable

from ed_monitor import MetricRecord

from ed_probes.core.domain.builders import gauge_record


class LoopLagProbe:
    """Measures asyncio event-loop scheduling lag in milliseconds."""

    def __init__(
        self,
        emitter: Callable[[MetricRecord], None],
        *,
        source: str = "ed_probes.loop_lag",
        interval_s: float = 1.0,
    ) -> None:
        self._emitter = emitter
        self._source = source
        self._interval_s = interval_s
        self._task: asyncio.Task[None] | None = None
        self._last_lag_ms: float = 0.0

    def sample(self) -> list[MetricRecord]:
        return [gauge_record(self._source, "loop_lag_ms", self._last_lag_ms)]

    def start(self) -> None:
        if self._task is None:
            self._task = asyncio.create_task(self._run())

    def stop(self) -> None:
        if self._task is not None:
            self._task.cancel()
            self._task = None

    async def _run(self) -> None:
        with contextlib.suppress(asyncio.CancelledError):
            while True:
                expected = time.perf_counter() + self._interval_s
                await asyncio.sleep(self._interval_s)
                lag_ms = max(0.0, (time.perf_counter() - expected) * 1000.0)
                self._last_lag_ms = lag_ms
                for rec in self.sample():
                    with contextlib.suppress(Exception):
                        self._emitter(rec)
