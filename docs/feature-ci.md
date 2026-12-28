# Feature Branch CI (Phase 2)

## Scope

The `01-feature-ci.yml` workflow is a validation-only workflow for pull requests targeting
`Master` and pushes to `Feature/**`, `Bugfix/**`, and `Hotfix/**`.

It performs:
1. Source-branch eligibility validation.
2. YAML syntax and duplicate-key validation for Stage and Production configuration.
3. Simulation-safety checks (dummy `.invalid` registry, simulated digest, simulated namespace).
4. JSON structure validation for the deployment ledger and feature manifest.
5. Feature-flag key parity checks across both environments and the feature manifest.

## Explicit non-goals

This phase does not compile an application, build or publish a container image, access Cloudsmith,
connect to KPAAS, or deploy to any environment. No secrets are required. The workflow has
read-only repository permissions.

## Required GitHub branch-protection check

After the workflow has run at least once on a pull request to `Master`, configure the required
status check using the exact job name:

`Feature Branch CI / repository-validation`

Do not guess the check name or require it before GitHub has reported it. The workflow is
intentionally named so the check remains stable.

## Local execution

From the repository root:

```bash
python -m pip install PyYAML==6.0.2
python scripts/validate_repository.py
```

A successful run prints five PASS messages. A validation failure exits with status 1.
