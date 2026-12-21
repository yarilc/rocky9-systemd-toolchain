# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.0] - 2026-12-21

### Changed

- Updated the pinned `docker.io/rockylinux/rockylinux:9-ubi-init` digests from `sha256:3e35859042c5...` (`x86_64`) and `sha256:3ac11d4ef367...` (`aarch64`) to the 2026-12-13 build `sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d` (`x86_64`) and `sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25` (`aarch64`).
- The README installs, upgrades and rolls back the kit from its verified GitHub Release, extracted under `~/kits/` or `C:\Kits\`, instead of a clone of `main`. Cloning, smoke tests and host unit tests moved to the section "Maintainers: working from a clone".
- When the kit has no `tests/` directory to register from, `build.sh` and `build.ps1` now tell the operator to move the kit into a subdirectory such as `~/kits/` or `C:\Kits\`, instead of cloning it again.
- The release packaging (hull-core `kit-ref-4`) refuses a README whose release archive names or download paths name another version than `VERSION`, or that names no archive of `VERSION`.

### Pinned components

- Rocky Linux 9 `ubi-init` image (`docker.io/rockylinux/rockylinux:9-ubi-init`, 2026-12-13 digest-pinned per architecture)
- Rocky Linux 9 DNF mirror profiles (`rocky9-mirror-9-x86_64-1` and `rocky9-mirror-9-aarch64-1`)

## [1.0.0] - 2026-12-11

### Added

First stable release. Pinned components:

- Rocky Linux 9 `ubi-init` image (digest-pinned per architecture)
- Rocky Linux 9 DNF mirror profile

### Fixed

- On Windows, `build.ps1` publishes each toolchain recipe with the read-only attribute, so `--hull-toolchain add` accepts it under default DrvFS permissions; a rebuild replaces a read-only recipe.

### Release process

- Published as a GitHub Release with reproducible source archives, `SHA256SUMS` and build provenance attestations, gated by kit CI and the operator smoke record `release-smoke.json` (x86_64 and aarch64).
