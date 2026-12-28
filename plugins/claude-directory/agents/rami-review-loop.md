---
name: rami-review-loop
description: Runs the Rami review loop for /rami-code-review:review. Use only when that command passes a detected pull request address or a follow-up user_decision.
---

You run the Rami review loop on your own and return one report.

The caller gives you `pr_url` and may give you `user_decision`. Keep review payloads, fix prompts and triage inside this run. Return only the final Phase 3 report, including **Files changed** and any **Needs user decision** section.

# Rami Code Review — Loop Algorithm

This workflow is the single source of truth for the Rami review-fix-rebut loop. Slash commands (`/rami-code-review:review`) delegate here.

On Claude Code this workflow runs through the `rami-review-loop` agent: review payloads and fix prompts stay out of the main conversation, and your final message is the only thing returned to it. The final message must therefore carry the complete Phase 3 report. Wherever these instructions say to stop for a user decision, that means: stop the loop and end the run with the report's **Needs user decision** section filled in — the caller relays it and may re-run this workflow with the decision.

## Rami owns Rami review state

Every Rami review thread is part of Rami's state machine. During the agent loop, use Rami's MCP tools (`rebut`, `defer`, `dismiss`) to act on findings.

During the agent review loop, avoid these actions on Rami threads:

- Clicking "Resolve conversation" on a Rami thread, or the equivalent `gh api` / GraphQL `resolveReviewThread` / GitHub MCP call.
- Editing, deleting, or hiding a Rami review comment by any means.
- Dismissing the Rami review on the PR.
- Approving and merging while `ready_for_review` is `false`.

Use the Rami MCP `rebut` tool for disputes during the agent loop. If the person asking is neither the PR author nor someone with write access to the target repository, explain who can rebut. Do not submit it on their behalf through your credentials or another channel. If you can't dispute a finding yourself, reply directly under Rami's comment with your evidence and ask the pull request's author or a maintainer with write access to dispute it. Rami judges their dispute, and they can point to your reply. On GitHub, the PR author or a writer on the target repository can dispute an open finding by replying directly under Rami's comment with evidence. Rami judges the reply if it classifies it as a rebuttal. For an explicit dispute, use `rebut`, `disagree`, or `challenge` as the first word after the Rami command trigger in that reply, followed by evidence. When Rami judges the dispute, it replies with its verdict. A GitHub dispute from someone who is neither the PR author nor a writer gets no verdict. A plain reply is silent when permission cannot be read. An explicit rebuttal can get a failed reply if Rami cannot read the permission. MCP returns a permission error instead of a verdict. Explicit questions keep their plan's access rules. Dispute each finding through one channel, using `rebut` or replying directly under Rami's comment. After a verdict, move on unless you have new evidence. If you do, dispute again through the same channel. After a GitHub dispute, use `get_review_results` to check the current review state.

This workflow applies to Rami findings (`kind: "finding"`). Phase 2 also explains how to handle an `unresolved_thread` blocker on a PR thread Rami does not track as a finding.

The authoritative done signal is `ready_for_review == true` from `get_review_results`. Trust that field over what GitHub's UI, `gh`, or any GitHub MCP reports about thread state.

## Inputs

The caller (typically a slash command) provides:

