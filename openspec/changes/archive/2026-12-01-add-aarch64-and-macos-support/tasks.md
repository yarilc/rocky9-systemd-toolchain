# Tasks

## 1. Recipes & Mirror Profiles
- [x] 1.1 Create `recipes/rocky9-systemd.x86_64.json` and `recipes/rocky9-systemd.aarch64.json` (schema 2, LF, UTF-8 without BOM) with verified OCI digests and remove root `rocky9-systemd.json`.
- [x] 1.2 Create `mirrors/rocky9.x86_64.json` and `mirrors/rocky9.aarch64.json` (schema 1, LF, UTF-8 without BOM) with verified `BaseOS`/`AppStream`/`extras` URLs and remove `mirrors/rocky9.json`.

## 2. Installers & Smoke Scripts
- [x] 2.1 Update `build.sh` to support `--arch` auto-detection/normalization and load `recipes/rocky9-systemd.<arch>.json` + `mirrors/rocky9.<arch>.json`.
- [x] 2.2 Update `build.ps1` to support `-Arch` auto-detection/normalization and load `recipes\rocky9-systemd.<arch>.json` + `mirrors\rocky9.<arch>.json`.
- [x] 2.3 Update `tests/smoke-systemd.sh` and `tests/smoke-dnf-mirror.sh` to select `recipes/rocky9-systemd.<arch>.json` from `uname -m`.

## 3. Documentation & Tests
- [x] 3.1 Update `README.md` with architecture status table, `--arch`/`-Arch`, both pinned image digests, and macOS Apple Silicon Podman Machine (Model B, `sandbox-ref-47+` / `sandbox-ref-48+`) section.
- [x] 3.2 Update `tests/test_build_sh.py` and `tests/build_ps1_tests.ps1` for dual-arch recipes, dual-arch mirrors, `--arch`/`-Arch` normalization/rejection, dual-arch `sandbox-container` cross-validation, and `aarch64` smoke test coverage.

## 4. Verification
- [x] 4.1 Validate OpenSpec change strictly (`openspec validate add-aarch64-and-macos-support --strict`).
- [x] 4.2 Run `tests/test_build_sh.py` in `localhost/docgen:1.0.0` with `SANDBOX_CONTAINER_DIR=/sandbox`, run ShellCheck 0.11.0 on `build.sh`, `tests/smoke-systemd.sh`, and `tests/smoke-dnf-mirror.sh`, and run `git diff --check`.
- [x] 4.3 Follow-up after closure: run `tests/build_ps1_tests.ps1` on Windows PowerShell 5.1/7 and run `tests/smoke-systemd.sh` + `tests/smoke-dnf-mirror.sh` on a real Apple Silicon macOS Podman Machine. (closed 2026-12-13: superseded by the v1.0.0 release smoke runs on macOS Apple Silicon and Windows 11 x86_64)
