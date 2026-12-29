---
name: rami-rebut-finding
description: Use when the user wants to challenge, rebut, or dispute a Rami code review finding, with phrases like "rebut this", "this is a false positive", "Rami is wrong about X", or "tell Rami this is intentional". Covers the right tool, the four valid reasons, and what to do when Rami rejects the dispute.
---

# Rami Rebut Finding

Use the Rami tool `rebut` to dispute a finding. Rami judges the evidence and returns a verdict.

## Choose the right tool first

| Situation | What to use |
|---|---|
| The finding is wrong | `rebut` |
| The finding is right and should be fixed now | Fix the code, commit and push, then call `get_review_results` |
| The finding is right but outside this pull request | `defer` |
| The user explicitly wants it discarded without a judgment | `dismiss` |
| No finding is involved, and the user states a standing decision | `record_decision`, with the rami-record-decision skill |
| You have no evidence for any valid reason | Fix the code |

## Valid reasons

1. **False positive.** The code does not do what Rami claims. Cite the line that shows it.
2. **Framework guarantee.** The framework, runtime or library already handles the case. Name it and the guarantee.
3. **Intentional design.** The code is deliberate and the trade-off is defensible. Cite the reason.
4. **Duplicate.** The same finding was already raised and handled. Cite the other one.

## Who can dispute

Only the pull request's author or someone with write access to the repository. If the user is neither, explain that and do not submit it for them. They can reply under Rami's comment with their evidence and ask the author or a maintainer to dispute it.

Dispute each finding through one place, either with `rebut` or by replying under Rami's comment on GitHub, not both.

## How to dispute

1. Take the finding's `content_hash` from the newest `get_review_results` response. If new commits were pushed since, call it again first. A fix settles by itself in the next review, so dispute only what is still there.
2. Call `rebut` with the `pr_url`, the `content_hash` and an `author_reply`. Write one paragraph with the reason and the specific evidence, in at most 2000 characters.
3. Act on the answer:
   - `valid`: Rami dismissed the finding.
   - `partial`: part of it stands. Fix that part, or ask the user.
   - `invalid`: Rami stands by it. Fix the code, or ask the user.
   - `review_required`: Rami has not reviewed the newest commit, so nothing was judged. Call `get_review_results`, then dispute only if the finding is still open.

Dispute again only with new evidence. After two rejected disputes on one finding, stop and ask the user.

## What not to do

Do not resolve, edit, hide or delete Rami's thread or comment on GitHub, by any means. Do not dismiss its review there, and do not merge while `ready_for_review` is false. Resolving a thread by hand does not verify a fix.

## Report

Tell the user the finding, the reason you cited, the verdict, and what happened next.