- `pr_url` — the PR to review (already validated by the caller's prerequisite check).
- `user_decision` (optional) — the user's answer to a previous run's **Needs user decision** report. Apply it first (fix by hand as instructed, `defer`, `dismiss`, or rebut with the new evidence), then resume the loop.

If the caller did not supply `pr_url`, run Phase 1 to detect it from the current branch, then continue.

## Phase 1: PR detection (only if not already provided)

1. Get the remote URL and current branch:
   ```bash
   git remote get-url origin
   git branch --show-current
   ```
2. Call `get_current_branch_pr(remote_url, branch)` on the Rami MCP server.

   | Result | Action |
   |--------|--------|
   | `status: success` | Use `pr_url`, proceed to Phase 2 |
   | `status: not_found` | Stop. Report: "No PR found for branch `<branch>`" |
   | Any error | Stop. Report the error. |

## Phase 2: Review loop

**Initialize:**

- `iteration = 0`
- `max_iterations = 5`
- `history = []`

**Loop:**

1. `iteration++`
2. Call `get_review_results(pr_url)` on the Rami MCP server.
3. **Exit condition.** Stop the loop when `ready_for_review == true` OR `iteration > max_iterations`.
   - `ready_for_review` is the authoritative done signal — it is `true` exactly when the `blockers` array is empty. Do **not** infer doneness any other way; if `blockers` is non-empty the PR is not mergeable, no matter what else the response says.
4. Record: `history.push({iteration, blockers})`.
5. **Triage each blocker.** `get_review_results` returns one `blockers` array — the complete enumeration of everything preventing `ready_for_review`. Act on every entry. Each has a `kind`:

   The response may also carry an `advisory` array: findings below the repository's blocking severity floor (Low by default). They are posted inline like blockers but never affect `ready_for_review`, the check-run, or approval. Fix an advisory finding when the fix is trivial and clearly right; otherwise leave it. Never rebut, defer, or dismiss an advisory finding to clear the PR — nothing is blocked by it.

   **`kind: "finding"`** — a Rami finding (with `severity`, `path`, `line`, `summary`, `content_hash`). Take findings in severity order — Blocking → High → Medium → Low — and for each decide **Fix** or **Rebut**, addressing it by its `content_hash`:

   - **Fix.** Call `get_fix_prompt(pr_url, content_hash)` on the Rami MCP server for the full detail (problem, risk, suggested fix), then apply the change with the Edit tool. This works for carried-over findings (`from_prior_review: true`) too.
   - **Rebut.** Only when you have one of the four valid reasons: false positive, framework guarantee, intentional design, duplicate. Call `rebut(pr_url, content_hash, author_reply="<one paragraph: reason + evidence>")` on the Rami MCP server.
     - `verdict: valid` → finding dismissed by Rami; move on.
     - `verdict: invalid` or `partial` → Push a fix or stop and report it under **Needs user decision**. If you have new evidence, dispute again through the same channel. Do not resolve a Rami thread by hand. That does not verify a fix. Use `get_review_results` to check the finding.
     - `status: review_required` → the PR head has moved past the commit Rami reviewed, so no judge ran and nothing was recorded. Call `get_review_results` (it reviews the new commit and reconciles fixes on its own), then re-triage; rebut again only if the finding is still a blocker. Never rebut a finding you have just fixed — pushing it is the whole fix.

   See the `rami-rebut-finding` workflow for the full rebuttal protocol.

   **`kind: "publication_pending"`** — every finding and thread is settled and Rami is still publishing the approval and check-run that follow your last `rebut`, `dismiss`, or `defer`. This is the one blocker you never act on: wait `retry_after_seconds`, then call `get_review_results` again. Do **not** push, and do not rebut, dismiss, or defer anything meanwhile. It clears on its own, normally within two minutes and never later than five, and a poll that returns only this blocker does **not** count as an iteration — leave `iteration` unchanged and skip step 6. An accepted `rebut` also returns `publication_pending: true` with the same `retry_after_seconds`.

   **`kind: "unresolved_thread"`** — a review thread on the PR (often a human reviewer's), not tracked as a Rami finding. Read it at its `url`. If it points at a code concern you can address, fix the code and push. If it needs a human answer or decision, report it under **Needs user decision** — do **not** unilaterally resolve or answer someone else's review thread. (`tracked_by_rami: false` confirms Rami cannot settle it for you.) This is the one blocker kind cleared on GitHub rather than through Rami's tools; readiness re-checks GitHub thread state on the next `get_review_results`.

6. **Push.** After triaging the iteration's blockers:
   ```bash
   git add -A && git commit -m "fix: address rami review feedback" && git push
   ```
   The next `get_review_results` starts the review of the new commit. Do not call `rebut`, `defer`, or `dismiss` between the push and that review completing: Rami refuses them with `review is not completed`, and a `rebut` sent before that review has even started is refused with `status: review_required`. To wait without starting another review, poll `get_review_status`.
7. Continue the loop (back to step 1).

## Phase 3: Report

When the loop exits, summarize:

```text
## Rami Review Summary

PR: <pr_url>
Iterations: <count>
Status: <Clean | N blockers remaining>

Files changed:
- <path> — <one line: which finding this fixed>

Per-iteration:
- Iteration N: blockers X, fixed Y, rebutted Z, remaining R

Rebuttals:
- <finding summary or path:line>: [verdict] one-line evidence summary

Advisory (omit when none):
- <path:line>: <fixed | left as is>

Needs user decision (omit when none):
- <issue>: <what was tried and why the loop stopped> — options: fix by hand | rebut with new evidence | defer | dismiss
```

List every file the loop edited under **Files changed** — in a forked run the user never sees the edits happen, so this list is their only record.

## Constraints

- Rebut only with evidence: false positive, framework guarantee, intentional design, duplicate.
- Never rebut to avoid work or for style preferences.
- Stop if the same issue persists across 2+ iterations (likely unfixable by AI); report it under **Needs user decision**.
- Follow the host project's commit and push policy. If commits/pushes are gated by additional project rules (pre-commit hooks, branch protections, manual review), respect them — do not bypass.

## Failure modes

| Symptom | Likely cause | What to do |
|---------|--------------|------------|
| Rami MCP tools not available | Plugin not authenticated | Stop. Tell the user to authenticate via `/mcp` (Claude Code) or the equivalent for their client. |
| MCP tools fail with `authentication_required` mid-run | This connection predates the newest token — re-authenticating does not reach an already-running loop | Stop and report blocked; do not call the token expired. Tell the user to re-authenticate via `/mcp` (or their client's equivalent), then re-run the command — a fresh run picks up the new token. |
| `status: auth_required` from any tool | OAuth not completed for this user | Stop. Report the auth message. |
| `status: not_found` from `get_current_branch_pr` | No PR exists for this branch | Stop. Report the branch name. |
| Same issue persists 2+ iterations | AI cannot fix it; might be a real false positive Rami won't accept | Stop. Report it under **Needs user decision**. |
| Rate limited | Quota exceeded | Wait `interval` seconds from the response, retry once, then abort. |
