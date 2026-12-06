## MODIFIED Requirements

### Requirement: Verify Rocky Linux 9 DNF through the dependency mirror
The project SHALL provide an LF-encoded mirror smoke test (`tests/smoke-dnf-mirror.sh`) for `mirror` or `provider` sessions with `rocky9` active. It SHALL select the architecture-matched recipe (`x86_64` or `aarch64`), verify local mirror `repomd.xml` availability, install a package (default `tree`) inside a disposable `rocky9-systemd` container using `dnf` with `gpgcheck=1` and the Rocky Linux 9 GPG key, verify `--network=none` isolation, and remove its container on exit.

#### Scenario: Mirror DNF smoke test installs a signed RPM
- **WHEN** a developer runs `bash tests/smoke-dnf-mirror.sh [package]` on `x86_64` or `aarch64` in a `mirror` or `provider` session with `rocky9-systemd` and an active `rocky9` mirror profile
- **THEN** it verifies `http://127.0.0.1:18081/mirror/rocky9/baseos/repodata/repomd.xml`, installs the package with `gpgcheck=1`, `RPM-GPG-KEY-Rocky-9` and `skip_if_unavailable=False` using the architecture-matched pinned image, confirms `--network=none` isolation, exits `0`, and removes its container

#### Scenario: Mirror DNF smoke test reports missing image or inactive mirror
- **WHEN** the pinned image is unavailable or the local mirror does not serve `rocky9/baseos/repodata/repomd.xml`
- **THEN** `tests/smoke-dnf-mirror.sh` exits nonzero with a diagnostic pointing to `README.md` (mentioning `--mirror-default` and `.hull-mirrors.json`) and leaves no container behind

#### Scenario: Isolation does not depend on the image's dnf defaults
- **WHEN** the `--network=none` probe runs
- **THEN** it passes `--setopt=m-baseos.skip_if_unavailable=False`, so `dnf` exits nonzero when the repository is unreachable whatever the image's `dnf.conf` sets
- **AND** the smoke test counts isolation as verified only when `dnf` fails with a connection error

#### Scenario: Container with --network=none reaches the mirror
- **WHEN** `dnf makecache` succeeds in the `--network=none` container
- **THEN** the smoke test exits nonzero stating that the container reached the local mirror, and removes its container

#### Scenario: Isolation probe fails for another reason
- **WHEN** the `--network=none` probe fails without a connection error, for example because the container cannot start or the probe times out
- **THEN** the smoke test exits nonzero naming the probe and showing the last lines of its output, does not report isolation as verified, and removes its container
