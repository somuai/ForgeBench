# Local captured-evidence dashboard

The ForgeBench dashboard runs on the local machine and displays the known, checksum-verified Click audit when that audit is available. It labels captured results as captured; opening the page does not run Harbor. Task generation and validation remain CLI workflows.

## Quick start for judges

Use the `main` checkout. Install Python 3.12+, npm and Node.js 22.12+.

```sh
git clone --branch main https://github.com/somuai/ForgeBench.git
cd ForgeBench
npm --prefix web ci
npm --prefix web run build
python3 web/server.py
```

Open **http://127.0.0.1:8765** on the same machine. No Docker or model key is needed for these views:

- **Captured audit**: inspect five tasks and 21 trials. Under **Regression & failures**, find `Echo terminator · ignore-no-newline`: 463 fewer required regressions than the reference, reward 0.
- **Your run → Load terminal result**: select [the saved Echo receipt](data/examples/echo-release-result.json) from this checkout, or select the actual `result.json` printed by the [pinned CLI smoke command](../README.md#judge-quick-check). The sample is a redacted copy of a completed run, not live traffic.

The dashboard reads only the receipt chosen in the browser, validates its expected shape and displays scores and regression counts. It does not authenticate the file, upload it, or run Harbor. The captured audit is kept separate. To independently grade the task archives, use the [frozen package release](https://github.com/somuai/ForgeBench/releases/tag/click-track1-2026-12-05-v2).

The optional analysis control requires a prepared work directory and a clean checkout of the pinned Click commit. Set `FORGEBENCH_DASHBOARD_HOME` to an existing writable directory and `FORGEBENCH_CLICK_CHECKOUT` to that checkout before starting the server. These may be on the internal drive; an SSD is not required. The control performs analysis and discovery only, not Harbor validation. Without this setup, captured evidence remains available and analysis is disabled.

To use an authorized local copy of the known audit at another path, start the server with `python3 web/server.py --audit /absolute/path/to/handoff-audit.json`. The file must still match a trusted SHA-256 and pass the evidence checks. This option reads local evidence only; it does not accept a repository URL or execute the file.

The optional evidence question uses an already-running local model; it can select from bounded evidence components but cannot supply scores or execute arbitrary queries. Manual selection works without a model. The interface has not completed full visual and interaction parity review, and adversarial verifier integrity is outside its scope.
