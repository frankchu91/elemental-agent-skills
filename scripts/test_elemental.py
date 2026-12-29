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


# 1. This repo passes its own check (dogfood).
r = run("check", str(ROOT))
expect("repo passes check", r.returncode == 0, r.stdout + r.stderr)

# 2. The example project passes.
r = run("check", str(ROOT / "examples" / "photo-backup-app"))
expect("example passes check", r.returncode == 0, r.stdout + r.stderr)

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
        f"\n## {i}. Protect {quality}\n\n"
        f"**Rule:** When speed conflicts with {quality}, choose {quality}.\n"
        f"**Because:** Restores depend on {quality}.\n"
        f"**Example:** Test {quality} before release.\n"
        for i, quality in enumerate(("accuracy", "privacy", "safety", "access", "integrity"), 1))
    goal = (
        "# Project Goals\n\n## Project goals\n\n### 1. Fast restore\n\n"
        "- **Metric:** restore seconds\n"
        f"- **Baseline:** 8s (measured {today})\n"
        "- **Target:** 2s by v1\n"
        "- **Guardrail:** zero lost files\n"
        "- **Method:** make bench\n")
    verdict = "- **Verdict:** adopt\n"
    body = "\nParallel reads cut restore time from 8s to 2s without losing any files.\n"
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
