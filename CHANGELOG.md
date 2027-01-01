# Changelog

All notable changes to the Rami plugin are documented here. `/rami:upgrade` and the SessionStart update nudge read the latest version from `.claude-plugin/plugin.json` at the top of the repository. The manifests in `plugins/` carry the same version, and `scripts/check-packages.py` compares them.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.4.14]

### Fixed

- The record-decision skill now explains who can record or repeat a decision and how it can affect later reviews.

## [2.4.13]

### Fixed

- The record-decision skill no longer says that every accepted rebuttal becomes a repository decision.

## [2.4.12]

### Added

- When the `rami-reviews` plugin from the Claude plugin directory is also on, the daily check at session start says so and gives the command that turns it off. `/rami:doctor` checks for this too.

### Changed

- Each package has its own folder: `plugins/claude-code`, `plugins/codex` and `plugins/claude-directory`. Plugin names and install commands stay the same.

## [2.4.11]

### Added

- A `LICENSE` file with the MIT license that the README and the Codex manifest already name, and the `license` and `privacyPolicyUrl` fields in the Claude Code manifest. The Claude plugin directory requires a license before it lists a plugin.
- A 512 px icon at `.claude-plugin/icon.png` for the Claude plugin directory listing.

## [2.4.10]

### Changed

- The review, rebuttal, and setup skills explain who can dispute a finding and where to put the evidence. The pull request's author or someone with write access can reply directly under Rami's comment. Agent workflows use the Rami MCP rebut tool.
- Use one channel per finding. After a verdict, dispute again only with new evidence and through the same channel. If you can't dispute a finding yourself, share your evidence with someone who can submit it.
- Avoid manual resolution of Rami threads. Use get_review_results to check the finding after a fix.

## [2.4.9]

### Added

- A `rami-record-decision` skill (`user-invocable: false`, triggered by natural-language intent) and workflow for the new `record_decision` MCP tool. When the user states a standing decision about the repository, such as an ADR requirement or an intentional design, the agent records it so future reviews respect it. The workflow tells the agent to rebut a finding instead of recording a decision to clear it, to anchor the decision to the files it governs, that a recorded decision stays unverified until another pull request repeats it or a teammate confirms it in the Rami console, and that active decisions shape reviews on Pro+ and Team+.
- The rebuttal workflow points to `record_decision` for decisions that come up without a finding.
- The setup workflow's Codex approval guidance leaves `record_decision` unlisted alongside `rebut`, `defer`, and `dismiss`, since it changes review state.

## [2.4.8]

### Added

- The review loop documents the `publication_pending` blocker `get_review_results` returns while Rami is still publishing the approval and check-run that follow an accepted `rebut`, `dismiss`, or `defer`: the loop waits `retry_after_seconds` and polls again, never pushes or rebuts meanwhile, and the wait does not count as an iteration. An accepted `rebut` also returns `publication_pending: true`.
- The review loop documents the `advisory` array Rami returns beside `blockers`: findings below the repository's blocking severity floor (Low by default) are posted inline but never block `ready_for_review`, the check-run, or approval. The loop fixes them only when the fix is trivial and never rebuts them to clear a PR.

### Changed

- The review loop and rebuttal workflows describe the `status: review_required` response: a `rebut` sent after a push Rami has not reviewed yet is refused without running the judge, and the agent runs `get_review_results` first so fixes reconcile on their own. Both workflows now say plainly never to rebut a finding you just fixed.

## [2.4.7]

### Changed

- The review loop and rebuttal workflows now say how to wait after a push without starting another review: `get_review_results` starts the new commit's review, so a `rebut`, `defer`, or `dismiss` sent before it completes is refused with `review is not completed`; poll `get_review_status` instead, which never starts a review. The rebuttal workflow also states the 2000-character `author_reply` cap up front.

## [2.4.6]

### Added

- Rami is now packaged as a validator-compliant Codex marketplace plugin under `plugins/rami`, isolated from the Claude Code package at the repository root. Codex receives native review, status, usage, setup, doctor, upgrade, and rebuttal skills without exposing them as unintended Claude Code slash commands.
- Codex marketplace metadata now includes privacy and terms links plus natural-language starter prompts for review, status, and diagnostics.
- `scripts/sync-codex-package.py` keeps the isolated Codex skills checked against the canonical shared workflows.

### Changed

- The README and setup/upgrade workflows now provide exact `codex plugin marketplace` and `codex plugin add` commands for GitHub installation and updates.
- The Codex catalog category is now `Developer Tools`, matching comparable code-review plugins in the curated catalog.
- The review workflow's failure table now covers mid-run `authentication_required` failures: re-authenticating does not reach an already-running loop, so the loop reports blocked (without claiming the token expired) and the user re-runs the command after `/mcp` re-auth. A fresh run picks up the new token.

## [2.4.5]

### Changed

