"""Unit tests for LoopLagProbe and ResourceProbe."""

from __future__ import annotations

import asyncio

from ed_monitor import MetricRecord

from ed_probes import BackgroundProbe, LoopLagProbe, ResourceProbe


def test_probes_satisfy_protocol_and_sample() -> None:
    records: list[MetricRecord] = []
    loop_probe = LoopLagProbe(records.append, interval_s=0.01)
    res_probe = ResourceProbe(records.append, interval_s=0.01)

    assert isinstance(loop_probe, BackgroundProbe)
    assert isinstance(res_probe, BackgroundProbe)

    res_samples = res_probe.sample()
    assert len(res_samples) == 1
    assert res_samples[0].kind == "gauge"
    assert res_samples[0].name == "rss_mb"

    async def _run() -> None:
        loop_probe.start()
        res_probe.start()
        await asyncio.sleep(0.03)
        loop_probe.stop()
        res_probe.stop()

    asyncio.run(_run())
    assert any(r.name == "loop_lag_ms" for r in records)
    assert any(r.name == "rss_mb" for r in records)
