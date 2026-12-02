# CI evidence

Candidate commit `b27e0632025e7d670117e3a82183a87c68fde86b` is on the private `codex/forgebench-ci-preflight` branch. The existing private `master` remains at `8d77f9b4137a747c03af1acdb98324c81767e395`.

- On macOS ARM64, a fresh Python 3.13 environment ran `scripts/ci-check.sh`: 173 passed, one missing-fixture skip, and the wheel built. The private log is `/Volumes/ForgeBenchRuns/runs/forgebench-ci-local-retry.log`. The first attempt failed because the existing virtual environment lacked pip.
- GitHub Actions ran the shared command on Ubuntu at the candidate SHA. The job passed, with 170 passed and four skipped, and built a wheel. [Private run](https://github.com/somuai/ForgeBench/actions/runs/46936614882)
- Jenkins and GitLab configuration exists. No Jenkins or GitLab runner was available in the local environment at the time of the check. The configurations have not been run on those platforms.
- No SonarQube scanner or service was found locally. A Sonar scan and quality-gate outcome remain unverified.
- The GitHub test result is distinct from the Click Harbor trials. See the private local audit for the five package results.
