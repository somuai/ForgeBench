# ForgeBench

**ForgeBench builds and validates benchmark tasks for coding agents.** Given a supported repository at a fixed commit, it proposes a change and packages the task specification, a correct reference patch, and tests for both the new behavior and existing behavior. The result is a runnable Harbor package that someone else can grade, not just a generated prompt.

The key test is whether the grader can tell a real fix from a plausible mistake. ForgeBench runs the reference, the unchanged code, and deliberately wrong implementations. It records the scores and regression counts so reviewers can see what passed and why. The verified workflow in this release is pinned Click.

## Start here

**Innodata India, Track 1.** Five distinct coding tasks from Click 8.5.1, graded with Harbor 0.25.0. This `main` branch is the judge front door. The independently tested [package release](https://github.com/somuai/ForgeBench/releases/tag/click-track1-2026-12-05-v2) stays pinned to `5492b44`; the dashboard import and documentation on `main` do not change those packages.

| If you want to… | Go here |
|---|---|
| Inspect or rerun the five tasks | [Download the packages, notices, audit and checksums](https://github.com/somuai/ForgeBench/releases/tag/click-track1-2026-12-05-v2) |
| See a result without Docker | [Start the dashboard and load the saved Echo receipt](web/README.md#quick-start-for-judges) |
| Generate Echo on your machine | [Run the pinned CLI smoke test](#judge-quick-check) |
| Read the Track 1 technical report | [Organizer requirements, validation matrix and evidence](docs/competition/track1-technical-report.md) |
| Check the evidence | [Independent 10-trial Linux replay](https://github.com/somuai/ForgeBench/actions/runs/47457353792) · [Results and evidence](#results-and-evidence) |

![ForgeBench architecture: pinned source through analysis, supported generation, Harbor trials and captured evidence](docs/competition/assets/forgebench-architecture.svg)

To download and verify every public package with one command from this branch:

```sh
sh scripts/fetch-judge-packages.sh ../judge-packages
```

This verifies the files without extracting them or starting Docker. Choose a new output directory. The [release page](https://github.com/somuai/ForgeBench/releases/tag/click-track1-2026-12-05-v2) has the manual download and Harbor replay instructions.

## What ForgeBench does

The CLI analyzes the pinned checkout and selects changes a supported adapter can implement and test. Before export, it checks that the reference satisfies the new behavior and preserves the required regressions. If the adapter cannot find the expected code anchors or a task fails the quality gate, that task does not count as accepted. Harbor then grades the exported package. An infrastructure error is reported separately from a valid zero score.

The organizer workflow exercised here uses [Click 8.5.1](https://github.com/pallets/click) at commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` and Harbor **0.25.0**. Its five distinct behaviors concern parameter provenance, echo terminators, grouped help, ISO date-time parsing and confirmation retries. Analysis supports additional languages and frameworks; that does not mean task generation works for every repository. See [limitations](docs/competition/limitations.md).

## Architecture

The [workflow diagram above](#start-here) shows the pipeline from the pinned input to the saved evidence.

1. **Pin and analyze:** resolve a commit and produce a versioned manifest with repository and test evidence.
2. **Nominate and preflight:** rank candidates and check whether an adapter supports their language, layout and source anchors.
3. **Generate and validate:** produce the spec, reference and feature tests; run baseline, reference and regression checks in the supported execution environment. Failed quality checks do not become accepted tasks.
4. **Export and evaluate:** produce Harbor task directories and run the reference, no-op and recorded controls. A regression failure forces a zero reward; infrastructure failures are distinct from a valid zero.
5. **Audit and inspect:** retain task and export provenance and trial evidence. The optional local dashboard renders a captured audit; it does not start a benchmark merely by opening a page.

**Trust boundary:** in the tested Click verifier, submitted application code and pytest share a runtime. These controlled trials do not prove a protected grader against adversarial submissions or broad containment of arbitrary builds. Read the [architecture](docs/competition/architecture.md), [release scope](docs/competition/release-scope.md) and [limitations](docs/competition/limitations.md) before extending the system.

## Results and evidence

| Evidence | Result | What it verifies |
|---|---|---|
| [Public archive replay](https://github.com/somuai/ForgeBench/actions/runs/47457353792) | **5/5 packages; 10/10 trials** | Fresh Ubuntu Docker runners downloaded the release archives, checked their SHA-256 hashes, and ran Harbor 0.25.0. All five references scored 1 and all five no-ops scored 0. Every trial preserved 2,434/2,434 required regressions. |
| [Local validation of reviewed copies](https://github.com/somuai/ForgeBench/releases/download/click-track1-2026-12-05-v2/AUDIT.json) | **21 trials** | Five references scored 1, five no-ops scored 0, and all 11 deliberately wrong implementations scored below 1. No trial exceptions. These are separate from the Linux replay. |
| Clean-checkout Echo smoke | **Passed on macOS with Linux ARM64 Docker** | The documented command regenerated Echo from source at the pinned revision and wrote a local HTML and JSON report. |

In the local audit, the Echo `ignore-no-newline` control broke 463 required regression checks and scored 0. The bundled dashboard shows a historical captured audit, not the independent Linux replay or a live execution. FlashNotes is private rehearsal evidence and does not count toward the five Click tasks.

## Judge quick check

**Fastest path:** use the [release download and replay instructions](https://github.com/somuai/ForgeBench/releases/tag/click-track1-2026-12-05-v2) to inspect or grade the already generated packages with Harbor. Check `SHA256SUMS` before extracting an archive.

**Generate and validate Echo from scratch:** use a separate checkout so this `main` branch remains available for the dashboard.

```sh
git clone --branch click-track1-2026-12-05-v2 --single-branch https://github.com/somuai/ForgeBench.git ForgeBench-release
cd ForgeBench-release
python3 scripts/judge-smoke.py --release 5492b4435ada1eb1218579e18c4150598a776f11 --out ../judge-output
```

The checkout at the release tag may have older README wording. Use the commands above and the release page; do not substitute the current default-branch SHA.

Choose an output directory outside the checkout, or replace `../judge-output` with an absolute path to such a directory. Docker must be able to bind-mount that directory. With Docker Desktop, check that the selected volume is available to Docker before starting. Each attempt creates a new run directory and puts scratch, dependency files, outputs and logs under it. It needs Python 3.12+, Git, uv, Linux Docker and at least 7 GiB free on both the system and output volumes. The bootstrap installs Python 3.13 environments and may need network access for dependencies and images. The Track 1 validator runs the reference, unchanged baseline and both Echo semantic controls.

Open `result.html` in that run directory, or load its `result.json` into **Your run** in the [full dashboard on main](web/README.md). The receipt shows reference and no-op scores and counts; the raw Harbor report includes the two known-wrong controls. If Docker is unavailable, open [Captured audit](web/captured-console.html) from your checkout in a browser. It is an offline view of earlier results, not your run.

## Quickstart

The CLI requires Python 3.12 or newer. The reproducibility path below uses Python 3.13, [uv](https://docs.astral.sh/uv/), Git, and a Linux Docker engine. macOS users can run the Linux engine through Docker Desktop. Dependency installation and uncached images require network access. Use a dedicated writable output directory with sufficient disk space; preserve existing runs and do not reuse a live Harbor jobs directory.

For a local development installation on macOS or Linux:

```sh
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -e '.[dev]'
.venv/bin/forgebench --help
```

The following handoff runbook pins the known Click input and checks the chosen ForgeBench revision. **It runs generation and Harbor trials and can take significant time and disk space.** Use existing captured reports for a demonstration when a run is already active or the environment is unsuitable. Do not run it against an untrusted repository without reviewing the execution and isolation limitations.

```sh
set -eu
: "${FORGEBENCH_RUN_ROOT:?Set an absolute output directory}"
: "${FORGEBENCH_RELEASE_SHA:?Set the frozen ForgeBench commit}"
case "$FORGEBENCH_RUN_ROOT" in
  /*) ;;
  *) printf '%s\n' 'Use an absolute output directory' >&2; exit 1 ;;
esac
test -z "$(git status --porcelain)"
test "$(git rev-parse HEAD)" = "$FORGEBENCH_RELEASE_SHA"
printf '%s\n' "$FORGEBENCH_RELEASE_SHA"
docker version --format '{{.Server.Os}}/{{.Server.Arch}} {{.Server.Version}}'
test "$(docker version --format '{{.Server.Os}}')" = linux
df -kP / | awk 'NR == 2 { enough = ($4 >= 7340032) } END { exit !enough }'
mkdir -p "$FORGEBENCH_RUN_ROOT"
run=$(mktemp -d "$FORGEBENCH_RUN_ROOT/click-track1.XXXXXX")
mkdir "$run/tmp"
export TMPDIR="$run/tmp" FORGEBENCH_TMP="$run/tmp"
uv venv --python 3.13 "$run/forgebench-venv"
uv pip install --python "$run/forgebench-venv/bin/python" .
uv venv --python 3.13 "$run/harbor-venv"
uv pip install --python "$run/harbor-venv/bin/python" harbor==0.25.0
export FORGEBENCH_HARBOR="$run/harbor-venv/bin/harbor"
test "$("$FORGEBENCH_HARBOR" --version)" = 0.25.0
fb="$run/forgebench-venv/bin/forgebench"
ref=cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
repo="$run/click"
git clone --no-checkout https://github.com/pallets/click.git "$repo"
git -C "$repo" checkout --detach "$ref"
test "$(git -C "$repo" rev-parse HEAD)" = "$ref"
test -z "$(git -C "$repo" status --porcelain)"
printf '%s\n' "$run"
"$fb" intel analyze "$repo" --ref "$ref" --out "$run/intel/click" --validate
"$fb" discover run "$run/intel/click" --repo "$repo" --out "$run/discover"
"$fb" discover validate "$run/discover"
"$fb" task generate "$run/intel/click" --features "$run/discover/features.json" \
  --repo "$repo" --out "$run/tasks" --work "$run/gen" --workers 1 \
  --feature F-a9bb2a4447 --feature F-afa48710a2 --feature F-901f00121d \
  --feature F-00beaac1b4 --feature F-19dcac5d9c
set -- "$run"/tasks/*
test "$#" -eq 5
for package do
  "$fb" task validate "$package"
done
"$fb" harbor export "$run/tasks" --repo "$repo" --out "$run/harbor-tasks" --track1
"$fb" harbor validate "$run/harbor-tasks" --packages "$run/tasks" --jobs "$run/harbor-jobs"
```

The output directory contains the analysis, candidate list, generated task packages, Harbor exports and job records. Inspect the validation report and raw trial results; a missing reward, timeout or infrastructure error is not a successful test. The independent Linux check replayed the downloaded release archives; it did not regenerate all five on those runners. The clean-checkout smoke verified end-to-end generation for Echo on macOS.

## Judge dashboard

![ForgeBench dashboard showing the captured Click audit: five tasks, 21 trials, and reward charts](docs/competition/assets/forgebench-dashboard.jpg)

*The Captured audit overview shows saved Harbor results, not a live run.*

The [local dashboard](web/README.md) has two evidence views. **Captured audit** displays the five-task snapshot and the separate Echo control that broke 463 regression checks. **Your run** opens a terminal receipt selected by the reviewer. Importing it does not upload the file, start Docker, or recompute scores. The bundled [saved Echo receipt](web/data/examples/echo-release-result.json) is a redacted excerpt for a Docker-free walkthrough; it is not a new run.


## Limitations

- Task generation uses profile-specific recipes and source anchors; arbitrary repositories are not guaranteed to work. Static analysis can report unresolved calls or conditional framework behavior.
- The tested verifier shares a runtime between submitted code and pytest; adversarial verifier integrity and broad untrusted-build isolation have not been established.
- The recorded trials use reference, unchanged and scripted controls. The five-archive Linux replay covers reference and no-op behavior. Real-agent difficulty calibration and full five-task Linux regeneration remain unverified.
- Hosted Jenkins, GitLab CI and a SonarQube quality gate are not established by local checks. CI results must be reported for their exact revision and runner.
- The captured dashboard is not a live run and does not by itself establish release or judge access.

## Documentation

- [Organizer contract and reproducible Click procedure](docs/competition/india-kit.md)
- [Release scope and preflight](docs/competition/release-scope.md)
- [Evidence, audit and limitations](docs/competition/engineering-audit.md)
- [Repository intelligence](docs/intel/README.md) · [Discovery](docs/discover/README.md) · [Task generation](docs/tasks/README.md) · [Harbor export](docs/harbor/README.md)
- [Recording run-of-show](docs/competition/recording-run-of-show.md) · [Historical project README](docs/competition/historical-readme-dec4.md)

The five public task packages retain Click’s upstream license and attribution. See the release notes for the exact distribution scope.
