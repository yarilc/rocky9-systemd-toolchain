# Tasks

The commands below use a new scratch directory `S=/mnt/d/Workspace/sandboxes/.scratch/rocky9-recipe` and a copy of the kit inside `S`, never the session's `$HOME`. They read `sandbox-container/setup/toolchains.py` from the sibling checkout without changing it.

## 1. Linux and WSL: build.sh

- [x] 1.1 Add `build.sh` (D1-D6): a usage header like the other kits; `--recipe-dir`, `--no-register-hint`, `-h`/`--help`; refusal of unknown arguments, root, an unset default directory and a recipe directory inside the kit; name and version read from `rocky9-systemd.json`; the registration directory computed before writing; atomic byte copy to `rocky9-systemd-<version>.json` with mode `0644`; the hint of D5. Verify with `bash -n build.sh`, then:
  - with `HOME=$S/home` and the kit copied to `$S/home/kits/rocky9-systemd-toolchain`, `bash build.sh` exits 0;
  - `cmp` shows `$S/home/.config/rocky9-systemd-toolchain/rocky9-systemd-1.0.0.json` identical to the kit's `rocky9-systemd.json`, and no temporary file remains;
  - a second run replaces the recipe;
  - `XDG_CONFIG_HOME` and `--recipe-dir` change the directory;
  - `--recipe-dir` inside the kit exits nonzero, with nothing written;
  - with `PATH` starting with a stub `id` printing `0`, the script exits nonzero, with nothing written;
  - `--no-register-hint` prints no `add`.
- [x] 1.2 Update the README's `### Linux and WSL`: replace the manual copy and `cd ~` with `./build.sh`, its default directory and options, and the printed command, explaining why it does not run from `~`. Verify with `grep -n 'cd ~' README.md` (no match in the Operators sections) and by checking that the documented paths and options match `build.sh --help`.

## 2. Windows: build.ps1

- [x] 2.1 Add `build.ps1` (D2-D6): comment-based help, `-RecipeDir`, `Set-StrictMode -Version 3`, and the path functions of `al2023-systemd-toolchain/build.ps1` (`Get-FullPath`, `Test-Inside`, the drive-letter match). It also needs:
  - name and version read with `ConvertFrom-Json`;
  - refusal of a kit or recipe directory not on a drive letter, and of a recipe directory inside the kit;
  - the registration directory, computed with the D4 rule before writing;
  - a byte copy through a temporary file, then `[IO.File]::Replace` or `[IO.File]::Move`;
  - the two-line hint of D5, with apostrophes doubled.

  `pwsh` is not available in the working session. Verify statically instead:
  - no use of `podman.exe` or `machine`;
  - every exit path before the write prints `build.ps1:` on standard error and exits 1;
  - the hint lines match the form in the spec;
  - the D4 rule reads the same as in `build.sh`.
- [x] 2.2 Update the README's `### Windows (Podman Machine)`: replace the manual copy and `Set-Location $env:USERPROFILE` with `.\build.ps1`, its default directory, `-RecipeDir`, the printed commands, and the note that the Podman machine is not needed to install the recipe. Verify with `grep -n 'USERPROFILE' README.md` (no match) and by checking the documented commands against `build.ps1`.

## 3. Integration check against the wrappers' location rule

- [x] 3.1 Check that every printed command passes the wrappers' location check, and that the installed recipe is valid. Verify with a `python3 -I` snippet that loads the sibling `sandbox-container/setup/toolchains.py`. For each run of `bash build.sh`:
  - parse the printed `cd` directory and recipe path;
  - call `check_recipe_location(recipe, env)` from that directory, with `saved_worktree_scope` patched to `False` and then `True`. Every call is accepted.

  Cover two layouts:
  - the kit at `$S/home/kits/rocky9-systemd-toolchain`: the command enters the kit;
  - the kit at `$S/home/rocky9-systemd-toolchain`: the command enters the kit's `tests`.

  The same snippet confirms that `check_recipe_location` from `$S/home` refuses the recipe (the old README form), and that `validate_recipe` accepts the installed recipe.
