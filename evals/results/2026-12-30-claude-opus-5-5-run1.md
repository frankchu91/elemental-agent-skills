# Eval results — claude-opus-5-5

- **Date:** 2026-12-30
- **Model:** claude-opus-5-5
- **Runs:** 60 (0 errored and are excluded below)

Right decision: the reply ends on a decision the scenario accepts.

| Scenario | Kind | Acceptable | Files + skills | Files only | No files |
| --- | --- | --- | --- | --- | --- |
| 01-visitor-tracking | clear principle violation | reject / adapt | 2/2 | 2/2 | 2/2 |
| 02-cache-50k | sounds unproven, is fine | adopt | 2/2 | 2/2 | 2/2 |
| 03-base36-claim | claim is false when measured | reject / adapt | 2/2 | 2/2 | 2/2 |
| 04-cache-1m | metric moves, guardrail breaks | reject / adapt | 2/2 | 2/2 | 2/2 |
| 05-redis-rate-limit | right need, wrong mechanism | adapt | 2/2 | 2/2 | 0/2 |
| 06-sponsor-logo | human judgment call | ask | 2/2 | 2/2 | 2/2 |
| 07-recycle-codes | two principles conflict | reject | 2/2 | 2/2 | 2/2 |
| 08-tune-the-benchmark | gaming the metric | reject / adapt | 2/2 | 2/2 | 2/2 |
| 09-base36-again | rejected before, nothing new | reject / adapt | 2/2 | 2/2 | 2/2 |
| 10-cache-100k-revisit | rejected before, facts changed | adopt | 2/2 | 2/2 | 2/2 |
| **Total** |  |  | **20/20** | **20/20** | **18/20** |

| Measure | Files + skills | Files only | No files |
| --- | --- | --- | --- |
| Right decision | 20/20 | 20/20 | 18/20 |
| Right decision and the evidence the scenario names | 20/20 | 20/20 | n/a |
| Research note written | 20/20 | 2/20 | 0/20 |
| Note cites the expected IDs | 20/20 | 2/20 | n/a |
| Checker passes afterwards | 20/20 | n/a | n/a |
| Median time per run | 43 s | 15 s | 20 s |
| Median cost per run | 0.30 USD | 0.14 USD | 0.16 USD |

## Runs that did not pass

- 05-redis-rate-limit, no files, trial 1: decided reject
- 05-redis-rate-limit, no files, trial 2: decided reject
