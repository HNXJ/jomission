# OCMA-PREE cycle 1: owner decision packets (2026-11-29)

Basis: HEAD `8ed25f8` on `dev` (receipt r6 `8ed25f8`; candidate `1472fd5`). project_check at `8ed25f8`: PROJECT_CHECK_PASS (tier-0 261 passed). Checklist: `checklist-score.md`, v4, recorded 69/100. Plan: `cycle1_plan_v2_2026-11-29.md`. Lane results: `cycle1_lane_c_results_2026-11-29.md`.

Nothing here is scored as passed. Each packet gives the decision, ranked options (recommended first, with the reason where the case is clear), the score consequence against v4, and the closing check after the owner decides. A packet is answered by the owner; agents do not act on it before then.

## Class counts after the lane runs (each item once)

| Class | Count | Items |
|---|---|---|
| MET | 19 | 3, 4, 5, 9, 10, 11, 12, 14, 15, 16, 21, 23, 32, 36, 37, 41, 42, 43, 45 |
| READY | 5 | 22, 26, 38, 40, 48 |
| OWNER-GATED | 25 | 1, 2, 6, 8, 13, 17, 18, 19, 20, 24, 25, 27, 28, 29, 30, 31, 33, 34, 35, 39, 44, 46, 47, 49, 50 |
| DEPENDENCY-BLOCKED | 1 | 7 (on 8) |

Total 19 + 5 + 25 + 1 = 50.

Changes since plan v2: item 28 moved to OWNER-GATED (Lane B: none of the five claim lines has a receipt; removal or receipt is an owner decision). Item 39 moved to OWNER-GATED (tier 1 was redefined by `7bf0d6a`). Item 47 is OWNER-GATED on its literal wording (the identity itself is MET). Item 49 is OWNER-GATED on the rulings (the three files pass, 56 tests). Items 42 and 43 are MET (Lane C). Items 10 and 15 are MET (Lane C).

## Ceiling

- Without any owner decision: 69. No READY item can lift without an owner decision. Items 22, 40 and 48 can drop if their runs fail.
- With owner decisions that the evidence supports (25 and 27 via the pointer; 28 via removals or the scoring ruling; 34 via scope; 39 via the tier-1 definition; 49 via the rulings): up to 76, provided each decision is favourable and its closing check passes.
- Not reachable by agent work: 100. It needs the science items (1, 2, 6, 8, 17–20) and the publication or main items (44, 50), which depend on owner rulings and on scientific outcomes.

## Packets

