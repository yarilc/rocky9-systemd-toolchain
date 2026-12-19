# Design

## Context

Each schema 2 recipe carries an architecture-specific image reference twice, once for loading and once for the offline image check. The companion mirror profiles point to live Rocky 9 repositories. See `proposal.md` for the affected input.

## Goals / Non-Goals

**Goals**

- Select and verify an admitted release of the Rocky Linux 9 systemd kit image digests.
- Preserve the existing acceptance contracts that the updated input serves.

**Non-Goals**

- Unrelated pin changes or publication outside the existing release procedure.

## Decisions

1. **Admission and evidence.** Use the family update admission policy in `hull-core/docs/propagation.md` before editing the pin. The December 19 availability check is a baseline for review. Record the check time, source publication times, any exclusions, package and advisory findings, and the decision in the owning repository's `docs/validation.md`. Recheck the shared source index and actual Linux architecture digests, and compare the Rocky errata and installed package versions for the image build.
2. **Update scope.** Use the matching platform digest for both references in each recipe. Maintain independent RPM mirror settings and signed package verification.
3. **Integration and rollout.** Keep the kit version and release-smoke files within the existing release procedure. Verify the changed inputs with the kit's Bash/PowerShell entry points as applicable.

## Risks / Trade-offs

- A source/check mismatch or swapped platform digest can fail only during registration → verify both pairs and run offline systemd and DNF smoke against the correct architecture.

## Migration Plan

1. Verify the source and artifact identity before selecting the candidate.
2. Stage the scoped changes and run the applicable session checks before treating the candidate as usable.
3. If validation finds a regression, retain the previous pin and record the failure. If a candidate image or kit was already installed for a smoke run, revert to the last verified installation through its existing rollback or registration procedure.

## Upstream Sources

- [Rocky Linux image tags](https://hub.docker.com/r/rockylinux/rockylinux/tags?name=9-ubi-init) and [Rocky Linux errata](https://errata.rockylinux.org/)
