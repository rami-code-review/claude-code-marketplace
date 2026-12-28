---
description: Check the Rami connection, GitHub App coverage and quota without changing anything
---

# Rami Doctor

Read-only diagnosis. Run every check, then print one checklist. Change nothing. Each failed check names the step that fixes it.

A failure in an early check makes later checks meaningless, so mark those `skipped` rather than failed.

## Checks

1. **MCP server connected.** The Rami tools (`get_usage`, `get_current_branch_pr`, `get_review_results`) are available. If not, the fix is `/rami-code-review:setup`.
2. **Signed in.** Read the MCP resource `rami://auth/status`, which uses no quota. `authenticated: true` passes, and the checklist shows `github_login`. If false, the fix is `/mcp`, then `plugin:rami-code-review:rami`, then log in.
3. **GitHub App covers this repository.** Get the `origin` remote address and the current branch name with git, then call `get_current_branch_pr` with `remote_url` and `branch`.
   - `success`: the App is installed and a pull request exists.
   - `auth_required`: the App is not installed here. The fix is https://github.com/apps/rami-code-remeow, scoped to this repository.
   - `not_found`: the App is reachable, but this branch has no open pull request. Report it as a warning.
4. **Quota.** Call `get_usage`. `can_execute_review: true` passes, with the plan, the remaining reviews and the credits. If false, warn and point to `dashboard_url`.

## Report

Print one checklist with ✓, ✗, ⚠ or `skipped` for each check, then a one-line verdict:

```text
Rami doctor
  ✓ MCP server connected
  ✓ Signed in (octocat)
  ✓ GitHub App covers this repository (PR #128)
  ✓ Quota: pro, 87 left

Verdict: ready to review.
```

If any ✗ remains, the verdict is "not ready" and names the single next step.
