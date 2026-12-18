"""Measure single-request scoring latency.   python -m scamshield.benchmark"""
from __future__ import annotations

import itertools
import statistics

from .engine import ScamShield
from .scenarios import SCENARIOS


def main(n: int = 500) -> None:
    engine = ScamShield()
    engine.score(SCENARIOS[0]["request"])  # warm-up
    cycle = itertools.cycle(SCENARIOS)
    times = sorted(engine.score(next(cycle)["request"])["latency_ms"] for _ in range(n))
    print(f"requests={n}  p50={statistics.median(times):.1f} ms  p95={times[int(n * 0.95)]:.1f} ms  max={times[-1]:.1f} ms")


if __name__ == "__main__":
    main()
