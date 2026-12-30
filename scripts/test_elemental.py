#!/usr/bin/env python3
"""Tests for tools/elemental.py. Zero dependencies; run directly."""
import datetime
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLI = ROOT / "tools" / "elemental.py"
failures = []
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="backslashreplace")


def run(*argv, cwd=None):
    return subprocess.run([sys.executable, "-X", "utf8", str(CLI), *argv],
                          capture_output=True, encoding="utf-8", cwd=cwd)


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        failures.append(name)


def has_diagnostic(result, level, *keywords):
    return any(line.startswith(level) and any(word in line for word in keywords)
               for line in result.stdout.lower().splitlines())


# 1. The example project passes.
# --as-of pins "today" so the example's dated baselines never go stale.
r = run("check", str(ROOT / "examples" / "photo-backup-app"),
        "--strict", "--as-of", "2026-02-01")
expect("example passes check --strict", r.returncode == 0, r.stdout + r.stderr)

# 2. This repo passes its own check (P3: dogfood or delete).
r = run("check", str(ROOT))
expect("repo passes its own check", r.returncode == 0, r.stdout + r.stderr)

with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    # 3. init scaffolds, and check then flags the unfilled placeholders.
    r = run("init", str(tmp))
    expect("init creates files", (tmp / "PRINCIPLES.md").exists()
           and (tmp / "GOALS.md").exists() and (tmp / "docs" / "research").is_dir())
    r = run("init", str(tmp))
    expect("init never overwrites", "already exists" in r.stdout)
    r = run("check", str(tmp))
    expect("check flags TODO scaffold as incomplete or warned",
           r.returncode != 0 or "warning" in r.stdout, r.stdout)

    # 4. Seeded defects are caught: missing guardrail, placeholder, stale baseline.
    (tmp / "PRINCIPLES.md").write_text(
        "# Design Principles\n\n## 1. Never lose data\n\n"
        "**Rule:** When speed conflicts with durability, choose durability.\n"
        "**Because:** trust.\n**Example:** rejected single-copy delete.\n")
    (tmp / "GOALS.md").write_text(
        "# Project Goals\n\n## Project goals\n\n### 1. Fast restore\n\n"
        "- **Metric:** restore seconds\n"
        "- **Baseline:** 8s (measured 2020-01-01)\n"
        "- **Target:** <2s by v1\n"
        "- **Method:** make bench\n")  # no Guardrail on purpose
    r = run("check", str(tmp))
    expect("missing guardrail is an error",
           r.returncode == 1 and "Guardrail" in r.stdout, r.stdout)
    expect("stale baseline is a warning", "days old" in r.stdout, r.stdout)

    # 5. research new prefills principles and goals, refuses duplicates.
    r = run("research", "new", "Add server-side thumbnails", str(tmp))
    notes = list((tmp / "docs" / "research").glob("*.md"))
    expect("research note created", len(notes) == 1, r.stdout + r.stderr)
    if notes:
        text = notes[0].read_text(encoding="utf-8")
        expect("note prefilled with principles and goals",
               "Never lose data" in text and "Fast restore" in text, text)
    r = run("research", "new", "Add server-side thumbnails", str(tmp))
    expect("duplicate note refused", r.returncode == 1)

    # 6. Undecided verdict template is an error, not silently OK.
    r = run("check", str(tmp))
    expect("undecided verdict flagged", "verdict" in r.stdout.lower(), r.stdout)

    # 7. Citing a principle/goal ID that doesn't exist is an error
    #    (the mickyarun test: invented after the fact doesn't pass).
    if notes:
        text = notes[0].read_text(encoding="utf-8").replace(
            "**Verdict:** adopt | adapt | reject | ask",
            "**Verdict:** reject\n- Cited: P7")
        notes[0].write_text(text)
        r = run("check", str(tmp))
        expect("unknown citation ID is an error",
               r.returncode == 1 and "P7" in r.stdout, r.stdout)



def project(tmp, principles=None, goals=None, notes=()):
    """Write a small valid project, with overrides, and return its path."""
    tmp = pathlib.Path(tmp)
    (tmp / "PRINCIPLES.md").write_text(principles or (
        "# Design Principles\n\n## P1 — Never lose data\n\n"
        "**Rule:** When speed conflicts with durability, choose durability.\n"
        "**Because:** trust.\n**Example:** rejected single-copy delete.\n"),
        encoding="utf-8")
    (tmp / "GOALS.md").write_text(goals or GOALS_OK, encoding="utf-8")
    (tmp / "docs" / "research").mkdir(parents=True, exist_ok=True)
    for i, body in enumerate(notes):
        (tmp / "docs" / "research" / f"2026-12-0{i + 1}-n.md").write_text(
            body, encoding="utf-8")
    return tmp


