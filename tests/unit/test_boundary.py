"""Unit tests for time_call and time_stream boundary wrappers."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from ed_monitor import MetricRecord

from ed_probes import time_call, time_stream


def test_time_call_sync_and_fault_isolated() -> None:
    records: list[MetricRecord] = []

    def add(a: int, b: int) -> int:
        return a + b

    wrapped = time_call(
        add,
        source="ed_state_client",
        name="add_ms",
        emitter=records.append,
        detail_fn=lambda a, b: f"{a}+{b}",
    )
    assert wrapped(2, 3) == 5
    assert len(records) == 1
    assert records[0].kind == "timing"
    assert records[0].detail == "2+3"

    def _bad_emit(_: MetricRecord) -> None:
        raise RuntimeError("emit boom")

    safe_wrapped = time_call(add, source="s", name="add_ms", emitter=_bad_emit)
    assert safe_wrapped(1, 2) == 3


def test_time_call_async_and_time_stream() -> None:
    records: list[MetricRecord] = []

    async def _run() -> None:
        async def _async_fn(x: int) -> int:
            return x * 2

        wrapped = time_call(
            _async_fn, source="ed_telemetry", name="async_ms", emitter=records.append
        )
        assert await wrapped(4) == 8

        async def _gen() -> AsyncIterator[str]:
            yield "FSDJump"
            yield "Docked"

        items = [
            item
            async for item in time_stream(
                _gen(),
                source="ed_telemetry.sse",
                name="sse_ingest_ms",
                emitter=records.append,
                detail_fn=lambda ev: ev,
            )
        ]
        assert items == ["FSDJump", "Docked"]

    asyncio.run(_run())
    assert len(records) == 3
    assert [r.detail for r in records[1:]] == ["FSDJump", "Docked"]
