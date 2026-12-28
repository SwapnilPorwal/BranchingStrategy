# Deployment Process

## Simulation boundary
This repository is currently a simulation lab. Do not add real infrastructure credentials or production endpoints. Image publication and environment deployments will be represented by deterministic dummy values and explicit simulated outcomes until a later integration phase is approved.

## Stage lifecycle
1. A PR is merged into `Master`.
2. The Stage workflow verifies the branch and captures the exact application source commit.
3. CI builds and validates the application (dummy build in this lab).
4. The pipeline creates a candidate artifact identity and dummy digest.
5. The pipeline updates `deployment/non-prod.yaml` on Master.
6. The workflow captures the resulting deployment configuration commit.
7. The Stage simulation reads configuration from that exact commit and simulates deployment.
8. Smoke/regression checks are simulated.
9. The workflow appends a Stage attempt event to the deployment ledger.
10. Only a successful Stage event is eligible for Production promotion.

Serialize the complete Stage operation. Do not let concurrent runs overwrite shared Stage YAML or deploy out of order. Keep both last-attempted and last-successful Stage IDs in the audit model.

## Production promotion lifecycle
1. Manually start the Production workflow from `Master`.
2. Supply a Stage deployment ID, not an arbitrary tag or digest.
3. Verify that the Stage event exists and succeeded.
4. Verify that the source commit is reachable from Master and the artifact identity is valid.
5. Evaluate a Production environment approval gate when configured.
6. Update `deployment/prod.yaml` with the same image digest that passed Stage.
7. Capture the exact configuration commit and deploy from that commit.
8. Run Production smoke checks.
9. On success, create a Release snapshot and append a Production success event.
10. On failure, record the failed attempt and restore the previous known-good Production configuration through a compensating commit. Do not create a Release snapshot.

## Build once, promote many
The image digest is the deployment identity. The tag is a human-readable label. Stage and Production may have different environment configuration, but the application image digest must remain identical for a normal promotion. Never rebuild in the Production workflow.

## Feature selection
Prefer environment-specific feature flags. Stage may enable Feature ABC and Feature XYZ while Production enables only Feature XYZ; the artifact remains the same.

Feature flags must not hide unsafe schema migrations, background jobs, partner calls or irreversible side effects. Database changes must be backward-compatible with the rollback window.

## Deployment commit pinning
After an automated YAML update, deploy using the exact configuration commit created by that update. Do not read YAML from a moving Master HEAD because another run may have changed it.

## Concurrency and stale candidates
Use separate concurrency groups for Stage and Production. Revalidate candidate eligibility immediately before deployment. Define whether queued Stage runs are all deployed in order or superseded by the newest Master candidate; do not silently deploy an outdated candidate after a newer one.