def goal(**over):
    f = {"Metric": "restore seconds", "Baseline": "8s (measured 2026-12-01)",
         "Target": "2s by v1", "Guardrail": "success rate stays at 99%",
         "Method": "`make bench`"}
    f.update(over)
    return ("# Project Goals\n\n## Project goals\n\n### G1 — Fast restore\n\n"
            + "".join(f"- **{k}:** {v}\n" for k, v in f.items()))


GOALS_OK = goal()
ASOF = ("--as-of", "2026-12-15")
NOTE = "# Research: x\n\n- **Verdict:** {v}\n\n{body}\n"

# 8. Regressions found by running the skills with a real agent (2026-12-29).
with tempfile.TemporaryDirectory() as tmp:
    # Prose an agent actually wrote must not be read as an unfilled template.
    tmp = project(tmp, principles=(
        "# Design Principles\n\n## How to read this file\n\nOrder is priority.\n\n"
        "## P1 — Output is for pipes\n\n"
        "**Rule:** When pretty output conflicts with plain text, keep plain text. "
        "Each line is `<status> <url>`; see <https://example.com/spec>.\n"
        "**Because:** reports get grepped.\n"
        "**Example:** we return List<String>, not a table.\n\n"
        "```\n## not a heading\n```\n\n"
        "## Open questions for sign-off\n\n1. Should it crawl?\n"))
    r = run("check", str(tmp), *ASOF)
    expect("code spans, links and generics are not placeholders",
           "placeholder" not in r.stdout, r.stdout)
    expect("non-principle headings are not principles",
           "Open questions" not in r.stdout and "How to read" not in r.stdout
           and "not a heading" not in r.stdout, r.stdout)

with tempfile.TemporaryDirectory() as tmp:
    tmp = project(tmp, principles=(
        "# Design Principles\n\n## P1 — <Principle name>\n\n"
        "**Rule:** When <X> conflicts with <Y>, we choose <X>.\n"
        "**Because:** ...\n**Example:** fine.\n"))
    r = run("check", str(tmp), *ASOF)
    expect("real template placeholders are still errors",
           r.returncode == 1 and "unfilled placeholder" in r.stdout, r.stdout)
    expect("'...' is not a filled-in field", "**Because:** is empty" in r.stdout, r.stdout)

for value in ("none", "N/A", "...", "TBD.", "无"):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = project(tmp, goals=goal(Guardrail=value))
        r = run("check", str(tmp), *ASOF)
        expect(f"guardrail '{value}' is an error",
               r.returncode == 1 and "**Guardrail:** is empty" in r.stdout, r.stdout)

with tempfile.TemporaryDirectory() as tmp:
    tmp = project(tmp, goals=goal(Baseline="$3 (measured 2026-13-45)"))
    r = run("check", str(tmp), *ASOF)
    expect("impossible baseline date is an error, not a crash",
           r.returncode == 1 and "invalid baseline date" in r.stdout
           and "Traceback" not in r.stderr, r.stdout + r.stderr)

with tempfile.TemporaryDirectory() as tmp:
    tmp = project(tmp, goals=goal(Baseline="8s (measured 2027-06-01)"))
    r = run("check", str(tmp), *ASOF)
    expect("future baseline date is warned", "in the future" in r.stdout, r.stdout)

with tempfile.TemporaryDirectory() as tmp:
    tmp = project(tmp, notes=[
        NOTE.format(v="reject", body="P1 decides it. P95 went 210ms to 160ms for G1."),
        NOTE.format(v="adopt", body="Principle 1 allows it and goal #1 improves."),
    ])
    r = run("check", str(tmp), *ASOF)
    expect("percentiles are not citations; long-form IDs parse",
           r.returncode == 0 and "unknown" not in r.stdout
           and "cites no" not in r.stdout and "adopt: 1, reject: 1" in r.stdout,
           r.stdout)

with tempfile.TemporaryDirectory() as tmp:
    tmp = project(tmp, notes=[
        NOTE.format(v="reject (adapt the ask to on-device)", body="P1."),
        NOTE.format(v="adopt", body="Principle 4 demands it."),
    ])
    r = run("check", str(tmp), *ASOF)
    expect("two verdicts on the verdict line is an error",
           "pick exactly one" in r.stdout, r.stdout)
    expect("long-form citation of a missing principle is an error",
           "unknown ID(s) P4" in r.stdout, r.stdout)

