# Change Proposal: Add `aarch64` Support and macOS Apple Silicon Workflow

## Why

`rocky9-systemd-toolchain` currently publishes only a single `x86_64` image recipe (`rocky9-systemd.json`) and a single `x86_64` RPM mirror profile (`mirrors/rocky9.json`), with no `--arch`/`-Arch` selector in `build.sh`/`build.ps1` and no architecture detection in the smoke tests. Apple Silicon Macs (`arm64` / `aarch64` Podman Machine) and `aarch64` Linux hosts cannot register or test native Rocky Linux 9 systemd targets and RPM mirrors.

## What Changes

- Organize recipes under `recipes/rocky9-systemd.x86_64.json` and `recipes/rocky9-systemd.aarch64.json` (removing root `rocky9-systemd.json`), pinning verified single-arch digests of `docker.io/rockylinux/rockylinux:9-ubi-init` for both architectures.
- Organize companion RPM mirror profiles under `mirrors/rocky9.x86_64.json` (`revision: "9-x86_64-1"`) and `mirrors/rocky9.aarch64.json` (`revision: "9-aarch64-1"`, `BaseOS`, `AppStream`, and `extras` under `aarch64/os/`, removing single-arch `mirrors/rocky9.json`).
- Add `--arch` (`build.sh`) and `-Arch` (`build.ps1`) architecture auto-detection and normalization (`amd64`/`x64` -> `x86_64`, `arm64` -> `aarch64`), failing cleanly before writing when an unsupported architecture is requested.
- Update `tests/smoke-systemd.sh` and `tests/smoke-dnf-mirror.sh` to select `recipes/rocky9-systemd.<arch>.json` from `uname -m`.
- Update `README.md` with an architecture status table, `--arch`/`-Arch` options, both pinned digests, and a native macOS Apple Silicon Podman Machine (Model B, `sandbox-ref-47+` / `sandbox-ref-48+`) section.
- Update `tests/test_build_sh.py` (including dual-arch `sandbox-container` cross-validation and `aarch64` smoke script verification) and `tests/build_ps1_tests.ps1`.

## Impact

- **Consistent kit layout**: aligns `rocky9-systemd-toolchain` with the `recipes/<tool>.<arch>.json` and `--arch`/`-Arch` convention used across all zero-build toolchain kits.
- **No external regressions**: verified via git grep across all sibling repositories that no external wrapper or kit references `rocky9-systemd.json` or `mirrors/rocky9.json` directly.
- **Backward-compatible outputs on `x86_64`**: `./build.sh` and `.\build.ps1` continue writing `rocky9-systemd-1.0.0.json` and `rocky9-mirror-9-x86_64-1.json` on `x86_64` hosts; on `aarch64` they write `rocky9-systemd-1.0.0.json` and `rocky9-mirror-9-aarch64-1.json`.
