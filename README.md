# rocky9-systemd-toolchain

A Rocky Linux 9 init image for end-to-end tests that manage systemd services in a sandbox session.

## Operators

Every sandbox wrapper (`sandbox-container`, `claude-container`, `codex-container`,
`opencode-container`, `pi-container`, or `antigravity-container`) shares one
host toolchain library. Register `rocky9-systemd.json` once on the host from an
operator-controlled directory outside every session-writable workspace: the
wrapper refuses recipe files inside a session's writable mounts.

### Linux and WSL

Use this workflow on a native Linux host or inside a standalone WSL2 Linux
distribution (for example Ubuntu in WSL2) that runs its own rootless Podman
engine and Linux sandbox wrapper. If you run the sandbox from Windows
PowerShell with Podman Desktop's WSL-backed Podman Machine instead, follow
[Windows (Podman Machine)](#windows-podman-machine).

Prerequisites:
- rootless Podman running as your own non-root user:
  ```bash
  podman info --format '{{.Host.Security.Rootless}}'          # must print: true
  podman info --format '{{.Host.CgroupVersion}} {{.Host.CgroupManager}}'  # expect: v2 systemd
  ```
- cgroup v2 with the `systemd` cgroup manager for nested systemd containers (on
  standalone WSL2, ensure `[boot]` has `systemd=true` in `/etc/wsl.conf`); if
  the host is ineligible, session launch announces `systemd containers and
  explicit limits for nested containers are unavailable`;
- on standalone WSL2, keep this checkout and copied recipe files on the native
  WSL2 Linux filesystem (`~/...`, `~/.config/...`) rather than under `/mnt/c`
  (`drvfs`) for Unix permissions, performance, and LF line endings;
- a configured sandbox wrapper (`--container-setup`) with an engine image that
  supports nested systemd cgroup delegation;
- network access to Docker Hub during registration only (behind a
  TLS-intercepting proxy, enable host CA trust in `--container-setup`).

From this checkout, copy the recipe outside every workspace, move outside the
checkout, and register it with any sandbox wrapper:

```bash
recipe_dir="${XDG_CONFIG_HOME:-$HOME/.config}/rocky9-systemd-toolchain"
mkdir -p "$recipe_dir"
cp ./rocky9-systemd.json "$recipe_dir/rocky9-systemd.json"
cd ~
sandbox-container --container-toolchain add "$recipe_dir/rocky9-systemd.json"
```

The wrapper pulls the pinned image into the shared toolchain library and runs
an offline check for Rocky Linux 9 and systemd. Sessions that already have a
container engine can use the image immediately; if a session started before the
library held any images, open a new session to start its engine.

Managing the toolchain:

```bash
sandbox-container --container-toolchain list
sandbox-container --container-toolchain verify rocky9-systemd
sandbox-container --container-toolchain remove rocky9-systemd
```

Close running sessions that have a container engine before removing or
replacing an image toolchain.

### Windows (Podman Machine)

Use this workflow from Windows PowerShell when the sandbox runs in Podman
Desktop's WSL-backed Podman Machine. If you run rootless Podman and a Linux
sandbox wrapper natively inside a standalone WSL2 Linux distribution instead,
follow [Linux and WSL](#linux-and-wsl).

Prerequisites:
- a running rootless Podman Machine with the WSL provider and a configured
  sandbox wrapper (`--container-setup`);
- this checkout and the recipe folder on a local Windows drive letter;
- network access to Docker Hub from the machine during registration (on a
  network that re-signs TLS, import Windows certificates once with
  `podman machine stop`, `podman machine set --import-native-ca`,
  `podman machine start`).

From PowerShell in this checkout, copy the recipe outside every
session-writable workspace and register it from outside the workspace with any
sandbox wrapper (for example `sandbox-container` or `codex-container`):

```powershell
$recipeDir = Join-Path $env:LOCALAPPDATA 'rocky9-systemd-toolchain'
New-Item -ItemType Directory -Force -Path $recipeDir | Out-Null
$recipe = Join-Path $recipeDir 'rocky9-systemd.json'
Copy-Item -LiteralPath .\rocky9-systemd.json -Destination $recipe
Set-Location $env:USERPROFILE
sandbox-container --container-toolchain add $recipe
```

Listing, verifying, and removing work the same way from PowerShell (`list`,
`verify rocky9-systemd`, `remove rocky9-systemd`). If you recreate the Podman
Machine, its toolchain library is removed: rerun `--container-setup` and then
register the recipe again.

## Image reference

Use the exact image reference listed under `rocky9-systemd` in `/toolchains/toolchains.md`.

```text
docker.io/rockylinux/rockylinux:9-ubi-init@sha256:99cbe0f114cc4a71cca40a014d690251bb13df65ebc3fb06ff6ec1037e0e1086
```

## Verify systemd in the session

Start a sandbox session from this checkout (for example `sandbox-container`,
`claude-container`, or `codex-container`), then verify that `rocky9-systemd`
is listed in `/toolchains/toolchains.md` and run the offline smoke test with
Bash, Python 3, and the session's Podman client:

```bash
# On the host (Linux, WSL2, or PowerShell), from this checkout:
sandbox-container

# Inside the sandbox session:
grep -A6 '^## rocky9-systemd' /toolchains/toolchains.md
bash tests/smoke-systemd.sh
```

You can also run the smoke test non-interactively with `sandbox-container -c 'bash tests/smoke-systemd.sh'`.

The smoke test starts the image offline, verifies that systemd is PID 1, waits
for systemd to reach `running` or `degraded`, and checks that a transient
service starts and writes to the journal. It removes its container on exit and
prints the failed step if a check fails.

For end-to-end service tests, set `image` to the pinned reference from
`/toolchains/toolchains.md` and start a disposable target:

```bash
image=docker.io/rockylinux/rockylinux:9-ubi-init@sha256:99cbe0f114cc4a71cca40a014d690251bb13df65ebc3fb06ff6ec1037e0e1086
target=$(podman run --detach --rm --pull=never --network=none \
    --systemd=always --entrypoint /sbin/init "$image")
podman exec "$target" timeout 120 sh -c '
    until systemctl is-system-running 2>/dev/null | grep -qxE "running|degraded"; do
        sleep 1
    done
'
# Run the service tests with podman exec "$target" ...
podman stop "$target"
```
