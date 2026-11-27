# Proposal

## Why

Operators and developers need to register and test `rocky9-systemd-toolchain` on native Linux hosts and inside standalone WSL2 Linux distributions, not only from Windows PowerShell on a Podman Machine. Today the README, smoke-test failure diagnostic, and specification cover only Windows PowerShell and omit Linux/WSL2 registration, nested systemd engine prerequisites, library management, and end-to-end session test steps.

## What Changes

- Document operator registration, library management (`list`, `verify`, `remove`), and end-to-end smoke testing for **Linux and standalone WSL2 distributions** alongside **Windows (Podman Machine)** in `README.md`.
- Document Linux/WSL2 prerequisites for nested systemd containers (rootless Podman, cgroup v2 with the `systemd` cgroup manager, `systemd=true` in `/etc/wsl.conf` on WSL2, keeping recipes outside session workspaces on the native Linux filesystem in WSL2, and any sandbox wrapper sharing the toolchain library).
- Update `tests/smoke-systemd.sh` so its missing-image diagnostic points operators to `README.md` across all supported host environments instead of mentioning Windows PowerShell only.
- Add `.gitattributes` to enforce LF line endings on shell scripts across checkouts.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rocky9-systemd-toolchain`: Broaden registration, discovery, and verification requirements to cover native Linux hosts and standalone WSL2 Linux distributions in addition to Windows Podman Machine.

## Impact

- `README.md`: adds Linux/WSL2 registration, prerequisites, library management, and session test instructions; preserves Windows Podman Machine instructions and updates wrapper examples to reflect the shared library.
- `tests/smoke-systemd.sh`: platform-neutral missing-image error message.
- `.gitattributes`: guarantees LF line endings for `*.sh`.
- `rocky9-systemd.json`: unchanged pinned upstream Rocky Linux 9 init recipe.
