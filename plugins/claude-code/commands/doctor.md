---
description: Diagnose a Rami install — checks auth, GitHub App coverage, quota, and plugin version
---

# Rami Doctor

Run a read-only health check of the Rami setup for this repo and report exactly what is and isn't working.

Read and follow @${CLAUDE_PLUGIN_ROOT}/workflows/rami-doctor/SKILL.md. It probes MCP authentication, GitHub App coverage for the current repository, remaining quota, and whether the installed plugin is up to date, then prints a single ✓/✗ checklist with the precise fix for each failure. It never changes anything.

Then add one more check, **One Rami plugin**. Run `claude plugin list` and look for an enabled `rami-reviews@…`, the edition from the Claude plugin directory.

- Not there, or disabled → ✓
- Enabled → ⚠ **Two Rami plugins are on.** They run the same reviews, so keep one. To keep `rami`, which has the update check: `claude plugin disable rami-reviews@…` with the full name from the list. To keep the directory edition: `claude plugin disable rami@rami-code-review`. Then run `/reload-plugins`. Show both commands and let the user choose.
