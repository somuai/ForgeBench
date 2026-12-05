# Local captured-evidence dashboard

The ForgeBench dashboard runs on the local machine and displays the known, checksum-verified Click audit when that audit is available. It labels captured results as captured; opening the page does not run Harbor. Task generation and validation remain CLI workflows.

From the repository root, with Python, Node.js and npm installed:

```sh
cd web
npm ci
npm run build
cd ..
python3 web/server.py
```

Open the loopback address printed by the server. The viewer defaults to a bundled, path-free summary of five captured Click tasks and 21 trials. The summary and the original audit have different SHA-256 values; the summary records the source audit hash. Both are hash checked. If the selected file is unavailable or fails verification, the dashboard reports that no captured evidence is available; it does not fabricate sample values. The viewer is a local prototype, not a hosted or multiuser service.

The optional analysis control requires a prepared work directory and a clean checkout of the pinned Click commit. Set `FORGEBENCH_DASHBOARD_HOME` to an existing writable directory and `FORGEBENCH_CLICK_CHECKOUT` to that checkout before starting the server. These may be on the internal drive; an SSD is not required. The control performs analysis and discovery only, not Harbor validation. Without this setup, captured evidence remains available and analysis is disabled.

To use an authorized local copy of the known audit at another path, start the server with `python3 web/server.py --audit /absolute/path/to/handoff-audit.json`. The file must still match a trusted SHA-256 and pass the evidence checks. This option reads local evidence only; it does not accept a repository URL or execute the file.

The optional evidence question uses an already-running local model; it can select from bounded evidence components but cannot supply scores or execute arbitrary queries. Manual selection works without a model. The interface has not completed full visual and interaction parity review, and adversarial verifier integrity is outside its scope.

### Local demo: load a terminal result

Run the pinned Echo smoke command in a checkout of the public judge release. It prints an output directory and writes `result.json`. In this dashboard, choose **Your run**, then **Load terminal result**, and select that file. This import reads the file in the browser; it does not upload the receipt or run Docker. **Captured audit** stays separate and contains the earlier five-task audit. Imported receipts are structurally checked, not independently authenticated.

For a recording rehearsal, you can load a previously completed verified smoke result; label it as a saved run. This local demo view does not change the public release.
