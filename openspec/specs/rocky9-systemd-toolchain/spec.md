# rocky9-systemd-toolchain Specification

## Purpose

Provides a reproducible Rocky Linux 9 systemd target for testing services end to end inside a sandbox session.

## Requirements

### Requirement: Register the Rocky Linux 9 target
The project SHALL publish an image-only recipe named `rocky9-systemd` for the sandbox toolchain library. The recipe SHALL pin the Rocky Linux 9 init image by OCI digest and use an offline check that verifies Rocky Linux major version 9 and the presence of systemd. Registration SHALL work with any sandbox wrapper that shares the toolchain library on native Linux, standalone WSL2 Linux distributions, and Windows Podman Machine.

#### Scenario: Register on native Linux or standalone WSL2
- **WHEN** an operator on a native Linux host or standalone WSL2 Linux distribution copies `rocky9-systemd.json` to an operator-controlled directory outside session-writable workspaces (on the native WSL2 Linux filesystem when using WSL2) and runs `--container-toolchain add <recipe>` from outside the workspace
- **THEN** the shared library contains the pinned image and the recipe check passes without network access in the check container

#### Scenario: Register on Windows Podman Machine
- **WHEN** an operator with a prepared sandbox installation registers the copied recipe using `--container-toolchain add` from Windows PowerShell outside session-writable workspaces
- **THEN** the shared library contains the pinned image and the recipe check passes without network access in the check container

### Requirement: Discover and run the registered image
The project documentation SHALL cover native Linux, standalone WSL2 distributions, and Windows Podman Machine:
- host prerequisites for nested systemd containers (rootless Podman, cgroup v2 `systemd` manager, `systemd=true` in `/etc/wsl.conf`, native WSL2 filesystem);
- recipe registration outside workspaces with any shared wrapper, plus `list`, `verify`, and `remove`;
- session discovery in `/toolchains/toolchains.md`, the smoke test, and disposable E2E targets.

#### Scenario: Use the target in a running session
- **WHEN** the recipe is added on the host or Podman Machine serving a session that already has a container engine
- **THEN** the session can see the toolchain in `/toolchains/toolchains.md` and launch the pinned image locally without pulling it

#### Scenario: Operator sets up testing on Linux or WSL2 from the README
- **WHEN** an operator on native Linux or a standalone WSL2 distribution follows the README
- **THEN** they have explicit prerequisite checks, copy and registration commands, library management commands, and session smoke-test commands without Windows-only assumptions

### Requirement: Verify systemd in the session engine
The project SHALL provide an offline smoke test (`tests/smoke-systemd.sh`, stored with LF line endings) that boots the registered image in the session's rootless Podman engine. The test SHALL succeed only after verifying that systemd is PID 1, that boot reaches `running` or `degraded`, that a transient unit runs successfully, and that its journal includes the expected output. Its diagnostics SHALL remain valid across native Linux, standalone WSL2, and Windows Podman Machine sessions.

#### Scenario: Boot and run a unit
- **WHEN** a developer runs the smoke test with the image registered and the session engine eligible for systemd containers
- **THEN** the test exits successfully after verifying boot, unit state and journal output, and removes the container it created

#### Scenario: Image or runtime check unavailable
- **WHEN** the image is missing, the container fails to start, or a runtime check fails or exceeds its wait limit
- **THEN** the test exits nonzero with a platform-neutral diagnostic that identifies the failed step (pointing to `README.md` when the image is missing) and removes any container it created
