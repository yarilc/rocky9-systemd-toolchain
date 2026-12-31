# rocky9-systemd-toolchain

A Rocky Linux 9 init image for end-to-end tests that manage systemd services in a sandbox session, paired with its companion Rocky Linux 9 RPM dependency mirror profile (`baseos`, `appstream`, and `extras`).

## What this kit provides

- `recipes/rocky9-systemd.x86_64.json` and `recipes/rocky9-systemd.aarch64.json`: schema 2 image-only toolchain recipes (`version: "1.1.0"`, `default: false`, `registries: ["rocky9"]`) pinning `docker.io/rockylinux/rockylinux:9-ubi-init` by architecture-specific OCI digest.
- `mirrors/rocky9.x86_64.json` (`revision: "9-x86_64-1"`) and `mirrors/rocky9.aarch64.json` (`revision: "9-aarch64-1"`): schema 1 public dependency mirror profiles (`name: "rocky9"`, `default: false`) covering Rocky Linux 9 `baseos`, `appstream`, and `extras` on `https://dl.rockylinux.org/pub/rocky/9/`, with no LAN exceptions or credentials.

## Architecture status

| Target Linux architecture | Recipe | Mirror profile | Status |
| --- | --- | --- | --- |
| `x86_64` (`amd64`) | `recipes/rocky9-systemd.x86_64.json` | `mirrors/rocky9.x86_64.json` | Reviewed and pinned (`1.1.0`, `9-x86_64-1`) |
| `aarch64` (`arm64`) | `recipes/rocky9-systemd.aarch64.json` | `mirrors/rocky9.aarch64.json` | Reviewed and pinned (`1.1.0`, `9-aarch64-1`) |

`build.sh` and `build.ps1` auto-detect the host architecture (normalizing `amd64`/`x64` to `x86_64` and `arm64` to `aarch64`) and accept `--arch` / `-Arch`. Unsupported architectures fail cleanly before writing anything and list the available architectures.

## Operators

Every sandbox wrapper (`hull-core`, `hull-amber`, `hull-cobalt`,
`hull-jade`, `hull-opal`, `hull-quartz`, or `hull-slate`) shares one
toolchain library and one dependency mirror library. On native Linux and
standalone WSL2 both are on the host; through the Windows or macOS Podman
Machine the toolchains are inside the machine, while mirror profiles and saved
recipes stay on the host. `build.sh`
(Linux, standalone WSL2, and macOS) and `build.ps1` (Windows PowerShell 5.1 and
PowerShell 7) install the architecture-matched `rocky9-systemd-1.1.0.json` and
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
the kit directory.

### Releases