| # | Item (v4) | Decision | Options (ranked) | Score consequence | Closing check after the decision |
|---|---|---|---|---|---|
| P1 | 1 (0) | Tier-3 battery. The owner declined tier 3 on 2026-11-03 (Q19, `b21ed99`). | A. Keep declined; record item 1 as out of scope with the reason. B. Name one battery under a TODO; agent runs it. | A: none. B: 0 → 2 only with a sealed receipt whose status is not OPEN. | A: scope note in `checklist-score.md`. B: tier-3 receipt. |
| P2 | 2 (0) | V2 gate PASS. `current_program` retires the V2 chain (`manifests/current_state.json`). | A. Retire item 2 as out of program (owner scope change). B. Reinstate the V2 chain as a science program with its gate. | A: scope change. B: 0 → 2 only on a PASS. | A: ruling. B: `manifests/gates/v2_local_operation.json` PASS with a receipt. |
| P3 | 6 (1) | Network-level SST repeated-spiking question, listed as open in `current_state.json`. | A. State the question and its acceptance; then a sealed receipt. B. Retire the question. | A: 1 → 2 on a sealed answer. B: none. | Sealed receipt; the open_scientific_question entry removed. |
| P4 | 8 (0) | f-I engine equivalence. `docs/receipts/fi_engine_equivalence_v1.json` is NOT_EQUIVALENT and unsealed. `criteria v2` is an unsigned draft (`9e4a8de`). | A. Sign criteria v2 as drafted; then a sealed run; diagnose the G1 count mismatches (PV, SST, `efd4b52`) as separate work. B. Accept NOT_EQUIVALENT as the recorded result; item stays 0. | A: 0 → 2 only on a sealed EQUIVALENT. B: none. | Sealed verdict EQUIVALENT under the signed criteria. |
| P5 | 13 (2) | AGSDR stage-0 selection. OPEN-18 says NOT DETERMINED (open); the checklist says determined 2026-11-05. | A. OPEN-18 stands: correct the checklist (13 → 1 or 0). B. Close OPEN-18 with a selection receipt; 13 stays 2. | A: 2 → 1 or 0. B: none. | A: checklist corrected. B: selection receipt naming the frozen rule. |
| P6 | 17 (1) | H balance rule: H1–H3 hold 4 of 4 with n = 2 seeds per condition. | A. New sealed spec with ≥ 3 independent seeds per condition, then the run. B. Accept n = 2 as the limit; item stays 1. | A: 1 → 2 on a passing sealed run. B: none. | Spec sealed before the run; per-run JSON with H1–H3 recomputed. |
| P7 | 18 (0) | PV drive scan (matched state). No spec or receipt exists. Q15 keeps the item. | A. Approve a scan spec; then the run. B. Retire item 18. | A: 0 → 2 on a sealed scan receipt. B: scope change. | Sealed spec, then a receipt in `docs/receipts/`. |
| P8 | 19 (1) | H4 (rho and population Fano rise). Verdict NEITHER_M1_NOR_M2; H4 fails 4 of 4 (OPEN-27). | A. A sealed negative counts as resolved: 1 → 2. B. Resolved requires a PASS; item stays 1. | A: 1 → 2. B: none. | Ruling recorded in OPEN-27. |
| P9 | 20 (0) | H balance rule in the calibrated model with its own sealed calibration. Q7: not in the calibrated model. | A. Approve the calibrated-model entry and its calibration spec. B. Retire item 20. | A: 0 → 2 on a sealed calibration. B: scope change. | Model config references `activity_balance`; sealed calibration spec and receipt. |
| P10 | 24 (1) | Results inventory on the dashboard. Figure rendering is out of scope by OPEN-14 (ruled 2026-11-23). | A. Rule figures outside the objective: 1 → 2. B. Require a rendered figure section; agent builds it, then 1 → 2. | A: scope change. B: 1 → 2 after the work. | A: ruling. B: rendered section with its build receipt. |
| P11 | 25 (1) and 27 (1) | State and todo disagree. `current_state.json` names SCI-LANSA-GEOM-R2 (verified); OPEN-43 (row 69) says SCI-AGSDR-CALIBRATION and that the state does not describe LANSA; the todo's first OPEN item is SCI-AGSDR-CALIBRATION. | A. Owner sets `next_authorized_task` and `current_program`; agent updates the state file under that ruling; OPEN-43 closed. B. Owner rules LANSA is a separate program; OPEN-43 closed with the state unchanged. | A: 25 and 27 may reach 2 after an audit. B: 25 may reach 2; 27 stays 1 unless the todo is aligned. | Zero mismatches between state, todo and rulings. |
| P12 | 28 (1) | Claims without receipts. Lane B: five claim lines carry UNVERIFIED or CONFLICT. `docs/PROJECT_HANDOFF.md` lines 4 (publication score 42/100) and 34; `docs/FACTOR_ISOLATION_SEMANTIC.md` line 76 (`external_drive_examples.npz`; `results/rf_rate_factorial/` is not in the repo); `docs/PLASTICITY_RATE_INTERVENTION_DESIGN.md` lines 170 and 228 (H std 0.006 vs 0.0103; the CONFLICT notes cite lines 168 and 226). No receipt verifies any of the five. None is in `docs/review/UNVERIFIED_INVENTORY_2026-11-14.md`. | A. Remove the five claims (owner confirms each removal); then the repo-wide audit receipt. B. Keep the marked claims under the OPEN-08 rule ("not evidence") and rule that item 28 is scored on that rule. C. Keep as is; 28 stays 1. | A: 1 → 2 once no unreceipted claim remains. B: 1 → 2 if the owner accepts the rule as the objective. C: none. | Repo-wide audit receipt; zero UNVERIFIED or CONFLICT lines without a receipt, or the owner's ruling for B. |
| P13 | 29 (1) | Sealed-artifact policy. OPEN-04: seven in-place reseals. | A. Record each reseal as an additive correction (AGENTS.md: sealed files never change). B. Restore the sealed blobs (needs evidence that the reseals were wrong). | A: 1 → 2 after the records. B: 1 → 2 after the restore. | Sealed-blob check over all sealed entries with zero mismatches, plus the correction records. |
| P14 | 30 (1) | Commit and PR provenance. The written rule (`docs/checklist-score-v1.md` item 35) is not amended (OPEN-21). | A. Amend the written rule to the practice, naming the counted base. B. Keep the rule; the counts are a finding; item stays 1. | A: 1 → 2 after amendment and a counted check. B: none. | Amended rule; counted check over a named base. |
| P15 | 31 (1) | Gate thresholds single source. AGSDR predicates are copies of runner rules. Changing the runner changes `runner_sha`, which the frozen receipts name. | A. Keep copies with a sync test over the runner and the receipts; owner accepts it as the single source. B. Import the predicates; new runner SHA; receipts re-named under a new lineage. | A: 1 → 2 on acceptance. B: 1 → 2 after the new lineage and re-run. | Sync test passes; owner ruling. |
| P16 | 33 (0) | Goals ratification. `docs/GOALS_PROPOSED.md` says "for owner decision". | A. Ratify with a date and source lines. B. Decline; item stays 0. | A: 0 → 2. B: none. | Ratification line with date. |
| P17 | 34 (1) | Receipts name generator and hash. Lane B, from `docs/receipts/item34_json_classification.tsv` (1055 rows, 0 empty cells). Sealed 427 rows: both fields present 11, one missing 74, both missing 342. Unsealed 628 rows: both present 67, one missing 179, both missing 382. Sealed rows lack at least one field in 416 cases; sealed files cannot change. | A. Narrow the scope to receipts produced after a stated date; agent fills their fields. B. Accept a per-row reason for each sealed row that lacks a field (416). C. Keep the scope; item stays 1. | A or B: 1 → 2 after the work or the reasons. C: none. | awk over the TSV: zero rows without a field in the chosen scope. |
| P18 | 35 (1) | Compile cache trust (OPEN-17). Build receipt exists; trust is open. | A. Rule trust under a stated condition. B. Rule against cache use and document the rejection. | A or B: 1 → 2 on the written decision. | OPEN-17 ruled; decision in docs. |
| P19 | 39 (1) | Tier-1 definition. `7bf0d6a` (OPEN-42) redefined tier 1 as a per-subsystem targeted run (14 subsystems); the item's receipt counts an older list (88 passed, 1 skipped). Also the chart standard: counts-only receipts score 1 (`checklist-score.md` lines 63–65). | A. Accept the new tier-1 definition and the counts standard; agent runs the subsystems at HEAD and writes the receipt: 1 → 2 on a pass. B. Restore the old tier-1 list; agent re-runs it. C. Keep 1. | A or B: 1 → 2 on a passing run. C: none. | Tier-1 receipt at HEAD naming the definition. |
| P20 | 44 (0) | GitHub Pages current with the head. Pages deploys from `main` only (Q23). `origin/main` is `baeda246`; HEAD is not on main. | A. Owner approves a main push of a named SHA; the Pages run is then checked. B. Keep main; item stays 0. | A: 0 → 2 after a green Pages run on main containing HEAD. B: none. | Pages run on main containing HEAD. The agent does not push main. |
| P21 | 46 (2) | "Source of truth" conflict. `pyproject.toml` pins `jaxfne==0.5.8`; rulings 2026-11-24 (minimum ≥ 0.5.8) and 2026-11-25 (0.5.9 admitted for named families). | A. Reword to "0.5.8 is the minimum; 0.5.9 is admitted for named families": 2 holds. B. Keep "source of truth" and revisit the rulings. | A: 2 holds. B: reopens the rulings. | Owner ruling on the wording; checklist text updated. |
| P22 | 47 (2) | Literal check: "no commit to builder.py after a9fcb65". It fails on `5286643` (2026-11-07), which removes one unused import. The edge identity reproduces at HEAD (Lane C: 15 fields, 10666 edges, config hash). | A. Correct the check wording to the identity test; item stays 2. B. Keep the literal wording; item drops to 1. | A: 2 holds. B: 2 → 1. | Owner ruling on the wording; edge-identity receipt at HEAD. |
| P23 | 49 (1) | Sealed registry and guards. Lane C: the three guard files pass at HEAD (56 passed). OPEN-05 and OPEN-06 are open; two allowlist entries (`244d544`, `e0b6857`) and one scan exemption (`1bd3354`) were added after `70d5c37`. | A. Owner rules OPEN-05, OPEN-06 and the exemptions; 1 → 2 on acceptance. B. Owner rules that the guard integrity question stays open; item stays 1. | A: 1 → 2. B: none. | OPEN-05 and OPEN-06 ruled; the exemptions recorded. |
| P24 | 50 (2) | CI green on the head. `project-check` runs on `pull_request` only. The candidate is on `origin/dev` and `origin/_temp_lansa_score_2026-11-28`. The recorded CI run (41962989489) is for `205493d`. | A. Owner decides on a PR for the candidate; a green run on that SHA holds 2. B. No PR; item drops to 1. | A: 2 holds on a green run. B: 2 → 1. | Green project-check on the PR head. |

## Conditional items (READY, not in the ceiling until run)

- Item 38: tier-0 receipt at HEAD. Lift to 2 only under the owner's counts standard (P19 covers the same standard).
- Item 40: tier-2 receipt at HEAD. The defined compatibility command is running on the shared lock. A failure is recorded and lowers the item.
- Item 48: tiers 0–2 at HEAD. Tier 0 at `1472fd5` and at `8ed25f8`: 261 passed. Tier 2 running. Tier 1 needs P19's definition. A failure lowers the item.
- Item 22: verify-clone at the parent SHA (`scripts/verify_clone.py` runs tier 0 only). A failure lowers the item to 1.
- Item 26: `handoff --check` exit 0 and the section names the current task. The section is dated 2026-11-05 and routes to AGSDR stage 1; check whether it is generated before editing.

## Corrections of earlier figures

- The v1 plan's counts for item 34 ("rows 234 and 199") were wrong and are withdrawn; the table above is the Lane B count.
- The v1 plan's statement that items 38–40 were stale is withdrawn; they score 1 for the counts-only standard.
- The v1 plan's ceiling of 76 with no owner decision is withdrawn; without owner decisions the ceiling is 69.
