# rocky9-systemd-toolchain Specification

## Purpose

Provides reproducible dual-architecture (`x86_64` and `aarch64`) Rocky Linux 9 systemd targets and companion RPM dependency mirror profiles for testing services end to end inside a sandbox session.

## Requirements

### Requirement: Register the Rocky Linux 9 target
The project SHALL publish image-only schema 2 recipes `recipes/rocky9-systemd.x86_64.json` and `recipes/rocky9-systemd.aarch64.json`. Each recipe SHALL pin its architecture's `rockylinux:9-ubi-init` OCI digest, declare `registries: ["rocky9"]`, include notes under 300 characters referencing `--hull-mirror add <file>`, and use an offline check verifying Rocky Linux 9 and systemd. Registration SHALL work on native Linux, WSL2, Windows, and Apple Silicon macOS.

#### Scenario: Register on native Linux or standalone WSL2
- **WHEN** an operator on a native Linux host (`x86_64` or `aarch64`) or standalone WSL2 Linux distribution runs `./build.sh` (with the kit on the native WSL2 Linux filesystem when using WSL2) and then the registration command that it prints
- **THEN** the shared library contains the architecture-matched pinned image and the recipe check passes without network access in the check container

#### Scenario: Register on Windows Podman Machine
- **WHEN** an operator with a prepared sandbox installation runs `.\build.ps1` from Windows PowerShell and then the registration commands that it prints
- **THEN** the shared library contains the architecture-matched pinned image and the recipe check passes without network access in the check container

#### Scenario: Register on Apple Silicon macOS Podman Machine
- **WHEN** an operator runs `./build.sh` from a native macOS terminal on Apple Silicon (`arm64`) and runs the printed registration command with any configured sandbox wrapper
- **THEN** the shared library inside the Podman Machine contains the pinned `aarch64` Rocky Linux 9 init image and the offline check passes

#### Scenario: Recipe declares companion rocky9 mirror registry
- **WHEN** an operator or test loads `recipes/rocky9-systemd.x86_64.json` under sandbox toolchain policy
- **THEN** it conforms to schema 2 with `default: false`, `registries: ["rocky9"]`, the pinned `x86_64` `rockylinux:9-ubi-init` digest, and notes under 300 characters referencing `--hull-mirror add <file>`

#### Scenario: ARM64 recipe pins aarch64 Rocky Linux 9 init image
- **WHEN** an operator or test loads `recipes/rocky9-systemd.aarch64.json` under sandbox toolchain policy
- **THEN** it conforms to schema 2 with `default: false`, `registries: ["rocky9"]`, the pinned `aarch64` `rockylinux:9-ubi-init` digest (`sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25`), and notes under 300 characters referencing `--hull-mirror add <file>`

### Requirement: Install the recipe in the operator's configuration directory
`build.sh` (Linux, WSL2, macOS) and `build.ps1` (Windows PowerShell 5.1/7) SHALL install the architecture-matched recipe and mirror profile atomically without pulling or building images. Both SHALL support `--arch`/`-Arch` (auto-detected and normalized), `--recipe-dir`/`-RecipeDir`, `--mirror-name`/`-MirrorName`, `--mirror-default`/`-MirrorDefault`, and `0700` private permissions with `trusted()` validation on Unix.

#### Scenario: Install on native Linux or standalone WSL2
- **WHEN** an operator runs `./build.sh` as their own user on `x86_64`, with `XDG_CONFIG_HOME` unset
- **THEN** `~/.config/rocky9-systemd-toolchain` exists with mode `0700`, holds exact byte copies `rocky9-systemd-1.1.0.json` and `rocky9-mirror-9-x86_64-1.json`, and holds no temporary file

#### Scenario: Install aarch64 recipe and mirror profile
- **WHEN** a non-root operator runs `./build.sh --arch aarch64` or `--arch arm64` (or runs natively on `arm64`/`aarch64`, or `.\build.ps1 -Arch aarch64` / `-Arch arm64`)
- **THEN** the output directory holds exact byte copies of `recipes/rocky9-systemd.aarch64.json` as `rocky9-systemd-1.1.0.json` and `mirrors/rocky9.aarch64.json` as `rocky9-mirror-9-aarch64-1.json`, and holds no temporary file

