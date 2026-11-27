# Tasks

## 1. Register the Rocky Linux 9 image

- [x] 1.1 Add `rocky9-systemd.json` with the schema 2 image entry, version and offline check described in the design. Verify that the sandbox's recipe parser accepts it and that it uses the digest from the sandbox's Rocky Linux 9 init fixture.
- [x] 1.2 Document registration from PowerShell using a recipe outside session-writable workspaces. Verify that the README names the existing wrapper command, the shared library and the exact image reference that the session uses.

## 2. Check systemd in a nested container

- [x] 2.1 Add `tests/smoke-systemd.sh` to check systemd as PID 1, wait for boot, run a transient unit and read the expected journal output. Report the failed step and clean up the test container on exit. Verify Bash syntax and the missing-image diagnostic in the development session.
- [x] 2.2 Document running the smoke test and using the target for end-to-end service tests. Verify that the documented invocation uses the registered image, starts systemd and keeps the smoke test offline.

## 3. Validate in the Windows Podman Machine session

- [x] 3.1 Check the shared-library entry and the pinned image in the current session engine. Run the smoke test after the image is registered and confirm boot, unit and journal checks, plus container cleanup. Record the actual results and the reason for any check the session cannot run.

On 2026-11-27 the development session reached its rootless Podman 6.2.0 engine
on WSL2 kernel `6.6.87.2-microsoft-standard-WSL2` with `cgroupfs`. The sandbox
recipe parser, Bash syntax check and ten simulated Podman paths passed. Before
registration, the real smoke command reported the missing image as expected.

The operator registered the recipe from Windows PowerShell. The running
session saw `rocky9-systemd 1.0.0` in the library and resolved the pinned image
to `c7307cfbcff9` (linux/amd64). The offline recipe check passed with systemd
252. The real smoke test verified systemd as PID 1, reached `running`, started
the transient unit and found its journal entry. The session engine had no
remaining smoke test containers.
