"""Run the pinned Click Echo smoke and save a portable result."""
import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

REF = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
TASK = "click__F-19dcac5d9c__click-echo-terminator"
MIN_FREE = 7 * 1024**3


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def trial_result(trial, expected):
    trial = trial if isinstance(trial, dict) else {}
    grade = trial.get("grade")
    grade = grade if isinstance(grade, dict) else {}
    reward = trial.get("reward")
    feature = grade.get("feature")
    regression = grade.get("regression")
    feature = feature if isinstance(feature, dict) else {}
    regression = regression if isinstance(regression, dict) else {}
    counts = [feature.get("passed"), feature.get("total"),
              regression.get("passed"), regression.get("total"), grade.get("tests_reported")]
    complete = (
        trial.get("exception") is None and grade.get("infrastructure_failure") is False
        and type(reward) in (int, float) and reward in (0, 0.5, 1) and grade.get("reward") == reward
        and all(type(n) is int and n >= 0 for n in counts)
        and counts[0] <= counts[1] == 2 and counts[2] <= counts[3] == 2434
        and counts[4] >= sum((counts[1], counts[3]))
    )
    return {"expected": expected, "actual": reward if complete else None,
            "counts": dict(zip(("feature_passed", "feature_required", "regression_passed",
                                "regression_required", "tests_reported"), counts)) if complete else None,
            "status": "passed" if complete and reward == expected and (
                expected == 0 and counts[0] == 0 or expected == 1 and counts[0] == 2
            ) and counts[2] == counts[3] else "failed" if complete else "inconclusive"}


def failure_message(result):
    stage = result.get("failure_stage")
    if stage == "free-space":
        required = result["required_free_bytes"]
        volumes = result["free_bytes"]
        shortages = [f"{name}: {(required - free) / 1024**3:.2f} GiB more"
                     for name, free in volumes.items() if free < required]
        return "Storage preflight stopped the run. Free space needed — " + ", ".join(shortages) + "."
    statuses = {trial["status"] for trial in result.get("trials", {}).values()}
    if "inconclusive" in statuses:
        return "At least one trial produced no usable score. Inspect the Harbor logs and raw report."
    if "failed" in statuses:
        return "A trial differed from the expected score or test counts. Inspect the trial table and raw report."
    if stage:
        return f"The {stage} stage stopped the run. Check its log in the run directory."
    return ""