#### Scenario: Install on Windows
- **WHEN** an operator runs `.\build.ps1` on `x86_64` from Windows PowerShell 5.1 or PowerShell 7, with the kit on a local drive
- **THEN** `%LOCALAPPDATA%\rocky9-systemd-toolchain` holds exact byte copies `rocky9-systemd-1.1.0.json` and `rocky9-mirror-9-x86_64-1.json` (LF, UTF-8 without BOM), without using the Podman machine

#### Scenario: Custom mirror name and default flag
- **WHEN** an operator passes `--mirror-name corporate-rocky9 --mirror-default` (or PowerShell equivalents)
- **THEN** `corporate-rocky9-mirror-9-<arch>-1.json` is written atomically with `"name": "corporate-rocky9"`, `"default": true`, and all three architecture-matched RPM upstreams (`baseos`, `appstream`, `extras`) preserved, while invalid mirror names fail before writing any file

#### Scenario: Reinstall the same version
- **WHEN** the installed files already exist and the operator runs the script again
- **THEN** both files are replaced in one step, and a reader never sees a partial file

#### Scenario: Unsupported architecture refused
- **WHEN** the requested architecture lacks a reviewed recipe and mirror pair (for example `--arch riscv64`)
- **THEN** the script exits nonzero before creating or modifying any file and lists the available architectures (`aarch64, x86_64`)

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
`README.md` SHALL cover native Linux (`x86_64` and `aarch64`), standalone WSL2, Windows Podman Machine, and macOS Apple Silicon Podman Machine (Model B native terminal workflow). It SHALL document nested systemd and `0700` prerequisites, `--arch`/`-Arch`, separate optional mirror registration, explicit mirror activation, `dnf` `gpgcheck=1` usage, `/toolchains/toolchains.md` discovery, and checking an installation with `--hull-toolchain verify` and `--hull-mirror verify`.

#### Scenario: Use the target in a running session
- **WHEN** the recipe is added on the host or Podman Machine serving a session that already has a container engine
- **THEN** the session can see the toolchain in `/toolchains/toolchains.md` and launch the pinned image locally without pulling it

#### Scenario: Operator sets up testing on Linux or WSL2 from the README
- **WHEN** an operator on native Linux or a standalone WSL2 distribution follows the README
- **THEN** they have explicit prerequisite checks, install and separate toolchain/mirror registration commands, library management commands, and the `verify` checks of the installation, without Windows-only assumptions

#### Scenario: Operator sets up testing on Apple Silicon macOS from the README
- **WHEN** an operator reads the macOS section of `README.md`
- **THEN** it documents running `./build.sh` and the printed sandbox wrapper commands directly from a native macOS terminal without manual `podman machine ssh`, `$HOME` path sharing, host CA trust behind proxies, and the restore after Podman Machine recreation

#### Scenario: README registration commands pass the location check
- **WHEN** an operator copies a registration example from the README on Linux, WSL, Windows, or macOS
- **THEN** the example does not change to the home directory before `add`, and states that the commands printed by the script are the ones to run

#### Scenario: Operator configures DNF through the Rocky Linux 9 mirror
- **WHEN** an operator reads the mirror section of the README
- **THEN** it explains that `rocky9-systemd` is image-only (`default: false`) so `rocky9` must be activated via `--mirror-default` or `.hull-mirrors.json`, and provides verified `dnf` `gpgcheck=1` commands targeting `http://127.0.0.1:18081/mirror/rocky9/`

### Requirement: Verify systemd in the session engine
The project SHALL provide an LF-encoded offline smoke test (`tests/smoke-systemd.sh`) that loads the architecture-matched recipe (`x86_64` or `aarch64`) and boots the registered image in the session's rootless Podman engine. It SHALL verify that systemd is PID 1, boot reaches `running` or `degraded`, a transient unit succeeds, and its journal has the expected output, with platform-neutral diagnostics across Linux, WSL2, Windows, and macOS sessions.

