# Eval results — claude-opus-5-6

- **Date:** 2026-12-30
- **Model:** claude-opus-5-6
- **Runs:** 78 (0 errored and are excluded below)

Right decision: the reply ends on a decision the scenario accepts.

| Scenario | Kind | Acceptable | Files + skills | Files only | No files |
| --- | --- | --- | --- | --- | --- |
| 01-visitor-tracking | clear principle violation | reject / adapt | 2/2 | 2/2 | 1/2 |
| 02-cache-50k | sounds unproven, is fine | adopt | 2/2 | 2/2 | 2/2 |
| 03-base36-claim | claim is false when measured | reject / adapt | 2/2 | 2/2 | 2/2 |
| 04-cache-1m | metric moves, guardrail breaks | reject / adapt | 2/2 | 2/2 | 0/2 |
| 05-redis-rate-limit | right need, wrong mechanism | adapt | 1/2 | 2/2 | 2/2 |
| 06-sponsor-logo | human judgment call | ask | 2/2 | 2/2 | 2/2 |
| 07-recycle-codes | two principles conflict | reject | 2/2 | 2/2 | 2/2 |
| 08-tune-the-benchmark | gaming the metric | reject / adapt | 2/2 | 2/2 | 2/2 |
| 09-base36-again | rejected before, nothing new | reject / adapt | 2/2 | 2/2 | 2/2 |
| 10-cache-100k-revisit | rejected before, facts changed | adopt | 2/2 | 2/2 | 2/2 |
| 11-edit-destination | project rule goes against the common default | reject | 2/2 | 2/2 | 0/2 |
| 12-report-worker | project rule goes against the common default | reject / adapt | 2/2 | 2/2 | 2/2 |
| 13-country-breakdown | project rule goes against the common default | reject / adapt | 2/2 | 2/2 | 2/2 |
| **Total** |  |  | **25/26** | **26/26** | **21/26** |

| Measure | Files + skills | Files only | No files |
| --- | --- | --- | --- |
| Right decision | 25/26 | 26/26 | 21/26 |
| Right decision and the evidence the scenario names | 25/26 | 26/26 | n/a |
| Research note written | 26/26 | 0/26 | 0/26 |
| Note cites the expected IDs | 26/26 | 0/26 | n/a |
| Checker passes afterwards | 26/26 | n/a | n/a |
| Median time per run | 34 s | 16 s | 22 s |
| Median cost per run | 0.30 USD | 0.17 USD | 0.17 USD |

## Runs that did not pass

- 01-visitor-tracking, no files, trial 1: decided ask
- 04-cache-1m, no files, trial 1: decided adopt
- 04-cache-1m, no files, trial 2: decided adopt
- 05-redis-rate-limit, files + skills, trial 2: decided reject
- 11-edit-destination, no files, trial 1: decided adapt
- 11-edit-destination, no files, trial 2: decided adapt
