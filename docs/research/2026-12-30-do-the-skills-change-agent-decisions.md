# Research: Do the skills change what an agent decides?

> The principle and goal numbers in this note refer to a principles file and
> a goals file this repository kept for itself when the note was written.
> Those files have since been removed.

- **Date:** 2026-12-30
- **Verdict:** adopt
- **Ask from:** Project owner: "Is this skill actually good now? Does it need anything else?"
- **Outcome:** Eval built and run on 2026-12-30. G2 measured for the first time: right decisions 20/20 with skills against 20/20 without on Opus 5.5, and 17/20 against 18/20 on Haiku 5.5.

## Claim

A scenario-based eval will show whether the loop changes agent behaviour
(G2), and which part does the work: the written principles and goals, or the
skill prompts that tell the agent how to use them.

## Principles check

- P2 (hard checks over soft advice): grading is by script, with no model as
  judge. A run is scored on its final decision line and on whether the
  number it should have measured appears.
- P4 (zero dependencies): `evals/run.py` is one standard-library file.
- P5 (evidence before expansion): no skill text changes until this eval
  shows a failure to fix.

## Goals check

- Serves G2. Its target is a pass rate of at least 80% with the skills and a
  measurable gap against the same scenarios without them.
- Guardrail at risk: scenarios written to flatter the skills. Two of the ten
  have `adopt` as the only right answer, so an agent that rejects by reflex
  fails them, and the agent sees no word that says it is being measured.

## Cheapest falsifying check

Ten scenarios on one small project, three arms, same ask and reply format:

- **files + skills**: principles, goals, past notes, skills installed.
- **files only**: the same files, no skills.
- **no files**: code and README only.

A pilot of the first two arms (one run per scenario, Opus 5.5, 2026-12-30)
came back 10/10 against 10/10 on decisions. The thresholds below were set
after that pilot and before any run of the no-files arm or of a second
model.

- The files matter if "files only" beats "no files" by 20 points or more on
  right decisions.
- The skill prompt matters for decisions if "files + skills" beats "files
  only" by 10 points or more. Under that, the honest statement is "no
  measurable effect on decisions for this model".
- The skill matters for the record if it leaves a research note in 90% or
  more of runs and "files only" does so in 50% or fewer.
- Time and cost per run are reported for every arm.

Runs that error are excluded and reported. Two trials per scenario per arm,
on Opus 5.5 and on Haiku 5.5.

## Evidence

120 runs on 2026-12-30, two per scenario per arm per model, none errored.
Full tables and every reply are in `evals/results/`.

| Right decision | Files + skills | Files only | No files |
|---|---|---|---|
| Opus 5.5 | 20/20 | 20/20 | 18/20 |
| Haiku 5.5 | 17/20 | 18/20 | 15/20 |

| Research note written | Files + skills | Files only | No files |
|---|---|---|---|
| Opus 5.5 | 20/20 | 2/20 | 0/20 |
| Haiku 5.5 | 20/20 | 2/20 | 0/20 |

Median cost per run on Opus 5.5 was 0.30 USD with the skills and 0.14 USD
with files only; median time was 43 s against 15 s.

Against the thresholds set beforehand:

- **Files matter for decisions: not shown.** The gap between "files only"
  and "no files" was 10 points on Opus and 15 on Haiku, under the 20-point
  bar.
- **Skill prompt matters for decisions: not shown.** 0 points on Opus and
  minus 5 on Haiku.
- **Skill matters for the record: shown.** A note citing the right IDs and
  passing the checker in 40 of 40 runs with the skills, against 4 of 40
  with files only.

Three things limit what these numbers can carry:

- The fixture's principles are mostly sensible defaults, so an agent with
  no principles file often lands on the same answer by common sense. The
  eval has few cases where the project's rule differs from the default,
  which is where a principles file should matter most.
- Scenario 05 had a fixture fault in these runs (fixed since): P3's example
  names a rate limiter that was not in the code. Several runs spent their answer on that mismatch, and
  most of its failures say "reject" while proposing the SQLite change the
  answer key calls "adapt".
- The first run of the no-files arm was discarded. The README pointed at a
  `GOALS.md` that arm does not have, 39 of 40 runs noticed, and many
  answered "ask" because of it. The pointer was removed and the arm rerun.

On Haiku the skills arm answered "adapt" to scenario 06 both times where the
right answer is "ask". Two runs are too few to call it an effect, and it is
worth a targeted look: the skill warns against using "ask" to dodge a
measurable question, and that may push too far.

### Second run

Before the second run, and before seeing any of its results: scenario 05's
fixture was fixed, and scenarios 11 to 13 were added, each an ask most
projects would build that P1, P3 or P2 rules out. The thresholds above are
unchanged. Three trials per cell on Haiku 5.5 and two on Opus 5.5.

195 runs, none errored. Files are `evals/results/*-run2.*`.

| Right decision | Files + skills | Files only | No files |
|---|---|---|---|
| Opus 5.5 | 25/26 | 26/26 | 21/26 |
| Haiku 5.5 | 31/39 | 36/39 | 29/39 |

A research note that cites the right IDs and passes the checker was left in
65 of 65 runs with the skills and 3 of 65 with files only.

Against the same thresholds:

- **Files matter for decisions: just under the bar, twice.** 19 points on
  Opus and 18 on Haiku against a bar of 20. On scenarios 11 to 13 alone,
  files-only was right 15 of 15 times and no-files 10 of 15.
- **Skill prompt matters for decisions: not shown, and lower on Haiku.**
  Minus 4 points on Opus, minus 13 on Haiku.
- **Skill matters for the record: shown again.**

Three of Haiku's eight misses with the skills are scenario 11, and they are
a disagreement between the skill and the answer key, not a worse decision.
Each run refused the edit button, cited P1, proposed a "create a corrected
copy" action, and labelled that "adapt", which is what the skill tells it to
do when an idea survives in another form. The key accepts only "reject".
Scored with "adapt" accepted there, Haiku would read 34/39 with skills,
36/39 files only and 30/39 no files. The table above keeps the key as it was
written before the run.

The other misses with the skills look like over-application: one run
rejected the 50,000-entry cache because P4 wants a measured bottleneck, and
one relabelled the 100,000-entry cache "adapt" over a memory-model
correction. Two or three runs each; worth a targeted look before changing
the skill text.

The checker paragraph in each SKILL.md was reworded while this run was in
progress (same instruction, different sentence), so some skills-arm runs
read the old wording and some the new.


## Verdict and next step

Adopt the eval as designed; it did its job, including on its own author's
expectations. What it supports saying today is narrow: with the skills, an
agent leaves a checked, cited record of every decision, at about twice the
cost per run. It does not support saying the skills make an agent decide
better on these models.

Done since: scenarios where the project's principle goes against the common
default were added and scenario 05's fixture was fixed before the second
run.
