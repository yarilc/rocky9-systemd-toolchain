# rocky9-systemd-toolchain

A Rocky Linux 9 init image for end-to-end tests that manage systemd services in a sandbox session.

## Register on Windows Podman Machine

From PowerShell on a running rootless Podman Machine with a configured sandbox wrapper, copy the recipe to an operator-controlled folder outside every session-writable workspace. Run the installed wrapper's toolchain command from outside the workspace.

```powershell
$recipe = Join-Path $env:LOCALAPPDATA 'rocky9-systemd.json'
Copy-Item -LiteralPath .\rocky9-systemd.json -Destination $recipe
Set-Location $env:USERPROFILE
codex-container --container-toolchain add $recipe
```

Run the first two lines from this checkout. The wrapper pulls the pinned image into the shared toolchain library and runs an offline check for Rocky Linux 9 and systemd. The sandbox exposes the image to sessions with a container engine, including sessions already running. If a session started before the library contained any images, open a new session to start its engine.

## Image reference

Use the exact image reference listed under `rocky9-systemd` in `/toolchains/toolchains.md`.

```text
docker.io/rockylinux/rockylinux:9-ubi-init@sha256:99cbe0f114cc4a71cca40a014d690251bb13df65ebc3fb06ff6ec1037e0e1086
```

## Verify systemd in the session

From this checkout inside the sandbox session, run the smoke test with Bash, Python 3 and the session's Podman client.

```bash
bash tests/smoke-systemd.sh
```

The smoke test starts the image offline, waits for systemd to reach `running` or `degraded`, and checks that a transient service starts and writes to the journal. It removes its container on exit and prints the failed step if a check fails.

For end-to-end service tests, set `image` to the pinned reference from `/toolchains/toolchains.md` and start a disposable target.

```bash
target=$(podman run --detach --rm --pull=never --network=none \
    --systemd=always --entrypoint /sbin/init "$image")
podman exec "$target" timeout 120 sh -c '
    until systemctl is-system-running | grep -qxE "running|degraded"; do
        sleep 1
    done
'
# Run the service tests with podman exec "$target" ...
podman stop "$target"
```
