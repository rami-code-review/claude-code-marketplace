---
description: Check the Rami review status without starting a new review
model: haiku
---

# Rami Review Status

Report the Rami review state for the pull request on this branch. Do not start a new review.

If the Rami tools are not available, stop and ask the user to type `/mcp`, choose the Rami server, and sign in with GitHub.

1. Find the repository's origin address and the current branch name. Call `get_current_branch_pr` with `remote_url` and `branch`. If there is no open pull request, say so and stop.
2. Call `get_review_status` with the `pr_url`.
3. Report what it returns:

| Response | Report |
|---|---|
| `pending`, `in_progress` or `queued` | The review is in progress, with its current stage |
| `completed` and `ready_for_review` is true | Ready, with no blockers |
| `completed` and `ready_for_review` is false | Not ready, with the number of blockers and a short summary of each. Offer `/rami-reviews:review` |
| `not_found` | This pull request has no review yet |
| An error | The error message |

Use only `ready_for_review` to decide whether it is ready.
