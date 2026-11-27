# rocky9-systemd-toolchain

A Rocky Linux 9 init image for end-to-end tests that manage systemd services in a sandbox session.

## Operators

Every sandbox wrapper (`sandbox-container`, `claude-container`, `codex-container`,
`opencode-container`, `pi-container`, or `antigravity-container`) shares one
host toolchain library. `build.sh` (Linux and WSL) and `build.ps1` (Windows)
install the kit's recipe, `rocky9-systemd.json`, in your configuration
directory, outside every session-writable workspace: the wrapper refuses recipe
files inside a session's writable mounts. Nothing is built: the recipe pins the
Rocky Linux 9 init image by digest, and registration pulls it. The scripts end
by printing the registration command; run it as printed.

**Why not from `~`.** `--container-toolchain add` also refuses a recipe inside
the directory it runs from, or inside that directory's parent when setup saved
the worktree scope. The recipe directory is inside your home directory, so the
printed command first enters the kit directory, or the kit's `tests` directory
when the kit sits directly in your home directory.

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
- on standalone WSL2, keep this checkout and the recipe directory on the native
  WSL2 Linux filesystem (`~/...`, `~/.config/...`) rather than under `/mnt/c`
  (`drvfs`) for Unix permissions, performance, and LF line endings;
- a configured sandbox wrapper (`--container-setup`) with an engine image that
  supports nested systemd cgroup delegation;
- Python 3, which the sandbox wrappers also need on the host;
- network access to Docker Hub during registration only (behind a
  TLS-intercepting proxy, enable host CA trust in `--container-setup`).

Install the recipe as your own user, not root:

```bash
git clone https://github.com/yarilc/rocky9-systemd-toolchain.git ~/kits/rocky9-systemd-toolchain
cd ~/kits/rocky9-systemd-toolchain
./build.sh
```

`build.sh` writes `rocky9-systemd-1.0.0.json` to
`${XDG_CONFIG_HOME:-~/.config}/rocky9-systemd-toolchain` (choose another
directory outside the kit with `--recipe-dir DIR`), then prints the recipe path
and the registration command (`--no-register-hint` leaves both out). With the
clone above, it prints:

```bash
cd /home/me/kits/rocky9-systemd-toolchain && sandbox-container --container-toolchain add /home/me/.config/rocky9-systemd-toolchain/rocky9-systemd-1.0.0.json
```

Any wrapper can run it in place of `sandbox-container`. A recipe copied by hand
as `rocky9-systemd.json` with an earlier version of this README can be deleted:
it has the same content.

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
  sandbox wrapper (`--container-setup`), for registration;
- Windows PowerShell 5.1 or PowerShell 7 allowing local scripts (for example
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`);
- this checkout and the recipe directory on a local Windows drive letter;
- network access to Docker Hub from the machine during registration (on a
  network that re-signs TLS, import Windows certificates once with
  `podman machine stop`, `podman machine set --import-native-ca`,
  `podman machine start`).

From PowerShell, in this checkout on a local drive, install the recipe:

```powershell
git clone https://github.com/yarilc/rocky9-systemd-toolchain.git C:\Kits\rocky9-systemd-toolchain
cd C:\Kits\rocky9-systemd-toolchain
.\build.ps1
```

`build.ps1` copies the recipe itself and does not use the Podman Machine. It
writes `rocky9-systemd-1.0.0.json` under
`%LOCALAPPDATA%\rocky9-systemd-toolchain` (override with `-RecipeDir`, on a
drive letter outside the kit), then prints the recipe path and the
registration commands. With the clone above, it prints:

```powershell
Set-Location -LiteralPath 'C:\Kits\rocky9-systemd-toolchain'
sandbox-container --container-toolchain add 'C:\Users\me\AppData\Local\rocky9-systemd-toolchain\rocky9-systemd-1.0.0.json'
```

Run both lines with any sandbox wrapper, for example `sandbox-container` or
`codex-container`. Do not run them from your home folder, which contains
`%LOCALAPPDATA%`. A recipe copied by hand as `rocky9-systemd.json`
with an earlier version of this README can be deleted.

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
