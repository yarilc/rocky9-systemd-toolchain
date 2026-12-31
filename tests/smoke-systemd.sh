#!/usr/bin/env bash
set -euo pipefail

fail() {
    printf 'rocky9-systemd smoke test: %s\n' "$*" >&2
    exit 1
}

cleanup() {
    local status=$?
    if ! timeout 30 podman rm --force --ignore --time 5 "${container_id:-$container_name}" >/dev/null; then
        printf 'rocky9-systemd smoke test: could not remove %s\n' "$container_name" >&2
        if (( status == 0 )); then
            status=1
        fi
    fi
    if (( status == 0 )); then
        printf 'Rocky Linux 9 systemd smoke test passed.\n'
    fi
    exit "$status"
}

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

image=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["images"][0])' "$recipe") \
    || fail "Could not read the image reference from $recipe."

rootless=$(timeout 15 podman info --format '{{.Host.Security.Rootless}}') \
    || fail "Could not query the session Podman engine."
[[ "$rootless" == true ]] || fail "Run this test in a sandbox session with a rootless Podman engine."

if ! timeout 15 podman image exists "$image"; then
    version=$(tr -d '\r\n' < "$project_root/VERSION" 2>/dev/null || true)
    [[ -n "$version" ]] || version='<version>'
    fail "Image $image is unavailable in this session. Register rocky9-systemd-${version}.json with --hull-toolchain add on the host (see README.md)."
fi

read -r token < /proc/sys/kernel/random/uuid
container_name="rocky9-systemd-smoke-$token"
container_id=
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

container_id=$(timeout 60 podman create --name "$container_name" --pull=never --network=none \
    --systemd=always --entrypoint /sbin/init "$image") || fail "Could not create the systemd container."
timeout 60 podman start "$container_id" >/dev/null || fail "Could not start the systemd container."

timeout 130 podman exec "$container_id" timeout 120 /bin/sh -c '
    while :; do
        state=$(systemctl is-system-running 2>/dev/null)
        case "$state" in
            running|degraded)
                printf "systemd boot state: %s\n" "$state"
                exit 0
                ;;
        esac
        sleep 1
    done
' || {
    timeout 10 podman exec "$container_id" systemctl is-system-running >&2 || true
    fail "Could not verify that systemd reached running or degraded within 120 seconds."
}

timeout 30 podman exec "$container_id" /bin/sh -ec '
    [ "$(cat /proc/1/comm)" = systemd ] || [ "$(basename "$(readlink /proc/1/exe)")" = systemd ]
' || fail "Could not verify that systemd is PID 1."

unit=rocky9-systemd-smoke
message='rocky9-systemd-smoke journal entry'
timeout 30 podman exec "$container_id" systemd-run --unit="$unit" --property=Type=oneshot \
    --property=RemainAfterExit=yes /usr/bin/echo "$message" || fail "Could not start the transient unit."
timeout 30 podman exec "$container_id" systemctl is-active --quiet "$unit" \
    || fail "The transient unit did not become active."
timeout 20 podman exec "$container_id" timeout 10 /bin/sh -c '
    until journalctl --unit "$1" --no-pager --output=cat | grep -Fxq -- "$2"; do
        sleep 1
    done
' sh "$unit" "$message" || fail "The expected unit output did not appear in the journal."
