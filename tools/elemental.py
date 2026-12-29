#!/usr/bin/env python3
"""elemental.py — the hard-check layer for the three elemental skills.

The skills are Markdown methodology. This single-file, standard-library-only
CLI enforces the parts an agent should not be trusted to remember:

  init [dir]              scaffold PRINCIPLES.md + GOALS.md + docs/research/
  check [dir] [--strict]  structural checks; exit 1 on errors
  research new "title"    create a research note prefilled from your files
  audit [dir]             one-screen summary of the loop's health

No network. `check` and `audit` are read-only. `init` and `research new`
only create new files and never overwrite.
"""
import argparse
import datetime
import pathlib
import re
import sys
import unicodedata

VERDICTS = {"adopt", "adapt", "reject", "ask"}
GOAL_FIELDS = ["Metric", "Baseline", "Target", "Guardrail", "Method"]
PRINCIPLE_FIELDS = ["Rule", "Because", "Example"]
VAGUE = ["delightful", "world-class", "best-in-class", "high quality",
         "user-friendly", "robust and scalable", "seamless"]
PLACEHOLDER = re.compile(r"<[A-Za-z][^>\n]{2,}>")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
FIELD = re.compile(
    r"^[ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+)?\*\*([^*:\n]+):\*\*(.*)$", re.MULTILINE
)


def find_file(root, name):
    for cand in (root / name, root / "docs" / name):
        if cand.is_file():
            return cand
    return None


def sections(text, level):
    """Split markdown into (heading, body) at the given heading level."""
    pat = re.compile(rf"^{'#' * level} +(.*)$", re.MULTILINE)
    parts = pat.split(text)
    out = []
    for i in range(1, len(parts), 2):
        out.append((parts[i].strip(), parts[i + 1] if i + 1 < len(parts) else ""))
    return out


def field_value(body, field):
    # A blank value must not borrow the next line's field.
    return next((value.strip() for key, value in FIELD.findall(body) if key == field), None)


def check_principles(path, errors, warnings):
    text = path.read_text(encoding="utf-8")
    secs = [(h, b) for h, b in sections(text, 2)
            if h.lower() not in ("changelog",)]
    if not secs:
        errors.append(f"{path.name}: no principles found (expected '## N. Name' sections)")
        return 0
    if not 5 <= len(secs) <= 9:
        warnings.append(f"{path.name}: {len(secs)} principles; 5-9 is the usable range")
    for head, body in secs:
        for f in PRINCIPLE_FIELDS:
            if not field_value(body, f):
                errors.append(f"{path.name} [{head}]: missing **{f}:**")
        rule = field_value(body, "Rule") or ""
        # Limit the English wording hint to Latin script, including accented letters.
        latin = all("LATIN" in unicodedata.name(c, "") for c in rule if c.isalpha())
        if rule and latin and "when" not in rule.lower():
            warnings.append(f"{path.name} [{head}]: rule has no 'when' — "
                            "a principle should name the tradeoff it resolves")
        for word in VAGUE:
            if word in body.lower():
                warnings.append(f"{path.name} [{head}]: vague phrase '{word}' — "
                                "does this rule anything out?")
    if PLACEHOLDER.search(text) or "TODO" in text:
        errors.append(f"{path.name}: contains placeholder/TODO text — not filled in yet")
    return len(secs)


def check_goals(path, errors, warnings, today):
    text = path.read_text(encoding="utf-8")
    goals = []
    for head, body in sections(text, 2):
        if head.lower().startswith("met goals"):
            continue
        for ghead, gbody in sections(body, 3):
            goals.append((ghead, gbody))
    if not goals:
        errors.append(f"{path.name}: no goals found (expected '### N. Name' under a goals heading)")
        return 0
    for head, body in goals:
        for f in GOAL_FIELDS:
            if not field_value(body, f):
                errors.append(f"{path.name} [{head}]: missing **{f}:**")
        baseline = field_value(body, "Baseline") or ""
        m = DATE.search(baseline)
        if baseline and not m:
            warnings.append(f"{path.name} [{head}]: baseline has no measurement date")
        elif m:
            try:
                measured = datetime.date.fromisoformat(m.group())
            except ValueError:
                errors.append(f"{path.name} [{head}]: invalid baseline date {m.group()}")
                continue
            age = (today - measured).days
            if age < 0:
                warnings.append(f"{path.name} [{head}]: baseline date {measured} is in the future")
            elif age > 90:
                warnings.append(f"{path.name} [{head}]: baseline is {age} days old — re-measure")
    if PLACEHOLDER.search(text) or "TODO" in text:
        errors.append(f"{path.name}: contains placeholder/TODO text — not filled in yet")
    return len(goals)


