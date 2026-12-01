# Proposal

## Why

The Rocky Linux 9 RPM dependency mirror profile (`rocky9.json`, covering `baseos`, `appstream`, and `extras` on `dl.rockylinux.org`) currently lives in `sandbox-container/setup/mirror-catalog/` instead of alongside the `rocky9-systemd` target kit that uses it. Moving the companion RPM mirror profile into `rocky9-systemd-toolchain` keeps the Rocky Linux 9 image recipe and its DNF mirror configuration versioned together, aligns this kit with the standalone language toolchain kits, and prepares for removing the bundled catalog from `sandbox-container`.

## What Changes

- Publish the reviewed schema 1 Rocky Linux 9 RPM dependency mirror profile at `mirrors/rocky9.json` (`name: "rocky9"`, `revision: "9-x86_64-1"`, `default: false`, 3 RPM upstreams: `baseos`, `appstream`, and `extras` under `https://dl.rockylinux.org/pub/rocky/9/`), with no LAN exceptions or credentials.
- Update `rocky9-systemd.json` to declare `"registries": ["rocky9"]` and add a concise note (`<= 300` chars) pointing operators to optional `--container-mirror add <file>` and workspace `.sandbox-mirrors.json` selection, while keeping the pinned `rockylinux:9-ubi-init` OCI digest and version `1.0.0` unchanged.
- Upgrade `build.sh` (Linux, standalone WSL2, macOS) and `build.ps1` (Windows PowerShell 5.1 and 7) to install both `rocky9-systemd-1.0.0.json` and `rocky9-mirror-9-x86_64-1.json` atomically outside the kit, adding `--mirror-name`/`-MirrorName`, `--mirror-default`/`-MirrorDefault`, and `-NoRegisterHint` (in `build.ps1`), enforcing `0700` permissions and `trusted()` ancestor validation on Unix (removing GNU-only `realpath -m`), and printing two separate registration blocks: `--container-toolchain add` and optional `--container-mirror add` plus `--container-mirror verify`.
- Update `README.md` to document the companion Rocky Linux 9 RPM mirror profile, separate optional mirror registration (never from `~`), explicit mirror selection (`--mirror-default` or `.sandbox-mirrors.json`) for image-only toolchains, `dnf` `gpgcheck=1` usage against `http://127.0.0.1:18081/mirror/rocky9/...`, and both smoke tests and host test suites.
- Add mirror-mode session smoke test (`tests/smoke-dnf-mirror.sh`) verifying `gpgcheck=1` DNF installation through the local mirror and `--network=none` isolation, plus host installer test suites (`tests/test_build_sh.py` and `tests/build_ps1_tests.ps1`), and normalize `.gitignore` and `.gitattributes` to LF across all text extensions.

## Capabilities

### New Capabilities

### Modified Capabilities
- `rocky9-systemd-toolchain`: Add the companion Rocky Linux 9 RPM mirror profile, `registries: ["rocky9"]` metadata on the image recipe, private `0700`/`trusted()` multi-file installation and mirror customization flags in `build.sh`/`build.ps1`, separate optional mirror registration hints, mirror documentation, and DNF mirror smoke testing.

## Impact

- Changes are scoped exclusively to `rocky9-systemd-toolchain`; `sandbox-container` and sibling wrappers are not modified by this change (bundled catalog removal from `sandbox-container` is deferred to Phase 2).
- Backwards compatible with existing `build.sh` (`--recipe-dir`, `--no-register-hint`) and `build.ps1` (`-RecipeDir`) invocations and the existing `rocky9-systemd-1.0.0.json` filename and `tests/smoke-systemd.sh` offline workflow.
- Neither `build.sh` nor `build.ps1` requires Podman or network access; toolchain registration and mirror registration remain separate operator decisions.
