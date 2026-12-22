# Renovate for KAI Scheduler and KRM

KAI Scheduler hosts the reusable workflow and the policy in `hack/renovate.py`.
KRM calls the workflow at a reviewed KAI commit. Update the SHA in KRM's
`.github/workflows/renovate.yaml` to adopt policy changes. Both repositories
read the current [support matrix](../SUPPORT.md) on every run.

## Preview

In the target repository, open **Actions → Renovate → Run workflow** and
leave **dry-run** checked. This uses the read-only workflow token. Review
the selected branches and proposed PRs in the logs.

* On `main`, Renovate groups Go pins across modules, Dockerfiles, Make and
  CI. Patch and minor updates get separate PRs. Build tools get their own
  group. Add new Make tool version variables to `TOOLS` in the policy.
* Active and maintenance branches that exist in the target repository get
  Go patch updates on their own Go minor line. Renovate builds each PR from
  the target branch. Skip manual cherry-picks for updates already covered.
* Dependabot continues to handle Actions and npm. The policy excludes Go
  library updates. Keep the existing vulnerability checks and backport
  process for fixes outside these rules.

Run the branch selection tests locally with
`python3 -m unittest discover -s hack -p 'renovate_test.py'`.

## Enable draft PRs

1. Install a GitHub App on the selected repositories with read/write access
   to Contents, Pull requests and Workflows, plus read access to Issues.
   Go pins occur in workflow files.
2. Set the Actions secret `RENOVATE_APP_PRIVATE_KEY` in each enabled
   repository or share it with the selected repositories at organization level.
3. Set the Actions variable `RENOVATE_APP_CLIENT_ID` last. This enables
   weekly runs on Sunday UTC and manual runs with **dry-run** unchecked
   from the organization's `main` branch. Remove the variable to pause writes.

The App token is scoped to the calling repository. Review the first draft
PRs for DCO sign-off, expected files, and CI results before merging.
Automerge is disabled.
