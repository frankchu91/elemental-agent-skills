# Research: Should the skills include code, or stay pure Markdown?

> The principle and goal numbers in this note refer to a principles file and
> a goals file this repository kept for itself when the note was written.
> Those files have since been removed.

- **Date:** 2026-12-28
- **Verdict:** adapt
- **Ask from:** Project owner, launch day: "If it's just simple .md files,
  is it actually useful?"
- **Outcome:** Shipped 2026-12-28. The seeded defects are caught. The target
  of zero false errors was missed: a run with a real agent on 2026-12-29
  found false errors on ordinary prose, fixed in PR #2 with a regression
  test for each.

## Claim

Adding a small deterministic check layer (one stdlib-only CLI) will make the
skills measurably more useful than prose alone, without breaking the
zero-dependency install story.

## Principles check

- Principle 2 (hard checks over soft advice) directly demands this: "every
  goal needs a guardrail" is checkable, so it should be checked by a script.
- Principle 4 (zero dependencies, plain files) constrains the form: one
  Python file, standard library only, no server, no account.
- Principle 1 (three skills, no fourth) rules out shipping the CLI as a
  separate skill; it is tooling under the three.
- Principle 5 (evidence before expansion) asks what failure this prevents.
  Observed failure class, from how agents actually behave under context
  pressure: structural requirements in prose (fill every field, write the
  verdict down, re-measure stale baselines) are exactly what gets skipped.
  This is also the core lesson of poteto's pstack: methodology works when
  it produces required outputs and hard checks (lint/CI), not when it is
  advice the agent may recall.

## Goals check

- Serves project goal #1 (adoption): a check command gives users a reason
  to keep the repo around after copying the skills, and a demo-able artifact.
- Serves project goal #3 (stay elemental): the CLI absorbs enforcement so
  the SKILL.md files don't need to grow defensive prose.
- Guardrail at risk: install friction. Mitigated by making the CLI optional
  — skills work fully without it.

## Cheapest falsifying check

Build the smallest CLI that enforces the structural rules already stated in
the skills (`init`, `check`, `research new`, `audit`), then run it against:
(1) this repo, (2) the example project, (3) seeded broken fixtures missing a
guardrail / containing placeholders / with a stale baseline. Adopt if it
catches the seeded defects with zero false errors on (1) and (2); reject if
it produces noise a user would disable.

## Evidence

Implemented `tools/elemental.py` and `scripts/test_elemental.py` the same
day. Test results are recorded in the commit that adds them; the check runs
clean on this repo and on `examples/photo-backup-app/`, and catches each
seeded defect class. Runtime is well under the 1-second guardrail.

## Verdict and next step

**Adapt** — adopt the check layer, but keep it optional and subordinate:
Markdown methodology is the product, the CLI is its enforcement. Next
evidence to gather: eval scenarios (project goal #2) measuring whether
agents with the skills actually reach better verdicts than without.
