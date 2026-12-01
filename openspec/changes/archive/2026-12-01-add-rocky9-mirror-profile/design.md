# Design

## Context

See `proposal.md` for motivation and scope. `rocky9-systemd-toolchain` is an existing zero-build sandbox toolchain kit pinning `docker.io/rockylinux/rockylinux:9-ubi-init@sha256:99cbe0f114cc4a71cca40a014d690251bb13df65ebc3fb06ff6ec1037e0e1086` (`version: 1.0.0`, `default: false`). Its current `build.sh` uses GNU `realpath -m` and default-umask `mkdir -p`, neither of which satisfies macOS BSD `realpath` or `sandbox-container/setup/common.py:trusted()` when registering mirror profiles.

Three invariants shape this change:
1. **Backwards-compatible enrichment**: Preserve `rocky9-systemd.json` at the repo root, keep `version: "1.0.0"` and `rocky9-systemd-1.0.0.json` unchanged, preserve existing CLI flags (`--recipe-dir`, `--no-register-hint`, `-RecipeDir`), and keep `tests/smoke-systemd.sh` strictly offline and unchanged.
2. **Multi-upstream RPM mirror profile (`mirrors/rocky9.json`)**: Unlike single-upstream language mirror profiles, `rocky9.json` declares three RPM upstreams (`baseos`, `appstream`, `extras` under `https://dl.rockylinux.org/pub/rocky/9/` with `revision: "9-x86_64-1"`). Both installers must copy exact bytes when defaults are used and preserve all three upstreams when customizing `--mirror-name`/`--mirror-default` (or PowerShell equivalents).
3. **Strict `trusted()` and non-default mirror selection**: Because `rocky9-systemd` is an image-only recipe (`default: false`), adding `"registries": ["rocky9"]` documents the companion profile in `/toolchains/toolchains.md`, while actual session activation requires `--mirror-default` (`-MirrorDefault`) or workspace `.sandbox-mirrors.json`. On Unix, `build.sh` must validate all existing ancestors and create the output directory with `0700` so `--container-mirror add` succeeds.

## Goals / Non-Goals

**Goals:**
- Ship `mirrors/rocky9.json` matching `sandbox-container` mirror schema 1 (`baseos`, `appstream`, `extras`).
- Add `"registries": ["rocky9"]` and a concise standalone mirror note (`<= 300` chars) to `rocky9-systemd.json`.
- Upgrade `build.sh` (using `python3 -I` for portable path resolution, `trusted()` ancestor validation, `0700` dir creation, atomic `0644` writes, and separate toolchain/mirror hints) and `build.ps1` (PS 5.1 & 7 compatible, multi-upstream `Format-MirrorProfileJson`, LF UTF-8 no-BOM atomic writes, `-MirrorName`, `-MirrorDefault`, `-NoRegisterHint`).
- Add `tests/smoke-dnf-mirror.sh` (verifying local mirror `repomd.xml`, `dnf` `gpgcheck=1` install, and `--network=none` isolation) and host automated test suites (`tests/test_build_sh.py` with real `sandbox-container` cross-validation, and `tests/build_ps1_tests.ps1`).
- Update `README.md` with full Rocky Linux 9 mirror registration, activation, `dnf` `gpgcheck=1`, and test documentation.

**Non-Goals:**
- Changing the pinned Rocky Linux 9 image digest or adding an `aarch64` image/RPM variant in this change.
- Modifying `tests/smoke-systemd.sh` (stays strictly offline).
- Modifying `sandbox-container` or sibling wrappers (Phase 2 removes `setup/mirror-catalog/rocky9.json` from `sandbox-container`).
- Auto-registering toolchains or mirror profiles from `build.sh` or `build.ps1`.

## Decisions

