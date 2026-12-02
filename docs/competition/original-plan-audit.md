# Audit against the pasted ForgeBench discussion

Mapped the original F1–F12 audit, the R1, R1.1 and R1.2 prompts and the later reported results from the 2,165-line discussion supplied on Dec 2. Those passages contain a historical account of a different, uncommitted `fix/verifier-integrity` branch. This checkout is `codex/forgebench-ci-preflight` at `b27e0632025e7d670117e3a82183a87c68fde86b`, descended from `6f7fac8`. That historical branch and its reports are not present locally. Its stated attack results are not evidence of this checkout's behavior.

## Summary

The pinned Click workflow generates five distinct rule-based feature recipes and has controlled Harbor validation evidence. It is useful as a reproducible prototype for the India Track 1 scope. The pasted discussion's trusted verifier architecture and adversarial acceptance criteria are not demonstrated here. Application code executes inside the pytest process whose JUnit output is used to grade both feature and regression cases. Separate Harbor verifier provisioning does not establish an independent test process or protected grading channel. Treat the R1 objective as open for the current checkout.

| Original finding | Current evidence and scope | Remaining work |
|---|---|---|
| F1 Python verifier integrity | `src/forgebench/harbor/templates/test_track1.sh` restores tests into `/app`, executes the suite there and passes JUnit to the grader. The generated Click tests import Click into pytest. | An independent trusted execution and result boundary is not implemented or demonstrated. Avoid integrity claims for hostile submissions. |
| F2 Java verifier integrity | Legacy `test.sh` runs the generated suite command in `/app`; its separation and test restoration are visible, but the R1 architecture from the pasted account is absent. | Java trusted-toolchain and grading isolation remain unverified. |
| F3 network access | The Track 1 exporter writes `no-network` for both agent and verifier. Legacy FlashNotes export records public network mode, and local generation supports internal service networks. | Validate any broader egress claims per profile. Current controlled trials do not establish arbitrary-code containment. |
| F4 claims | The release scope describes the current Click and FlashNotes network modes and their grading limits. Some historical docs describe older runs. | Keep historical evidence labeled and synchronize any release-facing claims. |
| F5 task realism and variety | Five distinct Click behaviors pass the local task gates. They are preauthored recipes anchored to known symbols. | Difficulty and generalization remain uncalibrated; no real-agent outcomes. |
| F6 spec and mutation evidence | Requirements and two generated feature cases per Click package are mapped. Host probes and controlled semantic mutations add evidence. The owner confirmed spec approval, while generated metadata remains pending. | Supplemental probes are outside the scored tests. Mutation scores are a proxy, not proof of correctness. Reconcile release metadata and review preserved requirements. |
| F7 portability and reporting | Portable exporter tests and a clean-source replay exist. Host-specific paths still occur in private notes; the local judge README documents a clean clone. | Judge-host reproduction, release links and any remaining historical path claims need validation. |
| F8 history-informed discovery | Click discovery selects from `click_features.FEATURES`; no history-informed feature nomination was found. Migration history analysis is a separate function. | History-informed discovery remains unimplemented for the requested product vision. |
| F9 build network | Docker dependency images are built from pinned recipes and lockfiles; local sandbox source says image builds have network access. | Arbitrary untrusted builds remain outside the verified scope. Dependency availability and build-time isolation need separate evidence. |
| F10 execution isolation | Local sandbox sets `no-new-privileges`, network and resource settings and bind-mounts workspace and output writable. | A full least-privilege boundary against arbitrary code has not been established. |
| F11 integration coverage and CI | Private GitHub Actions passed at `b27e063` with 170 passed and four skipped. macOS local check passed 173 with one skip. Harbor has separate recorded controlled trials. | Hosted CI does not rerun all Harbor controls. Jenkins, GitLab and Sonar quality gates are not verified by these results. |
| F12 maintainability | Code is split into modules, with substantial files including `tasks/adapters/click.py` and `harbor/exporter.py`. | Maintainability review and refactoring are independent follow-up work. |

## Original R1.1 and R1.2 claims

The pasted discussion reports nine historical tasks, 37 honest negative controls and several attack runs. It also reports a regression-result integrity gap, an unexecuted Java extension case, and a missing PetClinic assertion in that historical migration. These are reported historical claims, not reproduced results here. No exploit creation or reproduction was performed in this audit.

The current original Spring adapter still generates and asserts the `Owner Deleted` flash message at `src/forgebench/tasks/adapters/spring_mvc.py:132` and `:159`, and states it in the spec at `:219`. This verifies the assertion remains in this source, not that a later out-of-process migration preserves it.

The current Click audit covers five local exports and 21 controlled trials. It does not implement or validate the pasted R1.2 acceptance gate for all nine original tasks, protect every grade-contributing test from the application process, or reproduce any exploit outcome. The existing goal prohibits exploit creation or reproduction, so the historical security acceptance suite was not run.

## Functional evidence to carry forward

- The clean-source Click replay and audit tie five exports to 21 trials, zero reported infrastructure errors, and 25 upstream platform skips per trial. Each oracle passed 2,434 scored regression cases and two feature cases. See the SSD `click-final-source.7jrx5jus/handoff-audit.json`.
- The FlashNotes rehearsal is a separate package and Harbor 0.27.0 run, with six trials and 139 cases each. It is not an official Click sample.
- The copied local evidence set and checksum manifest are under SSD `judge-handoff.0popHl`. Raw reports contain local paths and exports retain private-use metadata.
- The private dashboard is a captured read-only result view. It is not a live generator or evidence of real-agent performance.

The goal is strongest when presented as an honest, reproducible controlled task-factory prototype. The supplied discussion describes a broader verifier-integrity program and history-informed product. Those outcomes should not be claimed as complete without the missing implementation and appropriate verification.