Install the kit from its [GitHub Releases](https://github.com/yarilc/rocky9-systemd-toolchain/releases), not from a clone: `main` can hold changes that no release has smoke-tested yet. Each release publishes the kit in two formats, `rocky9-systemd-toolchain-vX.Y.Z.tar.gz` and `rocky9-systemd-toolchain-vX.Y.Z.zip`, with `SHA256SUMS` and a build provenance attestation for each archive. The archive holds everything the operator steps below use; tests, planning files and CI configuration stay in the repository.

The steps below install version `1.1.0`, the version of this README. Before you run the archive's files, verify both:
- **Checksum:** detects a damaged or incomplete download.
- **Attestation:** `gh attestation verify` checks, with the [GitHub CLI](https://cli.github.com/), that the archive was built by this repository's release workflow. If you cannot install the GitHub CLI, the checksum alone still detects a damaged download, but it does not prove where the archive came from.

Each archive extracts into its own versioned directory, such as `rocky9-systemd-toolchain-v1.1.0/`. Extract it under a kit directory such as `~/kits/` or `C:\Kits\`, never directly in your home directory: `build.sh` and `build.ps1` stop there and ask you to move the kit into a subdirectory.

### Linux and WSL

Use this workflow on a native Linux host (`x86_64` or `aarch64`) or inside a
standalone WSL2 Linux distribution (for example Ubuntu in WSL2) that runs its
own rootless Podman engine and Linux sandbox wrapper. On Apple Silicon macOS
with Homebrew `podman` and its `hull` Podman Machine, follow [macOS (Apple Silicon Podman Machine)](#macos-apple-silicon-podman-machine).
If you run the sandbox from Windows PowerShell with `podman.exe` and its
WSL-backed `hull` Podman Machine instead, follow [Windows (Podman Machine)](#windows-podman-machine).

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
- on standalone WSL2, keep the kit and the recipe directory on the native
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

#### Install from a release

Download the release into `~/kits`, verify it and extract it:

```bash
mkdir -p ~/kits && cd ~/kits
curl -fLO https://github.com/yarilc/rocky9-systemd-toolchain/releases/download/v1.1.0/rocky9-systemd-toolchain-v1.1.0.tar.gz
curl -fLO https://github.com/yarilc/rocky9-systemd-toolchain/releases/download/v1.1.0/SHA256SUMS
grep ' rocky9-systemd-toolchain-v1.1.0.tar.gz$' SHA256SUMS | sha256sum -c -
gh attestation verify rocky9-systemd-toolchain-v1.1.0.tar.gz --repo yarilc/rocky9-systemd-toolchain \
  --signer-workflow yarilc/rocky9-systemd-toolchain/.github/workflows/release.yml
tar -xzf rocky9-systemd-toolchain-v1.1.0.tar.gz
```

Install the recipe and companion mirror profile as your own user, not root:

```bash
cd ~/kits/rocky9-systemd-toolchain-v1.1.0
./build.sh
```

`build.sh` creates `${XDG_CONFIG_HOME:-~/.config}/rocky9-systemd-toolchain`
with mode `0700` (override with `--recipe-dir DIR` outside the kit) and writes
both `rocky9-systemd-1.1.0.json` and `rocky9-mirror-9-<arch>-1.json`
atomically. Useful options:
- `--arch x86_64|aarch64`: override architecture auto-detection (`amd64`/`x64` and `arm64` are normalized);
- `--recipe-dir DIR`: install into a private directory outside the kit;
- `--mirror-name NAME`: install the mirror profile under a custom name (default `rocky9`);
- `--mirror-default`: set `"default": true` on the installed mirror profile (default `false`);
- `--no-register-hint`: omit installed paths and registration commands.

With the kit in `~/kits/rocky9-systemd-toolchain-v1.1.0`, `./build.sh` prints two separate registration
blocks (run the exact commands that `./build.sh` prints for your kit directory):

```bash
# 1. Register the Rocky Linux 9 systemd image toolchain:
cd /home/me/kits/rocky9-systemd-toolchain-v1.1.0 && hull-core --hull-toolchain add /home/me/.config/rocky9-systemd-toolchain/rocky9-systemd-1.1.0.json

# 2. Optionally register and verify the Rocky Linux 9 RPM mirror profile (for mirror or provider mode):
cd /home/me/kits/rocky9-systemd-toolchain-v1.1.0 && hull-core --hull-mirror add /home/me/.config/rocky9-systemd-toolchain/rocky9-mirror-9-x86_64-1.json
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

Use this workflow from Windows PowerShell when the sandbox runs in the
WSL-backed `hull` Podman Machine of `podman.exe`. If you run rootless Podman
and a Linux sandbox wrapper natively inside a standalone WSL2 Linux
distribution instead, follow [Linux and WSL](#linux-and-wsl).

Prerequisites:
- `podman.exe` on `PATH` with WSL, and the `hull` Podman Machine that a
  wrapper's `--hull-install` or `--hull-setup` creates (it may be stopped: the
  wrappers start and stop it), for registration;
- Windows PowerShell 5.1 or PowerShell 7 allowing local scripts (for example
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`);
- the kit and the recipe directory on a local Windows drive letter;
- network access to Docker Hub from the machine during toolchain registration,
  and to `dl.rockylinux.org` during optional mirror verification (on a network
  that re-signs TLS, enable host CA trust in `--hull-install` / `--hull-setup`,
  which imports the Windows certificates into the `hull` machine with Podman
  6.0+, or import them once while no sandbox session is running with
  `podman machine stop hull`, `podman machine set hull --import-native-ca` and
  `podman machine start hull`).

#### Install from a release

From PowerShell, download the release into `C:\Kits`, compare the archive with its `SHA256SUMS` line, verify its attestation and extract it:

```powershell
New-Item -ItemType Directory -Force -Path C:\Kits | Out-Null
Set-Location -LiteralPath C:\Kits
Invoke-WebRequest -UseBasicParsing -OutFile rocky9-systemd-toolchain-v1.1.0.zip -Uri https://github.com/yarilc/rocky9-systemd-toolchain/releases/download/v1.1.0/rocky9-systemd-toolchain-v1.1.0.zip
Invoke-WebRequest -UseBasicParsing -OutFile SHA256SUMS -Uri https://github.com/yarilc/rocky9-systemd-toolchain/releases/download/v1.1.0/SHA256SUMS
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath rocky9-systemd-toolchain-v1.1.0.zip).Hash.ToLowerInvariant()
if (-not (Get-Content -LiteralPath SHA256SUMS | Where-Object { $_ -eq "$hash  rocky9-systemd-toolchain-v1.1.0.zip" })) { throw 'rocky9-systemd-toolchain-v1.1.0.zip does not match SHA256SUMS' }
gh attestation verify rocky9-systemd-toolchain-v1.1.0.zip --repo yarilc/rocky9-systemd-toolchain --signer-workflow yarilc/rocky9-systemd-toolchain/.github/workflows/release.yml
Expand-Archive -LiteralPath rocky9-systemd-toolchain-v1.1.0.zip -DestinationPath C:\Kits
```

If you downloaded the archive with a browser instead, Windows marks the extracted scripts as downloaded from the internet and `RemoteSigned` refuses to run them. After verifying the archive, unblock them once:

```powershell
Get-ChildItem -LiteralPath C:\Kits\rocky9-systemd-toolchain-v1.1.0 -Recurse | Unblock-File
```

Then install the recipe and companion mirror profile from the extracted directory:

```powershell
Set-Location -LiteralPath C:\Kits\rocky9-systemd-toolchain-v1.1.0
.\build.ps1
```

`build.ps1` writes both `rocky9-systemd-1.1.0.json` and
`rocky9-mirror-9-<arch>-1.json` (LF, UTF-8 without BOM) atomically under
`%LOCALAPPDATA%\rocky9-systemd-toolchain` without using the Podman Machine.
Supported parameters: `-Arch` (`x86_64` or `aarch64`), `-RecipeDir` (on a drive
letter outside the kit), `-MirrorName` (default `rocky9`), `-MirrorDefault`,
and `-NoRegisterHint`.
With the kit in `C:\Kits\rocky9-systemd-toolchain-v1.1.0`, `.\build.ps1` prints two separate registration blocks
(run the exact commands printed by `.\build.ps1`):

```powershell
# 1. Register the Rocky Linux 9 systemd image toolchain:
Set-Location -LiteralPath 'C:\Kits\rocky9-systemd-toolchain-v1.1.0'
hull-core --hull-toolchain add 'C:\Users\me\AppData\Local\rocky9-systemd-toolchain\rocky9-systemd-1.1.0.json'

# 2. Optionally register and verify the Rocky Linux 9 RPM mirror profile (for mirror or provider mode):
Set-Location -LiteralPath 'C:\Kits\rocky9-systemd-toolchain-v1.1.0'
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
and `--hull-mirror list`, `verify rocky9`, `remove rocky9`).

If you recreate the Podman Machine, the toolchain library inside it is
removed, but your `rocky9` mirror profile stays on the host in
`%USERPROFILE%\.config\hull\shared\mirrors\` and the saved `rocky9-systemd`
recipe in `%USERPROFILE%\.config\hull\shared\toolchains\`. Rerun
`--hull-setup` and accept its prompt to restore the saved toolchains, or run
`hull-core --hull-toolchain restore`, which pulls the pinned image again; you
do not add the recipe or the mirror profile again.

### macOS (Apple Silicon Podman Machine)

Use this workflow from a native macOS terminal (`zsh` or `bash`) on Apple
Silicon (`arm64` / `aarch64`) when running Homebrew `podman` and its `hull`
Podman Machine with a managed sandbox command.

Prerequisites:
- the `hull` Podman Machine (`podman machine list`) that a wrapper's
  `--hull-setup` creates (it may be stopped: the wrappers start and stop it),
  with an engine image that supports nested systemd cgroup delegation;
- Python 3 on macOS (also required by the sandbox wrapper);
- keep the kit and `--recipe-dir` under a host path shared with the
  Podman Machine (such as `~/kits/rocky9-systemd-toolchain-v1.1.0` and the default
  `~/.config/rocky9-systemd-toolchain`), outside every sandbox workspace;
- network access to Docker Hub from the Podman Machine during toolchain
  registration, and to `dl.rockylinux.org` during optional mirror verification
  (behind a TLS-intercepting proxy, enable host CA trust in `--hull-setup`,
  which imports the macOS CAs into `hull`).

#### Install from a release

From a native macOS terminal, download the release into `~/kits`, verify it and extract it (macOS uses `shasum -a 256` for the checksum):

```bash
mkdir -p ~/kits && cd ~/kits
curl -fLO https://github.com/yarilc/rocky9-systemd-toolchain/releases/download/v1.1.0/rocky9-systemd-toolchain-v1.1.0.tar.gz
curl -fLO https://github.com/yarilc/rocky9-systemd-toolchain/releases/download/v1.1.0/SHA256SUMS
grep ' rocky9-systemd-toolchain-v1.1.0.tar.gz$' SHA256SUMS | shasum -a 256 -c -
gh attestation verify rocky9-systemd-toolchain-v1.1.0.tar.gz --repo yarilc/rocky9-systemd-toolchain \
  --signer-workflow yarilc/rocky9-systemd-toolchain/.github/workflows/release.yml
tar -xzf rocky9-systemd-toolchain-v1.1.0.tar.gz
```

Then install the recipe and mirror profile from the extracted directory:

```bash
cd ~/kits/rocky9-systemd-toolchain-v1.1.0
./build.sh
```

`build.sh` automatically normalizes `arm64` to `aarch64`, selects
`recipes/rocky9-systemd.aarch64.json` and `mirrors/rocky9.aarch64.json`, writes
`rocky9-systemd-1.1.0.json` and `rocky9-mirror-9-aarch64-1.json` under
`~/.config/rocky9-systemd-toolchain` (mode `0700`), and prints the exact
commands to run directly from your macOS terminal — no manual
`podman machine ssh` is required. Run the printed `--hull-toolchain add`
command (and optionally `--hull-mirror add` and `verify`) with any
configured sandbox wrapper (`hull-core`, `hull-amber`,
`hull-jade`, etc.), never from `~`.

If you recreate the Podman Machine, the toolchain library inside it is
removed, but your `rocky9` mirror profile stays on the Mac in
`~/.config/hull/shared/mirrors/` and the saved `rocky9-systemd` recipe in
`~/.config/hull/shared/toolchains/`. Rerun `--hull-setup` and accept its
prompt to restore the saved toolchains, or run
`hull-core --hull-toolchain restore`, which pulls the pinned image again; you
do not add the recipe or the mirror profile again.

## Image reference

Use the exact image reference listed under `rocky9-systemd` in `/toolchains/toolchains.md`:

- `x86_64`:
  ```text
  docker.io/rockylinux/rockylinux:9-ubi-init@sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d
  ```
- `aarch64`:
  ```text
  docker.io/rockylinux/rockylinux:9-ubi-init@sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25
  ```

## Verify systemd in the session (offline)

Check the registered image from the host with any wrapper:

```bash
hull-core --hull-toolchain verify rocky9-systemd
```

Then start a sandbox session from a project directory (for example with
`hull-core`, `hull-amber`, or `hull-jade`) and check that `rocky9-systemd` is
listed in `/toolchains/toolchains.md`:

```bash
grep -A8 '^## rocky9-systemd' /toolchains/toolchains.md
```

For end-to-end service tests, set `image` to the pinned reference from
`/toolchains/toolchains.md` and start a disposable target:

```bash
image=docker.io/rockylinux/rockylinux:9-ubi-init@sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d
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

## Upgrading and rolling back

- **Upgrading:** install the new release next to the current one, as in your
  platform's section, for example into `~/kits/rocky9-systemd-toolchain-vX.Y.Z/` or
  `C:\Kits\rocky9-systemd-toolchain-vX.Y.Z\`. Run its `./build.sh` or `.\build.ps1` and the
  printed commands: the new toolchain version replaces `rocky9-systemd`, and a
  new mirror profile revision replaces `rocky9`. Close running sessions that
  have a container engine before replacing an image toolchain. Keep the
  previous directory until you no longer need to roll back, then delete it with
  its archive.
- **Rolling back:** in the previous version's directory, run `./build.sh` or
  `.\build.ps1` again with the same options, then its printed commands. This
  registers the previous recipe again.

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
image=docker.io/rockylinux/rockylinux:9-ubi-init@sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d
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

## Maintainers: working from a clone

Kit maintainers work from a clone of `main`, which can hold unreleased changes:

```bash
git clone https://github.com/yarilc/rocky9-systemd-toolchain.git ~/kits/rocky9-systemd-toolchain
cd ~/kits/rocky9-systemd-toolchain
```

Update the clone with `git pull`. Build and register from the clone as an operator does from a release. If the kit is cloned directly inside `~` (`~/rocky9-systemd-toolchain`), the printed commands enter the kit's `tests` directory so that `add` passes the location check even with worktree scope enabled.

### Session smoke tests

Start a sandbox session from the clone and run the offline smoke test with Bash, Python 3, and the session's Podman client:

```bash
# On the host (Linux, WSL2, or PowerShell), from the clone:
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


### DNF mirror smoke test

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

### Host unit tests

Run the installer and schema test suites on the host (no network or container
pulls required):

- Linux, WSL2, or macOS (use a private `0700` temporary directory for `trusted()` tests; set `HULL_REFERENCE_DIR` to also cross-validate against `hull`):
  ```bash
  ROCKY9_TOOLCHAIN_TEST_TMPDIR="$HOME/.cache" \
      HULL_REFERENCE_DIR=../hull \
      python3 -m unittest discover -s tests -v
  ```
- Windows PowerShell 5.1 or PowerShell 7:
  ```powershell
  powershell -NoProfile -ExecutionPolicy Bypass -File tests\build_ps1_tests.ps1
  pwsh -NoProfile -File tests\build_ps1_tests.ps1
  ```
  On Linux or macOS with PowerShell 7, run `pwsh -NoProfile -File tests/build_ps1_tests.ps1`.

### Releasing

A release bumps `VERSION` and updates this README's release names, download paths and printed examples to the new version in the same commit: the release packaging refuses a README that names another version.

Before a version is tagged, an operator runs the offline smoke tests
(`tests/smoke-systemd.sh`) in Hull sessions on x86_64 and on aarch64 and records both runs in
`release-smoke.json`, committing only that file on the tested commit. The
release workflow publishes nothing unless that record confirms the tagged
version on both architectures with no other change since the tested commit.
Mirror smoke tests are manual checks outside this gate. The shared release
files come from hull; see its `docs/propagation.md`, section "Toolchain
kits".
