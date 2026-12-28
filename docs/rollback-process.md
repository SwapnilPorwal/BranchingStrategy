# Production Rollback Process

## Principle
Rollback is a new deployment event that restores a previously successful Production artifact. It is not a Git reset, a Master revert or a rebuild from an old source branch.

## Steps
1. Manually start the rollback workflow from `Master`.
2. Select a previous successful Production deployment ID.
3. Look up its image repository, tag and exact immutable digest in the ledger.
4. Verify that the artifact is still retained and retrievable.
5. Update `deployment/prod.yaml` on Master to the selected digest.
6. Capture the configuration commit and deploy from that exact commit.
7. Run Production smoke tests.
8. Append a new rollback event, including `rollback_to_deployment_id`.
9. Keep Master and Stage unchanged.

## Failure handling
If rollback deployment fails, record the failed attempt and restore the prior known-good Production YAML value. Do not overwrite or delete historical ledger events.

## Data compatibility
Application rollback is safe only if database schema and data changes remain compatible. Use expand-and-contract migrations and plan explicitly for irreversible transformations, asynchronous jobs and external partner side effects.

## Audit requirements
Record rollback initiator, approver, source Production deployment ID, target image digest, configuration commit, workflow run, validation outcome and timestamp.