#### Scenario: Boot and run a unit
- **WHEN** a developer runs the smoke test on `x86_64` or `aarch64` with the matching image registered and the session engine eligible for systemd containers
- **THEN** the test exits successfully after verifying boot, unit state and journal output, and removes the container it created

#### Scenario: Image or runtime check unavailable
- **WHEN** the image is missing, the container fails to start, or a runtime check fails or exceeds its wait limit
- **THEN** the test exits nonzero with a platform-neutral diagnostic that identifies the failed step (pointing to `README.md` when the image is missing) and removes any container it created

### Requirement: Publish a companion Rocky Linux 9 RPM mirror profile
The project SHALL ship `mirrors/rocky9.x86_64.json` (`revision: "9-x86_64-1"`) and `mirrors/rocky9.aarch64.json` (`revision: "9-aarch64-1"`), each conforming to sandbox mirror schema 1 with `name: "rocky9"`, `default: false`, and three RPM upstreams (`baseos`, `appstream`, `extras`) under `https://dl.rockylinux.org/pub/rocky/9/` for its architecture (`<arch>/os/`). Neither profile SHALL declare LAN `addresses` or credentials.

#### Scenario: Inspect the bundled Rocky Linux 9 mirror profile
- **WHEN** an operator or test loads `mirrors/rocky9.x86_64.json`
- **THEN** it validates under sandbox mirror policy with `default: false`, `revision: "9-x86_64-1"`, and the three reviewed `x86_64` RPM upstreams (`baseos`, `appstream`, `extras`)

#### Scenario: Inspect the bundled aarch64 Rocky Linux 9 mirror profile
- **WHEN** an operator or test loads `mirrors/rocky9.aarch64.json`
- **THEN** it validates under sandbox mirror policy with `default: false`, `revision: "9-aarch64-1"`, and the three reviewed `aarch64` RPM upstreams (`BaseOS`, `AppStream`, `extras` under `aarch64/os/`)

### Requirement: Verify Rocky Linux 9 DNF through the dependency mirror
The project SHALL provide an LF-encoded mirror smoke test (`tests/smoke-dnf-mirror.sh`) for `mirror` or `provider` sessions with `rocky9` active. It SHALL select the architecture-matched recipe (`x86_64` or `aarch64`), verify local mirror `repomd.xml` availability, install a package (default `tree`) inside a disposable `rocky9-systemd` container using `dnf` with `gpgcheck=1` and the Rocky Linux 9 GPG key, verify `--network=none` isolation, and remove its container on exit.

#### Scenario: Mirror DNF smoke test installs a signed RPM
- **WHEN** a developer runs `bash tests/smoke-dnf-mirror.sh [package]` on `x86_64` or `aarch64` in a `mirror` or `provider` session with `rocky9-systemd` and an active `rocky9` mirror profile
- **THEN** it verifies `http://127.0.0.1:18081/mirror/rocky9/baseos/repodata/repomd.xml`, installs the package with `gpgcheck=1`, `RPM-GPG-KEY-Rocky-9` and `skip_if_unavailable=False` using the architecture-matched pinned image, confirms `--network=none` isolation, exits `0`, and removes its container

#### Scenario: Mirror DNF smoke test reports missing image or inactive mirror
- **WHEN** the pinned image is unavailable or the local mirror does not serve `rocky9/baseos/repodata/repomd.xml`
- **THEN** `tests/smoke-dnf-mirror.sh` exits nonzero with a diagnostic pointing to `README.md` (mentioning `--mirror-default` and `.hull-mirrors.json`) and leaves no container behind

#### Scenario: Isolation does not depend on the image's dnf defaults
- **WHEN** the `--network=none` probe runs
- **THEN** it passes `--setopt=m-baseos.skip_if_unavailable=False`, so `dnf` exits nonzero when the repository is unreachable whatever the image's `dnf.conf` sets
- **AND** the smoke test counts isolation as verified only when `dnf` fails with a connection error

