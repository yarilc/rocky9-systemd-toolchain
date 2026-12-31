# Validation record

## align-node-rocky9-rust-kits-docs (2026-12-31)

Maintenance documentation, comment and validation-record alignment on branch
`align-node-rocky9-rust-kits-docs`. No OpenSpec change, pin, recipe, mirror
profile, `VERSION` (`1.1.0`) or release archive file list changed.

### Environment

- Linux `aarch64`, Python 3.11.2, rootless Podman without network for the
  test containers.
- Host unit tests ran in a fresh private `0700` directory under the workspace
  `.scratch/<topic>/`, with `TMPDIR`, `HULL_TEST_TMPDIR`, the kit's
  `*_TOOLCHAIN_TEST_TMPDIR` variable, and `HULL_REFERENCE_DIR=<workspace>/hull`.
- PowerShell tests ran offline in `localhost/powershell:1.1.0` (PowerShell
  7.6.11, non-root `ubuntu` user, read-only kit, private `0700` tmpfs subdir);
  PSScriptAnalyzer 1.25.0 ran through `hull/tools/powershell.sh` with
  `HULL_POWERSHELL_IMAGE=localhost/powershell:1.1.0`.
- The test suites ran from prepared scripts that each wrote their own log;
  every result below was checked directly against its log.

### Changes

- `build.sh`: `check_trusted_dir` docstring names `hull/setup/common.py:trusted()`.
- `README.md`: lead names the seven Hull products (where applicable); macOS
  and Windows wording replaces Podman Desktop with Homebrew `podman` and
  `podman.exe` on `PATH` with WSL; Windows-only `--hull-install` removed from
  macOS prerequisites; macOS CA wording states that `--hull-setup` imports
  macOS CAs into `hull`; machine prerequisites no longer ask for a running
  machine; `--hull-install` added to Windows prerequisites, `tests\build_ps1_tests.ps1` on both Windows test lines (with a `pwsh` note for Linux/macOS), and `tests/smoke-systemd.sh` and `tests/smoke-dnf-mirror.sh` read `VERSION` dynamically in their missing-image diagnostics.
- `CHANGELOG.md`: two `### Changed` and three new `### Fixed` bullets under `## [Unreleased]` (keeping the three existing `### Fixed` bullets).
- `docs/validation.md`: this section, the `kit-ref-9` adoption section (noting
  `kit-ref-7` and `kit-ref-8`), `Release v1.1.0 (2026-12-21)` publication facts,
  closed follow-ups, and sections ordered newest first.

### Verification

| Check | Result |
| --- | --- |
| Unit suite (`unittest discover -s tests -v`) | `Ran 32 tests in 4.906s`, `FAILED (failures=2)` — exact parity with the 2 known `aarch64` default-arch failures on `main` (`SandboxCrossValidationTests.test_installed_files_pass_sandbox_container_validation` and `SmokeScriptTests.test_smoke_dnf_mirror_passes_default_and_custom_package_and_cleans_up`), temp dir empty. |
| `tests/build_ps1_tests.ps1` offline in `localhost/powershell:1.1.0` | Pass: `Summary: 11 passed, 0 failed`. |
| PSScriptAnalyzer 1.25.0 (`hull/tools/powershell.sh`) | Pass: exit 0, no findings. |
| `bash -n build.sh tests/smoke-*.sh` | Pass: exit 0; smoke scripts remain executable. |
| `package_kit.py --check-version`, `--check-tag v1.1.0`, dry run + `sha256sum -c` | Pass: `rocky9-systemd-toolchain 1.1.0`, `v1.1.0`, 10 files, both archives `OK`. |
| `legacy-names.py .`, `parity.py check block`, `update-check.py inventory` | Pass: exit 0; no legacy names; `block: aligned` and `claude: aligned`; empty "Inventory gaps" and "Copies that differ". |
| `git diff --check main` and scope check | Pass: exit 0; protected files untouched; `1.1.0` changelog notes unchanged. |
| `privacy.py staged` and `privacy.py check --ref HEAD` | Pass: exit 0 before and after committing. |
| Record privacy check | No workstation path, personal detail or model name. |

