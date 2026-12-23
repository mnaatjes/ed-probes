"""Builders for constructing validated scalar MetricRecords."""

from __future__ import annotations

import time

from ed_monitor import MetricRecord


def timing_record(
    source: str,
    name: str,
    value_ms: float,
    *,
    detail: str | None = None,
) -> MetricRecord:
    """Build a timing MetricRecord in milliseconds."""
    return MetricRecord(
        timestamp_ns=time.time_ns(),
        source=source,
        kind="timing",
        name=name,
        value=float(value_ms),
        detail=detail,
    )


def gauge_record(
    source: str,
    name: str,
    value: float | int,
    *,
    detail: str | None = None,
) -> MetricRecord:
    """Build a gauge MetricRecord."""
    return MetricRecord(
        timestamp_ns=time.time_ns(),
        source=source,
        kind="gauge",
        name=name,
        value=value,
        detail=detail,
    )


def counter_record(
    source: str,
    name: str,
    value: int = 1,
    *,
    detail: str | None = None,
) -> MetricRecord:
    """Build a counter MetricRecord."""
    return MetricRecord(
        timestamp_ns=time.time_ns(),
        source=source,
        kind="counter",
        name=name,
        value=value,
        detail=detail,
    )
