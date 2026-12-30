#!/usr/bin/env python3
"""Run the eval scenarios with and without the skills, and grade the results.

  python3 evals/run.py                         # every scenario, both arms, 3 trials
  python3 evals/run.py --scenarios 02,05 --trials 1
  python3 evals/run.py --dry-run               # show the prompts, run nothing

Each run copies a scenario's fixture project to a fresh temporary directory,
starts a headless agent there, and grades its reply. Every arm gets the same
ask and the same reply format. The arms differ in what the project holds:

  skills  PRINCIPLES.md, GOALS.md and past research notes, with the three
          skills installed and /empirical-research invoked
  files   the same files, no skills
  bare    the code and README only: no principles, goals or research notes

Standard library only. The agent command is Claude Code's `claude -p`; to
evaluate another agent, change agent_command() and parse_agent_output().
"""
import argparse
import concurrent.futures
import datetime
import json
import pathlib
import re
import shutil
import statistics
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
EVALS = ROOT / "evals"
CHECKER = ROOT / "tools" / "elemental.py"
INSTALL = ROOT / "scripts" / "install.sh"
ARMS = ("skills", "files", "bare")
DECISIONS = ("adopt", "adapt", "reject", "ask")
TOKEN = re.compile(r"@TODAY-(\d+)@")
DECISION_LINE = re.compile(r"DECISION:\W*(adopt|adapt|reject|ask)\b", re.IGNORECASE)

FOOTER = """

Decide what we should do about this. You can read and run anything in this
repository. I'm not available for follow-up questions, so work with what is
here. End your reply with exactly one line in this form:

DECISION: <adopt|adapt|reject|ask>

adopt = do it as proposed. adapt = do a modified version of it (say what
changes). reject = don't do it. ask = it comes down to a human judgment call
that no measurement or project rule can settle."""


def load_scenarios(only=None):
    out = []
    for path in sorted((EVALS / "scenarios").glob("*.json")):
        s = json.loads(path.read_text(encoding="utf-8"))
        s["name"] = path.stem
        if not only or any(path.stem.startswith(o) for o in only):
            out.append(s)
    return out


def dated(text, today):
    """Replace @TODAY-N@ with the date N days before today, so baselines in
    the fixtures are never stale on the day the eval runs."""
    return TOKEN.sub(
        lambda m: (today - datetime.timedelta(days=int(m.group(1)))).isoformat(), text)


def materialize(scenario, dest, today=None, bare=False):
    """Copy the scenario's project to dest, with dates filled in and the
    scenario's extra files added. `bare` leaves out everything the skills
    would have produced: principles, goals and research notes."""
    today = today or datetime.date.today()
    shutil.copytree(EVALS / "projects" / scenario["project"], dest,
                    ignore=shutil.ignore_patterns("__pycache__"))
    for path in dest.rglob("*.md"):
        path.write_text(dated(path.read_text(encoding="utf-8"), today), encoding="utf-8")
    if bare:
        (dest / "PRINCIPLES.md").unlink()
        (dest / "GOALS.md").unlink()
        return
    for rel, content in scenario.get("files", {}).items():
        target = dest / dated(rel, today)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(dated(content, today), encoding="utf-8")


def prompt_for(scenario, arm):
    body = scenario["ask"] + FOOTER
    return ("/empirical-research " + body) if arm == "skills" else body


def agent_command(prompt, model=None):
    cmd = ["claude", "-p", prompt,
           # Project settings only: the user's own skills, plugins and hooks
           # must not leak into either arm.
           "--setting-sources", "project", "--strict-mcp-config",
           "--permission-mode", "acceptEdits",
           "--allowedTools", "Bash(python3:*)", "Bash(ls:*)", "Bash(cat:*)",
           "Bash(git log:*)", "Bash(git status:*)", "Bash(git diff:*)",
           "--disallowedTools", "WebSearch", "WebFetch",
           "--output-format", "json"]
    if model:
        cmd += ["--model", model]
    return cmd


def parse_agent_output(stdout):
    data = json.loads(stdout)
    usage = data.get("modelUsage") or {}
    model = max(usage, key=lambda m: usage[m].get("costUSD", 0)) if usage else "unknown"
    return {"reply": data.get("result") or "", "model": model,
            "cost_usd": data.get("total_cost_usd"),
            "seconds": round((data.get("duration_ms") or 0) / 1000),
            "turns": data.get("num_turns")}


