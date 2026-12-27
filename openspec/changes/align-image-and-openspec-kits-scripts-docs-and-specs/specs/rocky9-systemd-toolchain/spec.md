## ADDED Requirements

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
- **WHEN** an operator runs `./build.sh` from a native macOS terminal on Apple Silicon (`arm64`) and runs the printed registration command with any configured sandbox wrapper
- **THEN** the shared library inside the Podman Machine contains the pinned `aarch64` Rocky Linux 9 init image and the offline check passes

#### Scenario: Recipe declares companion rocky9 mirror registry
- **WHEN** an operator or test loads `recipes/rocky9-systemd.x86_64.json` under sandbox toolchain policy
- **THEN** it conforms to schema 2 with `default: false`, `registries: ["rocky9"]`, the pinned `x86_64` `rockylinux:9-ubi-init` digest, and notes under 300 characters referencing `--hull-mirror add <file>`

#### Scenario: ARM64 recipe pins aarch64 Rocky Linux 9 init image
- **WHEN** an operator or test loads `recipes/rocky9-systemd.aarch64.json` under sandbox toolchain policy
- **THEN** it conforms to schema 2 with `default: false`, `registries: ["rocky9"]`, the pinned `aarch64` `rockylinux:9-ubi-init` digest (`sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25`), and notes under 300 characters referencing `--hull-mirror add <file>`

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