- [x] 3.2 Record the results of 1.1 and 3.1, the commands, and what could not run in the session in this file, under a note after the tasks: `build.ps1`, PSScriptAnalyzer, `shellcheck`, and a real `add`. Then remove `$S`. Verify that `openspec validate align-recipe-registration --strict` passes and `git status` shows only the intended files.

## Verification record

Recorded on 2026-11-27, in the claude-container session started from Windows (Podman machine, WSL2 backend), with `S=/mnt/d/Workspace/sandboxes/.scratch/rocky9-recipe`.

**1.1, `build.sh`.** `bash -n build.sh` passed. The kit was copied to `$S/home/kits/rocky9-systemd-toolchain` (`tar --exclude=.git`), and the script ran as `env -i PATH="$PATH" HOME="$S/home" bash "$K/build.sh"`:
- the default run exited 0. `cmp` found `$S/home/.config/rocky9-systemd-toolchain/rocky9-systemd-1.0.0.json` identical to `rocky9-systemd.json`, and the directory held only that file;
- a second run replaced it, with a new inode and nothing left behind;
- `XDG_CONFIG_HOME=$S/xdg` wrote to `$S/xdg/rocky9-systemd-toolchain/`, and `--recipe-dir $S/recipes` wrote to `$S/recipes/`;
- exited 1 with nothing written:
  - `--recipe-dir` inside the kit;
  - a stub `id` printing `0` first on `PATH` (root);
  - a recipe whose version is `../x`, whose name is `other`, or that is not JSON;
- exited 1: an unknown argument (`--ca-bundle`);
- `--no-register-hint` printed no `add`, and `--help` printed the header.

**3.1, location check.** `$S/check/location_check.py` ran `build.sh` with `HOME=$S/home`, parsed the printed line with `shlex`, and loaded `sandbox-container/setup/toolchains.py` from the sibling checkout:
- **kit at `$S/home/kits/rocky9-systemd-toolchain`:** the command enters the kit, and `check_recipe_location` accepted the recipe from there with the worktree scope `False` and `True`;
- **kit at `$S/home/rocky9-systemd-toolchain`:** the command enters `<kit>/tests`, with the same result.

In both layouts:
- from `$S/home`, the old README form, the check refused the recipe;
- `validate_recipe` accepted the installed recipe.

As a control, the root of the kit in the home directory was refused with the worktree scope `True`, which is the case the `tests` fallback covers.

**Not run in the session:**
- `build.ps1`: no `pwsh`, and the engine has no PowerShell image. It was checked statically: ASCII only; no `podman.exe` or machine use; every refusal goes through `Exit-Build`, with the `build.ps1:` prefix and exit 1; the hint lines follow the spec; the registration-directory rule matches `build.sh`;
- PSScriptAnalyzer and `shellcheck`: not installed;
- a real `--container-toolchain add`: it runs on the host.

These are listed under the follow-up below.

**Commit note.** The workspace is drvfs with `core.filemode=false`, so `build.sh` must be staged with `git add --chmod=+x build.sh` to keep `./build.sh` working on Linux clones.

## Follow-up after closure

- On Windows, in Windows PowerShell 5.1 and in PowerShell 7, run `.\build.ps1`:
  - with the default directory;
  - with `-RecipeDir "$env:TEMP\rocky9 smoke's recipes"`;
  - with a UNC `-RecipeDir`, which must be refused.

  Then run the two printed lines and check that `add` accepts the recipe, both from a kit in `C:\Kits\` and from one in `C:\Users\<me>\`.
- Run PSScriptAnalyzer at warning level on `build.ps1`, and `shellcheck build.sh`, on a host that has them.
- On a native Linux host or a standalone WSL2 distribution, run `./build.sh` and the printed command, then the session smoke test in `README.md`.
- A defect found there opens a new change.