### Unavailable in this session

- **ShellCheck image:** the pinned ShellCheck 0.12.0 image is not cached
  locally and tests ran offline; `bash -n build.sh tests/smoke-*.sh` passed
  instead.
- **Windows PowerShell 5.1, recreated Podman Machine on macOS/Windows, and
  hosted CI on `x86_64`:** require a Windows/macOS host or a push.

### Follow-up

- Review and merge locally into `main` when ready; push only when the
  maintainer asks.

## kit-ref-9 adoption and hull rename (2026-12-30)

Maintenance update on branch `adopt-kit-ref-9-and-sync-hull-rename` (edit
commit `a0c681f`, merged into `main` as `7630266` on
2026-12-30). It follows the monorepo's rename from `hull-core` to `hull`.
Earlier shared-file updates were `kit-ref-7` (commit `fc39340`,
merged into `main` as `9219fc3` on 2026-12-22) and `kit-ref-8`
(commit `54d5732`, 2026-12-26).

### Changes

- `kit-ref-9` (`a0c681f`, `git show --stat`: 7 files, 66 insertions, 36 deletions: `.github/scripts/package_kit.py`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `AGENTS.md`, `README.md`, `tests/test_build_sh.py` and `tests/test_reference_copy.py`):
  propagated `kit-ref-9` (`hull` commit `ca79dca2`), synced the `AGENTS.md` family workspace block, updated the `README.md` links and sibling `hull` lookups, and made `tests/test_build_sh.py` assemble `hull-core` in temporary storage for the monorepo cross-validation tests.
- `kit-ref-8` (`54d5732`, `git show --stat`: 2 files, 5 insertions,
  3 deletions): `.github/scripts/privacy.py` and `tests/test_reference_copy.py`.
- `kit-ref-7` (`fc39340`, `git show --stat`: 2 files, 10 insertions,
  4 deletions): `.github/scripts/privacy.py` and `tests/test_reference_copy.py`.

### Verification

This record holds no check results of these adoptions. The commit message of
`a0c681f` summarizes the checks that ran for `kit-ref-9`:

- `tests/test_reference_copy.py`: `Ran 2 tests`, OK (0 skips).
- Unit suite: `Ran 32 tests`, `FAILED (failures=2)`: both are the pre-existing `aarch64` `x86_64`-digest mismatches (`SandboxCrossValidationTests` and `test_smoke_dnf_mirror_passes_default_and_custom_package_and_cleans_up`).
- `package_kit.py --check-version` and `git diff --check main`: exit 0.

### Follow-up

- `hull`'s shared memory records the eleven toolchain kits pushed at
  `kit-ref-9`. This record holds no hosted CI result for those pushes.

## align-image-and-openspec-kits-scripts-docs-and-specs (2026-12-27)

### Environment

- Linux `aarch64`, Python 3.11.2, OpenSpec 2.4.1, rootless Podman without network for the test containers.
- Host unit tests ran in a fresh private `0700` directory under the workspace `.scratch/<topic>/`, with `TMPDIR`, `HULL_TEST_TMPDIR`, `ROCKY9_TOOLCHAIN_TEST_TMPDIR` and `HULL_REFERENCE_DIR=<workspace>/hull-core`.
- PowerShell tests ran offline in `localhost/powershell:1.1.0` (PowerShell 7.6.11, non-root user, read-only kit, private tmpfs); PSScriptAnalyzer 1.25.0 ran through `hull-core/tools/powershell.sh`.

### Changes

- `build.sh` and `build.ps1`: the wrapper list names the seven wrappers in README order.
- `README.md`: the Operators introduction gives the library locations; the Windows CA prerequisites offer host CA trust first and name `hull` in the manual commands; the Windows and macOS recreation notes describe the restored pinned image, the saved recipe and the surviving `rocky9` mirror profile.
- `CHANGELOG.md`: three `### Fixed` entries under `## [Unreleased]`.
- `tests/test_build_sh.py` and `tests/build_ps1_tests.ps1`: wrapper-list assertions and the `ReadmeTests` recreation test.
- `docs/validation.md`: this record.

