# rocky9-systemd-toolchain

A Rocky Linux 9 init image for end-to-end tests that manage systemd services in a sandbox session, paired with its companion Rocky Linux 9 RPM dependency mirror profile (`baseos`, `appstream`, and `extras`).

## What this kit provides

- `recipes/rocky9-systemd.x86_64.json` and `recipes/rocky9-systemd.aarch64.json`: schema 2 image-only toolchain recipes (`version: "1.0.0"`, `default: false`, `registries: ["rocky9"]`) pinning `docker.io/rockylinux/rockylinux:9-ubi-init` by architecture-specific OCI digest.
- `mirrors/rocky9.x86_64.json` (`revision: "9-x86_64-1"`) and `mirrors/rocky9.aarch64.json` (`revision: "9-aarch64-1"`): schema 1 public dependency mirror profiles (`name: "rocky9"`, `default: false`) covering Rocky Linux 9 `baseos`, `appstream`, and `extras` on `https://dl.rockylinux.org/pub/rocky/9/`, with no LAN exceptions or credentials.

## Architecture status

| Target Linux architecture | Recipe | Mirror profile | Status |
| --- | --- | --- | --- |
| `x86_64` (`amd64`) | `recipes/rocky9-systemd.x86_64.json` | `mirrors/rocky9.x86_64.json` | Reviewed and pinned (`1.0.0`, `9-x86_64-1`) |
| `aarch64` (`arm64`) | `recipes/rocky9-systemd.aarch64.json` | `mirrors/rocky9.aarch64.json` | Reviewed and pinned (`1.0.0`, `9-aarch64-1`) |

`build.sh` and `build.ps1` auto-detect the host architecture (normalizing `amd64`/`x64` to `x86_64` and `arm64` to `aarch64`) and accept `--arch` / `-Arch`. Unsupported architectures fail cleanly before writing anything and list the available architectures.

## Operators

Every sandbox wrapper (`hull-core`, `hull-amber`, `hull-jade`,
`hull-slate`, `hull-quartz`, or `hull-cobalt`) shares one
host toolchain library and one host dependency mirror library. `build.sh`
(Linux, standalone WSL2, and macOS) and `build.ps1` (Windows PowerShell 5.1 and
PowerShell 7) install the architecture-matched `rocky9-systemd-1.0.0.json` and
`rocky9-mirror-9-<arch>-1.json` (`rocky9-mirror-9-x86_64-1.json` or
`rocky9-mirror-9-aarch64-1.json`) in your configuration directory, outside every
session-writable workspace: the wrappers refuse recipe and mirror files inside
a session's writable mounts. Nothing is built: the recipe pins the Rocky Linux 9
init image by digest, and registration pulls it. The scripts never mutate
sandbox libraries: they print separate commands to register `rocky9-systemd`
and optionally the Rocky Linux 9 RPM mirror profile. Run the commands printed
by the script as shown.

**Why not from `~`.** Both `--hull-toolchain add` and
`--hull-mirror add` refuse files inside the directory they run from, or
inside that directory's parent when setup saved the worktree scope. The output
directory sits under your home directory, so the printed commands first enter
the kit directory, or the kit's `tests` directory when the kit sits directly in
your home directory.

### Linux and WSL

