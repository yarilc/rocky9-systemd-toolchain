# Tasks

## 1. Upstream admission

- [ ] 1.1 Recheck the Rocky Linux 9 systemd kit image digests under the family admission policy and record the result in `docs/validation.md`. Recheck the shared source index and actual Linux architecture digests, and compare the Rocky errata and installed package versions for the image build. Verify that the entry contains the sources, timestamps, version or digest, and the decision. When the input is held, defer the pin change until a candidate is admitted.

## 2. Pin update and session verification

- [ ] 2.1 Update both `recipes/rocky9-systemd.*.json` source digests and their offline check references. Update the current spec and kit validation evidence. Inspect the input diff and confirm that each changed source, version and digest matches the evidence from task 1.1. Compare the resulting code and records with the delta spec scenarios.
- [ ] 2.2 Run the kit's build script tests plus `tests/smoke-systemd.sh` and `tests/smoke-dnf-mirror.sh` in supported session environments. Confirm the registered recipe and its check use the same digest. Verify the kit's current docs and changelog reflect the selected input. Apply the existing kit release and smoke procedure at release time. Verify `git diff --check` and that the dated validation entry records the decision, previous and selected pin, supported checks, and reasons for any unavailable checks.

## Follow-up after closure

- Repeat the RPM and systemd release-candidate smokes on x86_64 and aarch64.
