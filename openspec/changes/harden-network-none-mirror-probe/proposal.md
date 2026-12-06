# Proposal

## Why

The `--network=none` probe of `tests/smoke-dnf-mirror.sh` has two weaknesses:
- It treats any `dnf makecache` exit 0 as a reached mirror. That conclusion is only correct because Rocky Linux 9's `/etc/dnf/dnf.conf` sets `skip_if_unavailable=False`.
- It treats any nonzero exit as isolation, so a container that could not even start would pass.

The same probe in `al2023-systemd-toolchain` already gives a false result. Amazon Linux 2023 sets `skip_if_unavailable=True`, so `dnf` skips the unreachable repository and exits 0, and its smoke test reported a reached mirror on an isolated container (2026-12-06, change `fix-network-none-mirror-probe` there).

## What Changes

- **Probe:** the `--network=none` probe passes `--setopt=m-baseos.skip_if_unavailable=False`, so it no longer depends on the image's `dnf.conf`. It counts isolation as verified only when `dnf` fails with a connection error. Any other failure stops the test with a diagnostic that shows `dnf`'s last lines. An exit 0 still reports a reached mirror.
- **Install:** the smoke test's install passes the option for `m-baseos` and `m-app`.
- **README:** the `dnf` example does the same, so an unreachable mirror is reported as such.
- **Unit tests:** the fake-podman unit tests cover the three probe outcomes and check that both `dnf` calls pass the option.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rocky9-systemd-toolchain`: the requirement "Verify Rocky Linux 9 DNF through the dependency mirror" defines how the `--network=none` probe decides that isolation holds.

## Impact

- **Files:** `tests/smoke-dnf-mirror.sh`, `tests/test_build_sh.py` and `README.md`.
- **Unchanged:** the recipe, the mirror profile and the install scripts.
- **Operators:** the smoke test result on working installations does not change.
