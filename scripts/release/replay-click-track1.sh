#!/usr/bin/env bash
set -euo pipefail
task="${FORGEBENCH_TASK:?Specify a task from the release matrix}"
base=https://github.com/somuai/ForgeBench/releases/download/click-track1-2026-12-05-v2
root="$(mktemp -d "${RUNNER_TEMP:-/tmp}/forgebench-release-replay.XXXXXXXX")"
checksum="$PWD/scripts/release/click-track1-checksums.txt"
cd "$root"
docker version --format '{{.Server.Os}}/{{.Server.Arch}}'
df -h .
curl -qfSL --retry 3 "$base/SHA256SUMS" -o SHA256SUMS
cmp "$checksum" SHA256SUMS
# Download only the known selected archive; the full release digest list itself is pinned above.
asset="$task.tar.gz"
test "$(awk -v f="$asset" '$2 == f { print $2 }' SHA256SUMS)" = "$asset"
curl -qfSL --retry 3 "$base/$asset" -o "$asset"
awk -v f="$asset" '$2 == f' SHA256SUMS | sha256sum -c -
tar -xzf "$asset"
python -m venv harbor
harbor/bin/python -m pip install --disable-pip-version-check 'harbor==0.25.0'
test "$(harbor/bin/harbor --version)" = "0.25.0"

for agent in oracle nop; do
  harbor/bin/harbor run -p "$task" -a "$agent" -o jobs --job-name "$agent" -e docker -k 1
  python - "$task" "$agent" <<'PY'
from pathlib import Path
import json,sys,os
task,agent=sys.argv[1:]
run=Path("jobs")/agent
grades=list(run.glob("*/verifier/forgebench/result.json"))
assert len(grades)==1, "expected one verifier grade"
grade=json.loads(grades[0].read_text())
trial=json.loads((grades[0].parents[2]/"result.json").read_text())
expected=1 if agent=="oracle" else 0
assert trial["task_name"]==task and trial["exception_info"] is None
assert trial["verifier_result"]["rewards"]["reward"] == grade["reward"] == expected
assert grade["infrastructure_failure"] is False
assert grade["regression"]["passed"] == grade["regression"]["total"] == 2434
assert grade["feature"]["passed"] == (2 if agent=="oracle" else 0)
assert grade["feature"]["total"] == 2
line=f"{task}: {agent} reward={expected}, required regressions 2434/2434, feature {grade['feature']['passed']}/2"
print(line)
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as f: f.write(line+"\n\n")
PY
done
