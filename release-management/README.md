# Deployment Audit Ledger

The machine-readable event store is `deployment-ledger.json`.

## Event model
Each workflow attempt should append an event; failed attempts must not be discarded or rewritten as successes.

Required fields for a deployment event:
- `deployment_id`
- `environment`
- `deployment_type` (NORMAL or ROLLBACK)
- `timestamp`
- `application_source_commit`
- `deployment_config_commit`
- `image.repository`, `image.tag`, `image.digest`
- `status` (STARTED, SUCCESS or FAILED)
- `workflow_run_url`
- `initiated_by`
- `stage_deployment_id` for Production promotion
- `rollback_to_deployment_id` for rollback events

Production success events should additionally record approver identity, feature-flag configuration, release branch and release tag.

## Integrity
The repository ledger is a convenient engineering history, not independently tamper-proof evidence. For stronger audit requirements, export workflow/deployment events to an access-controlled enterprise audit or logging platform. Restrict bot write permissions and protect the ledger path with CODEOWNERS.

## Current state
This file is a template. No deployment events have been generated in Phase 1.
