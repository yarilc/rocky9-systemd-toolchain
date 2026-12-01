# rocky9-systemd-toolchain Specification

## Purpose

Provides a reproducible Rocky Linux 9 systemd target for testing services end to end inside a sandbox session.

## Requirements

### Requirement: Register the Rocky Linux 9 target
The project SHALL publish an image-only recipe named `rocky9-systemd` for the sandbox toolchain library. The recipe SHALL pin the Rocky Linux 9 init image by OCI digest, declare `registries: ["rocky9"]` with notes under 300 characters referencing `--container-mirror add <file>`, and use an offline check verifying Rocky Linux 9 and systemd. Registration SHALL work with any shared wrapper on native Linux, standalone WSL2, and Windows Podman Machine.

#### Scenario: Register on native Linux or standalone WSL2
- **WHEN** an operator on a native Linux host or standalone WSL2 Linux distribution runs `./build.sh` (with the kit on the native WSL2 Linux filesystem when using WSL2) and then the registration command that it prints
- **THEN** the shared library contains the pinned image and the recipe check passes without network access in the check container

#### Scenario: Register on Windows Podman Machine
- **WHEN** an operator with a prepared sandbox installation runs `.\build.ps1` from Windows PowerShell and then the registration commands that it prints
- **THEN** the shared library contains the pinned image and the recipe check passes without network access in the check container

#### Scenario: Recipe declares companion rocky9 mirror registry
- **WHEN** an operator or test loads `rocky9-systemd.json` under sandbox toolchain policy
- **THEN** it conforms to schema 2 with `default: false`, `registries: ["rocky9"]`, the pinned `rockylinux:9-ubi-init` digest, and notes under 300 characters referencing `--container-mirror add <file>`

### Requirement: Install the recipe in the operator's configuration directory
The project SHALL provide `build.sh` (Linux, standalone WSL2, macOS) and `build.ps1` (Windows PowerShell 5.1 and 7), installing `rocky9-systemd-<version>.json` and `<mirror-name>-mirror-<revision>.json` (default `rocky9-mirror-9-x86_64-1.json`) atomically without building or pulling anything. Both SHALL support `--recipe-dir`/`-RecipeDir`, `--mirror-name`/`-MirrorName`, `--mirror-default`/`-MirrorDefault`, and `0700` private permissions with `trusted()` ancestor validation on Unix.

#### Scenario: Install on native Linux or standalone WSL2
- **WHEN** an operator runs `./build.sh` as their own user, with `XDG_CONFIG_HOME` unset
- **THEN** `~/.config/rocky9-systemd-toolchain` exists with mode `0700`, holds exact byte copies `rocky9-systemd-1.0.0.json` and `rocky9-mirror-9-x86_64-1.json`, and holds no temporary file

#### Scenario: Install on Windows
- **WHEN** an operator runs `.\build.ps1` from Windows PowerShell 5.1 or PowerShell 7, with the kit on a local drive
- **THEN** `%LOCALAPPDATA%\rocky9-systemd-toolchain` holds exact byte copies `rocky9-systemd-1.0.0.json` and `rocky9-mirror-9-x86_64-1.json` (LF, UTF-8 without BOM), without using the Podman machine

#### Scenario: Custom mirror name and default flag
- **WHEN** an operator passes `--mirror-name corporate-rocky9 --mirror-default` (or PowerShell equivalents)
- **THEN** `corporate-rocky9-mirror-9-x86_64-1.json` is written atomically with `"name": "corporate-rocky9"`, `"default": true`, and all three RPM upstreams (`baseos`, `appstream`, `extras`) preserved, while invalid mirror names fail before writing any file

#### Scenario: Reinstall the same version
- **WHEN** the installed files already exist and the operator runs the script again
- **THEN** both files are replaced in one step, and a reader never sees a partial file

#### Scenario: Recipe directory inside the kit
- **WHEN** the operator selects a recipe directory equal to or inside the kit directory
- **THEN** the script exits nonzero before writing anything and explains that the sandbox refuses recipes inside a session's writable mounts

