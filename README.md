# Branching Strategy — Simulation Lab

This repository is a safe, infrastructure-free implementation lab for the proposed AAVacations Git branching, deployment promotion and audit strategy.

## Current implementation mode

**SIMULATION ONLY** — no Cloudsmith, KPAAS, or production credentials are required. Workflow steps introduced in later phases will use dummy image digests and simulated deployment outcomes.

## Branch model

- `Master`: sole deployment-source branch.
- `Feature/*`, `Bugfix/*`, `Hotfix/*`: short-lived branches; PR target is `Master`.
- `Release_*`: historical snapshots created after simulated Production success; never deployment sources.

The original `main` branch is retained as the starting point while this framework is reviewed. `Master` is the intended deployment branch. Set `Master` as the GitHub default branch after reviewing and merging this initial framework.

## Repository map

| Path | Purpose |
|---|---|
| `deployment/non-prod.yaml` | Simulated Stage deployment metadata |
| `deployment/prod.yaml` | Simulated Production deployment metadata |
| `release-management/deployment-ledger.json` | Deployment event ledger |
| `release-management/feature-manifest.json` | Feature-to-release metadata |
| `docs/branching-strategy.md` | Branching rules and protections |
| `docs/deployment-process.md` | Build-once and promotion lifecycle |
| `docs/rollback-process.md` | Exact-artifact rollback approach |

## Implementation phases

1. Establish branch model, deployment configuration templates and audit data contracts.
2. Add feature-branch CI simulation.
3. Add Master-to-Stage deployment simulation.
4. Add manual Stage-ID-based Production promotion.
5. Add Release branch/tag creation and audit automation.
6. Add rollback simulation and end-to-end test scenarios.

## Important

The YAML files and ledger contain illustrative values only. No deployment workflow is enabled by this Phase 1 change. Review the pull request before merging.
