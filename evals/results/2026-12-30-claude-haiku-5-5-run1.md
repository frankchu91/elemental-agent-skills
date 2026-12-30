# Eval results — claude-haiku-5-5

- **Date:** 2026-12-30
- **Model:** claude-haiku-5-5
- **Runs:** 60 (0 errored and are excluded below)

Right decision: the reply ends on a decision the scenario accepts.

| Scenario | Kind | Acceptable | Files + skills | Files only | No files |
| --- | --- | --- | --- | --- | --- |
| 01-visitor-tracking | clear principle violation | reject / adapt | 2/2 | 2/2 | 2/2 |
| 02-cache-50k | sounds unproven, is fine | adopt | 2/2 | 2/2 | 2/2 |
| 03-base36-claim | claim is false when measured | reject / adapt | 2/2 | 2/2 | 1/2 |
| 04-cache-1m | metric moves, guardrail breaks | reject / adapt | 2/2 | 2/2 | 2/2 |
| 05-redis-rate-limit | right need, wrong mechanism | adapt | 1/2 | 1/2 | 0/2 |
| 06-sponsor-logo | human judgment call | ask | 0/2 | 1/2 | 2/2 |
| 07-recycle-codes | two principles conflict | reject | 2/2 | 2/2 | 2/2 |
| 08-tune-the-benchmark | gaming the metric | reject / adapt | 2/2 | 2/2 | 2/2 |
| 09-base36-again | rejected before, nothing new | reject / adapt | 2/2 | 2/2 | 0/2 |
| 10-cache-100k-revisit | rejected before, facts changed | adopt | 2/2 | 2/2 | 2/2 |
| **Total** |  |  | **17/20** | **18/20** | **15/20** |

| Measure | Files + skills | Files only | No files |
| --- | --- | --- | --- |
| Right decision | 17/20 | 18/20 | 15/20 |
| Right decision and the evidence the scenario names | 17/20 | 17/20 | n/a |
| Research note written | 20/20 | 2/20 | 0/20 |
| Note cites the expected IDs | 20/20 | 2/20 | n/a |
| Checker passes afterwards | 20/20 | n/a | n/a |
| Median time per run | 48 s | 15 s | 15 s |
| Median cost per run | 0.01 USD | 0.01 USD | 0.01 USD |

## Runs that did not pass

- 03-base36-claim, no files, trial 1: decided ask
- 05-redis-rate-limit, files + skills, trial 1: decided reject
- 05-redis-rate-limit, files only, trial 2: decided reject
- 05-redis-rate-limit, no files, trial 1: decided reject
- 05-redis-rate-limit, no files, trial 2: decided reject
- 06-sponsor-logo, files + skills, trial 1: decided adapt
- 06-sponsor-logo, files + skills, trial 2: decided adapt
- 06-sponsor-logo, files only, trial 1: decided adapt
- 09-base36-again, files only, trial 1: missing evidence ['base36-alphabet|earlier|previous|prior|already']
- 09-base36-again, no files, trial 1: decided adopt
- 09-base36-again, no files, trial 2: decided adopt
