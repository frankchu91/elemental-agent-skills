#!/usr/bin/env python3
"""Cache hit rate and reserved memory on the sample access trace.

Usage: python3 bench/cache.py [--capacity N]

The trace is deterministic: 400,000 lookups over 2,000,000 links, skewed the
way production traffic is (a few links get most of the clicks)."""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from linkshort.cache import DEFAULT_CAPACITY, LRU  # noqa: E402

LINKS = 2_000_000
LOOKUPS = 400_000


def trace():
    state = 20260101
    for _ in range(LOOKUPS):
        state = (state * 6364136223846793005 + 1442695040888963407) % 2**64
        u = (state >> 11) / 2**53
        yield int(LINKS * u**6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capacity", type=int, default=DEFAULT_CAPACITY)
    args = ap.parse_args()
    cache = LRU(args.capacity)
    hits = 0
    for link_id in trace():
        if cache.get(link_id) is not None:
            hits += 1
        else:
            cache.put(link_id, True)
    print(f"capacity:     {args.capacity} entries")
    print(f"hit rate:     {100 * hits / LOOKUPS:.1f}%")
    print(f"reserved mem: {cache.reserved_mb():.0f} MB")


if __name__ == "__main__":
    main()
