#!/usr/bin/env bash
# Install the kit's sandbox toolchain recipe, rocky9-systemd-<version>.json,
# outside the kit (README.md, Operators: Linux and WSL). Nothing is built: the
# recipe pins the Rocky Linux 9 init image by digest, and the sandbox's
# --container-toolchain add pulls it.
#
# Usage: ./build.sh [--recipe-dir DIR] [--no-register-hint]
#
#   --recipe-dir DIR     where to write rocky9-systemd-<version>.json
#                        (default: ${XDG_CONFIG_HOME:-$HOME/.config}/rocky9-systemd-toolchain)
#   --no-register-hint   leave the recipe path and the registration command out
#                        of the final message
#
# The script needs no network and no container engine. It never changes the
# sandbox toolchain library: it prints the command that registers the recipe.
set -Eeuo pipefail

NAME='rocky9-systemd'
WRAPPERS='sandbox-container, claude-container, codex-container, opencode-container, pi-container or antigravity-container'

die() { printf 'build.sh: %s\n' "$*" >&2; exit 1; }

usage() {
    sed -n '2,/^[^#]/s/^# \{0,1\}//p' "${BASH_SOURCE[0]}"
}

kit=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
default_config_root=${XDG_CONFIG_HOME:-${HOME:+$HOME/.config}}
recipe_dir=${default_config_root:+$default_config_root/rocky9-systemd-toolchain}
register_hint=true
while (($#)); do
    case "$1" in
        --recipe-dir) (($# >= 2)) || die '--recipe-dir needs a directory'; recipe_dir=$2; shift 2 ;;
        --no-register-hint) register_hint=false; shift ;;
        -h|--help) usage; exit 0 ;;
        *) die "unknown argument: $1 (see ./build.sh --help)" ;;
    esac
done

[[ -n "$recipe_dir" ]] || die 'cannot determine default recipe directory (HOME and XDG_CONFIG_HOME are unset); pass --recipe-dir DIR'

# The recipe belongs to the user who registers toolchains: the sandbox runs as
# that user, and root would write to its own configuration directory.
if [[ "$(id -u)" == 0 ]]; then
    die 'run build.sh as your own user, the one that registers sandbox toolchains: root writes the recipe to its own configuration directory'
fi

# The recipe must stay outside the kit: the sandbox refuses a recipe inside a
# session's writable mounts, and the kit must not become a workspace.
recipe_dir=$(realpath -m -- "$recipe_dir")
if [[ "$recipe_dir" == "$kit" || "$recipe_dir" == "$kit"/* ]]; then
    die "the recipe directory $recipe_dir is inside the kit; the sandbox refuses recipes inside a session's" \
        "writable mounts, so choose a directory outside it (--recipe-dir)"
fi

# The installed file is named after the recipe's own name and version.
source_recipe=$kit/$NAME.json
[[ -f "$source_recipe" && -r "$source_recipe" ]] || die "cannot read the kit's recipe $source_recipe"
command -v python3 >/dev/null || die 'python3 is not installed; the sandbox wrappers need it on this host too'
version=$(python3 -I - "$source_recipe" "$NAME" <<'EOF'
import json
import re
import sys

path, name = sys.argv[1], sys.argv[2]
try:
    with open(path, encoding='utf-8') as file:
        recipe = json.load(file)
except (OSError, ValueError) as error:
    sys.exit(f'build.sh: cannot read {path}: {error}')
if not isinstance(recipe, dict) or recipe.get('name') != name:
    sys.exit(f'build.sh: {path} does not name the toolchain {name}')
version = recipe.get('version')
if not isinstance(version, str) or not re.fullmatch(r'[0-9A-Za-z][0-9A-Za-z._-]*', version):
    sys.exit(f'build.sh: {path} has no usable version: {version!r}')
print(version)
EOF
) || exit 1
recipe=$recipe_dir/$NAME-$version.json

# The wrappers' --container-toolchain add refuses a recipe inside the directory
# it runs from, or inside that directory's parent when setup saved the worktree
# scope. The recipe is never inside the kit, so the kit is accepted unless its
# parent contains the recipe, as with a kit cloned directly in the home
# directory; the kit's tests directory, whose parent is the kit, is accepted
# in every case.
register_dir=$kit
kit_parent=$(dirname -- "$kit")
if [[ "$kit_parent" == / || "$recipe" == "$kit_parent"/* ]]; then
    register_dir=$kit/tests
    [[ -d "$register_dir" ]] || die "the kit has no tests directory ($register_dir); clone the kit again"
fi

mkdir -p -- "$recipe_dir"
staged=$(mktemp -- "$recipe_dir/.$NAME-$version.XXXXXX")
trap 'rm -f -- "$staged"' EXIT
cp -- "$source_recipe" "$staged"
chmod 0644 -- "$staged"
mv -f -- "$staged" "$recipe"
trap - EXIT

printf '\nInstalled the %s %s recipe (nothing to build: it pins the image by digest).\n' "$NAME" "$version"
if [[ "$register_hint" == true ]]; then
    printf 'Recipe: %s\n\n' "$recipe"
    printf 'Register the toolchain with any sandbox wrapper (%s), for example:\n\n' "$WRAPPERS"
    printf '  cd %q && sandbox-container --container-toolchain add %q\n\n' "$register_dir" "$recipe"
    printf 'Run it as printed, not from ~: the wrappers refuse a recipe inside the directory they run from.\n'
    printf 'Close running sessions that have a container engine before replacing an installed version.\n'
fi
