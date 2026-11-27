# Design

## Context

The sandbox toolchain library already imports OCI images by digest, checks them through a temporary rootless engine, and exposes them to running session engines. The sandbox's Windows validation booted systemd in a fixture based on Rocky Linux 9's init image. See [the proposal](proposal.md) for the motivation and [the specification](specs/rocky9-systemd-toolchain/spec.md) for acceptance criteria.

## Goals / Non-Goals

- Make the image reference and installation reproducible with the existing toolchain format.
- Exercise the session engine on Windows Podman Machine with no extra capabilities. Repository access and test-runner provisioning are separate integrations.

## Decisions

1. **Recipe and digest.** Publish `rocky9-systemd.json` as a versioned schema 2 image-only recipe with `default: false`. Start at version `1.0.0` and use the reference below, taken from the sandbox's `tests/systemd-sample.Containerfile`.

   ```text
   docker.io/rockylinux/rockylinux:9-ubi-init@sha256:99cbe0f114cc4a71cca40a014d690251bb13df65ebc3fb06ff6ec1037e0e1086
   ```

   Direct registration uses the library's existing pull and verification flow. A derivative image would duplicate the upstream init image. Bump the recipe version when changing the pinned digest.

2. **Registration from PowerShell.** The operator copies the reviewed recipe to an operator-controlled folder outside session-writable workspaces and runs `sandbox-container --container-toolchain add <recipe>` from Windows PowerShell. The prepared installation uses the Podman Machine's network to retrieve the pinned image. The recipe check runs a short command in the imported image with `--network=none --pull=never`, checks `ID=rocky` and major version 9 from `/etc/os-release`, and verifies that `/sbin/init` is executable and `systemctl --version` succeeds.

3. **Boot test in the development session.** `tests/smoke-systemd.sh` reads the pinned reference from the recipe so it exercises the same image. It checks that the image exists, starts it with `--systemd=always --network=none --pull=never` and explicitly runs `/sbin/init`. It uses the container ID for later commands and cleanup. It verifies PID 1 from `/proc/1/comm`, polls `systemctl is-system-running` with a deadline, and accepts `degraded` as a completed boot. Use a transient oneshot service with `RemainAfterExit=yes` to check active state and verify a known output line in that service's journal.

## Risks / Trade-offs

- **Image available only on the machine's launch engine** → Use the shared toolchain command and confirm visibility in the current session before running the real smoke test.
- **Engine lacks cgroup delegation for nested systemd** → Surface the start or boot error and exercise the test only with the session's existing rootless configuration.
- **The previous Windows test used a fixture derived from the pinned image** → Validate the direct image explicitly with the new smoke test in this Windows Podman Machine session.