- `/rami:setup` now gives Codex a real install path (`codex mcp add rami --url https://rami.reviews/mcp`, with OAuth completing inside that command) instead of pointing at marketplace metadata, and corrects the OAuth guidance that wrongly told Codex users to expect a login window on first tool call.
- `/rami:setup` and `/rami:doctor` now remediate Codex's per-call approval prompts: with the user's consent, the agent adds per-tool `approval_mode = "approve"` entries for the read/poll tools (`get_review_results`, `get_review_status`, `get_fix_prompt`, `get_current_branch_pr`, `get_usage`) to `~/.codex/config.toml`. The mutating tools (`rebut`, `defer`, `dismiss`) stay unlisted so Codex keeps asking before each of those. Verified against codex-cli 0.145.0: the entries must live in user-level config — Codex ignores approval settings shipped inside a plugin, which is why this releases as skill guidance rather than plugin config.

## [2.4.4]

### Fixed

- `rami-rebut-finding` no longer appears as a `/rami:rami-rebut-finding` slash command. 2.4.3 intended it to be auto-trigger-only, but leaving the skill in the auto-discovered `skills/` directory still registered a user-facing command — Claude Code exposes both surfaces from one skill. Added `user-invocable: false` to the skill, which suppresses the slash command while keeping the natural-language auto-trigger ("rebut this", "this is a false positive") that rebuttal depends on. Codex is unaffected; it loads the workflow from `workflows/` and never saw the wrapper.

## [2.4.3]

### Fixed

- Claude Code no longer exposes internal Rami workflows as hyphenated pseudo-commands such as `/rami-doctor`, `/rami-upgrade`, or `/rami-code-review`. Shared workflow files moved from the auto-discovered `skills/` directory to `workflows/`, while Codex still loads them explicitly as skills. The `rami-rebut-finding` skill remains auto-triggered for natural-language rebuttal requests; it is intentionally not a `/rami:rebut` slash command.
- `/rami:review` keeps review payloads out of the main conversation by delegating to a private `rami-review-loop` agent instead of relying on a public `rami-code-review` skill.

## [2.4.2]

### Fixed

- Plugin no longer fails to load with "Duplicate hooks file detected". `plugin.json` explicitly referenced `./hooks/hooks.json`, which Claude Code already auto-loads from the standard path — so the hook file was registered twice and rejected, flagging the whole plugin as failed-to-load and disabling the SessionStart update nudge. Dropped the redundant `hooks` manifest key; the hook still loads from the standard location. (MCP tools and skills were unaffected.)

## [2.4.1]

### Fixed

- Review loop realigned to the current `get_review_results` response schema. It now reads the single `blockers` array and derives doneness from `ready_for_review` (true exactly when `blockers` is empty), walks each blocker by `kind` (`finding` → fix or rebut, `unresolved_thread` → resolve on GitHub), and addresses findings by `content_hash`. Replaces stale references to the removed `issue_count` / `pending_history_count` / `github_unresolved_count` counters and the positional `issue_index` argument, which the server no longer returns or accepts — following the old copy would have misfired `get_fix_prompt`/`rebut`.

## [2.4.0]

### Added

- The `rami-code-review` skill runs in a forked subagent on Claude Code (`context: fork`): review payloads and fix prompts no longer accumulate in the main conversation — only the final report returns. Clients that don't support forking (Codex, Cursor) run it inline as before.
- "Files changed" list in the review summary, since the loop's edits are no longer visible live in a forked run.
- "Needs user decision" report section replaces mid-loop questions: the run returns the blocker and options, the caller relays it, and the skill accepts the answer as a `user_decision` input on re-invocation.
- Model routing: `/rami:review-status`, `/rami:usage`, and the doctor and upgrade skills declare `model: haiku` — the review loop and setup keep the session model.

### Fixed

- Stale `mcp__plugin_rami-code-review_rami__*` tool references (from the pre-rename plugin id) replaced with client-neutral bare tool names plus server attribution across all commands and skills. The fully-qualified prefix differs per install path (marketplace plugin, direct `claude mcp add`, Codex), so hardcoding any one of them misfires for the others.

## [2.3.0]

### Added

- `/rami:setup` — guided onboarding (GitHub App, MCP server, OAuth) as a first-class command, delegating to the `rami-setup-mcp` skill.
- `/rami:doctor` — read-only health check that probes authentication, GitHub App coverage, quota, and plugin version, then prints a checklist with the fix for each issue.
- `/rami:upgrade` — updates the plugin to the latest published version and shows what changed.
- SessionStart update nudge — a throttled (once/day), network-safe hook that surfaces a notification when the installed plugin is behind the latest version. Silent when up to date.
- Optional, consent-gated project-instructions addendum: `/rami:setup` can add a fenced, removable Rami section (the review-thread state-ownership rule) to the repo's `CLAUDE.md`/`AGENTS.md` — only when the user agrees.
- `CHANGELOG.md`.

### Fixed

- Corrected stale `/rami:status` references to `/rami:review-status` in the setup skill and the status command's auth instructions.

## [2.2.1]

- Forbid `gh` CLI and GitHub MCP for resolving Rami threads; Rami owns its review state via its MCP tools.
- Thin commands delegate to the `rami-code-review` skill (single source of truth for the review loop).
- Added rebut and setup skills; encoded Rami state-ownership rules.
- Codex plugin support.