with tempfile.TemporaryDirectory() as tmp:
    tmp = project(tmp, principles=(
        "# 设计原则\n\n## P1 — 本地优先\n\n"
        "**Rule:** 当云端便利与本地可用冲突时，选本地可用。\n"
        "**Because:** 用户经常离线。\n**Example:** 搜索索引放在设备上。\n"))
    r = run("check", str(tmp), *ASOF)
    expect("Chinese tradeoff rule is not warned as having no 'when'",
           "no 'when'" not in r.stdout, r.stdout)
    run("research", "new", "加一个中文标题", str(tmp))
    r = run("research", "new", "另一个中文标题", str(tmp))
    names = sorted(n.name for n in (tmp / "docs" / "research").glob("*.md"))
    expect("Chinese titles get distinct filenames",
           r.returncode == 0 and len(names) == 2, f"{names} {r.stdout}")

with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    r = run("research", "new", ".", "Title here", cwd=tmp)
    expect("swapped research-new arguments are refused, nothing created",
           r.returncode == 1 and not (tmp / "Title here").exists()
           and not (tmp / "docs").exists(), r.stdout)
    (tmp / "research").mkdir()
    (tmp / "AGENTS.md").write_text(
        "# Agents\n\n## Principles\n\n### P1 — Never lose data\n\n"
        "**Rule:** When speed conflicts with durability, choose durability.\n"
        "**Because:** trust.\n**Example:** rejected single-copy delete.\n\n"
        "## Workflow\n\nRun the tests.\n", encoding="utf-8")
    (tmp / "GOALS.md").write_text(GOALS_OK, encoding="utf-8")
    r = run("research", "new", "Add X", str(tmp))
    expect("research new uses the project's existing research/ directory",
           len(list((tmp / "research").glob("*.md"))) == 1
           and not (tmp / "docs").exists(), r.stdout)
    r = run("check", str(tmp), *ASOF)
    expect("principles in an AGENTS.md section are found",
           "1 principles" in r.stdout and "not found" not in r.stdout, r.stdout)
    expect("errors name the note's real path", "research/20" in r.stdout
           and "docs/research" not in r.stdout, r.stdout)

# 8b. Rules that used to live only in prose.
SUB = ("\n## Subsystem goals\n\n### Sync engine{serves}\n\n- **Metric:** photos per hour\n"
       "- **Baseline:** 38 (measured 2026-12-01)\n- **Target:** 60\n"
       "- **Guardrail:** zero silent failures\n- **Method:** `make bench-sync`\n")
for serves, want, name in ((" → serves G1", None, "a subsystem goal that serves a real goal passes"),
                           (" → serves G9", "serves unknown goal G9", "serving a goal that doesn't exist is an error"),
                           ("", "does not say which project goal", "a subsystem goal that serves nothing is warned")):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = project(tmp, goals=GOALS_OK + SUB.format(serves=serves))
        r = run("check", str(tmp), *ASOF)
        ok = (want in r.stdout) if want else ("serves" not in r.stdout and r.returncode == 0)
        expect(name, ok, r.stdout)

OLD = "# Research: x\n\n- **Date:** 2026-10-01\n- **Verdict:** {v}\n{outcome}\nP1 decides it.\n"
for v, outcome, warned, name in (
        ("adopt", "", True, "an old adopt with no outcome is warned"),
        ("adapt", "- **Outcome:** pending\n", True, "'pending' is not an outcome"),
        ("adopt", "- **Outcome:** restore p95 8.1s to 3.4s\n", False, "a recorded outcome clears the warning"),
        ("reject", "", False, "a reject needs no outcome")):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = project(tmp, notes=[OLD.format(v=v, outcome=outcome)])
        r = run("check", str(tmp), *ASOF)
        expect(name, ("no **Outcome:**" in r.stdout) == warned, r.stdout)

# 8c. One copy of each template: what init and research new write is the
#     skill's own template file.
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    run("init", str(tmp))
    src = (ROOT / "skills/design-principles/templates/PRINCIPLES.md").read_text(encoding="utf-8")
    expect("init writes the skill's template, dated today",
           (tmp / "PRINCIPLES.md").read_text(encoding="utf-8")
           == src.replace("YYYY-MM-DD", __import__("datetime").date.today().isoformat()))
    r = run("research", "new", "Add X", str(tmp))
    note = next((tmp / "docs" / "research").glob("*.md")).read_text(encoding="utf-8")
    expect("research new fills the skill's template",
           "# Research: Add X" in note and "**Outcome:** pending" in note
           and "- [ ] P1" in note and "- [ ] G1" in note and "YYYY-MM-DD" not in note, note)

