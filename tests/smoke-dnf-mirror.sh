#!/usr/bin/env bash
# Smoke test for Rocky Linux 9 DNF installs through the local sandbox dependency
# mirror (mirror or provider mode with the rocky9 profile active).
#
# Usage: bash tests/smoke-dnf-mirror.sh [package]
#   package: RPM package to install with gpgcheck=1 (default: tree)
#
# Optional environment overrides:
#   ROCKY9_MIRROR_PROFILE  mirror profile name (default: rocky9)
#   ROCKY9_MIRROR_BASE     mirror base URL (default: http://127.0.0.1:18081/mirror)
set -euo pipefail

fail() {
    printf 'rocky9-dnf mirror smoke test: %s\n' "$*" >&2
    exit 1
}

if (($# > 1)); then
    fail 'usage: bash tests/smoke-dnf-mirror.sh [package]'
fi

pkg=${1:-tree}
if [[ ! "$pkg" =~ ^[A-Za-z0-9][A-Za-z0-9._+-]*$ ]]; then
    fail "invalid package name: $pkg"
fi

profile=${ROCKY9_MIRROR_PROFILE:-rocky9}
if [[ ! "$profile" =~ ^[a-z0-9][a-z0-9._-]{0,63}$ ]]; then
    fail "invalid ROCKY9_MIRROR_PROFILE: $profile"
fi

mirror_base=${ROCKY9_MIRROR_BASE:-http://127.0.0.1:18081/mirror}
mirror_base=${mirror_base%/}
baseos_url="${mirror_base}/${profile}/baseos/"
appstream_url="${mirror_base}/${profile}/appstream/"
repomd_url="${baseos_url}repodata/repomd.xml"

command -v python3 >/dev/null || fail 'python3 is required.'
command -v podman >/dev/null || fail 'podman is required; run this test inside a sandbox session with a container engine.'

project_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
arch_raw=$(uname -m)
case "$arch_raw" in
    x86_64|amd64) arch='x86_64' ;;
    aarch64|arm64) arch='aarch64' ;;
    *) arch='x86_64' ;;
esac
recipe=$project_root/recipes/rocky9-systemd.$arch.json
[[ -f "$recipe" ]] || recipe=$project_root/recipes/rocky9-systemd.x86_64.json
[[ -f "$recipe" ]] || fail "Could not find a rocky9-systemd recipe under $project_root/recipes."

image=$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["images"][0])' \
    "$recipe") \
    || fail "Could not read the image reference from $recipe."

rootless=$(timeout 15 podman info --format '{{.Host.Security.Rootless}}') \
    || fail 'Could not query the session Podman engine.'
[[ "$rootless" == true ]] || fail 'Run this test in a sandbox session with a rootless Podman engine.'

if ! timeout 15 podman image exists "$image"; then
    version=$(tr -d '\r\n' < "$project_root/VERSION" 2>/dev/null || true)
    [[ -n "$version" ]] || version='<version>'
    fail "Image $image is unavailable in this session. Register rocky9-systemd-${version}.json with --hull-toolchain add on the host (see README.md)."
fi

if ! probe_err=$(python3 -I - "$repomd_url" <<'PY' 2>&1
import http.client
import sys
from urllib.parse import urlsplit

url = sys.argv[1]
parts = urlsplit(url)
if parts.scheme != 'http' or not parts.hostname:
    sys.exit(f'unsupported mirror URL: {url}')
port = parts.port or 80
path = parts.path or '/'
if parts.query:
    path = f'{path}?{parts.query}'
try:
    conn = http.client.HTTPConnection(parts.hostname, port, timeout=15)
    conn.request('GET', path)
    resp = conn.getresponse()
    body = resp.read(262144)
    conn.close()
except OSError as exc:
    sys.exit(f'could not reach {url}: {exc}')
if resp.status != 200 or b'repomd' not in body:
    sys.exit(f'{url} returned HTTP {resp.status} without repomd metadata')
PY
); then
    fail "Local Rocky Linux 9 mirror is not serving ${repomd_url} (${probe_err}). Run in a mirror or provider session and activate ${profile} with --mirror-default or workspace .hull-mirrors.json (see README.md)."
fi

token=$(python3 -I -c 'import uuid; print(uuid.uuid4())')
container_name="rocky9-dnf-mirror-smoke-$token"
netnone_name="rocky9-dnf-netnone-smoke-$token"
container_id=''

cleanup() {
    local status=$?
    if ! timeout 30 podman rm --force --ignore --time 5 "${container_id:-$container_name}" "$netnone_name" >/dev/null 2>&1; then
        printf 'rocky9-dnf mirror smoke test: could not remove smoke container(s)\n' >&2
        if (( status == 0 )); then
            status=1
        fi
    fi
    if (( status == 0 )); then
        printf 'Rocky Linux 9 DNF mirror smoke test passed (%s via %s).\n' "$pkg" "$profile"
    fi
    exit "$status"
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

container_id=$(timeout 60 podman create --name "$container_name" --pull=never --network=host \
    --entrypoint /bin/sh "$image" -c 'sleep 300') \
    || fail 'Could not create the Rocky Linux 9 mirror smoke container.'
timeout 60 podman start "$container_id" >/dev/null \
    || fail 'Could not start the Rocky Linux 9 mirror smoke container.'

# Disable skip_if_unavailable per repository so the verdict does not depend on
# the image's dnf.conf: with it enabled, dnf skips an unreachable mirror and exits 0.
timeout 180 podman exec "$container_id" dnf -y --disablerepo='*' \
    --repofrompath="m-baseos,${baseos_url}" \
    --repofrompath="m-app,${appstream_url}" \
    --enablerepo=m-baseos --enablerepo=m-app \
    --setopt=m-baseos.skip_if_unavailable=False --setopt=m-app.skip_if_unavailable=False \
    --setopt=m-baseos.gpgcheck=1 --setopt=m-app.gpgcheck=1 \
    --setopt=m-baseos.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
    --setopt=m-app.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
    install -- "$pkg" \
    || fail "DNF gpgcheck=1 install of $pkg failed through $baseos_url and $appstream_url."

timeout 30 podman exec "$container_id" rpm -q -- "$pkg" >/dev/null \
    || fail "Package $pkg was not installed inside the disposable container."

# Isolation holds only when dnf could not connect: exit 0 means the container
# reached the mirror, and any other failure proves nothing about isolation.
netnone_status=0
netnone_out=$(timeout 60 podman run --rm --name "$netnone_name" --pull=never --network=none \
    --entrypoint dnf "$image" -y --disablerepo='*' \
    --repofrompath="m-baseos,${baseos_url}" \
    --enablerepo=m-baseos \
    --setopt=m-baseos.skip_if_unavailable=False \
    --setopt=m-baseos.gpgcheck=1 \
    --setopt=m-baseos.gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9 \
    makecache 2>&1) || netnone_status=$?
if (( netnone_status == 0 )); then
    fail "Container with --network=none unexpectedly reached the local mirror ($baseos_url)."
fi
if ! grep -qE "Curl error \(7\)|Could not connect|Couldn't connect|Failed to connect" <<<"$netnone_out"; then
    fail "The --network=none isolation probe failed without a connection error (status $netnone_status): $(tail -n 5 <<<"$netnone_out")"
fi
