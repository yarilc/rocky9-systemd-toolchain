# Proposal

## Why

The audit of the image and OpenSpec kits against hull-core found operator-facing drift in this kit. The registration hint of `build.sh` and `build.ps1` omits `hull-opal` and lists the wrappers in another order than `README.md`. The Operators introduction (lines 20-22) says that every wrapper shares one host toolchain library, which is not true through the Windows or macOS Podman Machine. The Windows host CA commands (lines 167-168) act on the default Podman machine. The recreation notes (lines 228-230 and 282-284) tell operators to register the recipe and the mirror profile again, although both stay on the host and `restore` brings the pinned image back. The spec still names a `hull-ref-1+` wrapper, lists smoke tests among operator steps, and lacks requirements that hull-core sets for every kit. Fixing this before the next patch release keeps the kit's text in line with the wrappers that `1.1.0` operators run.

## What Changes

- `build.sh` (`WRAPPERS`, line 24) and `build.ps1` (`$Wrappers`, line 49) name `hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate`, the order of `README.md`, instead of `hull-core, hull-amber, hull-jade, hull-slate, hull-quartz or hull-cobalt`. Python and PowerShell host tests check the printed hint of each script.
- `README.md`:
  - the Operators introduction (lines 20-22) says that both libraries are on the host on native Linux and standalone WSL2, and that through the Windows or macOS Podman Machine the toolchains are inside the machine while mirror profiles and saved recipes stay on the host;
  - the Windows prerequisites (lines 166-168) offer host CA trust in `--hull-install` / `--hull-setup` first and name `hull` in the three manual commands;
  - the Windows (line 228) and macOS (line 282) recreation notes say that the toolchain library inside the machine is lost while the `rocky9` mirror profile and the saved `rocky9-systemd` recipe stay on the host, and that the operator accepts the restore prompt of `--hull-setup` or runs `hull-core --hull-toolchain restore`, which pulls the pinned image again.
- `CHANGELOG.md`: a `### Fixed` list under `## [Unreleased]`.
- `docs/validation.md`: a new record of this change.
- Spec: "Registration hint names every Hull wrapper", "Operators install the kit from verified releases", "A kit outside a subdirectory stops with relocation guidance", "Windows recipes are published read-only", "README describes the libraries, Podman Machine recovery and the hull machine" are added; "Register the Rocky Linux 9 target", "Discover and run the registered image" are modified.
- Nothing changes in `VERSION` (`1.1.0`), the `## [1.1.0]` and earlier sections of `CHANGELOG.md`, `recipes/`, `mirrors/`, `.github/`, `release.json`, `release-smoke.json` and `tests/smoke-*.sh`. The image, recipe and archive contents stay the same apart from the corrected text.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rocky9-systemd-toolchain`: adds "Registration hint names every Hull wrapper", "Operators install the kit from verified releases", "A kit outside a subdirectory stops with relocation guidance", "Windows recipes are published read-only", "README describes the libraries, Podman Machine recovery and the hull machine". "Register the Rocky Linux 9 target" drops `hull-ref-1+` from the macOS scenario. "Discover and run the registered image" replaces "both smoke tests" and the session smoke-test commands with the `verify` checks, and turns the macOS recreation item into the restore after recreation.

## Impact

- Files: `build.sh`, `build.ps1`, `README.md`, `CHANGELOG.md`, `docs/validation.md`, `tests/test_build_sh.py` and `tests/build_ps1_tests.ps1`.
- Operators: the printed hint and `README.md` name every wrapper and the `hull` machine, and the recovery after a Podman Machine recreation matches what hull-core does. Registered toolchains need no action.
- Maintainers: the host tests fail when a script's wrapper list or the corrected README text drifts.
- No change to dependencies, pinned inputs, the release workflow or the kit version.
