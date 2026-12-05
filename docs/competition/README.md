# ForgeBench: competition documentation

Start at the [judge README](../../README.md). Use these links for the current Track 1 handoff:

- [Track 1 technical report, grading matrix and evidence](track1-technical-report.md)
- [Five runnable Click packages, licenses and audit](https://github.com/somuai/ForgeBench/releases/tag/click-track1-2026-12-05-v2)
- [Independent Docker replay results](https://github.com/somuai/ForgeBench/actions/runs/47457353792)
- [Full dashboard and saved Echo receipt](../../web/README.md#quick-start-for-judges)
- [Workflow diagram](assets/forgebench-architecture.svg)
- [Pinned Click workflow and organizer contract](india-kit.md). This records earlier development history; use the public release for the final artifacts and results.

## Development references

| Document | What it covers |
|---|---|
| [technical-report.md](technical-report.md) | Historical Phase 7 report; not the official five-task Click results |
| [architecture.md](architecture.md) | System architecture: stages, data contracts, extension points, code map |
| [methodology.md](methodology.md) | Technical, repository-intelligence, task-generation and validation methodology |
| [results.md](results.md) | Measured evaluation results, each with its source artefact |
| [limitations.md](limitations.md) | Known limitations and the scope the results should be read at |
| [reproducibility.md](reproducibility.md) | What is pinned, the reproducibility audit, how to rerun everything |
| [demo.md](demo.md) | The repeatable demonstration: an unfamiliar repository in, an evaluated Harbor task out |

Earlier phase documents remain the detailed references:
[intel](../intel/README.md), [discover](../discover/README.md), [tasks](../tasks/README.md),
[harbor](../harbor/README.md), [evaluation](../evaluation/README.md).

**Measured vs illustrative.** Numbers in [results.md](results.md) and the technical report are measured: each one
names the command and artefact it came from. Examples in the methodology documents that are not tied to an artefact
are marked as illustrative.
