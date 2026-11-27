# Proposal

## Why

End-to-end tests that manage services need a Rocky Linux 9 target that boots systemd in a sandbox session. A pull on the Podman Machine does not put the image in the session's private engine, so operators need a repeatable way to publish the target through the shared toolchain library.

## What Changes

- Publish an image-only recipe for `rocky9-systemd` that uses the same digest-pinned Rocky Linux 9 init image as the sandbox's systemd tests.
- Document how to register the recipe from Windows PowerShell and use the resulting image in an existing sandbox session.
- Provide an offline smoke test for systemd boot, transient unit execution and journal output in a nested container.

## Capabilities

### New Capabilities

- `rocky9-systemd-toolchain`: Registers a reproducible Rocky Linux 9 target in the sandbox toolchain library and verifies that it runs systemd for end-to-end service tests.

### Modified Capabilities

## Impact

The recipe uses the sandbox's existing `--container-toolchain` command and the session's rootless Podman engine. The integration target is the development session on Windows Podman Machine. This release covers tests of services in an offline target. Package downloads and Ansible/Molecule provisioning are separate work.
