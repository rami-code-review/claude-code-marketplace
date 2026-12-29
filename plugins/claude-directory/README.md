# Rami Code Review

Rami reviews your GitHub pull requests for security problems, bugs and performance issues. This plugin connects Claude to Rami, so Claude can read the findings on your pull request, fix the valid ones, dispute the wrong ones with evidence, and repeat until nothing blocks the merge. You decide what merges.

## Get started

1. Add the [Rami GitHub App](https://github.com/apps/rami-code-remeow) to your repository.
2. Type `/mcp` in Claude Code, choose the Rami server, and sign in with GitHub.
3. On a branch with an open pull request, use `/rami-reviews:review`.

`/rami-reviews:setup` guides you through the same steps and checks the connection.

## Commands

- `/rami-reviews:review` goes through the findings on the current pull request, fixes or disputes each one, and repeats for up to five rounds.
- `/rami-reviews:review-status` checks the review without starting a new one.
- `/rami-reviews:usage` shows your remaining reviews and credits.
- `/rami-reviews:setup` guides the first connection.
- `/rami-reviews:doctor` checks the connection and changes nothing.

Two skills answer when you ask in your own words: one disputes a finding ("this is a false positive"), and one records a standing decision for future reviews ("we decided to do it this way").

## What it does and what it sends

- The review command edits files in your repository, commits the fixes and pushes them to your pull request's branch. It follows your project's rules for commits and branches.
- Nothing runs in the background.
- It connects to one server, `https://rami.reviews/mcp`. Claude sends it the repository's address and branch name, the pull request's address, the text of a dispute, and any decision you ask it to record. Rami reads the code itself through its GitHub App, only in repositories where you added the App.
- Rami sends code excerpts to model providers to produce the review. The [privacy policy](https://rami.reviews/privacy) lists the providers, what is stored and for how long.

If you already use the separate `rami` plugin, keep only one of the two. They run the same reviews, and you can turn one off in `/plugin`.

You need a Rami account. Plans and limits are at [rami.reviews](https://rami.reviews). For help, write to support@rami.reviews.

## License

MIT
