# Design

## Context

See `proposal.md` for the motivation. The base is `main` at `9c3353f` with `VERSION` `1.1.0`.

Current state:

- The Operators introduction (lines 20-22) says that every wrapper shares one host toolchain library, which is not true through the Windows or macOS Podman Machine. The Windows host CA commands (lines 167-168) act on the default Podman machine. The recreation notes (lines 228-230 and 282-284) tell operators to register the recipe and the mirror profile again, although both stay on the host and `restore` brings the pinned image back.
- The README already installs the kit from verified releases, upgrades and rolls back through releases, and checks an installation with `--hull-toolchain verify`. Both build scripts already refuse a kit without `tests/` when they would register from it (`build.sh` line 254, `build.ps1` line 364), and host tests cover that refusal.

hull-core sources that this design follows:

- `openspec/specs/toolchain-releases/spec.md`: "Operators install kits from verified releases" (line 186) and "A kit outside a subdirectory stops with relocation guidance" (line 227).
- `openspec/specs/toolchain-kit-windows-recipes/spec.md`: "Windows recipes are published read-only" (line 9).
- `docs/toolchains.md` line 24 and "Local images on macOS and Windows" (line 107): saved recipes, `restore`, and local images that must be rebuilt.
- `docs/windows.md` lines 33, 35, 151 and 166, and `docs/macos.md` lines 39 and 41: host locations of mirror profiles and recipe snapshots, and host CA trust in setup.

Check environment:

- Session: Linux `aarch64` (Debian 12 runtime image), Python 3.11.2, OpenSpec 2.4.1, a rootless Podman service without network for the test containers.
- Host unit tests: every file that `.github/scripts/package_kit.py --unit-tests` lists, each with `python3 -B -m unittest discover -v -s <dir> -p <file>`, with `TMPDIR`, `HULL_TEST_TMPDIR` and `ROCKY9_TOOLCHAIN_TEST_TMPDIR` on one private `0700` directory on the workspace disk and `HULL_REFERENCE_DIR` set to the absolute path of `<workspace>/hull-core`. The directory holds no leftover entry afterwards.
- PowerShell tests: `pwsh -NoProfile -NonInteractive -File tests/build_ps1_tests.ps1` in `localhost/powershell:1.1.0` (PowerShell 7.6.11), offline, as a non-root user, with the kit mounted read-only and `HOME`, `TMPDIR`, `ROCKY9_TOOLCHAIN_TEST_TMPDIR` and `HULL_TEST_TMPDIR` on a private tmpfs.
- PSScriptAnalyzer 1.25.0: `HULL_POWERSHELL_IMAGE=localhost/powershell:1.1.0 bash <workspace>/hull-core/tools/powershell.sh <kit>`.
- Markdown check: every relative link and anchor resolves, and every GFM table row has as many cells as its header (GFM splits cells at every unescaped `|`, also inside code spans).
- Unavailable here: the ShellCheck image, markdownlint, live image builds and Hull session smoke tests, Windows PowerShell 5.1, the Windows read-only attribute and a Podman Machine recreation.

## Goals / Non-Goals

**Goals:**

- Every operator-facing wrapper list and Windows Podman Machine command of this kit matches hull-core, with a host test that fails when it drifts.
- The spec states the release, relocation, read-only and README behavior that hull-core expects of every kit, without `hull-ref-1+`.

**Non-Goals:**

- No new release: `VERSION` stays `1.1.0` and released `CHANGELOG.md` sections stay as they are.
- No change to the image, recipes, pinned inputs, packaging, release workflow or `.github/` reference copies.
- No new Windows-only test infrastructure.

## Decisions

### D1. One wrapper list per script, checked in the printed hint

`build.sh` keeps `WRAPPERS` (line 24) and `build.ps1` keeps `$Wrappers` (line 49), now `hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate`. Both scripts print one registration hint with the wrapper list, followed by separate toolchain and mirror commands. Each test suite holds its own copy of the list and asserts it in the printed text, so a script that drifts fails its own suite.

Alternatives: a shared wrapper file would add a new packaged input to the release archive and to the archive file count that `package_kit.py` checks; reading the list from `README.md` in the tests would let the README and both scripts drift together.

### D2. Failing tests first

Every group adds its assertions before the edit and runs them on the unedited code, then makes the edit and runs them again. S2 shows that every new assertion fails on `main`; S3 shows that it passes with the edits, while the known session failures stay the same set.

### D3. Host CA trust: setup first, then commands that name `hull`

hull-core `docs/windows.md` line 151 makes host CA trust a choice of `--hull-install` / `--hull-setup`: with Podman 6.0+ it configures `--import-native-ca` on `hull` before starting it and stores the choice in `machine.json`. The README keeps that as the first route and names `hull` in the manual `stop`, `set` and `start` commands, which are run while no sandbox session is running because stopping `hull` ends every session.

Alternative: drop the manual commands. Rejected: operators who declined host CA trust at setup, or who need it only for a build, still need a route that does not rerun setup.

