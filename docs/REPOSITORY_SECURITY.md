# Protecting EVE's source code

EVE's build website is a static GitHub Pages site. A password prompt implemented in its HTML or JavaScript would only hide the page; visitors could still download the source and bypass the prompt. Do not put a repository password, GitHub token, deployment credential, or other secret in the website or browser code.

Use GitHub's account authentication and repository authorization as the security boundary:

1. Keep the repository private if the source itself must not be publicly readable. A public repository cannot make its source private with an in-site login.
2. Require two-factor authentication on every maintainer account and use passkeys or security keys where available.
3. Protect `main` with a branch ruleset or branch protection rule. Require a pull request before merging, at least one approving review, approval of the latest reviewable push, and code-owner review. Dismiss stale approvals when new commits are pushed.
4. Require the `verify` GitHub Actions workflow to pass before merging. Require branches to be up to date if the project can tolerate that workflow.
5. Restrict who can push to `main`, disable force pushes and branch deletion, and do not allow bypass except for a documented emergency-maintainer path.
6. Keep `.github/CODEOWNERS` current. CODEOWNERS requests review; it does not enforce it unless the branch rule requires code-owner review.
7. Enable Dependabot alerts and security updates, secret scanning and push protection where available for the repository's plan and visibility. Review dependency-update PRs before merging.
8. Use least-privilege GitHub Actions permissions. Pin third-party actions to reviewed full commit SHAs when adding or changing workflows. Never expose secrets to workflows triggered by untrusted fork code.
9. Review access periodically and remove stale collaborators, deploy keys, fine-grained tokens and GitHub App installations.

## Important distinction

These repository controls protect changes to the source. They do not authenticate users to a robot at runtime. EVE's current local HTTP server already requires its rotating runtime token for command endpoints, while some pages are intentionally public. Runtime login and role-based access would be a separate design and must be enforced by the Python server, not only by the browser UI.

## Merge gate

Do not merge a security change until the required CI checks pass and a maintainer has reviewed the diff. Hardware acceptance remains separate: never test movement on a live robot merely to validate a source-code permission change.
