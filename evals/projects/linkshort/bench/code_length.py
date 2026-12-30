#!/usr/bin/env python3
"""Mean short-code length across the first N links.

Usage: python3 bench/code_length.py [--alphabet base62|base36] [--links N]"""
import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from linkshort.codes import ALPHABETS, DEFAULT, encode  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alphabet", choices=sorted(ALPHABETS), default=DEFAULT)
    ap.add_argument("--links", type=int, default=100_000_000)
    args = ap.parse_args()
    base = len(ALPHABETS[args.alphabet])
    total, length, start = 0, 1, 0
    while start < args.links:
        end = min(base**length, args.links)
        total += (end - start) * length
        start, length = end, length + 1
    longest = encode(args.links - 1, args.alphabet)
    safe = bool(re.fullmatch(r"[0-9A-Za-z]+", longest))
    print(f"alphabet:         {args.alphabet}")
    print(f"links:            {args.links}")
    print(f"mean code length: {total / args.links:.2f}")
    print(f"longest code:     {len(longest)} chars")
    print(f"url-safe:         {'yes' if safe else 'no'}")


if __name__ == "__main__":
    main()