### D4. Recreation: restore, do not register again

The recipe names a pinned upstream image, so `restore` can pull it again. hull-core `docs/toolchains.md` line 24 describes the restore prompt of `--hull-setup` and `--hull-toolchain restore`; `docs/windows.md` lines 33 and 35 and `docs/macos.md` lines 39 and 41 put mirror profiles and recipe snapshots on the host. The Operators introduction and both recreation notes say so.

Alternative: keep "register the recipe and the mirror profile again". Rejected: adding again works, but it hides that nothing on the host was lost and skips the restore that setup offers.

### D5. Spec deltas follow hull-core and the README

The ADDED requirements ("Registration hint names every Hull wrapper", "Operators install the kit from verified releases", "A kit outside a subdirectory stops with relocation guidance", "Windows recipes are published read-only", "README describes the libraries, Podman Machine recovery and the hull machine") restate hull-core's `toolchain-releases` requirements "Operators install kits from verified releases" (line 186) and "A kit outside a subdirectory stops with relocation guidance" (line 227), `toolchain-kit-windows-recipes` "Windows recipes are published read-only" (line 9) for this kit, plus the kit-specific README behavior. The MODIFIED requirements copy the main block with every scenario and change only:
- "Register the Rocky Linux 9 target" drops `hull-ref-1+` from the macOS scenario.
- "Discover and run the registered image" replaces "both smoke tests" and the session smoke-test commands with the `verify` checks, and turns the macOS recreation item into the restore after recreation.

Operator requirements check an installation with `--hull-toolchain verify` and `--hull-mirror verify`; smoke tests that need a clone stay in the maintainer section. Every requirement text stays at or under 500 characters, which `openspec validate --strict` checks.

### D6. Read-only Windows recipes: specify what the code already does

`build.ps1` publishes the recipe with `Write-AtomicFile -ReadOnly` (lines 165 and 368), which sets the attribute on Windows only and restores it when a replacement fails; the case 'Windows recipes are published read-only, also over a read-only recipe' checks the attribute only on Windows. The added requirement takes hull-core's four scenarios unchanged. No Linux test can observe the Windows attribute, and hull-core `docs/validation.md` line 10372 ("Read-only Windows recipes in the toolchain kits") records the Windows evidence. This change adds no read-only test case; the validation record lists the Windows run as unavailable.

### D7. Validation record

A new section of `docs/validation.md` follows the layout of the earlier records: environment, changes, a verification table, unavailable checks and follow-up. It names the reference checkout as `<workspace>/hull-core`, gives no workstation path and names no AI model, and records each unavailable check with its reason.

## Spikes

The spike cloned the kit at `9c3353f` three times into a private scratch directory: base, red (test edits only) and spike (all edits). Each tree ran the checks of "Check environment"; a separate run checked each report against its log.

S1-S3. Host tests on the three trees:

| Check | Base `main` | Red (tests only) | Spike (all edits) |
| --- | --- | --- | --- |
| `tests/test_build_sh.py` | 27 run: 2 failures (the known cases) | 28 run: 14 failures: the 2 known cases, the hint assertion and 11 failures of the new README test | 28 run: 2 failures: the same 2 known cases |
| `test_reference_copy.py`, `test_release.py` | 2 and 2: OK | 2 and 2: OK | 2 and 2: OK |
| `tests/build_ps1_tests.ps1` | 11 passed, 0 failed | 10 passed, 1 failed: the hint assertion | 11 passed, 0 failed |

Known session failures on `main`: `test_build_sh.py` fails in `SandboxCrossValidationTests.test_installed_files_pass_sandbox_container_validation` and `test_smoke_dnf_mirror_passes_default_and_custom_package_and_cleans_up` in this session, as before this change.

S4. On the spike: `bash -n build.sh` passes; `package_kit.py --check-version`, `--check-tag v1.1.0`, `--extract-notes 1.1.0` and `--tag v1.1.0 --output-dir <scratch>` pass, and `sha256sum -c` accepts both archives (10 files); `git diff --check main` passes; the changed files have no CRLF and no BOM; PSScriptAnalyzer reports 0 findings; the Markdown check (relative links, anchors, GFM cell counts) reports no error in `README.md`, `CHANGELOG.md`, `AGENTS.md` and `docs/validation.md`; `legacy-names.py` reports nothing; `update-check.py inventory --repo rocky9-systemd-toolchain` on the spike workspace reports no gap and no copy that differs.

S5. `tests/test_build_sh.py` imports `from pathlib import Path` twice (lines 6 and 535); `import re` goes after the first `import os` / `from pathlib import Path` pair.

S6. The spec deltas of this change pass `openspec validate align-image-and-openspec-kits-scripts-docs-and-specs --strict` and `openspec validate --all --strict`; archiving a copy of `openspec/` with `openspec archive align-image-and-openspec-kits-scripts-docs-and-specs --yes` and validating it again reports 0 errors and 0 warnings.