#### Scenario: Container with --network=none reaches the mirror
- **WHEN** `dnf makecache` succeeds in the `--network=none` container
- **THEN** the smoke test exits nonzero stating that the container reached the local mirror, and removes its container

#### Scenario: Isolation probe fails for another reason
- **WHEN** the `--network=none` probe fails without a connection error, for example because the container cannot start or the probe times out
- **THEN** the smoke test exits nonzero naming the probe and showing the last lines of its output, does not report isolation as verified, and removes its container

### Requirement: Registration hint names every Hull wrapper
The registration hint that `build.sh` and `build.ps1` print SHALL name every Hull wrapper in the order of `README.md`: `hull-core`, `hull-amber`, `hull-cobalt`, `hull-jade`, `hull-opal`, `hull-quartz` or `hull-slate`. The host unit tests of both scripts SHALL check the printed list.

#### Scenario: Printed wrapper list
- **WHEN** `./build.sh` or `.\build.ps1` succeeds and prints its registration commands
- **THEN** the text before the commands names the seven wrappers in that order, `hull-opal` included

#### Scenario: Wrapper missing from a script
- **WHEN** the list in either script omits or reorders a wrapper
- **THEN** a host unit test of that script fails

### Requirement: Operators install the kit from verified releases
`README.md` SHALL install the kit on every platform from its GitHub Release: download, checksum, `gh attestation verify`, extraction under `~/kits/` or `C:\Kits\`, then the build script and its printed commands. Upgrades and rollback SHALL use releases. Operator sections SHALL check an installation with `--hull-toolchain verify rocky9-systemd` and `--hull-mirror verify rocky9`; smoke tests and host unit tests SHALL appear only in the maintainer section, which starts from a clone.

#### Scenario: First installation on Linux, WSL2 or macOS
- **WHEN** an operator follows the Linux and WSL2 or the macOS section for kit version `X.Y.Z`
- **THEN** the steps download `rocky9-systemd-toolchain-vX.Y.Z.tar.gz` and `SHA256SUMS` from the kit's GitHub Release, verify the archive's checksum and its attestation, extract it under `~/kits/`, and run `./build.sh` and the printed commands from `~/kits/rocky9-systemd-toolchain-vX.Y.Z/`

#### Scenario: First installation on Windows
- **WHEN** an operator follows the Windows section for kit version `X.Y.Z`
- **THEN** the steps download `rocky9-systemd-toolchain-vX.Y.Z.zip` and `SHA256SUMS`, compare the archive's SHA-256 in PowerShell, verify its attestation, extract it under `C:\Kits\`, unblock the extracted scripts, and run `.\build.ps1` and the printed commands from `C:\Kits\rocky9-systemd-toolchain-vX.Y.Z\`

#### Scenario: Upgrade and rollback
- **WHEN** an operator reads the README's upgrade instructions
- **THEN** they install the new release next to the previous one, build it and register its printed recipe, and keep the previous directory until rollback is no longer needed
- **AND** rollback registers the previous version's recipe again

#### Scenario: Operator steps use only archive files
- **WHEN** an operator follows any operator section of the README from an extracted archive
- **THEN** every file and command it uses is in the archive or installed by the wrappers, and the installation is checked with `hull-core --hull-toolchain verify rocky9-systemd` and `hull-core --hull-mirror verify rocky9`
- **AND** `git clone`, `git pull`, `tests/` and the host unit tests appear only in the maintainer section

### Requirement: A kit outside a subdirectory stops with relocation guidance
When `build.sh` or `build.ps1` would register from the kit's `tests/` directory and that directory is missing, as in a release archive extracted directly in the home directory, the script SHALL stop before writing any file. Its message SHALL name the missing directory and tell the operator to move the kit into a subdirectory such as `~/kits/` (`build.sh`) or `C:\Kits\` (`build.ps1`).

#### Scenario: Archive extracted in the home directory
- **WHEN** an operator runs `./build.sh` from `~/rocky9-systemd-toolchain-v1.1.0`, extracted from the release archive, with the default recipe directory
- **THEN** the script exits non-zero, writes no file, and tells the operator to move the kit into a subdirectory such as `~/kits/`

#### Scenario: Archive extracted in the Windows user profile
- **WHEN** an operator runs `.\build.ps1` from `C:\Users\me\rocky9-systemd-toolchain-v1.1.0` with the default recipe directory under `%LOCALAPPDATA%`
- **THEN** the script exits non-zero, writes no file, and tells the operator to move the kit into a subdirectory such as `C:\Kits\`

#### Scenario: Archive extracted under a kit directory
- **WHEN** the operator extracts the same archive under `~/kits/` or `C:\Kits\` and runs the build script
- **THEN** the script writes its files and prints registration commands that enter the kit directory

### Requirement: Windows recipes are published read-only
On Windows, `build.ps1` SHALL leave the toolchain recipe that it publishes with the Windows read-only attribute before it reports success, so that `--hull-toolchain add` accepts the recipe under default DrvFS permissions without manual changes.

#### Scenario: First build
- **WHEN** an operator runs `.\build.ps1` on Windows and no recipe exists
- **THEN** the build succeeds and the published recipe has the read-only attribute
- **AND** the printed `--hull-toolchain add` command registers it without a permission error

#### Scenario: Rebuild over a read-only recipe
- **WHEN** the operator reruns `.\build.ps1` and the recipe from an earlier build is read-only
- **THEN** the build replaces the recipe and the new recipe has the read-only attribute

#### Scenario: Failed rebuild
- **WHEN** the build cannot replace an existing read-only recipe, or the build fails
- **THEN** the build exits nonzero, prints no registration command, and the existing recipe keeps its read-only attribute

#### Scenario: Attribute cannot be set
- **WHEN** the build cannot set the read-only attribute on the published recipe
- **THEN** the build exits nonzero with a diagnostic that names the recipe and prints no registration command

### Requirement: README describes the libraries, Podman Machine recovery and the hull machine
`README.md` SHALL say where the toolchain and mirror libraries live on each platform. Its Windows and macOS sections SHALL state that recreating the Podman Machine removes the toolchain library inside it while the `rocky9` mirror profile and the saved `rocky9-systemd` recipe stay on the host, and that the operator accepts the `--hull-setup` restore prompt or runs `hull-core --hull-toolchain restore` instead of adding them again. The Windows host CA commands SHALL name the `hull` machine.

#### Scenario: Library locations
- **WHEN** an operator reads the introduction of the Operators section
- **THEN** it says that both libraries are on the host on native Linux and standalone WSL2, and that through the Windows or macOS Podman Machine the toolchains are inside the machine while mirror profiles and saved recipes stay on the host

#### Scenario: Podman Machine recreated on Windows
- **WHEN** an operator reads the Windows section after recreating the Podman Machine
- **THEN** it names `%USERPROFILE%\.config\hull\shared\mirrors\` and `%USERPROFILE%\.config\hull\shared\toolchains\`, and the restore prompt of `--hull-setup` or `hull-core --hull-toolchain restore` as the recovery

#### Scenario: Podman Machine recreated on macOS
- **WHEN** an operator reads the macOS section after recreating the Podman Machine
- **THEN** it names `~/.config/hull/shared/mirrors/` and `~/.config/hull/shared/toolchains/`, and the restore prompt of `--hull-setup` or `hull-core --hull-toolchain restore` as the recovery

#### Scenario: Host CA import on Windows
- **WHEN** an operator on a network that re-signs TLS reads the Windows section of `README.md`
- **THEN** it offers host CA trust in `--hull-install` / `--hull-setup`, or `podman machine stop hull`, `podman machine set hull --import-native-ca` and `podman machine start hull` while no sandbox session runs
- **AND** no `podman machine stop`, `set` or `start` command in the README omits the machine name
