# Tasks

## 1. Baseline

- [ ] 1.1 Create branch `align-image-and-openspec-kits-scripts-docs-and-specs` from `main` at `9c3353f`, run the checks of design "Check environment" on it, and verify that the results match the "Base `main`" column of design S1-S3 and the known session failures by name.

## 2. Registration hint names every Hull wrapper

- [ ] 2.1 Add the Python assertions: `tests/test_build_sh.py`: `import re` and a `WRAPPERS` constant; the hint in `test_default_install_creates_0700_dir_and_separate_registration_hints`. Run the file and verify that the new assertions fail on the old list.
- [ ] 2.2 Add the PowerShell assertions: `tests/build_ps1_tests.ps1`: `$expectedWrappers` after `$buildScript`; the hint in 'Default install writes exact recipe and mirror files and separate commands'. Run `tests/build_ps1_tests.ps1` and verify that they fail with "registration hint does not name all seven Hull wrappers".
- [ ] 2.3 Set `WRAPPERS` in `build.sh` (line 24) and `$Wrappers` in `build.ps1` (line 49) to `hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate`; verify that 2.1 and 2.2 pass, that `bash -n build.sh` passes and that PSScriptAnalyzer 1.25.0 reports 0 findings on `build.ps1` and `tests/build_ps1_tests.ps1`.

## 3. README matches hull-core

- [ ] 3.1 Add the README test: `ReadmeTests.test_readme_names_the_hull_machine_and_describes_recreation` in `tests/test_build_sh.py`: the Operators introduction says "mirror profiles and saved recipes stay on the host"; the Windows section holds the three `hull` commands, `%USERPROFILE%\.config\hull\shared\mirrors\`, `%USERPROFILE%\.config\hull\shared\toolchains\` and `hull-core --hull-toolchain restore`; the macOS section holds `~/.config/hull/shared/mirrors/`, `~/.config/hull/shared/toolchains/` and the restore command; `README.md` no longer says "its toolchain and mirror libraries are" and has no `podman machine stop`, `set` or `start` without `hull`. Run it and verify that it fails on the current `README.md`.
- [ ] 3.2 Edit `README.md` as in the design appendix: the Operators introduction (lines 20-22) says that both libraries are on the host on native Linux and standalone WSL2, and that through the Windows or macOS Podman Machine the toolchains are inside the machine while mirror profiles and saved recipes stay on the host; the Windows prerequisites (lines 166-168) offer host CA trust in `--hull-install` / `--hull-setup` first and name `hull` in the three manual commands; the Windows (line 228) and macOS (line 282) recreation notes say that the toolchain library inside the machine is lost while the `rocky9` mirror profile and the saved `rocky9-systemd` recipe stay on the host, and that the operator accepts the restore prompt of `--hull-setup` or runs `hull-core --hull-toolchain restore`, which pulls the pinned image again. Verify that 3.1 passes and that the Markdown check reports no broken link, anchor or table row in `README.md`.

## 4. Changelog

- [ ] 4.1 Add `### Fixed` under `## [Unreleased]` in `CHANGELOG.md` with the entries of the design appendix; verify that `package_kit.py --check-version` prints `rocky9-systemd-toolchain 1.1.0`, that `--extract-notes 1.1.0` prints the unchanged `1.1.0` notes, and that `test_release.py` passes.

## 5. Integration checks and validation record

- [ ] 5.1 Run every check of design "Check environment" on the branch; verify the "Spike (all edits)" column of design S1-S3: the known session failures are the same names as in 1.1, and no other test fails.
- [ ] 5.2 Run `package_kit.py --check-version`, `--check-tag v1.1.0`, `--extract-notes 1.1.0` and `--tag v1.1.0 --output-dir <scratch>`, then `sha256sum -c SHA256SUMS` in the output directory; verify both archives pass and hold 10 files.
- [ ] 5.3 Verify the scope: `git diff --exit-code main -- VERSION recipes/ mirrors/ .github/ release.json release-smoke.json tests/smoke-dnf-mirror.sh tests/smoke-systemd.sh` exits 0, and `git diff --stat main` lists only the files of `proposal.md` "Impact" and this change directory.
- [ ] 5.4 Run `git diff --check main`, a CRLF and BOM check on `git diff --name-only main`, the Markdown check on `README.md`, `CHANGELOG.md`, `AGENTS.md` and `docs/validation.md`, `python3 -I <workspace>/hull-core/tools/legacy-names.py <kit>`, and `python3 -I tools/update-check.py inventory --repo rocky9-systemd-toolchain` from hull-core; verify that each reports no finding.
- [ ] 5.5 Run `openspec validate align-image-and-openspec-kits-scripts-docs-and-specs --strict`, `openspec validate --all --strict`, and on a copy of `openspec/` `openspec archive align-image-and-openspec-kits-scripts-docs-and-specs --yes` followed by `openspec validate --all --strict`; verify 0 errors and 0 warnings each time.
- [ ] 5.6 Add a validation record for this change to `docs/validation.md` (design D7) with the environment, the changes, every check of this group and of groups 1-4 with its result, the unavailable checks of design "Check environment" with their reasons, and the follow-up. Verify that it names no workstation path and no AI model, and that the Markdown check passes.
- [ ] 5.7 Before each commit run `python3 -I .github/scripts/privacy.py staged`, and before handing over run `python3 -I .github/scripts/privacy.py check --ref align-image-and-openspec-kits-scripts-docs-and-specs`; verify that both pass.

## Requirement coverage

- "Registration hint names every Hull wrapper": tasks 2.1-2.3.
- "Operators install the kit from verified releases": existing README sections; 3.2 and the MODIFIED requirements keep smoke tests that need a clone out of the operator steps; 5.1.
- "A kit outside a subdirectory stops with relocation guidance": existing behavior and host tests; 5.1.
- "Windows recipes are published read-only": existing behavior (design D6); Windows run unavailable, recorded in 5.6.
- "README describes the libraries, Podman Machine recovery and the hull machine": tasks 3.1-3.2.
- "Register the Rocky Linux 9 target" (modified): tasks 3.2 and 5.5.
- "Discover and run the registered image" (modified): tasks 3.2 and 5.5.

## Workflow follow-up

- Merge the branch locally into `main`; push only when the user asks, then confirm hosted CI `verify` on `x86_64`.
- Archive the change after review, and verify `openspec validate --all --strict` on the archived result.
