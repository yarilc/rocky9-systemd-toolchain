# Validation record

## Kit pin refresh (2026-12-21)

Maintenance update on branch `refresh-kit-pins` (edit commit `ad90241`),
applying the admitted Rocky Linux 9 `ubi-init` image refresh from the
family-wide "Kit update check (2026-12-21)" in `hull-core` `docs/validation.md`.
Removed the superseded OpenSpec plan
`openspec/changes/refresh-rocky-systemd-images` per `define-two-cycle-process`.

### Environment

- Hull session on Linux `aarch64` (Debian 12 runtime image), Python 3.11.2,
  OpenSpec 2.3.0, and a TCP Podman service used to compare the installed RPM
  inventory across the pinned and candidate Rocky images.
- PowerShell checks ran offline in `localhost/powershell:1.0.0` (PowerShell
  7.6.11 LTS, PSScriptAnalyzer 1.25.0).
- ShellCheck 0.12.0 ran offline via `hull-core/tools/shellcheck.sh`
  (`docker.io/koalaman/shellcheck@sha256:f619045892a01fc24fca1f0e496db18fc4f8db6f71bd691d3042ad33bfac6514`,
  `linux/amd64` under emulation).

### Admission

Check time: `2026-12-21T16:19Z` (36-hour threshold: `2026-12-20T04:19Z`).

| Input | Previous pin | Releases after the pin (publication time, source) | Excluded (condition, source read) | Decision | Pending (candidate at) |
| --- | --- | --- | --- | --- | --- |
| `docker.io/rockylinux/rockylinux:9-ubi-init` (`recipes/rocky9-systemd.{x86_64,aarch64}.json`) | `x86_64` `sha256:3e35859042c5`, `aarch64` `sha256:3ac11d4ef367` | 2026-12-13 build (index `64a737ce96c4`: amd64 `0e02ee0d2051` 12-13T14:12:28Z, arm64 `583f3198533d` 12-13T14:13:29Z); 2026-12-20 build (index `e24bdae399e3`: amd64 `74bdd96082e5` 12-20T05:56:16Z, arm64 `c4d308ca5b38` 12-20T05:57:14Z; Docker Hub) | 2026-12-20 build (`e24bdae399e3`): under 36 hours at check time; RLSA feeds (Apollo v2 and errata v3) read and full `rpm -qa` diff between `3ac11d4ef367` and `c4d308ca5b38` verified 161 identical RPMs (zero package changes, no emergency) | admit 2026-12-13 build (`x86_64` `sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d`, `aarch64` `sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25`) | `e24bdae399e3` (`74bdd96082e5` / `c4d308ca5b38`) at `2026-12-21T17:57Z` |
| Rocky 9 mirror revision (`mirrors/rocky9.{x86_64,aarch64}.json`) | `9-<arch>-1` | not an upstream release (live Rocky 9 mirrors) | none | nothing to admit | none |

### Main spec lines updated in place

`openspec/specs/rocky9-systemd-toolchain/spec.md`:

- Line 30: `aarch64` `rockylinux:9-ubi-init` digest `sha256:3ac11d4ef367…` -> `sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25`.

### Verification

Unit tests ran in a `Gemini Hydrogen` subagent from a prepared script with its
own scratch directory and log; the report was verified directly against the
log.

| Check | Result |
| --- | --- |
| `python3 -B -m unittest discover -v -s tests -p test_reference_copy.py` | Pass: 2 tests, OK |
| `python3 -B -m unittest discover -v -s tests -p test_release.py` | Pass: 2 tests, OK |
| `python3 -B -m unittest discover -v -s tests -p test_build_sh.py` | 25 passed; 2 known `aarch64`-host failures expecting default `x86_64` Rocky digest when `--arch` is omitted (matching `kit-ref-6`) |
| `hull-core/tools/shellcheck.sh` (ShellCheck 0.12.0, warning level) | Pass: 0 findings |
| PSScriptAnalyzer 1.25.0 (warning/error) on `build.ps1` and `tests/build_ps1_tests.ps1` | Pass: 0 findings |
| `tests/build_ps1_tests.ps1` (PowerShell 7.6.11 on Linux) | Pass: 11 passed, 0 failed |
| `openspec validate --all --strict` | Pass: 1 passed, 0 failed |
| Reproducible packaging dry-run (`package_kit.py` twice + `sha256sum -c` + `cmp SHA256SUMS`), `--check-version`, `--check-tag` | Pass |
| `legacy-names.py`, CRLF check, `git diff --cached --check`, `privacy.py identity`, `privacy.py staged` | Pass |