# 8d. From a plugin install or a checkout, each skill's scripts/elemental.py
#     runs the one real checker.
for skill in ("design-principles", "project-goals", "empirical-research"):
    shim = ROOT / "skills" / skill / "scripts" / "elemental.py"
    r = subprocess.run([sys.executable, str(shim), "check",
                        str(ROOT / "examples" / "photo-backup-app"), "--strict",
                        "--as-of", "2026-02-01"], capture_output=True, text=True)
    expect(f"{skill}: the bundled scripts/elemental.py runs the checker",
           r.returncode == 0 and "5 principles, 4 goals" in r.stdout, r.stdout + r.stderr)
for name in ("plugin.json", "marketplace.json"):
    manifest = __import__("json").loads((ROOT / ".claude-plugin" / name).read_text())
    expect(f"{name} parses and names the plugin",
           "elemental" in __import__("json").dumps(manifest))

# 9. install.sh ships the checker with each skill and refuses bad arguments.
INSTALL = ROOT / "scripts" / "install.sh"
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    r = subprocess.run(["bash", str(INSTALL), "claude", "--project", str(tmp)],
                       capture_output=True, text=True)
    copies = sorted(tmp.glob(".claude/skills/*/scripts/elemental.py"))
    proj = tmp / "newproject"
    proj.mkdir()
    installed = tmp / ".claude/skills/empirical-research/scripts/elemental.py"
    r1 = subprocess.run([sys.executable, str(installed), "init", str(proj)],
                        capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, str(installed), "research", "new", "Add X", str(proj)],
                        capture_output=True, text=True)
    expect("an installed checker finds the templates of all three skills",
           r1.returncode == 0 and r2.returncode == 0 and (proj / "GOALS.md").is_file()
           and (proj / "PRINCIPLES.md").is_file()
           and len(list((proj / "docs/research").glob("*.md"))) == 1,
           r1.stdout + r1.stderr + r2.stdout + r2.stderr)
    expect("install copies elemental.py into every skill",
           r.returncode == 0 and len(copies) == 3
           and all(c.read_bytes() == CLI.read_bytes() for c in copies),
           r.stdout + r.stderr)
    home = tmp / "home"
    home.mkdir()
    env = {"HOME": str(home), "PATH": "/usr/bin:/bin"}
    for bad in (["claude", "--projekt", str(tmp)], ["--project", str(tmp), "claude"],
                ["claude", "--project", str(tmp / "missing")], ["claude", "--project"],
                ["claude", "extra"]):
        r = subprocess.run(["bash", str(INSTALL), *bad],
                           capture_output=True, text=True, env=env)
        expect(f"install refuses {bad[:2]}",
               r.returncode != 0 and not any(home.iterdir())
               and not (tmp / "missing").exists(), r.stdout + r.stderr)

