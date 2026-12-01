# Design: Add `aarch64` Support and macOS Apple Silicon Workflow

## Upstream Verification (2026-12-01)

- `docker.io/rockylinux/rockylinux:9-ubi-init`:
  - `x86_64` (`linux/amd64`): `docker.io/rockylinux/rockylinux:9-ubi-init@sha256:99cbe0f114cc4a71cca40a014d690251bb13df65ebc3fb06ff6ec1037e0e1086` (existing pin)
  - `aarch64` (`linux/arm64/v8`): `docker.io/rockylinux/rockylinux:9-ubi-init@sha256:6e04b867e63ac2a5c473bbe838e36661f48cb89227ee2761ba8efe02e04ff052` (verified OCI config `os=linux`, `architecture=arm64`, `variant=v8`)
- Rocky Linux 9 `aarch64` RPM repositories (all verified HTTP 200 on `repodata/repomd.xml`):
  - `https://dl.rockylinux.org/pub/rocky/9/BaseOS/aarch64/os/`
  - `https://dl.rockylinux.org/pub/rocky/9/AppStream/aarch64/os/`
  - `https://dl.rockylinux.org/pub/rocky/9/extras/aarch64/os/`

## Repository Layout & Installer Design

- Move `rocky9-systemd.json` -> `recipes/rocky9-systemd.x86_64.json` and add `recipes/rocky9-systemd.aarch64.json`.
- Move `mirrors/rocky9.json` -> `mirrors/rocky9.x86_64.json` and add `mirrors/rocky9.aarch64.json` (`revision: "9-aarch64-1"`).
- `build.sh` and `build.ps1`:
  - Accept `--arch` / `-Arch`, auto-detecting host architecture when omitted and normalizing `amd64`/`x64` -> `x86_64`, `arm64` -> `aarch64`.
  - Compute available architectures as the sorted intersection of `recipes/rocky9-systemd.<arch>.json` and `mirrors/rocky9.<arch>.json`.
  - Reject unsupported architectures before touching the filesystem, listing available architectures (`aarch64, x86_64`).
  - Write `rocky9-systemd-1.0.0.json` and `<mirror-name>-mirror-9-<arch>-1.json` atomically.

## Smoke Scripts & macOS Model B

- `tests/smoke-systemd.sh` and `tests/smoke-dnf-mirror.sh` normalize `uname -m` (`x86_64|amd64` -> `x86_64`, `aarch64|arm64` -> `aarch64`, fallback `x86_64`) and read `recipes/rocky9-systemd.$arch.json`.
- `README.md` documents the Model B native macOS terminal workflow (`sandbox-ref-47+` managed command + `sandbox-ref-48+` SELinux-compatible toolchain registration) without manual `podman machine ssh`, `$HOME` shared paths, host CA trust behind proxies, and nested systemd cgroup v2 eligibility in the Podman Machine.
