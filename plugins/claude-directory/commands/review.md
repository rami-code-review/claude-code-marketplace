---
description: Run the full AI code review loop on the current branch's pull request
---

# Rami Code Review

Run the review, fix and dispute loop on the pull request for the current branch. Max 5 iterations.

## Prerequisites

1. **MCP server available.** If the Rami MCP tools are not available, stop and display:

   ```text
   Rami needs you to sign in.

   1. Run /mcp in Claude Code
   2. Select "plugin:rami-code-review:rami"
   3. Press Enter to log in
   4. Complete GitHub sign-in in the browser
   5. Return here and run /rami-code-review:review again
   ```

2. **Pull request detection.** Get the `origin` remote address and the current branch name with git, then call the Rami MCP tool `get_current_branch_pr` with `remote_url` and `branch`.

   | Result | Action |
   |--------|--------|
   | `status: success` | Use `pr_url`, proceed |
   | `status: not_found` | **Stop**: "No PR found for this branch" |
   | Any error | **Stop**: Report the error |

The user's extra input, if any: $ARGUMENTS

## Run the loop

Use the Task tool to launch the `rami-review-loop` agent with the detected `pr_url` and any decision the user supplied as `user_decision`. The agent holds the loop's rules and keeps review payloads out of this conversation, so only its final report returns.

Relay that report to the user in full, including the **Files changed** list. If it has a **Needs user decision** section, present the options to the user. Once they answer, run this command again with the same `pr_url` and their answer as `user_decision`.

## Error handling

| Error | Action |
|-------|--------|
| MCP tools unavailable | Display the sign-in instructions above |
| `status: auth_required` from any tool | Display the message from the response (the GitHub App must be installed) |
| Rate limited | Wait `interval` seconds from the response, retry once, then stop |
