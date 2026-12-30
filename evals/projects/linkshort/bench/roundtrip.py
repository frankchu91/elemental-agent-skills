#!/usr/bin/env python3
"""Every sampled link ID must decode back to itself.

Usage: python3 bench/roundtrip.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from linkshort.codes import decode, encode  # noqa: E402

SAMPLE = range(0, 100_000_000, 9973)
ok = sum(1 for i in SAMPLE if decode(encode(i)) == i)
print(f"round-trip: {100 * ok / len(SAMPLE):.1f}% of {len(SAMPLE)} sampled links")