with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    docs = tmp / "docs"
    research = docs / "research"
    research.mkdir(parents=True)
    principles = docs / "PRINCIPLES.md"
    goals = docs / "GOALS.md"
    note = research / "restore.md"
    today = datetime.date.today()
    rules = "# Design Principles\n" + "".join(
        f"\n## P{i} — Protect {quality}\n\n"
        f"**Rule:** When speed conflicts with {quality}, choose {quality}.\n"
        f"**Because:** Restores depend on {quality}.\n"
        f"**Example:** Test {quality} before release.\n"
        for i, quality in enumerate(("accuracy", "privacy", "safety", "access", "integrity"), 1))
    goal = (
        "# Project Goals\n\n## Project goals\n\n### G1 — Fast restore\n\n"
        "- **Metric:** restore seconds\n"
        f"- **Baseline:** 8s (measured {today})\n"
        "- **Target:** 2s by v1\n"
        "- **Guardrail:** zero lost files\n"
        "- **Method:** make bench\n")
    verdict = "- **Verdict:** adopt\n"
    body = "\nParallel reads cut restore time from 8s to 2s without losing any files (G1).\n"
    principles.write_text(rules, encoding="utf-8")
    goals.write_text(goal, encoding="utf-8")
    note.write_text(verdict + body, encoding="utf-8")

    # 7. Start with a warning-free project and a short, decided note.
    r = run("check", str(tmp), "--strict")
    expect("one verdict and a paragraph pass strict check",
           r.returncode == 0, r.stdout + r.stderr)
    goals.write_text(goal.replace("- **", "+ **"), encoding="utf-8")
    note.write_text("1. **Verdict:** adopt\n" + body, encoding="utf-8")
    r = run("check", str(tmp), "--strict")
    expect("plus and numbered Markdown lists keep their fields",
           r.returncode == 0, r.stdout + r.stderr)
    note.write_text(verdict + body, encoding="utf-8")

    # 8. An empty field must not consume the next line.
    goals.write_text(goal.replace(" zero lost files", ""), encoding="utf-8")
    r = run("check", str(tmp))
    expect("empty Guardrail before Method is an error",
           r.returncode == 1 and has_diagnostic(r, "error", "guardrail"), r.stdout + r.stderr)

    # 9. Even a bad calendar date must allow research checks to finish.
    goals.write_text(goal.replace(str(today), "2026-02-30"), encoding="utf-8")
    r = run("check", str(tmp))
    expect("invalid baseline date is reported and research is still checked",
           r.returncode == 1 and "Traceback" not in r.stdout + r.stderr
           and has_diagnostic(r, "error", "date", "2026-02-30")
           and "adopt" in r.stdout, r.stdout + r.stderr)
    future = today + datetime.timedelta(days=365)
    goals.write_text(goal.replace(str(today), str(future)), encoding="utf-8")
    r = run("check", str(tmp))
    expect("future baseline warns by default",
           r.returncode == 0 and has_diagnostic(r, "warning", "future"), r.stdout + r.stderr)
    r = run("check", str(tmp), "--strict")
    expect("future baseline fails strict check",
           r.returncode == 1 and has_diagnostic(r, "warning", "future"), r.stdout + r.stderr)
    goals.write_text(goal, encoding="utf-8")

    # 10. Vary only the verdict lines, keeping the evidence intact.
    for case, lines in (
        ("repeated", verdict * 2),
        ("conflicting", verdict + "- **Verdict:** reject\n"),
        ("mixed list markers", verdict + "+ **Verdict:** reject\n"),
        ("empty", "- **Verdict:**\n"),
        ("undecided", "- **Verdict:** TODO adopt | adapt | reject | ask\n"),
        ("slash-separated", "- **Verdict:** adopt/reject\n"),
    ):
        note.write_text(lines + body, encoding="utf-8")
        r = run("check", str(tmp))
        expect(f"{case} verdict rejected",
               r.returncode == 1 and has_diagnostic(r, "error", "verdict"), r.stdout + r.stderr)
    note.write_text(f"# Restore\n- **Date:** {today}\n" + verdict + "- **Ask from:** Team\n",
                    encoding="utf-8")
    r = run("check", str(tmp), "--strict")
    expect("metadata without a rationale fails strict check",
           r.returncode == 1 and has_diagnostic(r, "warning", note.name), r.stdout + r.stderr)
    note.write_text(verdict + body, encoding="utf-8")

    # 11. English field labels can introduce a Chinese conditional rule.
    principles.write_text(rules.replace("When speed conflicts with accuracy, choose accuracy.",
                                        "Prefer café availability — always."), encoding="utf-8")
    r = run("check", str(tmp), "--strict")
    expect("English rule missing a tradeoff still warns",
           r.returncode == 1 and has_diagnostic(r, "warning", "when"), r.stdout + r.stderr)
    principles.write_text(rules.replace("When speed conflicts with accuracy, choose accuracy.",
                                        "当速度与准确冲突时，保证准确。"), encoding="utf-8")
    r = run("check", str(tmp), "--strict")
    expect("Chinese conditional passes without a missing when warning",
           r.returncode == 0 and "when" not in r.stdout.lower(), r.stdout + r.stderr)

    # 12. Existing docs must remain visible after init.
    before = [p.read_bytes() for p in (principles, goals)]
    r = run("init", str(tmp))
    expect("init does not shadow existing docs",
           r.returncode == 0 and not (tmp / principles.name).exists()
           and not (tmp / goals.name).exists()
           and before == [p.read_bytes() for p in (principles, goals)], r.stdout + r.stderr)

    # 13. Distinct Chinese titles must survive as separate notes.
    titles = ("并行读取", "增量备份")
    for i, title in enumerate(titles, 1):
        r = run("research", "new", title, str(tmp))
        expect(f"Chinese research title {i} accepted", r.returncode == 0, r.stdout + r.stderr)
    headings = [p.read_text(encoding="utf-8").partition("\n")[0]
                for p in research.glob("*.md") if p != note]
    expect("both Chinese titles retained in distinct notes",
           sorted(headings) == sorted(f"# Research: {title}" for title in titles), headings)

print()
if failures:
    print(f"{len(failures)} failure(s): {failures}")
    sys.exit(1)
print("All tests passed.")
