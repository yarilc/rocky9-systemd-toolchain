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
- **THEN** it conforms to schema 2 with `default: false`, `registries: ["rocky9"]`, the pinned `aarch64` `rockylinux:9-ubi-init` digest (`sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25`), and notes under 300 characters referencing `--hull-mirror add <file>`