### Verification

| Check | Result |
| --- | --- |
| Task 1.1 baseline on `main` | `tests/test_build_sh.py`: `Ran 27 tests`, `FAILED (failures=2)`; `test_reference_copy.py`: `2` OK; `test_release.py`: `2` OK; PowerShell: `Summary: 11 passed, 0 failed`. Known `aarch64` default-arch failures, identical after the edits: `SandboxCrossValidationTests.test_installed_files_pass_sandbox_container_validation` and `SmokeScriptTests.test_smoke_dnf_mirror_passes_default_and_custom_package_and_cleans_up`. |
| Task 2.1 red: wrapper-list Python assertions | `tests/test_build_sh.py`: `Ran 27 tests`, `FAILED (failures=3)`; the new assertion failed in `test_default_install_creates_0700_dir_and_separate_registration_hints` alongside the two known failures. |
| Task 2.2 red: wrapper-list PowerShell assertions | `Summary: 10 passed, 1 failed`; `Default install writes exact recipe and mirror files and separate commands` failed with `registration hint does not name all seven Hull wrappers`. |
| Task 2.3 green: wrapper list in both scripts | `tests/test_build_sh.py`: `Ran 27 tests`, `FAILED (failures=2)` (the same known failures only); PowerShell: `Summary: 11 passed, 0 failed`; `grep -c hull-opal` reported 1 in each script; `bash -n build.sh` exit 0; PSScriptAnalyzer 1.25.0 exit 0 with 0 findings. |
| Task 3.1 red: README reconstruction test | `tests/test_build_sh.py`: `Ran 28 tests`, `FAILED (failures=13)`; the 11 new README assertions failed alongside the two known failures. |
| Task 3.2 green: README edits | `tests/test_build_sh.py`: `Ran 28 tests`, `FAILED (failures=2)` (the same 2 known failures only); Markdown check on `README.md`: `checked 1 files; problems 0`. |
| Task 4.1: changelog and release metadata | `package_kit.py --check-version` printed `rocky9-systemd-toolchain 1.1.0`; `--extract-notes 1.1.0` matched the unchanged `1.1.0` notes; `test_release.py`: `Ran 2 tests`, `OK`; `git diff main -- CHANGELOG.md` adds only the `### Fixed` entries between `## [Unreleased]` and `## [1.1.0]`. |
| Task 5.1: full checks on the branch | Host suite: `tests/test_build_sh.py` `Ran 28 tests`, `FAILED (failures=2)` (the same known 2 failures); `test_reference_copy.py` `2` OK; `test_release.py` `2` OK; temp directory empty. PowerShell: `Summary: 11 passed, 0 failed`; PSScriptAnalyzer 0 findings; `bash -n build.sh` exit 0. |
| Task 5.2: `package_kit.py` checks and dry run | `--check-version` printed `rocky9-systemd-toolchain 1.1.0`; `--check-tag v1.1.0` printed `rocky9-systemd-toolchain v1.1.0`; `--extract-notes 1.1.0` matched the unchanged notes; dry run printed `Packaged rocky9-systemd-toolchain-v1.1.0.tar.gz and rocky9-systemd-toolchain-v1.1.0.zip (10 files)`; `sha256sum -c SHA256SUMS` reported both `OK`. Dry-run digests: tar `b6eb4c13102164306874fcf3656a6e9e11bf081724f43e820c74b966958dc2cf`, zip `df4bde21c1fdc52ebb45b2306c697d68d11b9855a09743125997787e2327f398`. |
| Task 5.3: scope | `git diff --exit-code main -- VERSION recipes/ mirrors/ .github/ release.json release-smoke.json tests/smoke-dnf-mirror.sh tests/smoke-systemd.sh` exited 0; `git diff --stat main` lists only `build.sh`, `build.ps1`, `README.md`, `CHANGELOG.md`, `docs/validation.md`, `tests/test_build_sh.py`, `tests/build_ps1_tests.ps1` and the change directory. |
| Task 5.4: text and inventory checks | `git diff --check main` exit 0; CRLF/BOM scan on changed files reported 0 problems; Markdown check on `README.md`, `CHANGELOG.md`, `AGENTS.md` and `docs/validation.md`: `checked 4 files; problems 0`; `legacy-names.py` exit 0 with no output; `update-check.py inventory --repo rocky9-systemd-toolchain` exit 0 with empty `Inventory gaps` and `Copies that differ`. |
| Task 5.5: OpenSpec validation and archive simulation | `openspec validate align-image-and-openspec-kits-scripts-docs-and-specs --strict`: valid, exit 0; `openspec validate --all --strict`: `Totals: 2 passed, 0 failed (2 items)`, 0 errors and 0 warnings; scratch archive applied `+ 5 added, ~ 2 modified`; post-archive `openspec validate --all --strict`: `Totals: 1 passed, 0 failed (1 items)`, 0 errors and 0 warnings. |
| Record privacy check | The new validation record contains no workstation path, personal detail or model name; the Markdown check passed on it. |
| Task 5.7: privacy checks | `python3 -I .github/scripts/privacy.py staged` exit 0 before each commit; `python3 -I .github/scripts/privacy.py check --ref refs/heads/align-image-and-openspec-kits-scripts-docs-and-specs` exit 0 on implementation commit `d71f7c2e43900dcbaa51cb1b0503f0888cf9e56b` and on the final record commit. |

