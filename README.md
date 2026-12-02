# ForgeBench — Coding Task Factory

ForgeBench generates feature-development tasks for the pinned Click 8.5.1 repository. Its CLI analyzes a source checkout, nominates five supported behaviors, and produces task instructions, reference changes, feature tests, regression lists and Harbor exports.

The verified input commit is `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`. The verified ForgeBench source and tests are contained in commit `8d77f9b4137a747c03af1acdb98324c81767e395`. The five tasks cover parameter provenance, echo terminators, grouped help, ISO date-time parsing and confirmation retries.

On a local Linux ARM64 Docker engine, Harbor 0.25.0 checked the five exports in 21 audited trials. All five references scored 1, all five unchanged baselines scored 0, and all eleven known-wrong controls scored below 1. Each trial reported 2,461 cases, including 25 upstream platform skips. The Docker reference suites passed 2,434 required regression cases and two feature cases each.

The Click generator uses repository-specific deterministic recipes. The verifier runs application code and pytest in the same verifier environment. The original plan’s independently protected test and reward boundary remains unverified, so these results establish controlled functional behavior only. The captured trials use controlled implementations. The portable bootstrap was checked through discovery and re-export on the local Mac. A separate judge host has not yet been tested.

## Captured evidence

The Judge Console displays a saved Click run. It reads the embedded captured results and performs no live evaluation. [Open the Judge Console](docs/competition/demo-viewer.html)

The five Click packages were technically validated. Judge-ready status remains open while the repository is private and final handoff materials are prepared. FlashNotes is a separate private rehearsal.

## Clean-checkout runbook for the handoff

Use a clean ForgeBench checkout at the revision being reviewed. The command targets the known Click repository and installs Harbor 0.25.0. It assumes Git, uv, a Linux Docker engine and space for Docker images. Dependency installation and uncached image builds need network access, including the Debian repository for the pinned pager package. Set `FORGEBENCH_RUN_ROOT` to an absolute writable directory and `FORGEBENCH_RELEASE_SHA` to the full handoff commit.

The bootstrap ran through discovery from a fresh local checkout with newly installed environments and a full clone of the pinned Click commit. The manifest records the checkout path and whether the history is shallow. Those fields and their dependent hashes changed. Analysis and candidate contents matched. The newly installed CLI validated all five captured packages and re-exported identical Harbor directories, which passed per-task lint with zero findings. Generation and Harbor trial evidence still comes from the audited Docker runs on macOS with a Linux ARM64 engine. A separate judge host remains untested.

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

Check each generated package and raw trial result before counting it. Preserve the complete jobs directory on failure so build, staging, collection and grading errors are diagnosable. Use the new run's own manifest and trial evidence when the checkout provenance changes. For the recording, open existing outputs from the evidence record.



## Historical project documentation

# ForgeBench

ForgeBench generates realistic, verifiable feature-development tasks from existing
software repositories and exports them to the Harbor evaluation framework.

**Status:** Phase 7 complete. The full pipeline runs end to end, from an unfamiliar repository to an evaluated
Harbor task:

repository → intelligence → feature discovery → task specification → reference implementation → tests →
test-quality gate → Harbor export → agent evaluation.

Measured results: 9 accepted tasks from 3 repositories in 2 languages, every one Harbor-valid. See
[docs/competition/](docs/competition/README.md) for the architecture, methodology, measured results, limitations,
reproducibility instructions, the demonstration and the technical report.

| Phase | Output |
|---|---|
| 0–1 | Environment and research on 7 external repositories: `research/` |
| 1.5 | Tool feasibility: `research/phase-1.5/` |
| 2 | Repository Intelligence Engine: `src/forgebench/intel/`, documented in `docs/intel/` |
| 3 | Feature discovery and change impact: `src/forgebench/discover/`, documented in `docs/discover/` |
| 4 | Task generation and verification: `src/forgebench/tasks/`, documented in `docs/tasks/` (needs Docker) |
| 4.5–5 | Governance decisions and Harbor 0.27 export and validation: `src/forgebench/harbor/`, `docs/harbor/` |
| 6 | Agent evaluation with free baselines and controls: `src/forgebench/evaluation/`, `docs/evaluation/` |
| 7 | Integration, dataset report, reproducibility audit, demonstration: `src/forgebench/benchmark/`, `scripts/`, `docs/competition/` |

## Repository Intelligence Engine

Turns a git URL or local path into a versioned, evidence-backed manifest of the repository at
one commit. The manifest covers:
- languages and dependencies;
- symbols, call graph and dependency graphs;
- architecture;
- API endpoints, ORM models and migrations;
- tests.

The engine is fully deterministic. It never executes repository code and makes no LLM calls.

```powershell
uv venv --python 3.13 .venv; uv pip install -e ".[dev]" --python .venv\Scripts\python.exe
```

```powershell
.venv\Scripts\forgebench.exe intel analyze https://github.com/spring-projects/spring-petclinic.git --out out\petclinic --validate
```

```powershell
.venv\Scripts\python.exe -m pytest
```

| Document | |
|---|---|
| [docs/intel/README.md](docs/intel/README.md) | Overview, CLI, pipeline, safety, incremental indexing, limitations |
| [docs/intel/manifest.md](docs/intel/manifest.md) | Manifest and artifact schema, evidence model |
| [docs/intel/language-support.md](docs/intel/language-support.md) | Language and framework support, call resolution and confidence |
| [docs/intel/validation.md](docs/intel/validation.md) | Validation on 4 real repositories |
| [docs/discover/README.md](docs/discover/README.md) | Phase 3 feature discovery |
| [docs/tasks/README.md](docs/tasks/README.md) | Phase 4 pipeline, sandbox, modules A–E, package format, adapters |
| [docs/tasks/validation.md](docs/tasks/validation.md) | Phase 4 results on fastapi-template and spring-petclinic |
| [docs/adr/0001-tree-sitter-primary-extractor.md](docs/adr/0001-tree-sitter-primary-extractor.md) | Why Tree-sitter adapters replaced codegraph (PAD-1) |

Supported languages: Python, TypeScript/JavaScript and Java, with full structural extraction.
About 40 other languages are detected and counted only, and are reported as such in every manifest.
