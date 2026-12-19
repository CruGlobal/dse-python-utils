# cru-dse-utils

Shared Python package (`src/cru_dse_utils/`) with helpers for BigQuery, Cloud Storage, credentials, dbt Cloud and HTTP requests. Tests are in `tests/`. A published GitHub release builds the package and uploads it to PyPI (`.github/workflows/python-publish.yml`).

This repository is public. Anything committed here, and any PR title, body or comment, can be read by anyone.

## Security rules

Every Claude review and every change built in this repo checks all five rules, docs-only diffs included. A review reports each rule as **passed**, **broken** (a finding) or **not touched** by the diff.

1. **Outside requests are checked.** Any endpoint that takes outside requests checks who is calling (a signature or token verified against a secret), rejects the request when that check is missing or fails, and has a test proving an unsigned or badly signed request is rejected. Check what any gateway or proxy in front of it does to the headers.
2. **Nothing internal in a public repo.** No secrets, internal hostnames, project IDs or example requests go in this repo, docs and tests included. Secrets live in Secret Manager and are read at run time.
3. **One service account per function or service.** Each function or service gets its own service account with only the roles it needs, never the default compute account.
4. **No secrets for pull-request code.** In GitHub Actions, no secret or write token is available to a workflow that runs code from a pull request. Check for `pull_request_target`, a checkout of the PR head, a broad `permissions:` block, and a secret passed to a job that runs PR code.
5. **Run `/security-review`.** When a diff changes an endpoint, sign-in or credential handling, IAM, or a GitHub workflow, run `/security-review` in Claude Code on the diff before merging, and include its result in the review.
