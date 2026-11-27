# Design

## Context

`rocky9-systemd-toolchain` publishes a static schema 2 image-only recipe (`rocky9-systemd.json`) pinning `docker.io/rockylinux/rockylinux:9-ubi-init@sha256:99cbe0f114cc4a71cca40a014d690251bb13df65ebc3fb06ff6ec1037e0e1086`. Unlike the other toolchains, it requires no local image build. See [proposal.md](proposal.md) for motivation and [specs/rocky9-systemd-toolchain/spec.md](specs/rocky9-systemd-toolchain/spec.md) for updated requirements.

Because `sandbox-container` and its sibling wrappers share one host toolchain library across native Linux, standalone WSL2 Linux distributions, and Windows Podman Machine, the same `rocky9-systemd.json` recipe already works on all three environments—only the documentation, smoke-test diagnostic, and line-ending safeguards are Windows-centric.

## Goals / Non-Goals

**Goals:**
- Document clear, end-to-end operator and test instructions for native Linux, standalone WSL2 distributions, and Windows Podman Machine in `README.md`.
- Document the exact host prerequisites for nested systemd containers on Linux and WSL2 so operators can verify engine eligibility before running tests.
- Document toolchain lifecycle commands (`add`, `list`, `verify`, `remove`) and clarify that any sandbox wrapper (`sandbox-container`, `claude-container`, `codex-container`, `opencode-container`, `pi-container`, `antigravity-container`) works against the shared library.
- Make `tests/smoke-systemd.sh` diagnostics platform-neutral and enforce LF line endings with `.gitattributes`.

**Non-Goals:**
- Changing the pinned Rocky Linux 9 image digest, recipe schema, or offline check command in `rocky9-systemd.json`.
- Adding a build script (no local build is needed for an upstream digest-pinned image).

## Decisions

1. **README structure aligned with `docgen-toolchain` and the sibling systemd toolchains.**
   - Split registration under `## Operators` into `### Linux and WSL` and `### Windows (Podman Machine)`.
   - On Linux and standalone WSL2, copy `rocky9-systemd.json` outside every session-writable workspace—defaulting the documented path to `${XDG_CONFIG_HOME:-~/.config}/rocky9-systemd-toolchain/rocky9-systemd.json`—then `cd ~` and run `sandbox-container --container-toolchain add ~/.config/rocky9-systemd-toolchain/rocky9-systemd.json` (noting all shared wrappers work).
   - *Alternative considered*: Registering `./rocky9-systemd.json` directly from the checkout. Rejected because `--container-toolchain add` refuses recipes inside the current directory / session-writable workspaces for security.

2. **Explicit Linux and WSL2 nested systemd prerequisites.**
   - Document checking rootless Podman (`podman info --format '{{.Host.Security.Rootless}}'`), cgroup v2 and the `systemd` cgroup manager (`podman info --format '{{.Host.CgroupVersion}} {{.Host.CgroupManager}}'`), and on standalone WSL2 ensuring `systemd=true` is enabled in `/etc/wsl.conf` and keeping both the checkout and copied recipe on the native WSL2 Linux filesystem (`~/...`, `~/.config/...`) rather than `/mnt/c` (`drvfs`).
   - Note that the sandbox wrapper must be set up (`--container-setup`) with an up-to-date engine image supporting nested systemd cgroup delegation, and that if the host is ineligible (e.g., cgroup v1 or WSL2 without systemd), session launch announces `systemd containers and explicit limits for nested containers are unavailable`.

3. **End-to-end session test instructions.**
   - Show the full host-to-session test flow: opening a sandbox session from the checkout (e.g. `sandbox-container` or another configured wrapper), verifying `rocky9-systemd` in `/toolchains/toolchains.md`, running `bash tests/smoke-systemd.sh`, and launching a disposable target with `--entrypoint /sbin/init` for E2E service tests (also silencing benign stderr on `systemctl is-system-running 2>/dev/null` to match the other systemd toolchains).

4. **Platform-neutral smoke-test diagnostic and `.gitattributes`.**
   - Update line 32 of `tests/smoke-systemd.sh` to tell the operator to register `rocky9-systemd.json` with `--container-toolchain add` (see `README.md`), removing `"from Windows PowerShell"`.
   - Add `.gitattributes` enforcing `*.sh text eol=lf` and `*.json text eol=lf` so Windows checkouts cannot break Bash execution.

## Risks / Trade-offs

- **WSL2 distro running without `systemd=true`** -> Document the `podman info` cgroup check and `/etc/wsl.conf` prerequisite upfront so operators catch ineligibility before debugging container boot timeouts.
- **Sessions started before the library held any image** -> Keep the note that sessions need a container engine (restart/open a new session if `rocky9-systemd` is the first image toolchain added).
