# Design

## Context

- **What the wrappers refuse.** `--container-toolchain add` refuses a recipe file in three places (`setup/toolchains.py`, `check_recipe_location`, in all six wrappers since `sandbox-ref-29`):
  - inside the directory it runs from;
  - inside that directory's parent, when setup saved the worktree scope;
  - inside a wrapper state directory.
- **Windows.** The Windows entry runs `add` from the PowerShell location translated to its drive mount, so `C:\Users\me` becomes `/mnt/c/Users/me`.
- **Measured 2026-11-27.** With the current directory set to the home directory, the check refuses `~/.config/<kit>/<recipe>.json`. The same holds on Windows for `%LOCALAPPDATA%\<kit>\…` after `Set-Location $env:USERPROFILE`.
- **State directories.** None of the six wrappers' state directories contains a default recipe directory: `~/.config/sandbox-container`, `~/.config/openspec`, `~/.claude`, `~/.codex`, `~/.config/opencode` with its `.local/share`, `.cache` and `.local/state` siblings, `~/.pi`, `~/.agents` and `~/.gemini`. On Windows they are inside the machine, while the recipe is on a drive mount.
- **The other kits.** docgen, al2023 and ubuntu already write their recipe to the default directories. Their changes of the same name fix only the printed command and the README, with the rule of D4.

## Goals / Non-Goals

**Goals:**
- One operator command per platform in every kit: `./build.sh` or `.\build.ps1`, then the command it prints.
- The printed command passes the location check in every documented layout, with or without the worktree scope.

**Non-Goals:**
- Changing the wrappers' location check, or detecting another project's directories.
- Validating the recipe's content beyond its name and version: `add` validates it.
- Pulling the image ahead of time: `add` pulls it by digest.

## Decisions

### D1. `build.sh` / `build.ps1` names, although nothing is built

This was the user's choice: the same command in every kit. Each script's header and the README state that rocky9's script only installs the recipe.

*Alternative:* `install-recipe.*`, a more precise name but a different command for one kit.

### D2. Name and version come from `rocky9-systemd.json`

The file name is `<name>-<version>.json`, read from the kit's recipe:
- `build.sh` uses `python3 -I`, which the wrappers already require on the host for `--container-toolchain`;
- `build.ps1` uses `ConvertFrom-Json`.

Before building a file name, both scripts check that the name is `rocky9-systemd` and that the version matches `^[0-9A-Za-z][0-9A-Za-z._-]*$`.

*Alternative:* a `VERSION` constant as in al2023 and ubuntu. That is a second place to bump, which can drift from the JSON.

### D3. Byte-for-byte copy, then an atomic rename

- **`build.sh`:** `mktemp` in the recipe directory, `cp`, `chmod 0644`, `mv -f`. On error the trap removes the temporary file, as in the other kits.
- **`build.ps1`:** copies to a temporary file in the same directory. It then moves it over the recipe with `[IO.File]::Replace` when the recipe exists, and `[IO.File]::Move` otherwise. Both behave the same in .NET Framework (PowerShell 5.1) and .NET (PowerShell 7). `Move-Item -Force` is avoided because its overwrite behaviour differs between versions.

### D4. Registration directory: the kit, or the kit's `tests`

The rule follows from the check in Context:
- **The kit (K):** the build already refuses a recipe directory inside K, so K is always accepted without the worktree scope. With the scope, the check looks at K's parent. That is still accepted unless the parent contains the recipe, as with a kit cloned directly in `~` or `C:\Users\me`.
- **The fallback, `K/tests`:** its parent is K, so it is accepted in both cases. Every kit has a tracked `tests` directory.

The script computes the directory before writing anything. If the fallback is needed and `tests` is missing, it exits nonzero before writing.

*Alternatives:*
- `cd ~`, the current README: always refused with the default directories.
- Always `K/tests`: always right, but odd for the common layout (`~/kits/<kit>`, `C:\Kits\<kit>`).
- A system directory such as `/usr/share`: outside the operator's tree, and arbitrary on Windows.
- Relaxing the wrappers: they could ignore a directory that contains the toolchain library, since the launcher refuses such a workspace anyway. That needs a reference change, a release and propagation, and installed releases would still refuse. It is out of scope.

### D5. Printed form

- **`build.sh`:** `cd %q && sandbox-container --container-toolchain add %q`, followed by one line saying that the command runs from the kit because the wrappers refuse a recipe inside the directory they run from.
- **`build.ps1`:** two lines, `Set-Location -LiteralPath '<dir>'` and `sandbox-container --container-toolchain add '<recipe>'`, with apostrophes doubled. Windows PowerShell 5.1 has no `&&`. The same explanatory line follows.

The line naming the six wrappers and the closing line about running sessions stay as in the other kits.

### D6. Checks without an engine

- **`build.sh`:** refuses root, because the recipe would land in root's configuration directory. It runs no `podman` checks and has no `--ca-bundle`.
- **`build.ps1`:** has no `-Machine` and needs neither `podman.exe` nor a running machine. It keeps the drive-letter checks for the kit and the recipe directory, because `add` translates only drive paths.

## Risks / Trade-offs

- [`build.ps1` cannot run in the working session: no `pwsh`, no PSScriptAnalyzer, no PowerShell image] → keep it small and reuse the path functions of the other kits' `build.ps1` (`Get-FullPath`, `Test-Inside`, the drive-letter match). List the Windows run under follow-up after closure.
- [A custom `--recipe-dir` inside a project or a wrapper state directory] → the script cannot know those. The README says to keep recipes outside them. The wrappers refuse state directories with a message naming the directory.
- [A recipe already copied by hand as `rocky9-systemd.json`] → nothing to migrate: the toolchain name and content are the same. The README says that the old copy can be deleted.
- [A future wrapper relaxes the check] → the printed command keeps working.

## Migration Plan

Nothing to migrate for registered libraries. An operator who reinstalls runs `./build.sh` or `.\build.ps1` and the printed command, which replaces the toolchain with the same content.