def research_notes(root):
    d = root / "docs" / "research"
    return sorted(d.glob("*.md")) if d.is_dir() else []


def check_research(root, errors, warnings):
    notes = research_notes(root)
    verdicts = {}
    for note in notes:
        text = note.read_text(encoding="utf-8")
        path = f"docs/research/{note.name}"
        values = [v.strip().lower() for key, v in FIELD.findall(text) if key == "Verdict"]
        if len(values) != 1:
            errors.append(f"{path}: expected exactly one **Verdict:** line, found {len(values)}")
            continue
        v = values[0]
        if v not in VERDICTS:
            errors.append(f"{path}: verdict '{v}' not one of "
                          f"{sorted(VERDICTS)} (undecided template?)")
            continue
        verdicts[v] = verdicts.get(v, 0) + 1
        # A short rationale is fine. A title and metadata alone aren't one.
        for line in text.splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            field = FIELD.match(line)
            if not field or field.group(1) not in ("Date", "Verdict", "Ask from"):
                break
        else:
            warnings.append(f"{path}: no supporting text for the verdict")
    return notes, verdicts


def cmd_check(args):
    root = pathlib.Path(args.dir).resolve()
    errors, warnings = [], []
    today = datetime.date.today()

    p = find_file(root, "PRINCIPLES.md")
    if p is None:
        errors.append("PRINCIPLES.md not found (root or docs/) — run the design-principles skill")
        n_principles = 0
    else:
        n_principles = check_principles(p, errors, warnings)

    g = find_file(root, "GOALS.md")
    if g is None:
        errors.append("GOALS.md not found (root or docs/) — run the project-goals skill")
        n_goals = 0
    else:
        n_goals = check_goals(g, errors, warnings, today)

    notes, verdicts = check_research(root, errors, warnings)
    if not notes:
        warnings.append("docs/research/ has no notes — empirical-research verdicts "
                        "should be written down, not left in chat")

    for e in errors:
        print(f"ERROR   {e}")
    for w in warnings:
        print(f"warning {w}")
    print(f"\n{n_principles} principles, {n_goals} goals, {len(notes)} research notes"
          + (f" ({', '.join(f'{k}: {v}' for k, v in sorted(verdicts.items()))})" if verdicts else ""))
    if errors or (args.strict and warnings):
        print("FAIL")
        return 1
    print("OK" + (" (with warnings)" if warnings else ""))
    return 0


PRINCIPLES_TEMPLATE = """# Design Principles

The durable decision rules for this project, in priority order. When two
principles conflict, the earlier one wins. Agents: load this file before
proposing options on any tradeoff. Humans approve changes to this file.

## 1. TODO name the first principle

**Rule:** When TODO conflicts with TODO, we choose TODO.
**Because:** TODO the reason this tradeoff resolves this way.
**Example:** TODO a concrete decision this principle decided, or would decide.

## Changelog

- {today} — Initial scaffold from elemental-agent-skills.
"""

GOALS_TEMPLATE = """# Project Goals

How success is measured, overall and per subsystem. Every goal has a metric,
a baseline, a target, and a guardrail. Ordering = priority when goals conflict.

## Project goals

### 1. TODO the outcome this project exists for

- **Metric:** TODO what is measured, in what unit
- **Baseline:** TODO current value (measured {today})
- **Target:** TODO value by TODO date or milestone
- **Guardrail:** TODO metric that must not get worse, and its limit
- **Method:** TODO exact command / query / dashboard

## Subsystem goals

## Met goals

- (none yet)
"""


