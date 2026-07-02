"""
percentile_lookup.py

Fast, offline percentile scoring against the cached sector benchmark data
built by fetch_benchmarks.py. No API calls here - this only reads
benchmark_data.json, so it's safe to call on every score request.
"""

import json
from pathlib import Path

BENCHMARK_PATH = Path("benchmark_data.json")


def load_benchmarks() -> list[dict]:
    if not BENCHMARK_PATH.exists():
        raise FileNotFoundError(
            f"{BENCHMARK_PATH} not found - run fetch_benchmarks.py first."
        )
    with open(BENCHMARK_PATH) as f:
        return json.load(f)


def percentile_score(value: float, sector: str, metric: str, benchmarks: list[dict] | None = None) -> float:
    """
    Score a company's metric value as a percentile (0-100) against its
    sector peers in the cached benchmark data.

    metric must be "market_cap" or "gross_margin" - the two fields
    fetch_benchmarks.py stores per company.

    Returns 50.0 (a neutral midpoint, not a penalty) if the sector has no
    cached peers at all - this can happen for sectors outside the 11 GICS
    categories in the seed list (e.g. some APIs use finer-grained or
    non-standard sector labels). Worth checking benchmark_data.json's
    sector values against what your scoring pipeline actually sees in
    production, rather than assuming every company will land in a
    populated sector.
    """
    if metric not in ("market_cap", "gross_margin"):
        raise ValueError(f"Unsupported metric: {metric!r}")

    if benchmarks is None:
        benchmarks = load_benchmarks()

    peer_values = [b[metric] for b in benchmarks if b["sector"] == sector]

    if not peer_values:
        return 50.0

    peer_values.sort()
    rank = sum(1 for v in peer_values if v <= value)
    return round((rank / len(peer_values)) * 100, 1)


def sector_summary(benchmarks: list[dict] | None = None) -> dict:
    """Quick sanity check: how many cached companies per sector.
    Useful to spot thin sectors before relying on their percentiles."""
    if benchmarks is None:
        benchmarks = load_benchmarks()
    counts: dict[str, int] = {}
    for b in benchmarks:
        counts[b["sector"]] = counts.get(b["sector"], 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: -kv[1]))


if __name__ == "__main__":
    # Quick manual check after running fetch_benchmarks.py
    data = load_benchmarks()
    print(f"Loaded {len(data)} cached companies.")
    print("Per-sector counts:")
    for sector, count in sector_summary(data).items():
        print(f"  {sector}: {count}")
