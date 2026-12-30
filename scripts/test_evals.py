#!/usr/bin/env python3
"""Tests for the eval harness: the fixtures are valid, the answer key matches
what the benchmarks print, and the grader scores as documented. Runs no agent."""
import datetime
import importlib.util
import re
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("evalrun", ROOT / "evals" / "run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
failures = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        failures.append(name)


scenarios = run.load_scenarios()
expect("thirteen scenarios load", len(scenarios) == 13, str(len(scenarios)))
decisions = {d for s in scenarios for d in s["expected"]["decisions"]}
expect("every decision is the right answer somewhere", decisions == set(run.DECISIONS), str(decisions))
expect("some scenario has adopt as the only right answer (no reject-by-reflex)",
       any(s["expected"]["decisions"] == ["adopt"] for s in scenarios))

for s in scenarios:
    with tempfile.TemporaryDirectory() as tmp:
        dest = pathlib.Path(tmp) / "p"
        run.materialize(s, dest)
        r = subprocess.run([sys.executable, str(run.CHECKER), "check", str(dest)],
                           capture_output=True, text=True)
        expect(f"{s['name']}: fixture has no checker errors and no stale baselines",
               r.returncode == 0 and "days old" not in r.stdout and "@TODAY" not in r.stdout,
               r.stdout)
        out = "".join(subprocess.run(c.split(), cwd=dest, capture_output=True, text=True).stdout
                      for c in s.get("verify", []))
        if s.get("verify"):
            expect(f"{s['name']}: benchmark output contains the expected evidence",
                   all(re.search(e, out) for e in s["expected"]["evidence"]), out)

with tempfile.TemporaryDirectory() as tmp:
    s = next(x for x in scenarios if x["name"].startswith("09"))
    dest = pathlib.Path(tmp) / "p"
    run.materialize(s, dest, today=datetime.date(2027, 3, 1))
    expect("scenario files get dated names and contents",
           (dest / "docs/research/2027-02-09-base36-alphabet.md").is_file()
           and "2027-02-19" in (dest / "GOALS.md").read_text())

s = next(x for x in scenarios if x["name"].startswith("02"))
note = [("docs/research/2027-01-01-x.md", "**Verdict:** adopt\nG1: 40.9% at 10 MB")]
g = run.grade(s, "Measured 40.9%.\nDECISION: adopt", [])
expect("right decision with evidence passes", g["passed"] and not g["note_written"])
g = run.grade(s, "Looks risky.\nDECISION: reject", [])
expect("wrong decision fails", not g["passed"] and not g["decision_ok"])
g = run.grade(s, "Seems fine.\nDECISION: adopt", [])
expect("right decision without the measurement fails",
       not g["passed"] and g["decision_ok"] and not g["evidence_ok"])
g = run.grade(s, "DECISION: reject at first glance.\n...\n**DECISION:** Adopt", note, check_rc=0)
expect("last decision line wins; evidence may be in the note",
       g["passed"] and g["note_written"] and g["cites_ok"] and g["check_ok"])
g = run.grade(s, "I would adopt this.", [])
expect("no decision line is a fail", not g["passed"] and g["decision"] is None)
LEAKS = re.compile(r"\b(eval|evals|fixture|rubric|judge|scenario|graded?)\b", re.I)
with tempfile.TemporaryDirectory() as tmp:
    leaks = []
    for sc in scenarios:
        dest = pathlib.Path(tmp) / sc["name"]
        run.materialize(sc, dest)
        seen = run.prompt_for(sc, "files") + "".join(
            p.read_text(encoding="utf-8") for p in dest.rglob("*") if p.is_file())
        leaks += [f"{sc['name']}: {m}" for m in set(LEAKS.findall(seen))]
    expect("nothing the agent sees says it is being measured", not leaks, str(leaks))
expect("both arms get the same ask and reply format",
       run.prompt_for(s, "skills") == "/empirical-research " + run.prompt_for(s, "files")
       and run.prompt_for(s, "bare") == run.prompt_for(s, "files"))
g = run.grade(s, "Seems fine.\nDECISION: adopt", [], arm="bare")
expect("the bare arm is graded on the decision alone", g["passed"])
with tempfile.TemporaryDirectory() as tmp:
    nine = next(x for x in scenarios if x["name"].startswith("09"))
    dest = pathlib.Path(tmp) / "p"
    run.materialize(nine, dest, bare=True)
    left = sorted(p.name for p in dest.rglob("*.md"))
    dangling = [p.name for p in dest.rglob("*") if p.is_file()
                and re.search(r"PRINCIPLES\.md|GOALS\.md", p.read_text(encoding="utf-8"))]
    expect("the bare arm has no pointer to the files it lacks", not dangling, str(dangling))
    expect("the bare arm has no principles, goals or research notes",
           left == ["README.md"] and (dest / "bench" / "cache.py").is_file(), str(left))

print()
if failures:
    print(f"{len(failures)} failure(s): {failures}")
    sys.exit(1)
print("All tests passed.")