def cmd_init(args):
    root = pathlib.Path(args.dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat()
    created = []
    for name, tpl in (("PRINCIPLES.md", PRINCIPLES_TEMPLATE),
                      ("GOALS.md", GOALS_TEMPLATE)):
        dest = find_file(root, name) or root / name
        if dest.exists():
            print(f"skip    {name} (already exists, not overwriting)")
        else:
            dest.write_text(tpl.format(today=today), encoding="utf-8")
            created.append(name)
            print(f"created {name}")
    research = root / "docs" / "research"
    research.mkdir(parents=True, exist_ok=True)
    keep = research / ".gitkeep"
    if not keep.exists():
        keep.write_text("", encoding="utf-8")
        print("created docs/research/")
    print("\nNext: run /design-principles and /project-goals with your agent to "
          "fill these in, then `elemental.py check` to verify the structure.")
    return 0


def slugify(title):
    slug = re.sub(r"[\W_]+", "-", title.lower()).strip("-")
    return slug[:60] or "research"


def headings_of(path, level):
    if path is None:
        return []
    text = path.read_text(encoding="utf-8")
    return [h for h, _ in sections(text, level)
            if h.lower() not in ("changelog", "met goals")]


def cmd_research(args):
    root = pathlib.Path(args.dir).resolve()
    today = datetime.date.today().isoformat()
    dest_dir = root / "docs" / "research"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{today}-{slugify(args.title)}.md"
    if dest.exists():
        print(f"already exists: {dest}")
        return 1
    principles = headings_of(find_file(root, "PRINCIPLES.md"), 2)
    goals = []
    g = find_file(root, "GOALS.md")
    if g:
        for head, body in sections(g.read_text(encoding="utf-8"), 2):
            if head.lower().startswith("met goals"):
                continue
            goals += [h for h, _ in sections(body, 3)]
    p_list = "\n".join(f"- [ ] {p}" for p in principles) or "- (no PRINCIPLES.md found)"
    g_list = "\n".join(f"- [ ] {x}" for x in goals) or "- (no GOALS.md found)"
    dest.write_text(f"""# Research: {args.title}

- **Date:** {today}
- **Verdict:** TODO adopt | adapt | reject | ask
- **Ask from:** TODO

## Claim

TODO the falsifiable version: doing X will improve TODO metric by TODO
without breaking TODO guardrail, consistent with TODO principles.

## Principles check

Which principles does this touch? Check the ones that bear on it:

{p_list}

## Goals check

Which goal metric should move, and which guardrails are at risk?

{g_list}

- Target metric + baseline: TODO
- Guardrails at risk: TODO

## Cheapest falsifying check

TODO what will be run, exactly. Thresholds decided in advance:
adopt if TODO, reject if TODO.

## Evidence

TODO observed numbers, target metric and guardrails, reproducible method.

## Verdict and next step

TODO the verdict and what happens next.
""", encoding="utf-8")
    print(f"created {dest.relative_to(root)}")
    return 0


def cmd_audit(args):
    root = pathlib.Path(args.dir).resolve()
    skills = sorted((root / "skills").glob("*/SKILL.md")) if (root / "skills").is_dir() else []
    if skills:
        total = sum(len(s.read_text(encoding="utf-8").splitlines()) for s in skills)
        print(f"skills: {len(skills)} ({', '.join(s.parent.name for s in skills)}), "
              f"{total} SKILL.md lines total")
    return cmd_check(args)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init", help="scaffold PRINCIPLES.md + GOALS.md + docs/research/")
    p.add_argument("dir", nargs="?", default=".")
    p.set_defaults(fn=cmd_init)

    p = sub.add_parser("check", help="structural checks (read-only)")
    p.add_argument("dir", nargs="?", default=".")
    p.add_argument("--strict", action="store_true", help="warnings also fail")
    p.set_defaults(fn=cmd_check)

    p = sub.add_parser("research", help="research note helpers")
    rsub = p.add_subparsers(dest="rcmd", required=True)
    rp = rsub.add_parser("new", help="create a prefilled research note")
    rp.add_argument("title")
    rp.add_argument("dir", nargs="?", default=".")
    rp.set_defaults(fn=cmd_research)

    p = sub.add_parser("audit", help="one-screen loop health summary (read-only)")
    p.add_argument("dir", nargs="?", default=".")
    p.add_argument("--strict", action="store_true")
    p.set_defaults(fn=cmd_audit)

    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