## Risks / Trade-offs

- [The session is `aarch64`, and known failures can hide a regression in the same cases] → Compare failing test names with the S1 list; any new name is a regression. Hosted CI on `x86_64` stays the reference.
- [Windows-only behavior (read-only attribute, PowerShell 5.1, Podman Machine recreation) cannot run here] → The validation record lists it as unavailable; the README text follows hull-core's documented behavior.
- [A manual `podman machine set hull --import-native-ca` is not stored in `machine.json`, so a later `--hull-setup` applies its own stored choice] → The README offers setup first; the manual route is for a session-free one-off import.

## Migration Plan

Nothing to migrate. The next patch release carries the corrected text; operators who registered `1.1.0` need no action. Rollback is a revert of the merge commit.

## Open Questions

- A Windows-only PowerShell case for the read-only attribute, like the one in `openspec-toolchain`, would give the operator's Windows run a direct check. It can be added later without changing this plan.

## Appendix: spike text

The spike edits of the documentation, as `git diff -U1 main`. The tests in `tasks.md` check this text; the implementation may reword it only together with those tests.

````diff
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -9,2 +9,14 @@ and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0

+### Fixed
+
+- The registration hint of `build.sh` and `build.ps1` names every Hull
+  wrapper, `hull-opal` included, in the order of `README.md`.
+- `README.md` says where the toolchain and mirror libraries live. Recreating
+  the Windows or macOS Podman Machine keeps the `rocky9` mirror profile and
+  the saved `rocky9-systemd` recipe on the host: accept the restore prompt of
+  `--hull-setup`, or run `hull-core --hull-toolchain restore`, instead of
+  registering them again.
+- The Windows host CA commands in `README.md` name the dedicated `hull`
+  Podman Machine.
+
 ## [1.1.0] - 2026-12-21
--- a/README.md
+++ b/README.md
@@ -22,3 +22,6 @@ Every sandbox wrapper (`hull-core`, `hull-amber`, `hull-cobalt`,
 `hull-jade`, `hull-opal`, `hull-quartz`, or `hull-slate`) shares one
-host toolchain library and one host dependency mirror library. `build.sh`
+toolchain library and one dependency mirror library. On native Linux and
+standalone WSL2 both are on the host; through the Windows or macOS Podman
+Machine the toolchains are inside the machine, while mirror profiles and saved
+recipes stay on the host. `build.sh`
 (Linux, standalone WSL2, and macOS) and `build.ps1` (Windows PowerShell 5.1 and
@@ -165,5 +168,7 @@ Prerequisites:
   and to `dl.rockylinux.org` during optional mirror verification (on a network
-  that re-signs TLS, import Windows certificates once with
-  `podman machine stop`, `podman machine set --import-native-ca`,
-  `podman machine start`).
+  that re-signs TLS, enable host CA trust in `--hull-install` / `--hull-setup`,
+  which imports the Windows certificates into the `hull` machine with Podman
+  6.0+, or import them once while no sandbox session is running with
+  `podman machine stop hull`, `podman machine set hull --import-native-ca` and
+  `podman machine start hull`).

@@ -226,6 +231,11 @@ Listing, verifying, and removing work the same way from PowerShell
 (`--hull-toolchain list`, `verify rocky9-systemd`, `remove rocky9-systemd`,
-and `--hull-mirror list`, `verify rocky9`, `remove rocky9`). If you
-recreate the Podman Machine, its toolchain and mirror libraries are removed:
-rerun `--hull-setup` and then register the recipe and optional mirror
-profile again.
+and `--hull-mirror list`, `verify rocky9`, `remove rocky9`).
+
+If you recreate the Podman Machine, the toolchain library inside it is
+removed, but your `rocky9` mirror profile stays on the host in
+`%USERPROFILE%\.config\hull\shared\mirrors\` and the saved `rocky9-systemd`
+recipe in `%USERPROFILE%\.config\hull\shared\toolchains\`. Rerun
+`--hull-setup` and accept its prompt to restore the saved toolchains, or run
+`hull-core --hull-toolchain restore`, which pulls the pinned image again; you
+do not add the recipe or the mirror profile again.

@@ -281,5 +291,9 @@ configured sandbox wrapper (`hull-core`, `hull-amber`,

-If you recreate the Podman Machine, its toolchain and mirror libraries are
-removed: rerun `--hull-install` / `--hull-setup`, then register
-`rocky9-systemd` and (optionally) `rocky9` again.
+If you recreate the Podman Machine, the toolchain library inside it is
+removed, but your `rocky9` mirror profile stays on the Mac in
+`~/.config/hull/shared/mirrors/` and the saved `rocky9-systemd` recipe in
+`~/.config/hull/shared/toolchains/`. Rerun `--hull-setup` and accept its
+prompt to restore the saved toolchains, or run
+`hull-core --hull-toolchain restore`, which pulls the pinned image again; you
+do not add the recipe or the mirror profile again.

````