def view(title, result):
    rows = []
    for case, trial in result.get("trials", {}).items():
        actual = trial["actual"]
        counts = trial["counts"]
        cells = (
            case, trial["expected"], actual if actual is not None else "Unavailable",
            f"{counts['regression_passed']:,} / {counts['regression_required']:,}" if counts else "Unavailable",
            trial["status"],
        )
        rows.append("<tr>" + "".join(f"<td>{html.escape(str(cell))}</td>" for cell in cells) + "</tr>")
    results = (
        '<section tabindex="0" aria-label="Trial results"><table><thead><tr>'
        '<th scope="col">Trial</th><th scope="col">Expected</th><th scope="col">Actual</th>'
        '<th scope="col">Regressions passed</th><th scope="col">Status</th>'
        '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></section>'
        if rows else "<p>No trial scores are available for this attempt.</p>"
    )
    return ('<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">'
            '<style>body{font:16px system-ui;margin:2rem auto;padding:0 1rem;max-width:56rem}'
            'pre{white-space:pre-wrap;overflow-wrap:anywhere}section{overflow:auto}'
            'th,td{text-align:left;padding:.5rem;border-bottom:1px solid #ccc}</style>'
            f'<title>{html.escape(title)}</title><h1>{html.escape(title)}</h1>'
            f'<p>Status: {html.escape(result.get("status", "unknown"))}</p>'
            f'<p>{html.escape(failure_message(result))}</p>{results}'
            f'<details><summary>Run receipt</summary><pre>{html.escape(json.dumps(result, indent=2))}</pre></details></html>')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--release", required=True, help="Full SHA of the clean checkout")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix="echo-", dir=args.out.resolve()))
    result = dict(schema_version=1, kind="your-run", run_id=run.name, release_sha=None,
                  input_sha=REF, harbor_version=None, status="failed", stages={},
                  trials={}, sha256={})
    print(f"Output: {run}", flush=True)

    def check(stage, condition):
        result["stages"][stage] = "passed" if condition else "failed"
        print(f"{stage}: {result['stages'][stage]}", flush=True)
        if not condition:
            result["failure_stage"] = stage
            raise ValueError(stage)

    def command(stage, *argv):
        with (run / f"{stage}.log").open("w+") as log:
            code = subprocess.run(argv, stdout=log, stderr=subprocess.STDOUT, check=False).returncode
            log.seek(0)
            output = log.read()
        check(stage, code == 0)
        return output.strip()

    try:
        check("tools", sys.version_info >= (3, 12) and all(shutil.which(t) for t in ("git", "uv", "docker")))
        sha = command("checkout", "git", "rev-parse", "HEAD")
        check("release", sha == args.release and not command("tree", "git", "status", "--porcelain"))
        result["release_sha"] = sha
        engine = command("docker", "docker", "version", "--format", "{{.Server.Os}}/{{.Server.Arch}}")
        check("linux-engine", engine.startswith("linux/"))
        result["docker_engine"] = engine
        result["free_bytes"] = {"system": shutil.disk_usage("/").free,
                                "output": shutil.disk_usage(run).free}
        result["required_free_bytes"] = MIN_FREE
        check("free-space", min(result["free_bytes"].values()) >= MIN_FREE)
        scratch = run / "tmp"
        scratch.mkdir()
        os.environ.update(TMPDIR=str(scratch), FORGEBENCH_TMP=str(scratch), UV_CACHE_DIR=str(run / "uv-cache"))
        for name, package in (("forge", "."), ("harbor", "harbor==0.25.0")):
            env = run / name
            command(f"{name}-venv", "uv", "venv", "--python", "3.13", str(env))
            command(f"{name}-install", "uv", "pip", "install", "--python", str(env / "bin/python"), package)
        fb = str(run / "forge/bin/forgebench")
        harbor = str(run / "harbor/bin/harbor")
        check("harbor-pin", command("harbor-version", harbor, "--version") == "0.25.0")
        result["harbor_version"] = "0.25.0"
        os.environ["FORGEBENCH_HARBOR"] = harbor
        repo, intel, discovery, tasks, exports, jobs = map(str, (run / n for n in ("click", "analysis/click", "discover", "tasks", "exports", "jobs")))
        command("clone", "git", "clone", "--no-checkout", "https://github.com/pallets/click.git", repo)
        command("pin-click", "git", "-C", repo, "checkout", "--detach", REF)
        check("input-sha", command("click-revision", "git", "-C", repo, "rev-parse", "HEAD") == REF)
        command("analyze", fb, "intel", "analyze", repo, "--ref", REF, "--out", intel, "--validate")
        command("discover", fb, "discover", "run", intel, "--repo", repo, "--out", discovery)
        command("validate-discovery", fb, "discover", "validate", discovery)
        command("generate", fb, "task", "generate", intel, "--features", discovery + "/features.json",
                "--repo", repo, "--feature", "F-19dcac5d9c", "--out", tasks, "--work", str(run / "gen"), "--workers", "1")
        command("validate-package", fb, "task", "validate", tasks + "/" + TASK)
        result["sha256"]["task_json"] = digest(Path(tasks) / TASK / "task.json")
        command("export", fb, "harbor", "export", tasks, "--repo", repo, "--out", exports, "--track1")
        try:
            command("harbor-trials", fb, "harbor", "validate", exports, "--packages", tasks, "--jobs", jobs)
        finally:
            report = Path(jobs) / TASK / "harbor-validation.json"
            if report.is_file():
                result["sha256"]["harbor_report"] = digest(report)
                data = json.loads(report.read_bytes())
                check("report-identity", data.get("task") == TASK and data.get("harbor_version") == "0.25.0")
                result["trials"] = {name: trial_result(data.get(name) or {}, reward)
                                    for name, reward in (("oracle", 1), ("nop", 0))}
        check("scores", len(result["trials"]) == 2 and all(t["status"] == "passed" for t in result["trials"].values()))
        result["status"] = "passed"
    except (ValueError, OSError, TypeError, AttributeError) as error:
        print(f"Smoke stopped ({type(error).__name__}). See stage logs in {run}.", file=sys.stderr)
    finally:
        (run / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        (run / "result.html").write_text(view("ForgeBench · Your run", result), encoding="utf-8")
        print(f"Report: {run.resolve() / 'result.html'}")
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
