# ForgeBench technical report: Innodata India Track 1

ForgeBench turns a clean, pinned repository into runnable coding-agent benchmark tasks. It automates the task package, then checks that the grader can distinguish a correct implementation from untouched code and plausible wrong answers. This report covers **only the five Click tasks** submitted for Track 1.

- **Input:** [Click 8.5.1](https://github.com/pallets/click/releases/tag/8.5.1), commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.
- **Frozen generator:** ForgeBench commit `5492b4435ada1eb1218579e18c4150598a776f11`. The public `main` branch provides judge instructions and the dashboard; the frozen tag supplies the generator revision.
- **Runtime:** Python CLI, Git, uv, Docker, Harbor **0.25.0**, Click's native pytest suite, and JUnit results. GitHub Actions ran the independent Linux archive replay. The verified generation and grading path is rule-based and used **no model or API key**. The optional React/Vite dashboard is an evidence viewer; it is not part of the grader.

## What the factory automates

1. Analyze the unchanged checkout and record repository and test evidence.
2. Nominate feature candidates from source anchors. The release replay selects five explicit candidate IDs; the Click adapter generates their instructions, reference patches and tests. Missing anchors or failed quality gates stop a candidate before export.
3. Run original and new tests, rerun the reference checks, and exercise deliberately incorrect behavior. Export the accepted tasks in Harbor format.
4. Grade the exported packages and retain task provenance and trial results. Changing the dashboard does not change the grader.

The Click profile reuses the upstream source layout, lockfile and test suite. Its five recipes change different public behaviors, not just names or prompt wording:

| Task | Behavior |
|---|---|
| Parameter sources | Inspect where parameter values came from and filter them by source. |
| Echo terminator | Configure the output terminator for text and binary output. |
| Grouped help | Group commands by prefix in help without changing command dispatch. |
| ISO 8601 parsing | Opt in to parsing ISO date-time strings with timezone offsets. |
| Confirmation retries | Set a retry budget for invalid confirmation responses. |

## Package and validation contract

Each archive includes `instruction.md`, the reference patch under `solution/`, a Dockerfile under `environment/`, and `task.toml` with the full `base_commit` and provenance. The verifier under `tests/` includes the new checks, native regression runner, `fail_to_pass.json` and `pass_to_pass.json`. Generated tests and the reference are kept out of the agent phase. Click's BSD-3-Clause license and attribution travel with each package.

| Harbor case | Required grade | Observed evidence |
|---|---|---|
| Unchanged baseline (`nop`) | 0; new checks fail and original checks pass | 5/5 on fresh Linux replay; each preserved 2,434/2,434 required regressions. |
| Correct reference (`oracle`) | 1; new and original checks pass | 5/5 on fresh Linux replay; each preserved 2,434/2,434 required regressions. |
| Partly correct and regression-safe | Fraction of new checks that pass | The local audit includes a parameter-sources control that earned 0.5. |
| Any required regression fails | 0, even if some feature checks pass | The Echo terminator control passed one of two feature checks, broke 463 required regressions, and scored 0. |
| Infrastructure failure | No valid reward; do not count as an ordinary 0 | No exceptions in the 21-trial reviewed-copy audit. |

The [public Linux replay](https://github.com/somuai/ForgeBench/actions/runs/47457353792) verified checksums and ran all **10** reference/baseline trials on the published archives. The separate [local audit JSON](https://github.com/somuai/ForgeBench/releases/download/click-track1-2026-12-05-v2/AUDIT.json) covers **21** trials on the reviewed copies, including **11** known-wrong implementations that all scored below 1. It is not a second Linux replay. The [saved Echo receipt](../../web/data/examples/echo-release-result.json) came from a clean macOS checkout using Linux ARM64 Docker and covers a full regeneration of Echo from source. Linux regraded all five public archives; that replay did not regenerate them.

**Documented interventions.** The Click generation environment was repaired after baseline pager tests exposed a missing dependency. The first public archive encoding failed the Linux replay because ZIP cannot store pre-1980 timestamps while building a wheel. The v2 archives use a fixed year-2000 timestamp; runnable contents and file modes were unchanged. The release links the successful replay. The public audit and receipt are portable summaries, not a dump of raw local logs.

## Submission and evaluation map

| Organizer deliverable | Judge entry point |
|---|---|
| Runnable source and setup | [Main README and pinned quick check](../../README.md#judge-quick-check). |
| Five inspectable sample outputs | [v2 archives, licensing, audit and SHA-256 checksums](https://github.com/somuai/ForgeBench/releases/tag/click-track1-2026-12-05-v2). |
| Validation evidence and failure cases | Grading table above, [public replay](https://github.com/somuai/ForgeBench/actions/runs/47457353792), and [local audit JSON](https://github.com/somuai/ForgeBench/releases/download/click-track1-2026-12-05-v2/AUDIT.json). |
| Technical explanation | This report and the [original architecture diagram](assets/forgebench-architecture.svg). |
| End-to-end walkthrough | Show the [pinned Echo command](../../README.md#judge-quick-check) and load its resulting JSON in the [full dashboard](../../web/README.md#quick-start-for-judges). Attach the recorded video in the submission portal; a saved receipt is not the video. |

For repeatability, start with the fresh Linux replay and the clean-checkout Echo command. For task validity, compare the reference, no-op and known-wrong cases. For novelty and variation, inspect the five behavior contracts and their feature tests. The judged scope is the pinned Click profile, not arbitrary repositories or adversarial submissions. The verifier and submitted code share a runtime during grading; the trials do not establish production-grade isolation or real-agent performance.
