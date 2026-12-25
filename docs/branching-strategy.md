# Branching Strategy

## Objective
Keep one canonical integration and deployment-source branch while allowing Master to move ahead of Production. Promote immutable artifacts between environments instead of rebuilding for each environment.

## Branch model

| Branch | Lifetime | Purpose | Deployment permission |
|---|---|---|---|
| `Master` | Permanent | Integration and only deployment source | Stage and Production workflows may run from this branch only |
| `Feature/<ticket>-<name>` | Short-lived | New functionality | No deployment |
| `Bugfix/<ticket>-<name>` | Short-lived | Defect correction | No deployment |
| `Hotfix/<ticket>-<name>` | Short-lived | Urgent correction | No direct deployment; PR to Master |
| `Release_<DD>_<MON>_<YYYY>` | Historical | Snapshot after successful Production deployment | Never a deployment source |

Examples: `Feature/AA-1234-HotelSearch`, `Bugfix/AA-1235-Validation`, `Hotfix/AA-1236-Payment`, `Release_25_DEC_2026`.

Do not create permanent Develop, Integration or Stage branches.

## Pull request policy for Master
Configure GitHub branch protection or a repository ruleset for `Master`:

1. Require pull requests; prohibit direct pushes for normal contributors.
2. Require at least one independent approval (set the final number according to team policy).
3. Require all mandatory CI checks to pass.
4. Require conversation resolution.
5. Restrict bypass permissions to a small, documented administrator group.
6. Protect `.github/workflows/**`, `deployment/**`, `release-management/**` and `scripts/**` with CODEOWNERS review when those files are introduced.
7. Consider a merge queue when concurrent PR merges are common.

## Deployment rules
- Workflows must explicitly verify that the checked-out ref is `Master`.
- Feature, Bugfix and Hotfix branches may run CI and publish labelled candidate images, but cannot deploy.
- Release branches are snapshots only and must not be accepted as workflow refs.
- Stage is automatically deployed after a qualifying application change is merged into Master.
- Production is manually promoted by selecting a successful Stage deployment ID.
- Production promotion uses the exact Stage-validated image digest.

## Source and configuration identity
Record these separately:
- `application_source_commit`: source commit from which the image was built.
- `deployment_config_commit`: Master commit containing the environment YAML used for deployment.
- `image.digest`: immutable artifact identity used by the deployment.

These SHAs may differ because automation can commit deployment metadata after the application image is built.