### Unavailable in this session

- **`x86_64` host unit tests, Windows PowerShell 5.1, and host `--hull-toolchain add` / nested systemd smoke:**
  session is `aarch64` without a Windows host or host wrapper CLI. Hosted
  GitHub Actions `verify` on `ubuntu-24.04` covers the `x86_64` default-arch
  cases in `test_build_sh.py`.

### Follow-up

- Merged locally into `main`, awaiting push by the user and confirmation of
  hosted CI `verify` on the pushed commit.
- Pending candidate `9-ubi-init` `e24bdae399e3` (`74bdd96082e5` / `c4d308ca5b38`)
  reaches 36 hours at `2026-12-21T17:57Z` (161 identical RPMs).
- Candidate `v1.1.0` packaging and operator smokes on `x86_64` and `aarch64`
  when the user starts the next kit release.

## Release v1.1.0 candidate (2026-12-21)

Release candidate preparation on branch `prepare-v1.1.0` (edit commit
`82792c1`). The previous pin refresh on `main` (`cf6d70bc8838`) passed hosted
GitHub Actions `ci.yml` (`verify`, run `50848687416`, attempt 1), including
the `x86_64` host unit tests.

### Changes

- Bumped `VERSION` from `1.0.0` to `1.1.0`, promoted `## [Unreleased]` in
  `CHANGELOG.md` to `## [1.1.0] - 2026-12-21` with pinned components, and
  updated `recipes/rocky9-systemd.{x86_64,aarch64}.json`, `README.md`,
  `tests/smoke-systemd.sh`, `tests/smoke-dnf-mirror.sh`,
  `tests/test_build_sh.py`, and `tests/build_ps1_tests.ps1` to `1.1.0`.
- Updated `openspec/specs/rocky9-systemd-toolchain/spec.md` in place at lines
  37, 41, and 45 (`rocky9-systemd-1.0.0.json` -> `rocky9-systemd-1.1.0.json`).
- Left `release-smoke.json` unchanged pending operator smoke runs on `x86_64`
  and `aarch64` against the merged candidate commit.

### Verification

Unit tests and metadata/packaging checks ran in `Gemini Hydrogen` subagents
from prepared scripts with separate scratch directories and logs; every result
was verified directly against its log.

| Check | Result |
| --- | --- |
| `package_kit.py --check-version`, `--check-tag v1.1.0`, `--extract-notes 1.1.0`, `--report-smoke` | Pass (`rocky9-systemd-toolchain 1.1.0`, `v1.1.0`; `--report-smoke` notes `release-smoke.json` does not yet record `1.1.0`) |
| Reproducible packaging dry-run (`v1.1.0` x2 + `sha256sum -c` + `cmp SHA256SUMS`, 10 files) | Pass |
| `hull-core/setup/toolchains.py load_recipe` on `recipes/rocky9-systemd.{x86_64,aarch64}.json` | Pass (`version: 1.1.0`, pinned Dec 13 digests) |
| `test_reference_copy.py` (2), `test_release.py` (2, including `test_recipe_versions_match`) | Pass |
| `test_build_sh.py` | 25 passed; 2 known `aarch64`-host default-arch failures (covered by `x86_64` hosted CI) |
| `hull-core/tools/shellcheck.sh` (ShellCheck 0.12.0, warning level) | Pass: 0 findings |
| PSScriptAnalyzer 1.25.0 (0 findings) and `tests/build_ps1_tests.ps1` (PowerShell 7.6.11 on Linux) | Pass: 11 passed, 0 failed |
| `openspec validate --all --strict`, `legacy-names.py`, CRLF check, `git diff --check`, `privacy.py` | Pass |

### Follow-up

- Merged locally into `main`, awaiting push and hosted CI `verify` on the
  candidate commit.
- Operator smoke runs on `x86_64` and `aarch64` (`tests/smoke-systemd.sh`
  under Hull `v1.2.0`), then record only `release-smoke.json`, push, verify
  CI, and tag `v1.1.0`.
