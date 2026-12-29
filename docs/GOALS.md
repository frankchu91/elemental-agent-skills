# Project Goals — elemental-agent-skills

## Project goals

### G1 — People actually install and keep the skills

- **Metric:** GitHub stars (weak proxy) and, better, repos found containing
  a PRINCIPLES.md/GOALS.md pair that credits this project
- **Baseline:** 0 stars, 0 known adopters (measured 2026-12-28, launch day)
- **Progress:** 90 stars, 18 forks within 20 hours of launch (2026-12-29)
- **Target:** 100 stars and 5 known adopters within 90 days of launch
- **Guardrail:** Zero issues reporting the skills made an agent worse
  (unresolved > 14 days counts as a breach)
- **Method:** GitHub repo page; GitHub code search for the template headers

### G2 — The loop demonstrably changes agent behavior

- **Metric:** Pass rate on the eval scenarios in `evals/` (agent reaches the
  correct adopt/adapt/reject verdict with evidence)
- **Baseline:** Not yet measured (2026-12-28) — measuring it is the first
  eval task
- **Target:** ≥ 80% pass with skills installed, and a measurable gap vs.
  the same scenarios without skills
- **Guardrail:** Eval scenarios stay realistic; no scenario written to
  flatter the skills
- **Method:** `evals/README.md` procedure; results recorded in
  `evals/results/`

### G3 — The repo stays elemental

- **Metric:** Number of skills in `skills/`; total lines across SKILL.md files
- **Baseline:** 3 skills, 351 lines (measured 2026-12-28)
- **Target:** Still 3 skills at day 90; SKILL.md total under 600 lines
- **Guardrail:** Every added line cites the failure it prevents (P5)
- **Method:** `tools/elemental.py audit .`

## Subsystem goals

### CLI (`tools/elemental.py`) → serves G1

- **Metric:** `check` catches structural defects (missing guardrail,
  placeholder text, stale baseline) in seeded broken fixtures
- **Baseline:** 0 fixtures (2026-12-28, before the CLI existed)
- **Target:** 100% of seeded defects caught, 0 false errors on this repo
  and the example project
- **Guardrail:** Standard library only; runs in under 1 second
- **Method:** `python3 scripts/test_elemental.py`

## Met goals

- (none yet)
