# Design

## Context

See proposal.md for the motivation. Spike, run on 2026-12-06 in a Claude Code session on the `hull` machine (Apple Silicon, Linux aarch64) with the pinned Rocky Linux 9 image (`rockylinux@sha256:6e04b867…`, image `21dfb2320b56`) and `--network=none`:

| Probe | Result |
| --- | --- |
| `dnf -y --disablerepo='*' --repofrompath="m-baseos,http://127.0.0.1:18081/mirror/rocky9/baseos/" --enablerepo=m-baseos --setopt=m-baseos.gpgcheck=1 --setopt=m-baseos.gpgkey=… makecache` | `Curl error (7): Couldn't connect to server … [Failed to connect to 127.0.0.1 port 18081: Connection refused]`, then `Error: Failed to download metadata for repo 'm-baseos'`; exit **1** |
| The same with `--setopt=m-baseos.skip_if_unavailable=False` | The same output; exit **1** |

Today's probe is right only because the image's `dnf.conf` sets `skip_if_unavailable=False`. Amazon Linux 2023's sets it to `True`, and there the same probe exits 0 on an isolated container (`al2023-systemd-toolchain`, `fix-network-none-mirror-probe`).

The fake-podman unit tests answer `run` with a bare exit status. On this `aarch64` host, `test_smoke_dnf_mirror_passes_default_and_custom_package_and_cleans_up` already fails, because the smoke stub sees the local image digest instead of the pinned one (the 2026-12-05 record). That failure is unrelated to this change.

## Goals / Non-Goals

**Goals:**
- The probe's verdict does not depend on the image's `dnf` defaults.
- Only a connection error counts as isolation; any other failure is a test failure with a useful diagnostic.
- Both kits use the same rules.

**Non-Goals:**
- No change to the recipe, the image or the unrelated digest expectation of the default smoke case.

## Decisions

### D1. Disable `skip_if_unavailable` per repository

- **Probe:** passes `--setopt=m-baseos.skip_if_unavailable=False`.
- **Install:** passes the option for both `m-baseos` and `m-app`.

This is the per-repository form of the existing `gpgcheck` and `gpgkey` options, as in the al2023 kit.

### D2. Classify the probe's outcome as the al2023 kit does

The probe captures the combined output and status.

- **Status 0:** the existing "unexpectedly reached the local mirror" failure.
- **Nonzero status with a connection error:** isolation is verified. A connection error is `Curl error (7)`, `Could not connect`, `Couldn't connect` or `Failed to connect`; Rocky Linux 9 prints `Couldn't connect` and `Failed to connect`.
- **Any other nonzero status:** "The --network=none isolation probe failed without a connection error (status N)", with the last 5 lines of the output.

The patterns and messages match `al2023-systemd-toolchain`'s, so operators read the same diagnostics in both kits.

### D3. Unit tests

`make_fake_podman` replaces `netnone_succeeds` with `netnone`, one of:
- `isolated`: exit 1 with the spike's curl error;
- `reached`: exit 0;
- `other`: exit 125 with an engine error.

The cases check the three outcomes, the container cleanup, and the option in the install (`exec`) and the probe (`run`).

### D4. README example

The `dnf` example passes `--setopt=m-baseos.skip_if_unavailable=False --setopt=m-app.skip_if_unavailable=False`. A sentence explains that an unreachable mirror is then reported as such, whatever the image's `dnf` defaults.

## Risks / Trade-offs

- **[Risk]** A future `dnf` prints another connection error text. → **Mitigation:** the test fails with the text shown and never passes silently.

## Verification record

The checks ran on 2026-12-06 in a Claude Code session on the `hull` machine (Linux aarch64 `7.2.11-300.fc45.aarch64`, Python 3.11.2), with npm absent from `PATH` and private workspace scratch storage. An independent Haiku subagent ran the suites; its report was checked against the logs.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests -v` with `HULL_REFERENCE_DIR=../hull-core`, branch `5b68259` | 25 tests, 1 failure: `test_smoke_dnf_mirror_passes_default_and_custom_package_and_cleans_up`. |
| Same suite on `main` (`180c963`, exported) | 24 tests, the same failure. The case expects the `x86_64` image digest (`99cbe0f1…`) and this `aarch64` host selects `6e04b867…`, as in the 2026-12-05 record. On the branch, the new checks of `skip_if_unavailable=False` in the install and the probe run before that assertion and pass. The new case `test_smoke_dnf_mirror_fails_when_network_none_probe_fails_without_connection_error` passes. |
| Live probe: the exact probe block of `tests/smoke-dnf-mirror.sh`, run against `rockylinux@sha256:6e04b867…` with `--network=none` | `dnf` exited 1 with `Curl error (7): Couldn't connect to server … [Failed to connect to 127.0.0.1 port 18081: Connection refused]`; the classification reported isolation. |
| `bash -n tests/smoke-dnf-mirror.sh`, `python3 -I ../hull-core/tools/legacy-names.py .`, `openspec validate harden-network-none-mirror-probe --strict`, `git diff --check main` | Passed. |
| ShellCheck | Unavailable in the session: no `shellcheck` binary or image. |
