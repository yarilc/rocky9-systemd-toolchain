# Tasks

## 1. Repository Hygiene, Mirror Profile, and Recipe Metadata

- [x] 1.1 Update `.gitignore` (LF, ignoring `__pycache__/` and `*.pyc` alongside `.agents` and `.claude`) and `.gitattributes` (enforcing LF for `*.sh`, `*.json`, `*.py`, `*.ps1`, `*.md`); verify `git check-attr` and LF encoding.
- [x] 1.2 Add `mirrors/rocky9.json` (schema 1, `name: "rocky9"`, `revision: "9-x86_64-1"`, `default: false`, 3 RPM upstreams `baseos`, `appstream`, `extras` on `https://dl.rockylinux.org/pub/rocky/9/`) and update `rocky9-systemd.json` to add `registries: ["rocky9"]` and a standalone mirror note (`<= 300` chars) while keeping the pinned OCI digest and `version: "1.0.0"` unchanged; verify both validate cleanly against `sandbox-container/setup/toolchains.py` and `setup/mirrors.py`.

## 2. Unix Installer (`build.sh`) and Unit Tests

- [x] 2.1 Upgrade `build.sh` to install both `rocky9-systemd-1.0.0.json` and `<mirror-name>-mirror-9-x86_64-1.json` atomically via `python3 -I` (replacing GNU-only `realpath -m`), adding `--mirror-name` (default `rocky9`) and `--mirror-default` while preserving `--recipe-dir` and `--no-register-hint`, enforcing `0700` dir creation and `trusted()` ancestor validation, and printing separate `--container-toolchain add` and optional `--container-mirror add`/`verify` hints (entering `tests/` when the kit's parent contains the output dir); verify syntax with `bash -n build.sh`.
- [x] 2.2 Add `tests/test_build_sh.py` covering default install (`0700`, exact copies `rocky9-systemd-1.0.0.json` and `rocky9-mirror-9-x86_64-1.json`, no temp files), custom `--mirror-name` and `--mirror-default` preserving all 3 RPM upstreams, invalid mirror names, atomic reinstall, root refusal, inside-kit and unsafe-ancestor/symlink refusals, home-directory `tests/` hint switching, `--no-register-hint`, and real cross-validation against `sandbox-container/setup/toolchains.py` and `setup/mirrors.py`; verify all tests pass with zero skips in Python 3.12 (`localhost/docgen:1.0.0`) and Rocky Linux 9 Python 3.9 (`c7307cfbcff9`) on a private `0700` tmpfs.

## 3. Windows Installer (`build.ps1`) and PowerShell Test Suite

- [x] 3.1 Upgrade `build.ps1` (Windows PowerShell 5.1 and 7 compatible, `Set-StrictMode -Version 3`, approved PSScriptAnalyzer singular verbs/nouns) to install both `rocky9-systemd-1.0.0.json` and `<mirror-name>-mirror-9-x86_64-1.json` atomically (LF UTF-8 without BOM), adding `-MirrorName`, `-MirrorDefault`, and `-NoRegisterHint` while preserving `-RecipeDir` and drive-letter checks, preserving all 3 RPM upstreams on customization, and printing separate `Set-Location -LiteralPath` hints; add `tests/build_ps1_tests.ps1` covering positive and negative cases, and verify LF/no-BOM and static PS 5.1 + PSScriptAnalyzer audit.

## 4. Mirror Smoke Test and Operator Documentation

- [x] 4.1 Implement executable LF-encoded `tests/smoke-dnf-mirror.sh` (verifying rootless Podman, pinned `rocky9-systemd` image, local mirror `repomd.xml`, disposable container `dnf` `gpgcheck=1` install with `RPM-GPG-KEY-Rocky-9` for default `tree` or custom `[package]`, `--network=none` isolation negative check, and container cleanup trap) without altering `tests/smoke-systemd.sh`; verify with `bash -n` and targeted mock-Podman/HTTP tests in `tests/test_build_sh.py`.
- [x] 4.2 Update `README.md` to document the companion Rocky Linux 9 RPM mirror profile, `0700` ancestor prerequisite, separate optional `--container-mirror add`/`verify`/`remove` commands (never from `~`), explicit mirror activation (`--mirror-default` or `.sandbox-mirrors.json`) for image-only `rocky9-systemd`, verified `dnf` `gpgcheck=1` commands targeting `http://127.0.0.1:18081/mirror/rocky9/`, `tests/smoke-dnf-mirror.sh`, and host unit test suites; verify all documented details via `ReadmeTests` in `tests/test_build_sh.py`.

## 5. Cross-Integration and Repository Hygiene Verification

- [x] 5.1 Run end-to-end verification across the kit: confirm LF line endings and absence of UTF-8 BOM on all files, `0755` permissions on `build.sh`, `tests/smoke-systemd.sh`, and `tests/smoke-dnf-mirror.sh`, clean `git diff --check`, clean `python3 -m py_compile tests/test_build_sh.py`, passing `tests/test_build_sh.py` on both Python 3.12 and Rocky Linux 9 Python 3.9, and `openspec validate add-rocky9-mirror-profile --strict` passing with 0 errors and 0 warnings.

## Workflow follow-up

- On a Windows host (PowerShell 5.1 and PowerShell 7), run `.\tests\build_ps1_tests.ps1` and `sandbox-container/tools/powershell.sh ../rocky9-systemd-toolchain`.
- On a real sandbox host (`sandbox-ref-38+`), register `rocky9-systemd` and `rocky9-mirror-9-x86_64-1.json` and run `bash tests/smoke-systemd.sh` (offline session) and `bash tests/smoke-dnf-mirror.sh` (mirror session).
- Archive the change with `/openspec-archive-change` after implementation and review complete.
