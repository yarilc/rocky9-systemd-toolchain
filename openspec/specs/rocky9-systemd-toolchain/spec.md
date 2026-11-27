# rocky9-systemd-toolchain Specification

## Purpose

Provides a reproducible Rocky Linux 9 systemd target for testing services end to end inside a sandbox session.

## Requirements

### Requirement: Register the Rocky Linux 9 target
The project SHALL publish an image-only recipe named `rocky9-systemd` for the sandbox toolchain library. The recipe SHALL pin the Rocky Linux 9 init image by OCI digest and use an offline check that verifies Rocky Linux major version 9 and the presence of systemd. Registration SHALL work with any sandbox wrapper that shares the toolchain library on native Linux, standalone WSL2 Linux distributions, and Windows Podman Machine.

#### Scenario: Register on native Linux or standalone WSL2
- **WHEN** an operator on a native Linux host or standalone WSL2 Linux distribution runs `./build.sh` (with the kit on the native WSL2 Linux filesystem when using WSL2) and then the registration command that it prints
- **THEN** the shared library contains the pinned image and the recipe check passes without network access in the check container

#### Scenario: Register on Windows Podman Machine
- **WHEN** an operator with a prepared sandbox installation runs `.\build.ps1` from Windows PowerShell and then the registration commands that it prints
- **THEN** the shared library contains the pinned image and the recipe check passes without network access in the check container

### Requirement: Install the recipe in the operator's configuration directory
The project SHALL provide `build.sh` (Linux, standalone WSL2) and `build.ps1` (Windows PowerShell), which install the kit's recipe without building or pulling anything. Each SHALL atomically write a byte-for-byte copy named `rocky9-systemd-<version>.json`, by default to `${XDG_CONFIG_HOME:-$HOME/.config}/rocky9-systemd-toolchain/` or `%LOCALAPPDATA%\rocky9-systemd-toolchain\`, or to the directory given with `--recipe-dir` or `-RecipeDir`.

#### Scenario: Install on native Linux or standalone WSL2
- **WHEN** an operator runs `./build.sh` as their own user, with `XDG_CONFIG_HOME` unset
- **THEN** `~/.config/rocky9-systemd-toolchain/rocky9-systemd-1.0.0.json` exists with the same bytes as the kit's `rocky9-systemd.json`, and the directory holds no temporary file

#### Scenario: Install on Windows
- **WHEN** an operator runs `.\build.ps1` from Windows PowerShell 5.1 or PowerShell 7, with the kit on a local drive
- **THEN** `%LOCALAPPDATA%\rocky9-systemd-toolchain\rocky9-systemd-1.0.0.json` exists with the same bytes as the kit's `rocky9-systemd.json`, without using the Podman machine

#### Scenario: Reinstall the same version
- **WHEN** the recipe already exists and the operator runs the script again
- **THEN** the recipe is replaced in one step, and a reader never sees a partial file

#### Scenario: Recipe directory inside the kit
- **WHEN** the operator selects a recipe directory equal to or inside the kit directory
- **THEN** the script exits nonzero before writing anything and explains that the sandbox refuses recipes inside a session's writable mounts

#### Scenario: Path not on a drive letter
- **WHEN** `build.ps1` runs from a kit, or with a recipe directory, that is not on a drive letter, such as `\\server\share\kits`
- **THEN** it exits nonzero before writing anything, stating that the sandbox reaches Windows files only through drive letters

#### Scenario: Run as root on Linux
- **WHEN** `./build.sh` runs as root
- **THEN** it exits nonzero before writing anything and tells the operator to run it as the user that registers toolchains

### Requirement: Print a registration command that the wrappers accept
Unless `--no-register-hint` is given, after a successful install each script SHALL print the recipe path and one registration command naming the shared wrappers. The command SHALL change to a registration directory and then run `sandbox-container --container-toolchain add <absolute recipe path>`. The directory SHALL be the kit directory, or the kit's `tests` directory when the kit's parent directory contains the recipe. Paths SHALL be quoted for the target shell.

#### Scenario: Printed command on Linux or WSL
- **WHEN** `./build.sh` finishes with the kit at `~/kits/rocky9-systemd-toolchain` and the default recipe directory
- **THEN** it prints `cd <kit> && sandbox-container --container-toolchain add <recipe>` with both paths absolute, and running that command passes the wrappers' recipe-location check, whether or not setup saved the worktree scope

#### Scenario: Kit cloned directly in the home directory
- **WHEN** the kit's parent directory contains the recipe, for example the kit at `~/rocky9-systemd-toolchain` or `C:\Users\me\rocky9-systemd-toolchain` with the default recipe directory
- **THEN** the printed command enters the kit's `tests` directory, and running it passes the wrappers' recipe-location check whether or not setup saved the worktree scope

#### Scenario: Printed command on Windows
- **WHEN** `.\build.ps1` finishes
- **THEN** it prints `Set-Location -LiteralPath '<registration directory>'` and `sandbox-container --container-toolchain add '<recipe>'` on two lines, with Windows paths and apostrophes doubled, and no machine path

#### Scenario: Registration hint suppressed or install failed
- **WHEN** `build.sh` runs with `--no-register-hint`, or either script fails
- **THEN** it prints no registration command

### Requirement: Discover and run the registered image
The project documentation SHALL cover native Linux, standalone WSL2 distributions, and Windows Podman Machine:
- host prerequisites for nested systemd containers (rootless Podman, cgroup v2 `systemd` manager, `systemd=true` in `/etc/wsl.conf`, native WSL2 filesystem);
- recipe install with `build.sh` or `build.ps1` and registration with the printed command, plus `list`, `verify`, and `remove`;
- session discovery in `/toolchains/toolchains.md`, the smoke test, and disposable E2E targets.

#### Scenario: Use the target in a running session
- **WHEN** the recipe is added on the host or Podman Machine serving a session that already has a container engine
- **THEN** the session can see the toolchain in `/toolchains/toolchains.md` and launch the pinned image locally without pulling it

#### Scenario: Operator sets up testing on Linux or WSL2 from the README
- **WHEN** an operator on native Linux or a standalone WSL2 distribution follows the README
- **THEN** they have explicit prerequisite checks, install and registration commands, library management commands, and session smoke-test commands without Windows-only assumptions

#### Scenario: README registration commands pass the location check
- **WHEN** an operator copies a registration example from the README on Linux, WSL or Windows
- **THEN** the example does not change to the home directory before `add`, and states that the command printed by the script is the one to run

### Requirement: Verify systemd in the session engine
The project SHALL provide an offline smoke test (`tests/smoke-systemd.sh`, stored with LF line endings) that boots the registered image in the session's rootless Podman engine. The test SHALL succeed only after verifying that systemd is PID 1, that boot reaches `running` or `degraded`, that a transient unit runs successfully, and that its journal includes the expected output. Its diagnostics SHALL remain valid across native Linux, standalone WSL2, and Windows Podman Machine sessions.

#### Scenario: Boot and run a unit
- **WHEN** a developer runs the smoke test with the image registered and the session engine eligible for systemd containers
- **THEN** the test exits successfully after verifying boot, unit state and journal output, and removes the container it created

#### Scenario: Image or runtime check unavailable
- **WHEN** the image is missing, the container fails to start, or a runtime check fails or exceeds its wait limit
- **THEN** the test exits nonzero with a platform-neutral diagnostic that identifies the failed step (pointing to `README.md` when the image is missing) and removes any container it created