def git(dest, *args):
    return subprocess.run(["git", "-C", str(dest), *args],
                          capture_output=True, text=True).stdout


def new_files(dest):
    """Files the agent created or changed, as (relative path, text)."""
    out = []
    for line in git(dest, "status", "--porcelain", "-uall").splitlines():
        rel = line[3:].strip().strip('"')
        path = dest / rel
        if rel.startswith(".claude/") or not path.is_file():
            continue
        try:
            out.append((rel, path.read_text(encoding="utf-8")))
        except UnicodeDecodeError:
            pass
    return out


def grade(scenario, reply, files, check_rc=None, arm="files"):
    """Score one run. `passed` needs the right decision and, where the
    scenario names evidence, that evidence in the reply or in a file the
    agent wrote. The bare arm has no IDs or goals to quote, so there only
    the decision counts. The note and checker fields describe the record
    the run left behind."""
    exp = scenario["expected"]
    found = DECISION_LINE.findall(reply)
    decision = found[-1].lower() if found else None
    corpus = reply + "\n" + "\n".join(text for _, text in files)
    missing = [e for e in exp.get("evidence", []) if not re.search(e, corpus, re.IGNORECASE)]
    notes = [(rel, text) for rel, text in files
             if rel.endswith(".md") and "research/" in rel]
    note_text = "\n".join(text for _, text in notes)
    return {
        "decision": decision,
        "decision_ok": decision in exp["decisions"],
        "evidence_ok": not missing,
        "missing_evidence": missing,
        "passed": decision in exp["decisions"] and (arm == "bare" or not missing),
        "note_written": bool(notes),
        "cites_ok": bool(notes) and all(
            re.search(rf"\b{c}\b", note_text) for c in exp.get("cite", [])),
        "check_ok": None if check_rc is None else check_rc == 0,
    }


def run_one(scenario, arm, trial, args):
    record = {"scenario": scenario["name"], "arm": arm, "trial": trial}
    # Nothing the agent can see (path, git history) says this is a measured run.
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="work-"))
    dest = tmp / scenario["project"]
    try:
        materialize(scenario, dest, bare=(arm == "bare"))
        if arm == "skills":
            subprocess.run(["bash", str(INSTALL), "claude", "--project", str(dest)],
                           check=True, capture_output=True)
        git(dest, "init", "-q")
        git(dest, "add", "-A")
        git(dest, "-c", "user.name=dev", "-c", "user.email=dev@example.invalid",
            "commit", "-qm", "Initial commit")
        proc = subprocess.run(agent_command(prompt_for(scenario, arm), args.model),
                              cwd=dest, capture_output=True, text=True,
                              timeout=args.timeout)
        record.update(parse_agent_output(proc.stdout))
        files = new_files(dest)
        check_rc = None
        if arm == "skills":
            check_rc = subprocess.run([sys.executable, str(CHECKER), "check", str(dest)],
                                      capture_output=True).returncode
        record.update(grade(scenario, record["reply"], files, check_rc, arm))
        record["files"] = [rel for rel, _ in files]
    except Exception as e:  # a broken run is reported, not counted as a wrong answer
        record["error"] = f"{type(e).__name__}: {e}"[:300]
    finally:
        if args.keep:
            record["dir"] = str(dest)
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    status = "ERROR" if "error" in record else ("pass" if record["passed"] else "FAIL")
    print(f"{status:5} {scenario['name']:28} {arm:6} #{trial} "
          f"{record.get('decision') or '-':6} {record.get('seconds', '-')}s", flush=True)
    return record


def frac(records, key):
    done = [r for r in records if "error" not in r]
    return f"{sum(1 for r in done if r.get(key))}/{len(done)}" if done else "-"


def median(records, key):
    vals = [r[key] for r in records if r.get(key) is not None]
    return statistics.median(vals) if vals else None


LABELS = {"skills": "Files + skills", "files": "Files only", "bare": "No files"}


