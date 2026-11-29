# main at baeda24: authorization audit, 2026-11-28

Ruling 1 (owner): preserve the current ref; investigate who advanced it, under what authorization, and whether any release or publication occurred; no reset. Status: **authorization unverified**. Nothing was reset, force-pushed or reverted.

## Ref movement (remote)

| Ref | Before | After | Window (local fetch records, -0600) | Source |
|---|---|---|---|---|
| `refs/heads/main` | `8e16c84` | `baeda24` | between 17:04:18 (last seen at `8e16c84`) and 17:38:35 (seen at `baeda24`) | `/home/hamm/workspace/dev/jomission-lansa` and `/mnt/d/cowork/jomission` reflogs, `refs/remotes/origin/main` |
| `refs/heads/dev` | `baeda24` | `5ccf779` | `baeda24` seen at 17:08:42 and 17:38:35; `5ccf779` seen at 17:46:06 | same reflogs, `refs/remotes/origin/dev` |

`main` and `dev` moved in the same window. Both fetch records are "fast-forward" with no local push entry.

## Who

- Not recoverable from this machine. No local checkout here has an "update by push" entry for `main` (`git reflog show --all`). The seal session worked in a scratch clone of `dev` and removed it (`docs/HANDOFF_2026-11-28.md` lines 8 and 28 describe its pushes).
- GitHub push events (`repos/HNXJ/jomission/events`, paginated) list no push to `main` after 2026-11-20 and no push to `dev` after 2026-11-26. The feed lags (it shows no 11-28 push at all), so it cannot settle the question.
- Inferred pusher: the seal session (`/mnt/d/cowork/jomission`, "main-jxm"). Its handoff says the remote reported a bypass on each `main` push.

## Authorization

- Ruleset `main protection` (id 26913360, active): rules `deletion`, `non_fast_forward`, `pull_request`; bypass actor `RepositoryRole` 5 (admin), mode `always`. The `pull_request` rule was bypassed (`docs/HANDOFF_2026-11-28.md` line 28 quotes the remote message "Bypassed rule violations for refs/heads/main: Changes must be made through a pull request").
- Claimed: `docs/HANDOFF_2026-11-28.md` line 28, "`main` was fast-forwarded to `baeda24` on owner approval of that SHA".
- Contradicted by the same handoff: line 9, "`main` stays at `baeda24` until the owner names a SHA"; line 71, "Owner: name the SHA for `main`, or keep `baeda24`".
- Contradicted by `docs/receipts/lansa_score_cycle_2026-11-28.md` item 17: "the SHA for main is Hamm's" (open).
- No owner approval text for `baeda24` is in the repo. Not searched: owner chat logs, `rules/decisions.md` outside the repo.

## Release or publication

- GitHub releases: 0.
- Tags: one, `archive/joint-objective-plan-20261112` (`b702db0`), predates this push.
- `gh-pages` or `pypi` refs on origin: none (`git ls-remote origin`).
- No publication of the manuscript was found. Not checked: PyPI and any external site.

## Consequences recorded

- `main` contains `f8af488` (round-1 LANSA rewrites) and everything `dev` had at `baeda24`. Ruling 2 handles `f8af488`.
- `scientific_head.main` in `manifests/current_state.json` is `be0db96`, not `baeda24` (handoff line 59). Not changed here.

## Owner question

Did you approve `baeda24` as the SHA for `main`, and did you approve the bypass of the pull-request rule for it? If not, the push needs review. No automatic action is taken.

## Owner answer and ruling (2026-11-28)

- Answer to the owner question: **Not approved.** The owner did not approve `baeda24` as the `main` SHA, and did not approve the bypass of the pull-request rule for it.
- Ruling (owner, 2026-11-28): "Keep `baeda24` as the current `main` SHA provisionally. Do not reset, replace, or advance `main`." It is a preservation ruling, not retrospective authorization of the earlier `main` push. The authorization history stays unresolved; this section records it separately from the audit facts above.
- Status: `main` is preserved at `baeda24` provisionally. The push is not authorized. Nothing in this receipt changes the ref history or the audit facts above.
- Constraint: no advance of `main` or `dev` until the outstanding gates pass and independent review passes (`docs/receipts/lansa_integration_r4_2026-11-28.md`).
