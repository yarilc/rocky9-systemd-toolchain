# Proposal

## Why

Rocky published a newer `9-ubi-init` image for both supported architectures. The kit recipes still select older platform manifests.

## What Changes

- Move the Rocky Linux 9 systemd kit image digests from amd64 `3e35859042c5` and arm64 `3ac11d4ef367` to amd64 `0e02ee0d2051` and arm64 `583f3198533d` from the admitted `9-ubi-init` index, subject to the update admission policy.
- Update both `recipes/rocky9-systemd.*.json` source digests and their offline check references. Update the current spec and kit validation evidence.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `rocky9-systemd-toolchain` — Update the expected aarch64 digest while preserving the architecture-matched offline check.

## Impact

- Affected repository — `rocky9-systemd-toolchain`. Each schema 2 recipe carries an architecture-specific image reference twice, once for loading and once for the offline image check. The companion mirror profiles point to live Rocky 9 repositories.
- Repeat the RPM and systemd release-candidate smokes on x86_64 and aarch64.
