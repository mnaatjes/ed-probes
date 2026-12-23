"""Generic boundary timing wrappers for sync/async callables and async streams."""

from __future__ import annotations

import functools
import inspect
import time
from collections.abc import AsyncIterable, AsyncIterator, Callable
from typing import Any

from ed_monitor import MetricRecord

from ed_probes.core.domain.builders import timing_record

EmitterFn = Callable[[MetricRecord], None]
DetailFn = Callable[..., str | None]


def _safe_emit(emitter: EmitterFn, record: MetricRecord) -> None:
    try:
        emitter(record)
    except Exception:
        pass


def time_call(
    fn: Callable[..., Any],
    *,
    source: str,
    name: str,
    emitter: EmitterFn,
    detail_fn: DetailFn | None = None,
) -> Callable[..., Any]:
    """Wrap a sync or async callable to emit execution duration in milliseconds."""
    if inspect.iscoroutinefunction(fn):

        @functools.wraps(fn)
        async def _async_wrapper(*args: Any, **kwargs: Any) -> Any:
            start = time.perf_counter_ns()
            try:
                return await fn(*args, **kwargs)
            finally:
                elapsed_ms = (time.perf_counter_ns() - start) / 1_000_000.0
                detail = detail_fn(*args, **kwargs) if detail_fn is not None else None
                _safe_emit(emitter, timing_record(source, name, elapsed_ms, detail=detail))

        return _async_wrapper

    @functools.wraps(fn)
    def _sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter_ns()
        try:
            return fn(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter_ns() - start) / 1_000_000.0
            detail = detail_fn(*args, **kwargs) if detail_fn is not None else None
            _safe_emit(emitter, timing_record(source, name, elapsed_ms, detail=detail))

    return _sync_wrapper


async def time_stream(
    aiter: AsyncIterable[Any],
    *,
    source: str,
    name: str,
    emitter: EmitterFn,
    detail_fn: Callable[[Any], str | None] | None = None,
) -> AsyncIterator[Any]:
    """Wrap an async iterable to emit per-item latency in milliseconds."""
    iterator = aiter.__aiter__()
    while True:
        start = time.perf_counter_ns()
        try:
            item = await iterator.__anext__()
        except StopAsyncIteration:
            break
        elapsed_ms = (time.perf_counter_ns() - start) / 1_000_000.0
        detail = detail_fn(item) if detail_fn is not None else None
        _safe_emit(emitter, timing_record(source, name, elapsed_ms, detail=detail))
        yield item
