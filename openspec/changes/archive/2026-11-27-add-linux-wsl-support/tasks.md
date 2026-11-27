# Tasks

## 1. Add Linux and WSL2 operator and test documentation

- [x] 1.1 Update `README.md` to add `## Operators` with `### Linux and WSL` and `### Windows (Podman Machine)`: document rootless Podman and nested systemd prerequisites (cgroup v2 with the `systemd` manager, `systemd=true` in `/etc/wsl.conf` on WSL2, keeping the checkout and copied recipe outside workspaces on the native WSL2 Linux filesystem), copying `rocky9-systemd.json` to `${XDG_CONFIG_HOME:-~/.config}/rocky9-systemd-toolchain/rocky9-systemd.json` (Linux/WSL2) or `%LOCALAPPDATA%\rocky9-systemd-toolchain\rocky9-systemd.json` (Windows), registering with any shared sandbox wrapper (`sandbox-container`, `claude-container`, `codex-container`, `opencode-container`, `pi-container`, `antigravity-container`), and managing the library (`list`, `verify`, `remove`, plus Podman Machine recreation). Verify every referenced path, wrapper subcommand, and image digest matches `rocky9-systemd.json` and `sandbox-container`.
- [x] 1.2 Update `## Verify systemd in the session` in `README.md` with explicit end-to-end steps from host to session (launching a sandbox session, checking `rocky9-systemd` in `/toolchains/toolchains.md`, running `bash tests/smoke-systemd.sh`, and running a disposable target with `--entrypoint /sbin/init` and `systemctl is-system-running 2>/dev/null`). Verify the documented flags match `tests/smoke-systemd.sh` and `rocky9-systemd.json`.

## 2. Align smoke-test diagnostics and line endings

- [x] 2.1 Update `tests/smoke-systemd.sh` so the missing-image error message is platform-neutral and points to `README.md` rather than Windows PowerShell only, and add `.gitattributes` enforcing LF line endings on `*.sh` and `*.json`. Verify with `bash -n tests/smoke-systemd.sh`, `shellcheck tests/smoke-systemd.sh` (if installed), and a missing-image diagnostic check.

## 3. End-to-end validation on Linux and WSL2

- [x] 3.1 Follow `README.md` on a native Linux host and/or standalone WSL2 Linux distribution with rootless Podman and an eligible `systemd` cgroup v2 engine: copy `rocky9-systemd.json` outside the workspace, register it with `--container-toolchain add`, confirm `rocky9-systemd` in `/toolchains/toolchains.md` inside a sandbox session, run `bash tests/smoke-systemd.sh`, and verify clean container removal (recording any environment checks unavailable in the current session).

Verified on 2026-11-27 in the offline sandbox session:
- Confirmed `rocky9-systemd 1.0.0` in `/toolchains/toolchains.md` (`grep -A6 '^## rocky9-systemd' /toolchains/toolchains.md`).
- Validated `rocky9-systemd.json` against `sandbox-container/setup/toolchains.py` (`validate_recipe`: OK).
- Verified `tests/smoke-systemd.sh` syntax (`bash -n`), missing-image platform-neutral diagnostic (exits 1, references `README.md`, no Windows PowerShell mention), and real execution in the session's rootless Podman engine (`systemd boot state: running`, `rocky9-systemd-smoke.service` active with journal entry verified, `Rocky Linux 9 systemd smoke test passed.`, no remaining containers).
- Unavailable in this offline sandbox session: `shellcheck` and host-side `sandbox-container --container-toolchain add` execution on an external Linux/WSL2 host (ready to run directly following `README.md`).