Use this workflow on a native Linux host (`x86_64` or `aarch64`) or inside a
standalone WSL2 Linux distribution (for example Ubuntu in WSL2) that runs its
own rootless Podman engine and Linux sandbox wrapper. On Apple Silicon macOS
with Podman Desktop, follow [macOS (Apple Silicon Podman Machine)](#macos-apple-silicon-podman-machine).
If you run the sandbox from Windows PowerShell with Podman Desktop's WSL-backed
Podman Machine instead, follow [Windows (Podman Machine)](#windows-podman-machine).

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
- private `0700` directory ancestors for the output directory (not writable by
  group or others, as required by `--hull-mirror add` `trusted()` checks;
  if an ancestor such as `~/.config` or an earlier `~/.config/rocky9-systemd-toolchain`
  is `0775`, fix it with `chmod 700 ~/.config` or `chmod 700 ~/.config/rocky9-systemd-toolchain`);
- a configured sandbox wrapper (`--hull-setup`) with an engine image that
  supports nested systemd cgroup delegation;
- Python 3, which `build.sh` and the sandbox wrappers need on the host;
- network access to Docker Hub during toolchain registration, and to
  `dl.rockylinux.org` during optional mirror verification (behind a
  TLS-intercepting proxy, enable host CA trust in `--hull-setup`).

Install the recipe and companion mirror profile as your own user, not root:

```bash
git clone https://github.com/yarilc/rocky9-systemd-toolchain.git ~/kits/rocky9-systemd-toolchain
cd ~/kits/rocky9-systemd-toolchain
./build.sh
```

`build.sh` creates `${XDG_CONFIG_HOME:-~/.config}/rocky9-systemd-toolchain`
with mode `0700` (override with `--recipe-dir DIR` outside the kit) and writes
both `rocky9-systemd-1.0.0.json` and `rocky9-mirror-9-<arch>-1.json`
atomically. Useful options:
- `--arch x86_64|aarch64`: override architecture auto-detection (`amd64`/`x64` and `arm64` are normalized);
- `--recipe-dir DIR`: install into a private directory outside the kit;
- `--mirror-name NAME`: install the mirror profile under a custom name (default `rocky9`);
- `--mirror-default`: set `"default": true` on the installed mirror profile (default `false`);
- `--no-register-hint`: omit installed paths and registration commands.

With the clone above, `./build.sh` prints two separate registration blocks (run
the exact commands that `./build.sh` prints for your checkout):

```bash
# 1. Register the Rocky Linux 9 systemd image toolchain:
cd /home/me/kits/rocky9-systemd-toolchain && hull-core --hull-toolchain add /home/me/.config/rocky9-systemd-toolchain/rocky9-systemd-1.0.0.json

# 2. Optionally register and verify the Rocky Linux 9 RPM mirror profile (for mirror or provider mode):
cd /home/me/kits/rocky9-systemd-toolchain && hull-core --hull-mirror add /home/me/.config/rocky9-systemd-toolchain/rocky9-mirror-9-x86_64-1.json
hull-core --hull-mirror verify rocky9
```

Any wrapper can run these commands in place of `hull-core`. A recipe
copied by hand as `rocky9-systemd.json` with an earlier version of this README
can be deleted: it has the same image reference.

The toolchain command pulls the pinned image into the shared toolchain library
and runs an offline check for Rocky Linux 9 and systemd. Sessions that already
have a container engine can use the image immediately; if a session started
before the library held any images, open a new session to start its engine.

Managing the toolchain and optional mirror profile:

```bash
hull-core --hull-toolchain list
hull-core --hull-toolchain verify rocky9-systemd
hull-core --hull-toolchain remove rocky9-systemd

hull-core --hull-mirror list
hull-core --hull-mirror verify rocky9
hull-core --hull-mirror remove rocky9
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
  sandbox wrapper (`--hull-setup`), for registration;
- Windows PowerShell 5.1 or PowerShell 7 allowing local scripts (for example
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`);
- this checkout and the recipe directory on a local Windows drive letter;
- network access to Docker Hub from the machine during toolchain registration,
  and to `dl.rockylinux.org` during optional mirror verification (on a network
  that re-signs TLS, import Windows certificates once with
  `podman machine stop`, `podman machine set --import-native-ca`,
  `podman machine start`).

From PowerShell, in this checkout on a local drive, install the recipe and
companion mirror profile:

```powershell
git clone https://github.com/yarilc/rocky9-systemd-toolchain.git C:\Kits\rocky9-systemd-toolchain
cd C:\Kits\rocky9-systemd-toolchain
.\build.ps1
```

`build.ps1` writes both `rocky9-systemd-1.0.0.json` and
`rocky9-mirror-9-<arch>-1.json` (LF, UTF-8 without BOM) atomically under
`%LOCALAPPDATA%\rocky9-systemd-toolchain` without using the Podman Machine.
Supported parameters: `-Arch` (`x86_64` or `aarch64`), `-RecipeDir` (on a drive
letter outside the kit), `-MirrorName` (default `rocky9`), `-MirrorDefault`,
and `-NoRegisterHint`.
With the clone above, `.\build.ps1` prints two separate registration blocks
(run the exact commands printed by `.\build.ps1`):

```powershell
# 1. Register the Rocky Linux 9 systemd image toolchain:
Set-Location -LiteralPath 'C:\Kits\rocky9-systemd-toolchain'
hull-core --hull-toolchain add 'C:\Users\me\AppData\Local\rocky9-systemd-toolchain\rocky9-systemd-1.0.0.json'

# 2. Optionally register and verify the Rocky Linux 9 RPM mirror profile (for mirror or provider mode):
Set-Location -LiteralPath 'C:\Kits\rocky9-systemd-toolchain'
hull-core --hull-mirror add 'C:\Users\me\AppData\Local\rocky9-systemd-toolchain\rocky9-mirror-9-x86_64-1.json'
hull-core --hull-mirror verify 'rocky9'
```

On Windows the build sets the read-only attribute on each toolchain recipe it publishes, because the sandbox sees DrvFS files without it as group- and world-writable and refuses them; run the printed `--hull-toolchain add` command as is, without changing attributes or permissions. A rebuild replaces a read-only recipe and leaves the new one read-only; if the build fails, an existing recipe keeps its attribute.

Run these lines with any sandbox wrapper, for example `hull-core` or
`hull-jade`. Do not run them from your home folder, which contains
`%LOCALAPPDATA%`. A recipe copied by hand as `rocky9-systemd.json` with an
earlier version of this README can be deleted.

Listing, verifying, and removing work the same way from PowerShell
(`--hull-toolchain list`, `verify rocky9-systemd`, `remove rocky9-systemd`,
and `--hull-mirror list`, `verify rocky9`, `remove rocky9`). If you
recreate the Podman Machine, its toolchain and mirror libraries are removed:
rerun `--hull-setup` and then register the recipe and optional mirror
profile again.

### macOS (Apple Silicon Podman Machine)

Use this workflow from a native macOS terminal (`zsh` or `bash`) on Apple
Silicon (`arm64` / `aarch64`) when running Podman Desktop's Linux Podman
Machine with a `hull-ref-1+` managed sandbox command (`hull-ref-1+`
required for SELinux-enforcing Podman Machine Linux guests).

Prerequisites:
- a running rootless Podman Machine (`podman machine list`) and a configured
  macOS sandbox wrapper (`--hull-install` / `--hull-setup`,
  `hull-ref-1+` recommended) with an engine image that supports nested
  systemd cgroup delegation;
- Python 3 on macOS (also required by the sandbox wrapper);
- keep this checkout and `--recipe-dir` under a host path shared with the
  Podman Machine (such as `~/kits/rocky9-systemd-toolchain` and the default
  `~/.config/rocky9-systemd-toolchain`), outside every sandbox workspace;
- network access to Docker Hub from the Podman Machine during toolchain
  registration, and to `dl.rockylinux.org` during optional mirror verification
  (behind a TLS-intercepting proxy, enable host CA trust in `--hull-setup`
  and import your CA into the Podman Machine).

From a native macOS terminal:

```bash
git clone https://github.com/yarilc/rocky9-systemd-toolchain.git ~/kits/rocky9-systemd-toolchain
cd ~/kits/rocky9-systemd-toolchain
./build.sh
```

`build.sh` automatically normalizes `arm64` to `aarch64`, selects
`recipes/rocky9-systemd.aarch64.json` and `mirrors/rocky9.aarch64.json`, writes
`rocky9-systemd-1.0.0.json` and `rocky9-mirror-9-aarch64-1.json` under
`~/.config/rocky9-systemd-toolchain` (mode `0700`), and prints the exact
commands to run directly from your macOS terminal — no manual
`podman machine ssh` is required. Run the printed `--hull-toolchain add`
command (and optionally `--hull-mirror add` and `verify`) with any
configured sandbox wrapper (`hull-core`, `hull-amber`,
`hull-jade`, etc.), never from `~`.

If you recreate the Podman Machine, its toolchain and mirror libraries are
removed: rerun `--hull-install` / `--hull-setup`, then register
`rocky9-systemd` and (optionally) `rocky9` again.

## Image reference

Use the exact image reference listed under `rocky9-systemd` in `/toolchains/toolchains.md`:

- `x86_64`:
  ```text
  docker.io/rockylinux/rockylinux:9-ubi-init@sha256:3e35859042c5fd4a408d5b67c7ac4908a341530f96a5cc5798a199146e422424
  ```
- `aarch64`:
  ```text
  docker.io/rockylinux/rockylinux:9-ubi-init@sha256:3ac11d4ef36789caa30419afb95d03ee90f6b23d34d72e6d0ad5c829b49fa117
  ```

## Verify systemd in the session (offline)

Start a sandbox session from this checkout (for example `hull-core`,
`hull-amber`, or `hull-jade`), then verify that `rocky9-systemd`
is listed in `/toolchains/toolchains.md` and run the offline smoke test with
Bash, Python 3, and the session's Podman client:

```bash
# On the host (Linux, WSL2, or PowerShell), from this checkout:
hull-core

# Inside the sandbox session:
grep -A8 '^## rocky9-systemd' /toolchains/toolchains.md
bash tests/smoke-systemd.sh
```

You can also run the smoke test non-interactively with `hull-core -c 'bash tests/smoke-systemd.sh'`.

The offline smoke test starts the image with `--network=none`, verifies that
systemd is PID 1, waits for systemd to reach `running` or `degraded`, and
checks that a transient service starts and writes to the journal. It removes
its container on exit and prints the failed step if a check fails.

For end-to-end service tests, set `image` to the pinned reference from
`/toolchains/toolchains.md` and start a disposable target:

```bash
image=docker.io/rockylinux/rockylinux:9-ubi-init@sha256:3e35859042c5fd4a408d5b67c7ac4908a341530f96a5cc5798a199146e422424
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

## Use DNF through the Rocky Linux 9 dependency mirror

In `mirror` or `provider` sessions, the sandbox dependency mirror serves
operator-approved Rocky Linux 9 RPM repositories on loopback at:

- `http://127.0.0.1:18081/mirror/rocky9/baseos/`
- `http://127.0.0.1:18081/mirror/rocky9/appstream/`
- `http://127.0.0.1:18081/mirror/rocky9/extras/`

**Explicit mirror activation.** Because `rocky9-systemd` is an image-only
toolchain (`default: false`), its `registries: ["rocky9"]` metadata documents
the companion profile in `/toolchains/toolchains.md` but does not auto-select
the profile at session startup. Activate `rocky9` using either:

1. Default profile installation: run `./build.sh --mirror-default` (or
   `.\build.ps1 -MirrorDefault`) and register the resulting profile with
   `--hull-mirror add`, OR
2. Per-workspace selection: create `.hull-mirrors.json` in your workspace
   root before launching the session:
   ```json
   {"profiles": ["rocky9"]}
   ```

Inside a `mirror` or `provider` session with `rocky9` active, containers
started with `--network=host` can install signed Rocky Linux 9 RPMs with
`gpgcheck=1` and the image's bundled Rocky Linux 9 GPG key, while containers
started with `--network=none` remain completely isolated from
`127.0.0.1:18081`:

```bash
image=docker.io/rockylinux/rockylinux:9-ubi-init@sha256:3e35859042c5fd4a408d5b67c7ac4908a341530f96a5cc5798a199146e422424
target=$(podman run --detach --rm --pull=never --network=host \
    --entrypoint /bin/sh "$image" -c 'sleep 300')
podman exec "$target" dnf -y --disablerepo='*' \
    --repofrompath='m-baseos,http://127.0.0.1:18081/mirror/rocky9/baseos/' \
    --repofrompath='m-app,http://127.0.0.1:18081/mirror/rocky9/appstream/' \
    --enablerepo=m-baseos --enablerepo=m-app \
    --setopt=m-baseos.skip_if_unavailable=False --setopt=m-app.skip_if_unavailable=False \
    --setopt=m-baseos.gpgcheck=1 --setopt=m-app.gpgcheck=1 \
    --setopt=m-baseos.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
    --setopt=m-app.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
    install tree
podman stop "$target"
```

With `skip_if_unavailable=False` for both repositories, `dnf` reports an
unreachable mirror as such, whatever the image's `/etc/dnf/dnf.conf` sets,
instead of skipping it and reporting only a missing package. You can use the
same `dnf` flags inside a `Containerfile` built with
`podman build --pull=never --network=host`. Add
`--repofrompath='m-extras,http://127.0.0.1:18081/mirror/rocky9/extras/'` when a
package requires the `extras` repository.

### Verify DNF through the mirror in a session

With `rocky9-systemd` registered and `rocky9` active in a `mirror` or
`provider` session, run the mirror smoke test (defaults to installing `tree`;
pass a different package name as the first argument, or set
`ROCKY9_MIRROR_PROFILE` when registered under a custom name):

```bash
bash tests/smoke-dnf-mirror.sh
# Or non-interactively from the host:
hull-core -c 'bash tests/smoke-dnf-mirror.sh'
```

`tests/smoke-dnf-mirror.sh` verifies rootless Podman, confirms the pinned image
is available, checks `http://127.0.0.1:18081/mirror/rocky9/baseos/repodata/repomd.xml`,
installs the package with `gpgcheck=1` and `RPM-GPG-KEY-Rocky-9` inside a
disposable container, verifies `--network=none` cannot reach the mirror, and
removes its containers on exit.

## Host unit tests

Run the installer and schema test suites on the host (no network or container
pulls required):

- Linux, WSL2, or macOS (use a private `0700` temporary directory for `trusted()` tests; set `HULL_REFERENCE_DIR` to also cross-validate against `hull-core`):
  ```bash
  ROCKY9_TOOLCHAIN_TEST_TMPDIR="$HOME/.cache" \
      HULL_REFERENCE_DIR=../hull-core \
      python3 -m unittest discover -s tests -v
  ```
- Windows PowerShell 5.1 or PowerShell 7:
  ```powershell
  powershell -NoProfile -ExecutionPolicy Bypass -File tests\build_ps1_tests.ps1
  pwsh -NoProfile -File tests/build_ps1_tests.ps1
  ```

## Releases

Each kit version is published as a GitHub Release of
[`yarilc/rocky9-systemd-toolchain`](https://github.com/yarilc/rocky9-systemd-toolchain/releases) with a source
archive in two formats (`rocky9-systemd-toolchain-vX.Y.Z.tar.gz` and `.zip`), `SHA256SUMS` and
a build provenance attestation for each file. Download the archive and
`SHA256SUMS`, then verify them before use:

```bash
sha256sum -c --ignore-missing SHA256SUMS
gh attestation verify rocky9-systemd-toolchain-vX.Y.Z.tar.gz --repo yarilc/rocky9-systemd-toolchain
```

The archive holds the files an operator needs to build and register the
toolchain; tests, planning files and CI configuration stay in the repository.

Before a version is tagged, an operator runs the offline smoke tests
(`tests/smoke-systemd.sh`) in Hull sessions on x86_64 and on aarch64 and records both runs in
`release-smoke.json`, committing only that file on the tested commit. The
release workflow publishes nothing unless that record confirms the tagged
version on both architectures with no other change since the tested commit.
Mirror smoke tests are manual checks outside this gate. The shared release
files come from hull-core; see its `docs/propagation.md`, section "Toolchain
kits".
