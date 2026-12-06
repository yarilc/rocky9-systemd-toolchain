# Tasks

## 1. Smoke test

- [x] 1.1 In `tests/smoke-dnf-mirror.sh`, add `--setopt=<repo>.skip_if_unavailable=False` to the install (`m-baseos`, `m-app`) and to the `--network=none` probe (`m-baseos`). Classify the probe's outcome as design D2 describes, with the patterns and messages of the al2023 kit. Verify with `bash -n tests/smoke-dnf-mirror.sh`.
- [x] 1.2 In `tests/test_build_sh.py`, update `make_fake_podman` and the smoke cases as design D3 describes. Verify that `python3 -m unittest discover -s tests -p test_build_sh.py -k smoke -v` shows no new failure compared with `main` on this host.
- [x] 1.3 Run the hardened probe live in the session against the pinned Rocky Linux 9 image with `--network=none`: it must exit nonzero with a connection error, and the classification must report isolation. Record the output.

## 2. README

- [x] 2.1 Add the options and their explanation to the README's `dnf` example (design D4). Verify that the README tests in `tests/test_build_sh.py` pass.

## 3. Verification

- [ ] 3.1 Run `python3 -m unittest discover -s tests -v` with `HULL_REFERENCE_DIR=../hull-core` and compare it with `main` on the same host. Also run `python3 -I ../hull-core/tools/legacy-names.py .`, `openspec validate harden-network-none-mirror-probe --strict` and `git diff --check`. Record the results in a "Verification record" section of this design.

## Follow-up after closure

- In a `mirror` or `provider` session with `rocky9` active, `bash tests/smoke-dnf-mirror.sh` passes.

## Workflow follow-up

- Archive the change after review, then commit and merge.