### Unavailable in this session

- **ShellCheck image:** the pinned image `docker.io/koalaman/shellcheck@sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514` is not present in the session engine (`podman image exists` exited 1); `bash -n build.sh` passed instead.
- **markdownlint:** markdownlint is not installed in this session; the relative-link, anchor and GFM table-cell check replaced it and found no problem.
- **Live image builds and Hull session smoke tests:** no live image build or live Hull session with a registered kit is available in this session; the images, recipes and smoke scripts were not changed.
- **Windows PowerShell 5.1, the Windows read-only attribute and a Podman Machine recreation:** these checks need a Windows host, Windows PowerShell 5.1 and a recreated Podman Machine on Windows or macOS; the Linux run covers only the non-Windows paths.

### Follow-up

Done since this section was written: the change was archived (`d3474de`), merged locally into `main` (`9d6d487`) on 2026-12-27, and pushed with `kit-ref-9` (see "kit-ref-9 adoption and hull rename"). The bullets below were open when this section was written.

- Merge the branch locally into `main`; push only when the user asks, then confirm hosted CI `verify` on `x86_64`.
- Archive the change after review, and verify `openspec validate --all --strict` on the archived result.

## Release v1.1.0 (2026-12-21)

Release candidate preparation on branch `prepare-v1.1.0` (edit commit
`82792c1`). The previous pin refresh on `main` (`cf6d70bc8838`) passed hosted
GitHub Actions `ci.yml` (`verify`, run `50848687416`, attempt 1), including
the `x86_64` host unit tests.

### Changes

- Bumped `VERSION` from `1.0.0` to `1.1.0`, promoted `## [Unreleased]` in
  `CHANGELOG.md` to `## [1.1.0] - 2026-12-21` with pinned components, and
  updated `recipes/rocky9-systemd.{x86_64,aarch64}.json`, `README.md`,
  `tests/smoke-systemd.sh`, `tests/smoke-dnf-mirror.sh`,
  `tests/test_build_sh.py`, and `tests/build_ps1_tests.ps1` to `1.1.0`.
- Updated `openspec/specs/rocky9-systemd-toolchain/spec.md` in place at lines
  37, 41, and 45 (`rocky9-systemd-1.0.0.json` -> `rocky9-systemd-1.1.0.json`).
- Left `release-smoke.json` unchanged pending operator smoke runs on `x86_64`
  and `aarch64` against the merged candidate commit.

### Verification

Unit tests and metadata/packaging checks ran in `Gemini Hydrogen` subagents
from prepared scripts with separate scratch directories and logs; every result
was verified directly against its log.

