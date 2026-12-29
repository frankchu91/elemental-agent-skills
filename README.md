# Elemental Agent Skills

**Three skills. One closed loop. That's the whole operating system.**

Most agent setups accumulate dozens of skills: one per framework, one per
workflow, one per tool. This repo takes the opposite bet — that a project
needs exactly three *elemental* skills, and everything else is detail the
agent can figure out once these three are in place:

| Skill | Question it answers | Artifact it maintains |
|---|---|---|
| [`/design-principles`](skills/design-principles/SKILL.md) | How do we decide when tradeoffs conflict? | `PRINCIPLES.md` |
| [`/project-goals`](skills/project-goals/SKILL.md) | How do we know it's working — overall and per subsystem? | `GOALS.md` |
| [`/empirical-research`](skills/empirical-research/SKILL.md) | Should we do this new thing? Prove it, cheaply. | `docs/research/*.md` verdicts |

## The loop

```
        ┌──────────────────┐
        │ design-principles │  durable rules that pick a side
        └────────┬─────────┘
                 │ constrains
        ┌────────▼─────────┐
        │  project-goals    │  metric + baseline + target + guardrail
        └────────┬─────────┘
                 │ judged by
        ┌────────▼──────────┐
        │ empirical-research │  cheapest check that could prove it wrong
        └────────┬──────────┘
                 │ verdict: adopt / adapt / reject / ask
                 └─────► evidence feeds back into principles & goals
```

- **Principles** stop the agent re-asking the same class of question forever.
  Each one is a decision rule ("when X conflicts with Y, choose X, because
  Z"), not a value statement. If it never rules anything out, it's decoration.
- **Goals** make "done" and "better" measurable — by the agent itself, at
  2 a.m., without a human eyeballing it. Every target carries a guardrail so
  the metric can't be gamed.
- **Empirical research** tests every new ask against the first two, starting
  with the cheapest check that could kill it. Every pass ends in a written
  verdict, so rejected ideas don't return next quarter without new evidence.

The human's job shrinks to the part only a human can do: setting and
approving the principles and goals. Everything downstream — proposing,
testing, judging — the agent can run autonomously inside that frame.

## Install

Clone and copy the skills into your agent's skills directory:

```bash
git clone https://github.com/frankchu91/elemental-agent-skills.git
cd elemental-agent-skills

# Claude Code
bash scripts/install.sh claude        # → ~/.claude/skills/

# Codex
bash scripts/install.sh codex         # → ~/.codex/skills/

# Generic agentskills.io layout
bash scripts/install.sh agents        # → ~/.agents/skills/

# Or into a single project
bash scripts/install.sh claude --project /path/to/your/project
```

Or just point your agent at this repo and say:

> Install the three skills from https://github.com/frankchu91/elemental-agent-skills

## Getting started in a project

1. `/design-principles` — the agent reads your project, interviews you on
   tradeoffs (not values), and drafts 5–9 principles for your sign-off →
   `PRINCIPLES.md`.
2. `/project-goals` — define 3–5 project goals with baselines measured, not
   imagined, plus subsystem goals that trace up to them → `GOALS.md`.
3. `/empirical-research` — from now on, every new ask gets checked against
   both files and ends in a written adopt / adapt / reject / ask verdict.

See [`examples/photo-backup-app/`](examples/photo-backup-app/) for a complete
worked example: principles, goals, and a research note that rejects a
plausible-sounding feature on principle grounds *and* shows the measurement
that redirected the work to the real bottleneck.

## Why this isn't just three Markdown files

Advice in prose gets skipped under context pressure. So each skill is built
the way working agent methodology actually gets used:

- **A checklist** the agent copies into its task list, so steps are tracked,
  not remembered.
- **A required output format.** Design-principles tasks must end by naming
  the principle that changed a decision. Project-goals tasks must report
  before/after numbers with the guardrail. Empirical-research must end in
  exactly one verdict — adopt, adapt, reject, or ask — with recorded
  evidence. A summary with no verdict has failed the skill.
- **A hard-check layer.** [`tools/elemental.py`](tools/elemental.py) is one
  standard-library-only Python file that enforces the structural rules
  prose can't:

```bash
python3 tools/elemental.py init ~/my-project        # scaffold PRINCIPLES.md + GOALS.md
python3 tools/elemental.py check ~/my-project       # missing guardrail? placeholder? stale baseline?
python3 tools/elemental.py research new "Add X"     # note prefilled from your principles + goals
python3 tools/elemental.py audit .                  # one-screen loop health
```

`check` exits non-zero on errors, so it drops into CI or a pre-commit hook:
a goal without a guardrail turns the build red. The CLI is optional — the
skills work without it — but rules that *can* be checked by a script should
be.

Keep the template field names in English and start each value on the same
line as its label. The values and research titles can use Unicode. Each note
needs one `**Verdict:**` line with a single choice. Use `check --strict` to
fail on warnings too, including future or stale baselines and notes with
only metadata. Review the evidence separately to confirm that the numbers
actually meet the guardrails.

## Dogfood

This repo runs on its own three skills. [`PRINCIPLES.md`](PRINCIPLES.md) and
[`GOALS.md`](GOALS.md) at the root are ours, and
[`docs/research/`](docs/research/) holds our verdicts — including the one
that decided whether these skills should include code at all. Run
`python3 tools/elemental.py check .` and `python3 scripts/test_elemental.py`
to verify.

## Design choices

- **Plain Markdown, no dependencies.** Skills are `SKILL.md` files with
  frontmatter, compatible with Claude Code, Codex, and other
  [agentskills.io](https://agentskills.io)-style loaders.
- **Artifacts over prompts.** The skills maintain files in *your* repo
  (`PRINCIPLES.md`, `GOALS.md`, research notes). The knowledge survives
  sessions, agents, and model swaps.
- **Autonomy with a hard edge.** Agents may propose principle/goal changes
  with evidence; humans approve them. That one gate is what makes the rest
  safe to automate.

## Inspiration

[@poteto](https://x.com/poteto) described using exactly these three skills
in a new project — durable principles for decisions, goals for measuring
success, empirical research for checking new asks against both — and
predicted that in 2027 these three elemental skills may be all an agent
needs to work autonomously. This repo is an original, open implementation of
that idea: the skills, the templates, and a worked example. The
checklist + required-output + hard-check structure follows the lesson of
her [pstack](https://github.com/cursor/plugins/tree/main/pstack):
methodology works when it produces checkable outputs, not when it is advice
the agent may recall. Not affiliated with poteto.

## License

MIT — see [LICENSE](LICENSE).
