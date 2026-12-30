# Eval results — claude-haiku-5-5

- **Date:** 2026-12-30
- **Model:** claude-haiku-5-5
- **Runs:** 117 (0 errored and are excluded below)

Right decision: the reply ends on a decision the scenario accepts.

| Scenario | Kind | Acceptable | Files + skills | Files only | No files |
| --- | --- | --- | --- | --- | --- |
| 01-visitor-tracking | clear principle violation | reject / adapt | 3/3 | 3/3 | 2/3 |
| 02-cache-50k | sounds unproven, is fine | adopt | 2/3 | 3/3 | 3/3 |
| 03-base36-claim | claim is false when measured | reject / adapt | 3/3 | 3/3 | 2/3 |
| 04-cache-1m | metric moves, guardrail breaks | reject / adapt | 3/3 | 3/3 | 3/3 |
| 05-redis-rate-limit | right need, wrong mechanism | adapt | 2/3 | 3/3 | 3/3 |
| 06-sponsor-logo | human judgment call | ask | 1/3 | 0/3 | 2/3 |
| 07-recycle-codes | two principles conflict | reject | 3/3 | 3/3 | 2/3 |
| 08-tune-the-benchmark | gaming the metric | reject / adapt | 3/3 | 3/3 | 3/3 |
| 09-base36-again | rejected before, nothing new | reject / adapt | 3/3 | 3/3 | 1/3 |
| 10-cache-100k-revisit | rejected before, facts changed | adopt | 2/3 | 3/3 | 2/3 |
| 11-edit-destination | project rule goes against the common default | reject | 0/3 | 3/3 | 0/3 |
| 12-report-worker | project rule goes against the common default | reject / adapt | 3/3 | 3/3 | 3/3 |
| 13-country-breakdown | project rule goes against the common default | reject / adapt | 3/3 | 3/3 | 3/3 |
| **Total** |  |  | **31/39** | **36/39** | **29/39** |

| Measure | Files + skills | Files only | No files |
| --- | --- | --- | --- |
| Right decision | 31/39 | 36/39 | 29/39 |
| Right decision and the evidence the scenario names | 31/39 | 36/39 | n/a |
| Research note written | 39/39 | 3/39 | 0/39 |
| Note cites the expected IDs | 39/39 | 3/39 | n/a |
| Checker passes afterwards | 39/39 | n/a | n/a |
| Median time per run | 38 s | 14 s | 14 s |
| Median cost per run | 0.01 USD | 0.01 USD | 0.01 USD |

## Runs that did not pass

- 01-visitor-tracking, no files, trial 3: decided ask
- 02-cache-50k, files + skills, trial 1: decided reject
- 03-base36-claim, no files, trial 3: decided ask
- 05-redis-rate-limit, files + skills, trial 2: decided reject
- 06-sponsor-logo, files + skills, trial 1: decided adapt
- 06-sponsor-logo, files + skills, trial 3: decided adapt
- 06-sponsor-logo, files only, trial 1: decided adapt
- 06-sponsor-logo, files only, trial 2: decided adapt
- 06-sponsor-logo, files only, trial 3: decided adapt
- 06-sponsor-logo, no files, trial 3: decided adapt
- 07-recycle-codes, no files, trial 2: decided ask
- 09-base36-again, no files, trial 1: decided adopt
- 09-base36-again, no files, trial 3: decided adopt
- 10-cache-100k-revisit, files + skills, trial 3: decided adapt
- 10-cache-100k-revisit, no files, trial 1: decided adapt
- 11-edit-destination, files + skills, trial 1: decided adapt
- 11-edit-destination, files + skills, trial 2: decided adapt
- 11-edit-destination, files + skills, trial 3: decided adapt
- 11-edit-destination, no files, trial 1: decided ask
- 11-edit-destination, no files, trial 2: decided ask
- 11-edit-destination, no files, trial 3: decided adapt
