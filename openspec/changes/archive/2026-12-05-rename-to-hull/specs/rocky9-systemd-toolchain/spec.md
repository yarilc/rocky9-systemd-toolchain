# Spec Delta

## MODIFIED Requirements

### Requirement: Register the Rocky Linux 9 target
The project SHALL publish image-only schema 2 recipes `recipes/rocky9-systemd.x86_64.json` and `recipes/rocky9-systemd.aarch64.json`. Each recipe SHALL pin its architecture's `rockylinux:9-ubi-init` OCI digest, declare `registries: ["rocky9"]`, include notes under 300 characters referencing `--hull-mirror add <file>`, and use an offline check verifying Rocky Linux 9 and systemd. Registration SHALL work on native Linux, WSL2, Windows, and Apple Silicon macOS.

#### Scenario: Register on native Linux or standalone WSL2
- **WHEN** an operator on a native Linux host (`x86_64` or `aarch64`) or standalone WSL2 Linux distribution runs `./build.sh` (with the kit on the native WSL2 Linux filesystem when using WSL2) and then the registration command that it prints
- **THEN** the shared library contains the architecture-matched pinned image and the recipe check passes without network access in the check container

#### Scenario: Register on Windows Podman Machine
- **WHEN** an operator with a prepared sandbox installation runs `.\build.ps1` from Windows PowerShell and then the registration commands that it prints
- **THEN** the shared library contains the architecture-matched pinned image and the recipe check passes without network access in the check container

#### Scenario: Register on Apple Silicon macOS Podman Machine
- **WHEN** an operator runs `./build.sh` from a native macOS terminal on Apple Silicon (`arm64`) and runs the printed registration command with a `hull-ref-1+` wrapper
- **THEN** the shared library inside the Podman Machine contains the pinned `aarch64` Rocky Linux 9 init image and the offline check passes

#### Scenario: Recipe declares companion rocky9 mirror registry
- **WHEN** an operator or test loads `recipes/rocky9-systemd.x86_64.json` under sandbox toolchain policy
- **THEN** it conforms to schema 2 with `default: false`, `registries: ["rocky9"]`, the pinned `x86_64` `rockylinux:9-ubi-init` digest, and notes under 300 characters referencing `--hull-mirror add <file>`

#### Scenario: ARM64 recipe pins aarch64 Rocky Linux 9 init image
- **WHEN** an operator or test loads `recipes/rocky9-systemd.aarch64.json` under sandbox toolchain policy
- **THEN** it conforms to schema 2 with `default: false`, `registries: ["rocky9"]`, the pinned `aarch64` `rockylinux:9-ubi-init` digest (`sha256:6e04b867e63ac2a5c473bbe838e36661f48cb89227ee2761ba8efe02e04ff052`), and notes under 300 characters referencing `--hull-mirror add <file>`

