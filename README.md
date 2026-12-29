<p align="center">
  <img src="https://rami.reviews/static/images/rami_logo_full.png" alt="Rami" width="200">
</p>

# Rami Code Review

**Works with Claude Code AND Codex.** Rami reviews every PR for security, bugs, and performance — then fixes the findings through MCP. You stay in control of what merges.

## Which plugin to install

This repository holds three packages. They use the same Rami server and run the same reviews, so you need only one for each client.

| Package | Plugin name | For |
|---|---|---|
| [`plugins/claude-code`](plugins/claude-code) | `rami` | Claude Code, installed from this repository's marketplace. The steps are below. |
| [`plugins/codex`](plugins/codex) | `rami` | Codex, installed from the same marketplace. |
| [`plugins/claude-directory`](plugins/claude-directory) | `rami-reviews` | The Claude plugin directory, which delivers its updates. It runs no hooks or scripts. |

If you have both `rami` and `rami-reviews`, keep one. `rami` tells you when it finds the other, and `/rami:doctor` shows the command that turns either one off. To keep `rami`, find the full name of the other with `claude plugin list`, then run `claude plugin disable rami-reviews@<name>`.

<p align="center">
  <img src="https://rami.reviews/static/images/rami_pr_check.png" alt="Rami PR check" width="720">
</p>

## Disputing Findings

Not every finding needs a fix. Push back when you have evidence — Rami evaluates the dispute and either accepts it or asks you to fix:

- **False positive** — the code is actually correct
- **Framework guarantee** — the framework handles this case
- **Intentional design** — this is by design, not a mistake
- **Duplicate** — the same issue is reported elsewhere

The dispute loop runs in the same session as the review, so accepted disputes drop out and only real issues land in your commits.

## Getting Started

### 1. Install the GitHub App

[Install Rami](https://github.com/apps/rami-code-remeow) on your repository.

### 2. Add the marketplace

Claude Code:

```
/plugin marketplace add rami-code-review/claude-code-marketplace
```

Codex:

```bash
codex plugin marketplace add rami-code-review/claude-code-marketplace
```

### 3. Install the plugin

Claude Code:

```
/plugin install rami@rami-code-review
```

Codex:

```bash
codex plugin add rami@rami-code-review
```

Start a new Codex task after installation so the Rami skills and MCP tools are loaded.

### 4. Run a review

On a PR branch, run:

```
/rami:review
```

Rami fetches the review, walks each finding by priority, and applies fixes (or accepts disputes) until the PR is clean.

## Commands

### `/rami:review`

Full review-fix-dispute loop on the current PR branch:

- Fetches review results
- Walks findings by priority (blocking → high → medium → low)
- Fixes each one — or lets you dispute with evidence
- Commits and pushes
- Repeats until clean (up to 5 iterations)

### `/rami:review-status`

Check review status without triggering a new review.

### `/rami:usage`

Check remaining quota and credit balance.

### `/rami:setup`

Guided setup — installs the GitHub App, registers the MCP server, completes OAuth, and verifies the connection. Run this first if Rami isn't connected yet. It can also offer, only if you agree, to add a short removable Rami section to your `CLAUDE.md` / `AGENTS.md`.

### `/rami:doctor`

Read-only health check. Reports auth, GitHub App coverage, quota, and whether the plugin is up to date — with the fix for anything that's off.

### `/rami:upgrade`

Updates the plugin to the latest published version and shows what changed.

## Troubleshooting

**"No PR found for branch"** — push the branch and open a pull request.

**"Authentication required"** — install the [Rami GitHub App](https://github.com/apps/rami-code-remeow) on the repo.

**Review taking too long?** — `/rami:review-status` checks progress without triggering a new review.

## Keeping Rami up to date

Rami checks once a day — silently — whether a newer plugin version is published, and nudges you when one is. To update at any time:

```
/rami:upgrade
```

Or manually:

```bash
claude plugin marketplace update rami-code-review
claude plugin update rami@rami-code-review
```

Then run `/reload-plugins` (or start a new session) to activate it.

For Codex:

```bash
codex plugin marketplace upgrade rami-code-review
codex plugin add rami@rami-code-review
```

Then start a new task to activate the updated plugin.

## Links

- [Rami](https://rami.reviews)
- [GitHub App](https://github.com/apps/rami-code-remeow)

## License

MIT
