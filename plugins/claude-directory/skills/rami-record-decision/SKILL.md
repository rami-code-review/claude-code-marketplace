---
name: rami-record-decision
description: Use when the user states a standing decision about the repository that future Rami reviews should respect, such as "we decided X", "our design document requires this", "this module intentionally does Y", or "record that for Rami". Covers when to record a decision, how to phrase it, and what happens to it afterwards.
---

# Rami Record Decision

Use the Rami tool `record_decision` to tell Rami about a decision this repository has made, so future reviews can take it into account.

## Record it or dispute it

| Situation | What to use |
|---|---|
| Rami flagged code that is right because of a deliberate choice | `rebut`. |
| The user states a lasting decision and no finding is involved | `record_decision` |
| A design document in the repository settles how something must work | `record_decision`, citing the document |
| The user wants a finding to go away | Fix it, `rebut` it or `defer` it. Do not record a decision. |

Never record a decision only to clear a finding. Rami treats recorded decisions as the team's own rules; a decision that exists only to clear a blocker is a false rule that can mislead later reviews.

## How to record

1. Find the pull request with `get_current_branch_pr`. Rami must have reviewed it already. If not, call `get_review_results` first.
2. Call `record_decision` with:
   - `pr_url`
   - `statement`: one sentence of at most 400 characters, with the decision and the reason when known. A reviewer who never saw this conversation must be able to apply it. "Record failed provider responses as evidence, because our audit rules require it" works. "This is fine" does not.
   - `anchors`: up to 16 files or folders that it governs. A folder ends with a slash. Leave this out only when the decision holds for the whole repository.
   - `category`: optional, such as security or design.

## What happens next

- The decision is recorded for the organization or account that pays for the pull request. To record or repeat one, you need write access to the repository, and you must belong to that organization or own that account.
- It starts unverified and does not shape reviews yet. It becomes active when another pull request records the same decision, or when a teammate confirms it in the Rami console.
- Active decisions shape reviews on the plans that include learned context. On other plans the decision is kept and applies after a plan change.
- A decision that a teammate dismissed before stays dismissed.

Tell the user what you recorded, and that a teammate can confirm or dismiss it in the console.
