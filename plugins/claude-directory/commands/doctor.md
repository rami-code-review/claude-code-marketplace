---
description: Check the Rami connection, GitHub App coverage and quota without changing anything
---

# Rami Doctor

Make every check, then print one checklist. Change nothing. When an early check fails, mark the later ones as skipped.

1. **Connected and signed in.** Call `get_usage`. If the Rami tools are missing or ask for sign-in, this fails. The fix is `/mcp`, then the Rami server, then sign in with GitHub.
2. **Quota.** In the same response, `can_execute_review` is true. Show the plan, the reviews left and the credits. If it is false, warn that no reviews or credits are left.
3. **GitHub App covers this repository.** Find the repository's origin address and the current branch name, then call `get_current_branch_pr` with `remote_url` and `branch`.
   - `success`: it passes, with the pull request's number.
   - `not_found`: the App has access, but this branch has no open pull request. Show a warning.
   - An error that Rami can't access the repository: it fails. The fix is to add the Rami GitHub App, named `rami-code-remeow`, to this repository.
4. **One Rami plugin.** If commands that start with `/rami:` are also available, the separate `rami` plugin is on too. Both run the same reviews, so show a warning and suggest that the user keeps one. The other can be turned off in `/plugin`.

Print ✓, ✗, ⚠ or "skipped" for each check, then one line with the verdict. If any check failed, the verdict is "not ready" and names the next step.