### 1. Recipe metadata update without breaking installed filename
- **Choice**: Add `"registries": ["rocky9"]` and a 3rd note (`"In mirror or provider mode, enable Rocky Linux 9 DNF downloads with --container-mirror add <file> (for example rocky9-mirror-9-x86_64-1.json from rocky9-systemd-toolchain) and select it via default or .sandbox-mirrors.json."`, 223 chars `<= 300`) to `rocky9-systemd.json`, keeping `version: "1.0.0"` and the existing image digest.
- **Alternatives considered**: Moving `rocky9-systemd.json` into a `recipes/` subfolder (rejected to avoid breaking existing docs, scripts, and references in this repository).

### 2. Multi-upstream `Format-MirrorProfileJson` in `build.ps1`
- **Choice**: Copy `mirrors/rocky9.json` verbatim when `-MirrorName` is `rocky9` and `-MirrorDefault` is not set. When customized, validate every upstream in `upstreams` (`id`, `ecosystem`, `base_url`, and optional `artifact_bases`) and serialize the full array in 2-space indented LF UTF-8 no-BOM JSON, enforcing the 64 KiB `MAX_PROFILE` limit.
- **Alternatives considered**: Hardcoding the three Rocky 9 URLs in `build.ps1` (rejected so future RPM upstream updates in `mirrors/rocky9.json` propagate automatically).

### 3. Replacing GNU `realpath -m` in `build.sh` with `python3 -I`
- **Choice**: Move path normalization, kit-containment check, `trusted()` ancestor check, JSON validation, `0700` dir creation, atomic `mkstemp` + `0644` + `os.replace`, and shell-quoted hint printing into the `python3 -I` block already required by `build.sh`.
- **Alternatives considered**: Keeping Bash `realpath -m` + `mktemp` + `cp`/`mv` (rejected because `realpath -m` fails on macOS and default-umask `mkdir -p` violates `trusted()` under `umask 0002`).

### 4. Mirror smoke test (`tests/smoke-dnf-mirror.sh`)
- **Choice**: Mirror the verified Rocky 9 DNF check from `sandbox-container/tools/mirror-validate.sh`: check `podman info` rootless and image presence, probe `http://127.0.0.1:18081/mirror/<profile>/baseos/repodata/repomd.xml` via `python3` (`http.client`), run a disposable `--pull=never --network=host` container installing `[package]` (default `tree`) via `dnf` with `--disablerepo='*'`, `--repofrompath` for `baseos` and `appstream`, `gpgcheck=1`, and `file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9`, confirm `rpm -q "$pkg"`, run a `--network=none` negative check confirming `dnf makecache` fails, and clean up containers via trap. Allow overriding profile name with `ROCKY9_MIRROR_PROFILE` (default `rocky9`).
- **Alternatives considered**: Booting systemd inside `tests/smoke-dnf-mirror.sh` (rejected because `tests/smoke-systemd.sh` already tests systemd boot offline, while using `--entrypoint /bin/sh` lets `smoke-dnf-mirror.sh` verify DNF + GPG + mirror isolation even on hosts without systemd cgroup delegation).

## Risks / Trade-offs

- **[Existing `0775` `~/.config/rocky9-systemd-toolchain` from earlier `build.sh` runs]** → Previous `build.sh` ran `mkdir -p` without `chmod 0700`. Mitigation: `build.sh`'s `check_trusted_dir` detects `mode & 0o022` and prints the exact `chmod 700 <dir>` command before writing, matching `sandbox-container/setup/mirrors.py`.
- **[Image-only toolchain does not auto-select mirror profiles]** → Operators might expect `registries: ["rocky9"]` to auto-activate the mirror. Mitigation: document `.sandbox-mirrors.json` and `--mirror-default` (`-MirrorDefault`) explicitly in `README.md`, `build.sh`/`build.ps1` hints, and `tests/smoke-dnf-mirror.sh` error diagnostics.
- **[Windows PowerShell 5.1/7 execution unavailable in this Linux container]** → Mitigation: keep `build.ps1` and `tests/build_ps1_tests.ps1` strictly aligned with PS 5.1 syntax and PSScriptAnalyzer rules, verify via static audit, and track real Windows host execution in `tasks.md` follow-up.