| Check | Result |
| --- | --- |
| `package_kit.py --check-version`, `--check-tag v1.1.0`, `--extract-notes 1.1.0`, `--report-smoke` | Pass (`rocky9-systemd-toolchain 1.1.0`, `v1.1.0`; `--report-smoke` notes `release-smoke.json` does not yet record `1.1.0`) |
| Reproducible packaging dry-run (`v1.1.0` x2 + `sha256sum -c` + `cmp SHA256SUMS`, 10 files) | Pass |
| `hull-core/setup/toolchains.py load_recipe` on `recipes/rocky9-systemd.{x86_64,aarch64}.json` | Pass (`version: 1.1.0`, pinned Dec 13 digests) |
| `test_reference_copy.py` (2), `test_release.py` (2, including `test_recipe_versions_match`) | Pass |
| `test_build_sh.py` | 25 passed; 2 known `aarch64`-host default-arch failures (covered by `x86_64` hosted CI) |
| `hull-core/tools/shellcheck.sh` (ShellCheck 0.12.0, warning level) | Pass: 0 findings |
| PSScriptAnalyzer 1.25.0 (0 findings) and `tests/build_ps1_tests.ps1` (PowerShell 7.6.11 on Linux) | Pass: 11 passed, 0 failed |
| `openspec validate --all --strict`, `legacy-names.py`, CRLF check, `git diff --check`, `privacy.py` | Pass |

### Publication

Facts of `hull`'s record "Kit release v1.1.0 (2026-12-21)" in `docs/validation/archive/hull-core.md` (on `kit-ref-6`, `cff7736`):

