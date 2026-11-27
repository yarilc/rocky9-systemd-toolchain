# Proposal

## Why

Rocky9 is the only toolchain kit without `build.sh` and `build.ps1`. The operator copies `rocky9-systemd.json` by hand, and the README then has them register it after `cd ~` (Linux) or `Set-Location $env:USERPROFILE` (Windows). Every sandbox wrapper refuses a recipe inside the directory that `add` runs from, and both default recipe directories (`~/.config/...`, `%LOCALAPPDATA%\...`) are inside the home directory, so the documented command always fails. The other kits are fixed in their own changes with the same name; this one brings rocky9 to the same operator workflow.

## What Changes

- Add `build.sh` (Linux and standalone WSL2) and `build.ps1` (Windows PowerShell). They build nothing: they install the kit's `rocky9-systemd.json`, byte for byte and atomically, as `rocky9-systemd-<version>.json` in the operator's configuration directory:
  - `${XDG_CONFIG_HOME:-$HOME/.config}/rocky9-systemd-toolchain/` on Linux and WSL;
  - `%LOCALAPPDATA%\rocky9-systemd-toolchain\` on Windows.
- The options match the other kits: `--recipe-dir DIR` and `--no-register-hint` for `build.sh`, `-RecipeDir DIR` for `build.ps1`. The scripts refuse a recipe directory inside the kit. `build.ps1` also refuses a kit or recipe directory that is not on a drive letter. `build.sh` refuses root.
- At the end, both scripts print the recipe path and a registration command that the wrappers accept. The command enters a registration directory, then runs `sandbox-container --container-toolchain add <recipe>`. The registration directory is the kit directory, or the kit's `tests` directory when the kit's parent directory contains the recipe.
- Update `README.md`: the manual copy and the `cd ~` / `Set-Location $env:USERPROFILE` steps are replaced by `./build.sh` or `.\build.ps1` and the printed command.
- The installed recipe name changes from the documented `rocky9-systemd.json` to `rocky9-systemd-1.0.0.json`. A recipe already registered keeps working, because the toolchain name and content do not change.

## Capabilities

### New Capabilities

### Modified Capabilities

- `rocky9-systemd-toolchain`: registration now goes through `build.sh` / `build.ps1`, which install the recipe in the operator's configuration directory and print a registration command that the wrappers accept; the README requirement follows.

## Impact

- New `build.sh` and `build.ps1` at the kit root. `.gitattributes` already keeps `*.sh` and `*.json` LF, so the installed copy is the same on every checkout. `build.ps1` needs no rule: PowerShell reads either line ending, as in the other kits.
- `README.md`: Operators sections for Linux/WSL and Windows.
- `rocky9-systemd.json`, `tests/smoke-systemd.sh`: unchanged.
- No wrapper change: the sandbox wrappers' recipe-location check (`setup/toolchains.py`, `check_recipe_location`) stays as it is.
- Verification: in the working session `build.sh` can run, but nothing PowerShell can: `pwsh` is not available, PSScriptAnalyzer is not installed, and the engine holds no PowerShell image. The Windows run of `build.ps1` is recorded as a follow-up after closure.
