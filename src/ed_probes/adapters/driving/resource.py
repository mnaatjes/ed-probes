"""Resource efficiency background probe (stdlib resource + optional psutil)."""

from __future__ import annotations

import asyncio
import contextlib
import resource
import sys
from collections.abc import Callable

from ed_monitor import MetricRecord

from ed_probes.core.domain.builders import gauge_record


class ResourceProbe:
    """Samples process RSS memory (MB) using stdlib resource or optional psutil."""

    def __init__(
        self,
        emitter: Callable[[MetricRecord], None],
        *,
        source: str = "ed_probes.resource",
        interval_s: float = 5.0,
    ) -> None:
        self._emitter = emitter
        self._source = source
        self._interval_s = interval_s
        self._task: asyncio.Task[None] | None = None

    def sample(self) -> list[MetricRecord]:
        rss_mb = self._read_rss_mb()
        return [gauge_record(self._source, "rss_mb", rss_mb)]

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
                for rec in self.sample():
                    with contextlib.suppress(Exception):
                        self._emitter(rec)
                await asyncio.sleep(self._interval_s)

    @staticmethod
    def _read_rss_mb() -> float:
        usage = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        # On Linux ru_maxrss is in KiB; on macOS it is in bytes.
        divisor = 1024.0 * 1024.0 if sys.platform == "darwin" else 1024.0
        return round(usage / divisor, 3)