#### Scenario: Path not on a drive letter
- **WHEN** `build.ps1` runs from a kit, or with a recipe directory, that is not on a drive letter, such as `\\server\share\kits`
- **THEN** it exits nonzero before writing anything, stating that the sandbox reaches Windows files only through drive letters

#### Scenario: Run as root on Linux
- **WHEN** `./build.sh` runs as root
- **THEN** it exits nonzero before writing anything and tells the operator to run it as the user that registers toolchains

#### Scenario: Untrusted ancestor directory or symlink refused on Unix
- **WHEN** `./build.sh` targets a directory under a group/world-writable ancestor (such as `/tmp` or `0775` parent) or a symlink directory
- **THEN** it exits nonzero before creating or modifying any file with an actionable permissions diagnostic

### Requirement: Print a registration command that the wrappers accept
Unless `--no-register-hint`/`-NoRegisterHint` is given, each script SHALL print both installed file paths and two separate shell-quoted registration blocks from the kit directory (or `tests/` when the kit's parent contains the output directory): first `--container-toolchain add` for `rocky9-systemd`, and separately optional `--container-mirror add` and `verify` commands for the mirror profile. Neither script SHALL mutate sandbox libraries.

#### Scenario: Printed command on Linux or WSL
- **WHEN** `./build.sh` finishes with the kit at `~/kits/rocky9-systemd-toolchain` and the default recipe directory
- **THEN** it prints `cd <kit> && sandbox-container --container-toolchain add <recipe>` followed separately by `cd <kit> && sandbox-container --container-mirror add <mirror>` and `sandbox-container --container-mirror verify rocky9`, with absolute quoted paths that pass wrapper location checks regardless of worktree scope

#### Scenario: Kit cloned directly in the home directory
- **WHEN** the kit's parent directory contains the output directory, for example the kit at `~/rocky9-systemd-toolchain` or `C:\Users\me\rocky9-systemd-toolchain` with the default recipe directory
- **THEN** every printed registration command enters the kit's `tests` directory, and running them passes the wrappers' writable-mount checks whether or not setup saved the worktree scope

#### Scenario: Printed command on Windows
- **WHEN** `.\build.ps1` finishes
- **THEN** it prints PowerShell commands using `Set-Location -LiteralPath '<registration directory>'` and single-quoted Windows paths (with apostrophes doubled and no machine path) for `rocky9-systemd`, and separately for optional `--container-mirror add` and `verify`

#### Scenario: Registration hint suppressed or install failed
- **WHEN** `build.sh` runs with `--no-register-hint`, `build.ps1` runs with `-NoRegisterHint`, or either script fails
- **THEN** it prints no registration command

### Requirement: Discover and run the registered image
The project documentation SHALL cover native Linux, standalone WSL2, and Windows Podman Machine: host prerequisites for nested systemd and `0700` mirror paths, `build.sh`/`build.ps1` install with separate optional `--container-mirror add`/`verify`/`remove`, explicit mirror selection (`--mirror-default` or `.sandbox-mirrors.json`), `dnf` `gpgcheck=1` mirror usage, `/toolchains/toolchains.md` discovery, both smoke tests, and disposable E2E targets.

#### Scenario: Use the target in a running session
- **WHEN** the recipe is added on the host or Podman Machine serving a session that already has a container engine
- **THEN** the session can see the toolchain in `/toolchains/toolchains.md` and launch the pinned image locally without pulling it

#### Scenario: Operator sets up testing on Linux or WSL2 from the README
- **WHEN** an operator on native Linux or a standalone WSL2 distribution follows the README
- **THEN** they have explicit prerequisite checks, install and separate toolchain/mirror registration commands, library management commands, and session smoke-test commands without Windows-only assumptions

#### Scenario: README registration commands pass the location check
- **WHEN** an operator copies a registration example from the README on Linux, WSL or Windows
- **THEN** the example does not change to the home directory before `add`, and states that the commands printed by the script are the ones to run

#### Scenario: Operator configures DNF through the Rocky Linux 9 mirror
- **WHEN** an operator reads the mirror section of the README
- **THEN** it explains that `rocky9-systemd` is image-only (`default: false`) so `rocky9` must be activated via `--mirror-default` or `.sandbox-mirrors.json`, and provides verified `dnf` `gpgcheck=1` commands targeting `http://127.0.0.1:18081/mirror/rocky9/`

### Requirement: Verify systemd in the session engine
The project SHALL provide an offline smoke test (`tests/smoke-systemd.sh`, stored with LF line endings) that boots the registered image in the session's rootless Podman engine. The test SHALL succeed only after verifying that systemd is PID 1, that boot reaches `running` or `degraded`, that a transient unit runs successfully, and that its journal includes the expected output. Its diagnostics SHALL remain valid across native Linux, standalone WSL2, and Windows Podman Machine sessions.

#### Scenario: Boot and run a unit
- **WHEN** a developer runs the smoke test with the image registered and the session engine eligible for systemd containers
- **THEN** the test exits successfully after verifying boot, unit state and journal output, and removes the container it created

#### Scenario: Image or runtime check unavailable
- **WHEN** the image is missing, the container fails to start, or a runtime check fails or exceeds its wait limit
- **THEN** the test exits nonzero with a platform-neutral diagnostic that identifies the failed step (pointing to `README.md` when the image is missing) and removes any container it created

### Requirement: Publish a companion Rocky Linux 9 RPM mirror profile
The project SHALL ship `mirrors/rocky9.json` conforming to sandbox mirror schema 1 with `name: "rocky9"`, `revision: "9-x86_64-1"`, `default: false`, and three RPM upstreams (`baseos`, `appstream`, and `extras`) under `https://dl.rockylinux.org/pub/rocky/9/` (`BaseOS`, `AppStream`, `extras` for `x86_64/os/`). The profile SHALL declare no LAN `addresses` or credentials.

#### Scenario: Inspect the bundled Rocky Linux 9 mirror profile
- **WHEN** an operator or test loads `mirrors/rocky9.json`
- **THEN** it validates under sandbox mirror policy with `default: false`, `revision: "9-x86_64-1"`, and the three reviewed `x86_64` RPM upstreams (`baseos`, `appstream`, `extras`)

### Requirement: Verify Rocky Linux 9 DNF through the dependency mirror
The project SHALL provide an LF-encoded mirror smoke test (`tests/smoke-dnf-mirror.sh`) for `mirror` or `provider` sessions with the `rocky9` mirror profile active. It SHALL verify local mirror `repomd.xml` availability, install a package (default `tree`) inside a disposable `rocky9-systemd` container using `dnf` with `gpgcheck=1` and the Rocky Linux 9 GPG key, verify `--network=none` cannot reach the mirror, and remove its container on exit.

#### Scenario: Mirror DNF smoke test installs a signed RPM
- **WHEN** a developer runs `bash tests/smoke-dnf-mirror.sh [package]` in a `mirror` or `provider` session with `rocky9-systemd` and an active `rocky9` mirror profile
- **THEN** it verifies `http://127.0.0.1:18081/mirror/rocky9/baseos/repodata/repomd.xml`, installs the package with `gpgcheck=1` and `RPM-GPG-KEY-Rocky-9`, confirms `--network=none` isolation, exits `0`, and removes its container

#### Scenario: Mirror DNF smoke test reports missing image or inactive mirror
- **WHEN** the pinned image is unavailable or the local mirror does not serve `rocky9/baseos/repodata/repomd.xml`
- **THEN** `tests/smoke-dnf-mirror.sh` exits nonzero with a diagnostic pointing to `README.md` (mentioning `--mirror-default` and `.sandbox-mirrors.json`) and leaves no container behind
