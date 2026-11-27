# rocky9-systemd-toolchain Specification

## Purpose

Provides a reproducible Rocky Linux 9 systemd target for testing services end to end inside a sandbox session.

## Requirements

### Requirement: Register the Rocky Linux 9 target
The project SHALL publish an image-only recipe named `rocky9-systemd` for the sandbox toolchain library. The recipe SHALL pin the Rocky Linux 9 init image by OCI digest and use an offline check that verifies Rocky Linux major version 9 and the presence of systemd.

#### Scenario: Register on Windows Podman Machine
- **WHEN** an operator with a prepared sandbox installation registers the recipe using `--container-toolchain add` from Windows PowerShell
- **THEN** the shared library contains the pinned image and the recipe check passes without network access in the check container

### Requirement: Discover and run the registered image
The project documentation SHALL show how to register the recipe from an operator-controlled location and run the image by the exact reference the library publishes in `/toolchains/toolchains.md`.

#### Scenario: Use the target in a running session
- **WHEN** the recipe is added on the machine hosting a session that already has a container engine
- **THEN** the session can see the toolchain in `/toolchains/toolchains.md` and launch the pinned image locally without pulling it

### Requirement: Verify systemd in the session engine
The project SHALL provide an offline smoke test that boots the registered image in the session's rootless Podman engine. The test SHALL succeed only after verifying that systemd is PID 1, that boot reaches `running` or `degraded`, that a transient unit runs successfully, and that its journal includes the expected output.

#### Scenario: Boot and run a unit
- **WHEN** a developer runs the smoke test with the image registered and the session engine eligible for systemd containers
- **THEN** the test exits successfully after verifying boot, unit state and journal output, and removes the container it created

#### Scenario: Image or runtime check unavailable
- **WHEN** the image is missing, the container fails to start, or a runtime check fails or exceeds its wait limit
- **THEN** the test exits nonzero with a diagnostic that identifies the failed step and removes any container it created
