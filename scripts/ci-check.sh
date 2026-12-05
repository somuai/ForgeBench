#!/bin/sh
set -eu
python -m pip install -e ".[dev]"
python -m pytest -ra -m "not network"
python -m pip wheel --no-deps --wheel-dir "${CI_ARTIFACT_DIR:-/tmp/forgebench-ci-wheel}" .