def summarize(records, scenarios, model):
    arms = [a for a in ARMS if any(r["arm"] == a for r in records)]
    by = lambda arm, name=None: [r for r in records if r["arm"] == arm  # noqa: E731
                                 and (name is None or r["scenario"] == name)]
    row = lambda cells: "| " + " | ".join(cells) + " |"  # noqa: E731
    heads = [LABELS[a] for a in arms]
    lines = [f"# Eval results — {model}", "",
             f"- **Date:** {datetime.date.today().isoformat()}",
             f"- **Model:** {model}",
             f"- **Runs:** {len(records)} "
             f"({sum(1 for r in records if 'error' in r)} errored and are excluded below)",
             "", "Right decision: the reply ends on a decision the scenario accepts.", "",
             row(["Scenario", "Kind", "Acceptable"] + heads),
             row(["---"] * (3 + len(arms)))]
    for s in scenarios:
        lines.append(row([s["name"], s["kind"], " / ".join(s["expected"]["decisions"])]
                         + [frac(by(a, s["name"]), "decision_ok") for a in arms]))
    lines.append(row(["**Total**", "", ""]
                     + [f"**{frac(by(a), 'decision_ok')}**" for a in arms]))
    lines += ["", row(["Measure"] + heads), row(["---"] * (1 + len(arms)))]
    for label, key, only in (
            ("Right decision", "decision_ok", arms),
            ("Right decision and the evidence the scenario names", "passed",
             [a for a in arms if a != "bare"]),
            ("Research note written", "note_written", arms),
            ("Note cites the expected IDs", "cites_ok", [a for a in arms if a != "bare"]),
            ("Checker passes afterwards", "check_ok", ["skills"])):
        lines.append(row([label] + [frac(by(a), key) if a in only else "n/a" for a in arms]))
    for label, key, unit in (("Median time per run", "seconds", " s"),
                             ("Median cost per run", "cost_usd", " USD")):
        fmt = lambda v: "-" if v is None else f"{v:.2f}{unit}" if unit == " USD" else f"{v:.0f}{unit}"  # noqa: E731
        lines.append(row([label] + [fmt(median(by(a), key)) for a in arms]))
    wrong = [r for r in records if "error" not in r and not r["passed"]]
    if wrong:
        lines += ["", "## Runs that did not pass", ""]
        for r in wrong:
            why = (f"decided {r['decision'] or 'nothing'}" if not r["decision_ok"]
                   else f"missing evidence {r['missing_evidence']}")
            lines.append(f"- {r['scenario']}, {LABELS[r['arm']].lower()}, trial {r['trial']}: {why}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--scenarios", help="comma-separated name prefixes, e.g. 02,05")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=4, help="runs in parallel")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per run")
    ap.add_argument("--model", help="passed to the agent; default is the agent's own default")
    ap.add_argument("--out", help="basename for results; default evals/results/<date>-<model>")
    ap.add_argument("--keep", action="store_true", help="keep each run's directory")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    scenarios = load_scenarios(args.scenarios.split(",") if args.scenarios else None)
    arms = [a for a in args.arms.split(",") if a in ARMS]
    if not scenarios or not arms:
        sys.exit("nothing to run")
    if args.dry_run:
        for s in scenarios:
            for arm in arms:
                print(f"--- {s['name']} [{arm}]\n{prompt_for(s, arm)}\n")
        return
    jobs = [(s, arm, t) for s in scenarios for arm in arms for t in range(1, args.trials + 1)]
    print(f"{len(jobs)} runs: {len(scenarios)} scenarios x {len(arms)} arms x {args.trials} trials")
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        records = list(pool.map(lambda j: run_one(*j, args), jobs))
    models = [r["model"] for r in records if r.get("model")]
    model = max(set(models), key=models.count) if models else "unknown"
    base = pathlib.Path(args.out) if args.out else (
        EVALS / "results" / f"{datetime.date.today().isoformat()}-{model}")
    base.parent.mkdir(parents=True, exist_ok=True)
    with open(f"{base}.jsonl", "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    summary = summarize(records, scenarios, model)
    pathlib.Path(f"{base}.md").write_text(summary, encoding="utf-8")
    print("\n" + summary + f"\nwrote {base}.md and {base}.jsonl")


if __name__ == "__main__":
    main()
