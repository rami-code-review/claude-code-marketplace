---
description: Connect Rami, with the GitHub App, the sign-in and a check that it works
---

# Set Up Rami

The plugin already includes the Rami MCP server. Two things are left before Rami can review. Do them in order, then verify.

## Step 1: Install the GitHub App

You cannot do this for the user. Ask them to open https://github.com/apps/rami-code-remeow and install the App on at least one repository. Rami then reviews new pull requests in the repositories they chose.

## Step 2: Sign in

Ask the user to:

1. Run `/mcp` in Claude Code.
2. Select `plugin:rami-code-review:rami`.
3. Press Enter to log in.
4. Complete GitHub sign-in in the browser tab that opens.
5. Return to Claude Code.

## Step 3: Verify

Call `get_usage` on the Rami MCP server. It starts no review and changes nothing.

- A response with the plan and the remaining reviews means the connection works. Zero reviews left is a plan limit, not a connection problem.
- `auth_required` means sign-in did not complete. Go back to Step 2.

## Step 4: First review (optional)

If the user has an open pull request in a repository with the App, offer to run `/rami-code-review:review`.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `auth_required` from `get_usage` | Sign-in not completed | Step 2 |
| `auth_required` or `not_found` for a real pull request | The GitHub App is not installed on this repository | Step 1, and include this repository |
| `get_current_branch_pr` returns `not_found` | No pull request for this branch yet | Push the branch and open a pull request |
| Rate-limited responses | Quota used up for the period | Run `/rami-code-review:usage` |
