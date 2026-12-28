# Rami Code Review

Rami reviews your GitHub pull requests for security problems, bugs and performance issues. This plugin connects Claude to Rami, so Claude can read the findings on your pull request, fix the valid ones, dispute the wrong ones with evidence, and repeat until nothing blocks the merge. You decide what merges.

## Get started

1. Install the [Rami GitHub App](https://github.com/apps/rami-code-remeow) on your repository.
2. Run `/mcp` in Claude Code, select the Rami server, and sign in with GitHub.
3. On a branch with an open pull request, run `/rami-code-review:review`.

`/rami-code-review:setup` walks you through the same steps and checks the connection.

## Commands

- `/rami-code-review:review` runs the review, fix and dispute loop on the current pull request, up to five rounds.
- `/rami-code-review:review-status` checks the review without starting a new one.
- `/rami-code-review:usage` shows your remaining reviews and credits.
- `/rami-code-review:setup` guides the first connection.
- `/rami-code-review:doctor` runs a read-only health check.

Two skills run when you ask in your own words: one disputes a finding ("this is a false positive"), and one records a standing decision for future reviews ("we decided to do it this way").

## What it does on your machine and what it sends

- The review command edits files in your repository, then commits and pushes the fixes to your pull request's branch. It follows your project's hooks and branch protections.
- The plugin has no hooks and no scripts, and it runs nothing in the background.
- It connects to one server, `https://rami.reviews/mcp`. Claude sends it the repository's remote address and branch name, the pull request's address, the text of a dispute, and any decision you ask it to record. Rami reads the code itself through its GitHub App, only in repositories where you installed the App.
- Rami sends code excerpts to model providers to produce the review. The [privacy policy](https://rami.reviews/privacy) lists the providers, what is stored and for how long.

You need a Rami account. Plans and limits are at [rami.reviews](https://rami.reviews). For help, write to support@rami.reviews.

## License

MIT