### Requirement: Print a registration command that the wrappers accept
Unless `--no-register-hint`/`-NoRegisterHint` is given, each script SHALL print both installed file paths and two separate shell-quoted registration blocks from the kit directory (or `tests/` when the kit's parent contains the output directory): first `--hull-toolchain add` for `rocky9-systemd`, and separately optional `--hull-mirror add` and `verify` commands for the mirror profile. Neither script SHALL mutate sandbox libraries.

#### Scenario: Printed command on Linux or WSL
- **WHEN** `./build.sh` finishes with the kit at `~/kits/rocky9-systemd-toolchain` and the default recipe directory
- **THEN** it prints `cd <kit> && hull-core --hull-toolchain add <recipe>` followed separately by `cd <kit> && hull-core --hull-mirror add <mirror>` and `hull-core --hull-mirror verify rocky9`, with absolute quoted paths that pass wrapper location checks regardless of worktree scope

#### Scenario: Kit cloned directly in the home directory
- **WHEN** the kit's parent directory contains the output directory, for example the kit at `~/rocky9-systemd-toolchain` or `C:\Users\me\rocky9-systemd-toolchain` with the default recipe directory
- **THEN** every printed registration command enters the kit's `tests` directory, and running them passes the wrappers' writable-mount checks whether or not setup saved the worktree scope

#### Scenario: Printed command on Windows
- **WHEN** `.\build.ps1` finishes
- **THEN** it prints PowerShell commands using `Set-Location -LiteralPath '<registration directory>'` and single-quoted Windows paths (with apostrophes doubled and no machine path) for `rocky9-systemd`, and separately for optional `--hull-mirror add` and `verify`

#### Scenario: Registration hint suppressed or install failed
- **WHEN** `build.sh` runs with `--no-register-hint`, `build.ps1` runs with `-NoRegisterHint`, or either script fails
- **THEN** it prints no registration command

### Requirement: Discover and run the registered image
`README.md` SHALL cover native Linux (`x86_64` and `aarch64`), standalone WSL2, Windows Podman Machine, and macOS Apple Silicon Podman Machine (Model B native terminal workflow, `hull-ref-1+` / `hull-ref-1+`). It SHALL document nested systemd and `0700` prerequisites, `--arch`/`-Arch`, separate optional mirror registration, explicit mirror activation, `dnf` `gpgcheck=1` usage, `/toolchains/toolchains.md` discovery, and both smoke tests.

#### Scenario: Use the target in a running session
- **WHEN** the recipe is added on the host or Podman Machine serving a session that already has a container engine
- **THEN** the session can see the toolchain in `/toolchains/toolchains.md` and launch the pinned image locally without pulling it

#### Scenario: Operator sets up testing on Linux or WSL2 from the README
- **WHEN** an operator on native Linux or a standalone WSL2 distribution follows the README
- **THEN** they have explicit prerequisite checks, install and separate toolchain/mirror registration commands, library management commands, and session smoke-test commands without Windows-only assumptions

#### Scenario: Operator sets up testing on Apple Silicon macOS from the README
- **WHEN** an operator reads the macOS section of `README.md`
- **THEN** it documents running `./build.sh` and the printed sandbox wrapper commands directly from a native macOS terminal (`hull-ref-1+` / `hull-ref-1+`) without manual `podman machine ssh`, `$HOME` path sharing, host CA trust behind proxies, and Podman Machine recreation

#### Scenario: README registration commands pass the location check
- **WHEN** an operator copies a registration example from the README on Linux, WSL, Windows, or macOS
- **THEN** the example does not change to the home directory before `add`, and states that the commands printed by the script are the ones to run

#### Scenario: Operator configures DNF through the Rocky Linux 9 mirror
- **WHEN** an operator reads the mirror section of the README
- **THEN** it explains that `rocky9-systemd` is image-only (`default: false`) so `rocky9` must be activated via `--mirror-default` or `.hull-mirrors.json`, and provides verified `dnf` `gpgcheck=1` commands targeting `http://127.0.0.1:18081/mirror/rocky9/`

### Requirement: Verify Rocky Linux 9 DNF through the dependency mirror
The project SHALL provide an LF-encoded mirror smoke test (`tests/smoke-dnf-mirror.sh`) for `mirror` or `provider` sessions with `rocky9` active. It SHALL select the architecture-matched recipe (`x86_64` or `aarch64`), verify local mirror `repomd.xml` availability, install a package (default `tree`) inside a disposable `rocky9-systemd` container using `dnf` with `gpgcheck=1` and the Rocky Linux 9 GPG key, verify `--network=none` isolation, and remove its container on exit.

#### Scenario: Mirror DNF smoke test installs a signed RPM
- **WHEN** a developer runs `bash tests/smoke-dnf-mirror.sh [package]` on `x86_64` or `aarch64` in a `mirror` or `provider` session with `rocky9-systemd` and an active `rocky9` mirror profile
- **THEN** it verifies `http://127.0.0.1:18081/mirror/rocky9/baseos/repodata/repomd.xml`, installs the package with `gpgcheck=1` and `RPM-GPG-KEY-Rocky-9` using the architecture-matched pinned image, confirms `--network=none` isolation, exits `0`, and removes its container

#### Scenario: Mirror DNF smoke test reports missing image or inactive mirror
- **WHEN** the pinned image is unavailable or the local mirror does not serve `rocky9/baseos/repodata/repomd.xml`
- **THEN** `tests/smoke-dnf-mirror.sh` exits nonzero with a diagnostic pointing to `README.md` (mentioning `--mirror-default` and `.hull-mirrors.json`) and leaves no container behind