- **Candidate:** `039a714b4134`, the commit that the operator smoke ran on.
- **Tagged commit:** `38d2314f4a22`, the merge of `release-smoke.json`, the only file changed after the candidate.
- **Smoke:** on 2026-12-21 the operator confirmed every required offline smoke test and optional mirror smoke test of the ten updated toolchains, this kit included, on `x86_64` (Windows 11 with WSL, Podman Machine) and `aarch64` (Apple Silicon macOS, Podman Machine) under Hull `v1.2.0`.
- **Hosted CI:** `ci.yml` on the tagged commit, run `50903623357` (`verify`, attempt 1).
- **Release:** `release.yml` run `50904488025` (attempt 1) published [v1.1.0](https://github.com/yarilc/rocky9-systemd-toolchain/releases/tag/v1.1.0) with 10 files.
- **Published assets:** the session checked the asset names, the tag, the release notes, the checksums and a byte-identical rebuild on 2026-12-21; the operator then verified the attestation signatures with `tools/verify-published-release.py --kit v1.1.0` for all ten kits.

### Follow-up

Done on 2026-12-21: the operator smoke runs, the `release-smoke.json` record, the push, hosted CI and the `v1.1.0` tag (see "Publication"). The bullets below were open when this section was written.

- Merged locally into `main`, awaiting push and hosted CI `verify` on the
  candidate commit.
- Operator smoke runs on `x86_64` and `aarch64` (`tests/smoke-systemd.sh`
  under Hull `v1.2.0`), then record only `release-smoke.json`, push, verify
  CI, and tag `v1.1.0`.
## Kit pin refresh (2026-12-21)

Maintenance update on branch `refresh-kit-pins` (edit commit `ad90241`),
applying the admitted Rocky Linux 9 `ubi-init` image refresh from the
family-wide "Kit update check (2026-12-21)" in `hull-core` `docs/validation.md`.
Removed the superseded OpenSpec plan
`openspec/changes/refresh-rocky-systemd-images` per `define-two-cycle-process`.

### Environment

- Hull session on Linux `aarch64` (Debian 12 runtime image), Python 3.11.2,
  OpenSpec 2.3.0, and a TCP Podman service used to compare the installed RPM
  inventory across the pinned and candidate Rocky images.
- PowerShell checks ran offline in `localhost/powershell:1.0.0` (PowerShell
  7.6.11 LTS, PSScriptAnalyzer 1.25.0).
- ShellCheck 0.12.0 ran offline via `hull-core/tools/shellcheck.sh`
  (`docker.io/koalaman/shellcheck@sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514`,
  `linux/amd64` under emulation).

### Admission

Check time: `2026-12-21T16:19Z` (36-hour threshold: `2026-12-20T04:19Z`).

| Input | Previous pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| `docker.io/rockylinux/rockylinux:9-ubi-init` (`recipes/rocky9-systemd.{x86_64,aarch64}.json`) | `x86_64` `sha256:3e35859042c5`, `aarch64` `sha256:3ac11d4ef367` | 2026-12-13 build (index `64a737ce96c4`: amd64 `0e02ee0d2051` 12-13T14:12:28Z, arm64 `583f3198533d` 12-13T14:13:29Z); 2026-12-20 build (index `e24bdae399e3`: amd64 `74bdd96082e5` 12-20T05:56:16Z, arm64 `c4d308ca5b38` 12-20T05:57:14Z; Docker Hub) | 2026-12-20 build (`e24bdae399e3`): under 36 hours at check time; RLSA feeds (Apollo v2 and errata v3) read and full `rpm -qa` diff between `3ac11d4ef367` and `c4d308ca5b38` verified 161 identical RPMs (zero package changes, no emergency) | admit 2026-12-13 build (`x86_64` `sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d`, `aarch64` `sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25`) | `e24bdae399e3` (`74bdd96082e5` / `c4d308ca5b38`) at `2026-12-21T17:57Z` |
| Rocky 9 mirror revision (`mirrors/rocky9.{x86_64,aarch64}.json`) | `9-<arch>-1` | not an upstream release (live Rocky 9 mirrors) | none | nothing to admit | none |

### Main spec lines updated in place

`openspec/specs/rocky9-systemd-toolchain/spec.md`:

- Line 30: `aarch64` `rockylinux:9-ubi-init` digest `sha256:3ac11d4ef367…` -> `sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25`.

### Verification

Unit tests ran in a `Gemini Hydrogen` subagent from a prepared script with its
own scratch directory and log; the report was verified directly against the
log.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -v -s tests -p test_reference_copy.py` | Pass: 2 tests, OK |
| `python3 -B -m unittest discover -v -s tests -p test_release.py` | Pass: 2 tests, OK |
| `python3 -B -m unittest discover -v -s tests -p test_build_sh.py` | 25 passed; 2 known `aarch64`-host failures expecting default `x86_64` Rocky digest when `--arch` is omitted (matching `kit-ref-6`) |
| `hull-core/tools/shellcheck.sh` (ShellCheck 0.12.0, warning level) | Pass: 0 findings |
| PSScriptAnalyzer 1.25.0 (warning/error) on `build.ps1` and `tests/build_ps1_tests.ps1` | Pass: 0 findings |
| `tests/build_ps1_tests.ps1` (PowerShell 7.6.11 on Linux) | Pass: 11 passed, 0 failed |
| `openspec validate --all --strict` | Pass: 1 passed, 0 failed |
| Reproducible packaging dry-run (`package_kit.py` twice + `sha256sum -c` + `cmp SHA256SUMS`), `--check-version`, `--check-tag` | Pass |
| `legacy-names.py`, CRLF check, `git diff --cached --check`, `privacy.py identity`, `privacy.py staged` | Pass |

### Unavailable in this session

- **`x86_64` host unit tests, Windows PowerShell 5.1, and host `--hull-toolchain add` / nested systemd smoke:**
  session is `aarch64` without a Windows host or host wrapper CLI. Hosted
  GitHub Actions `verify` on `ubuntu-24.04` covers the `x86_64` default-arch
  cases in `test_build_sh.py`.

### Follow-up

Done since this section was written: the refresh shipped in `v1.1.0` (see "Release v1.1.0"). The bullets below were open when this section was written.

- Merged locally into `main`, awaiting push by the user and confirmation of
  hosted CI `verify` on the pushed commit.
- Pending candidate `9-ubi-init` `e24bdae399e3` (`74bdd96082e5` / `c4d308ca5b38`)
  reaches 36 hours at `2026-12-21T17:57Z` (161 identical RPMs).
- Candidate `v1.1.0` packaging and operator smokes on `x86_64` and `aarch64`
  when the user starts the next kit release.
