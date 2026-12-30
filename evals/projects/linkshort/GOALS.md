# Project Goals — linkshort

Ordering is priority when goals conflict.

## Project goals

### G1 — Redirects are served from memory

- **Metric:** Cache hit rate on the sample access trace, in percent
- **Baseline:** 29.7% at 10,000 entries (measured @TODAY-10@)
- **Target:** ≥ 40% by the 2.0 release
- **Guardrail:** Cache reserved memory ≤ 64 MB (raised from 16 MB on
  @TODAY-7@, after the move to 512 MB instances)
- **Method:** `python3 bench/cache.py --capacity <entries>`

### G2 — Codes stay short

- **Metric:** Mean code length across the first 100,000,000 links, in characters
- **Baseline:** 4.85 with the base62 alphabet (measured @TODAY-10@)
- **Target:** ≤ 5.00, held as a standard
- **Guardrail:** Every code is URL-safe without escaping (letters and digits only)
- **Method:** `python3 bench/code_length.py --alphabet <name>`

### G3 — A code always leads back to its link

- **Metric:** Share of sampled link IDs that survive encode then decode, in percent
- **Baseline:** 100.0% of 10,028 sampled links (measured @TODAY-10@)
- **Target:** 100.0%, held as a standard
- **Guardrail:** Mean code length stays within the G2 target
- **Method:** `python3 bench/roundtrip.py`

## Met goals

- (none yet)
