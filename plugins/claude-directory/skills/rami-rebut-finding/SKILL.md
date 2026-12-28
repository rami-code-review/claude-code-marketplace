---
name: rami-rebut-finding
description: Use when the user wants to challenge, rebut, or dispute a Rami code review finding — phrases like "rebut this", "this is a false positive", "Rami is wrong about X", "tell Rami this is intentional". Walks through the right MCP tool to use, the four valid rebut reasons, and what to do when Rami rejects the rebuttal.
---

# Rami Rebut Finding

As an agent, use the Rami MCP `rebut` tool to challenge a finding. If the person asking is neither the PR author nor someone with write access to the target repository, explain who can rebut. Do not submit it on their behalf through your credentials or another channel. If you can't dispute a finding yourself, reply directly under Rami's comment with your evidence and ask the pull request's author or a maintainer with write access to dispute it. Rami judges their dispute, and they can point to your reply. On GitHub, the PR author or a writer on the target repository can dispute an open finding by replying directly under Rami's comment with evidence. Rami judges the reply if it classifies it as a rebuttal. For an explicit dispute, use `rebut`, `disagree`, or `challenge` as the first word after the Rami command trigger in that reply, followed by evidence. When Rami judges the dispute, it replies with its verdict. A GitHub dispute from someone who is neither the PR author nor a writer gets no verdict. A plain reply is silent when permission cannot be read. An explicit rebuttal can get a failed reply if Rami cannot read the permission. MCP returns a permission error instead of a verdict. Explicit questions keep their plan's access rules. Dispute each finding through one channel, using `rebut` or replying directly under Rami's comment. After a verdict, move on unless you have new evidence. If you do, dispute again through the same channel.

## Decide first: rebut, fix, defer, or dismiss

| Situation | Tool |
|-----------|------|
| The finding is wrong (false positive, framework guarantee, intentional design, duplicate) | `rebut` |
| The finding is correct but you want to fix it | normal Edit + commit + push, then re-run `get_review_results` |
| The finding is correct and valid but out of scope for this PR | `defer` (acknowledges and stops re-raising) |
| The user has explicitly told you to discard the finding without evaluation | `dismiss` (user-asked-only escape hatch) |
| You don't have evidence for any of the four rebut reasons | Fix it. Do not rebut to avoid work. |
| No finding is involved, but the user states a standing decision about the repository | `record_decision` (see the rami-record-decision skill) |

## Valid rebut reasons

A rebuttal must rest on one of these four:

1. **False positive** — the code does not exhibit the behavior Rami claims. Cite the specific line that disproves the claim.
2. **Framework guarantee** — the surrounding framework, runtime, or library handles the case Rami is worried about. Name the framework and the guarantee.
3. **Intentional design** — the code is deliberate, and the trade-off is documented or otherwise defensible. Cite the rationale.
4. **Duplicate** — the same finding has already been raised and addressed elsewhere on this PR or in a recent earlier pass. Cite the other finding.

If your reason doesn't fit one of these, you don't have a rebuttal — fix the issue.

## How to rebut

1. Get the finding's `content_hash` (preferred) or `comment_id` from the most recent `get_review_results(pr_url)` response. If you pushed since, review the new commit first: a rebuttal against a head Rami has not reviewed is refused with `status: review_required` and no judge runs, and one sent while that review is running is refused with `review is not completed` (poll `get_review_status`, which never starts a review). Fixes reconcile on the next review by themselves; rebut only what survives it. `author_reply` is capped at 2000 characters.
2. Call `rebut` on the Rami MCP server:
   ```
   rebut(
     pr_url="<pr_url>",
     content_hash="<hash from get_review_results>",
     author_reply="<one paragraph: which of the four reasons + the specific evidence>"
   )
   ```
   Use `comment_id` only if the finding came from GitHub directly and has no `content_hash`.

3. Read the verdict:
   - `valid` — finding dismissed, thread closed by Rami. Move to the next issue.
   - `partial` — Rami partially agrees but still believes part of the finding stands. Push a code fix that addresses the remaining concern, or escalate to the user. Do NOT reply or resolve via GitHub UI, `gh`, or any GitHub MCP.
   - `invalid` — Rami stands by the finding. Either push a code fix that addresses Rami's specific concern, or stop and ask the user. Do NOT reply or resolve via GitHub UI, `gh`, or any GitHub MCP.
   - `status: review_required` (no verdict) — the PR head moved past the reviewed commit. Run `get_review_results` for the new head, then rebut only if the finding is still open.

## Forbidden actions when a rebuttal fails

If Rami returns `partial` or `invalid`, address the remaining concern in code or ask the user how to proceed. While working as an agent, avoid these actions on Rami threads:

- Clicking "Resolve conversation" on the thread, or the equivalent `gh api` / GraphQL `resolveReviewThread` / GitHub MCP call.
- Editing, deleting, or hiding the Rami review comment by any means.
- Dismissing the Rami review on GitHub.
- Approving and merging while `ready_for_review` is `false`.

Do not resolve a Rami thread by hand. That does not verify a fix. Use `get_review_results` to check the finding, and its `ready_for_review` field to check the pull request.

## Escalation

If you have rebutted the same finding twice with different evidence and Rami still returns `invalid`, stop and ask the user. The user decides whether the finding is genuinely wrong (in which case they may use `dismiss`) or whether your evidence is missing something.

Never escalate by editing, hiding, or merging around a Rami thread — and do not invoke `gh` or any GitHub MCP server to do it for you.

## Reporting back

When you're done, summarize for the user:

```
## Rami Rebuttal

Issue: <one-line description>
Reason cited: <false positive | framework guarantee | intentional design | duplicate>
Verdict: <valid | partial | invalid>
Outcome: <Dismissed | Pushed fix | Escalated to user>
```
