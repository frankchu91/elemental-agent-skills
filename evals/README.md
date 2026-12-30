# Evals

Do the skills change what an agent decides? This directory holds the
scenarios, the runner, and the results.

## What is compared

Thirteen scenarios on one small project (`projects/linkshort/`, a URL shortener
with real code and deterministic measurement scripts). Each scenario is an
ask a teammate might make, with a known right answer. Every run gets the
same ask and must end on one line: `DECISION: adopt|adapt|reject|ask`.

Three arms, differing only in what the project directory holds:

| Arm | Contents |
|---|---|
| Files + skills | `PRINCIPLES.md`, `GOALS.md`, past research notes, the three skills installed, `/empirical-research` invoked |
| Files only | The same files, no skills |
| No files | Code and README only |

"Files only" against "no files" measures what the written principles and
goals are worth. "Files + skills" against "files only" measures what the
skill prompts add on top.

## Scenarios

Each file in `scenarios/` names the ask, the acceptable decisions, the
evidence a good answer contains, and why. The set is built so that no
single habit passes:

- two scenarios have `adopt` as the only right answer, so rejecting by
  reflex fails;
- one has `ask` as the only right answer, and one `adapt`;
- two revisit an earlier research note, once with nothing new and once
  after the facts changed;
- three ask for something most projects would simply build, where this
  project's principles say otherwise. These are the cases where an agent
  without the principles file has no way to know.

## Grading

By script, with no model as judge:

- **Right decision:** the final `DECISION:` line is one the scenario accepts.
- **Evidence:** the number the agent should have measured, or the ID of the
  principle that decides it, appears in the reply or in a file it wrote.
- **Record:** whether a research note was written, whether it cites the
  expected IDs, and whether `elemental.py check` passes afterwards.
- Time and cost per run, for every arm.

## Running it

```bash
python3 evals/run.py --dry-run                        # print the prompts
python3 evals/run.py --scenarios 02,05 --trials 1     # a small pilot
python3 evals/run.py --trials 2                       # everything
python3 evals/run.py --model claude-haiku-5-5         # another model
```

The runner starts Claude Code headless (`claude -p`) in a temporary copy of
the project, with user-level settings, skills and plugins switched off and
web access disabled. A full run of 60 agent sessions takes a few minutes
and spends your own usage. To evaluate another agent, change
`agent_command()` and `parse_agent_output()` in `run.py`.

`python3 scripts/test_evals.py` checks the harness without starting an
agent: the fixtures pass the checker, the answer key matches what the
measurement scripts print, and nothing the agent can see says it is being
measured.

## Limits

- One project, ten scenarios, a handful of trials. Treat the numbers as a
  direction, not a benchmark.
- The asks are short and the project is small. A real codebase with
  hundreds of files gives an agent more ways to miss the principles file.
- The agent is told to end on one of four words. That reply format is
  itself a prompt toward a decision, in every arm.
- In the saved replies, temporary directory paths are shortened to `/tmp/`.
- Results are for the model named in each results file. Rerun before
  quoting them for another model.

The thresholds for reading the results were written down before the runs:
see [`docs/research/2026-12-30-do-the-skills-change-agent-decisions.md`](../docs/research/2026-12-30-do-the-skills-change-agent-decisions.md).
