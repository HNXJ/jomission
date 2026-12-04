# Owner packet: Neon findings F7-F10 and F12 (2026-12-03)

Source of the findings: the Neon review of `f31c471` (2026-12-01; 4 blockers, 7 majors, 1 minor), held only in the
session transcript of that day; the owner ruling on it (pasted, id 9415): "F7-F10: independently adjudicate against
source records and declared estimands. No unsupported upgrades"; "F12: evaluate separately from scientific
acceptance". `paper/jomission_lansa/evidence/keeper_receipt_2026-12-01.md:46` lists them as unresolved and
owner-only. Each row below gives the finding, what the manuscript now holds (OBSERVED, `path:line`), what is
resolved, what this session can fix without a ruling, and the remaining decision with a ranked pick.

Naming defect found on the way: `paper/jomission_lansa/data/rescore_39ddfed/repairs/F12_independent_review_2026-11-30.md`
is the F1-F2 receipt (its title line says so), not an F12 record.

## F7 (major): abstract omits sigma = 0.15, stationary drive and isolated-module scope

| part | state now |
|---|---|
| (a) mid-depth gamma 0.23-0.26 quoted without sigma = 0.15 | open: `abstract.tex:2` has no sigma; Results states it (`results.tex:124`) |
| (b) stationary drive vs peri-stimulus target | open in the abstract; stated in Discussion (`discussion.tex:88`) |
| (c) E1/E1b read as the column, not one isolated module | open: the E1 sentence follows "We built a three-unit ... column" |
| (d) "placed alpha-beta" for a correlation | resolved: abstract says "correlated 0.32-0.47" |
| (e) "Density and ramp controls, with unrecorded delivery" (M5 m4, 2026-12-03) | stale: T8B regenerated all five arms with event delivery recorded and kept every T8 sign (`results.tex:373-380`); Discussion now says so, the abstract does not |

Decision: the abstract is fixed at 271 words by owner ruling (2026-12-01), and (a)-(c) add about 12 words.
1. (pick) Add "at probe width 0.15", "under stationary drive" and "In one isolated module,", replace "with
   unrecorded delivery" by "rerun with recorded delivery", and cut the same number of words elsewhere, keeping
   271. Claim strength unchanged; the qualifiers narrow scope and (e) corrects a stale clause.
2. Add them and let the abstract grow to about 283 words.
3. Leave the abstract; the qualifiers stay in Results and Discussion.

## F8 (major): depth-placement headline is an in-sample maximum against a mismatched null

| part | state now |
|---|---|
| unsealed, in-sample 0.72 from 0.38 | stated: "An unsealed depth search raised ... to 0.72 from 0.38, not separated from a spectral-shift null" (`abstract.tex:2`) |
| held-out transfer: r_ab >= 0.6 on 1 of 8 other ladder runs | in Results (`results.tex:491`), not in the abstract |
| null on incoherent diagonal spectra (0.725), not coherent-vs-coherent; 20 draws | stated with its limits (`results.tex:494`) |
| permuted unit order S-D-M reaches 0.740, above S-M-D 0.720 | resolved: already in Results (`results.tex:494`, "S--D--M reached 0.740 and D--S--M 0.692"); `depth_placement.json` `perm_null.SDM` 0.7400531 |

Decisions:
1. (pick) Abstract: replace "raised the best probe correlation to 0.72 from 0.38" with the held-out result
   ("the selected depths reached r_ab >= 0.6 on 1 of 8 other runs"), keeping "unsealed" and the null clause.
2. Keep the abstract sentence as is.
Second decision: a coherent-vs-coherent null with >= 1000 draws is a new analysis on saved spectra (no
simulation). Pick: do not run; the placement result stays exploratory and is not a pillar of any claim.

## F9 (major): the n = 3 rule (2 SD / sqrt 3) over-calls borderline T8 differences

| part | state now |
|---|---|
| per-seed differences, 95% t-intervals, rule bound beside the sealed label | resolved 2026-12-03 by owner order: Table S6 (`tables/t8_paired.tex`), Results sentence naming the four directional labels whose t-interval includes 0 (`results.tex:329`) |
| borderline calls (dflat mid-gamma 0.056 vs 0.046, "ref higher"; rrev r_gm 0.1776 vs 0.1778, "no consistent difference") | both shown with t-intervals [-0.043, 0.156] and [-0.560, 0.205] |
| T6 tilt confounded by covered bins 21, 17, 11 | stated (`results.tex:504`) |
| n >= 10 seeds with Holm/BH | new runs; carried into the H03/H05 design (n = 12, Holm step-down, prespecified t-intervals) |

Decision: whether the sealed labels stay in Table 2's last column.
1. (pick) Keep them: they are the sealed rule's outputs, and Table S6 now shows each beside its t-interval.
2. Replace labels for |mean| < 1.0 with "descriptive" in the main table (Neon's fix); the sealed record is unchanged.

## F10 (major): readout ceiling and PV mapping undermine the "missing fast mode at M" reading

| part | state now |
|---|---|
| three-source incoherent readout capped at mid-depth 0.665 at sigma 0.15 | stated in Results (`results.tex:423`), not in the abstract or the first Results mention of the deficit |
| built PV counts 868/344/159 invert LANSA's PV peak | stated (`results.tex:21-23`) |
| E1 module (8000 E) used to reason about M (3,668 E) | resolved 2026-12-03: the Discussion sentence now gives 8000 E (`E1_SEAL.md:13`), published in-degree 560 E inputs per cell (`methods.tex:11`) against M's 3,668 E and about 513 |
| rate-matched M tau_PV->E experiment | new lineage; not designed |
| linear-response speculation in Discussion | Discussion now proposes a rate-level reduction as the next step (`discussion.tex:75`) |

Decisions:
1. (pick) State the 0.665 ceiling where the mid-depth deficit is first reported in Results; leave the abstract.
2. Also add it to the abstract (about 10 words; see the F7 word budget).
Second decision: the rate-matched M experiment. Pick: defer behind H03 and H05a; it is an H07-class question.

## F12 (major, process): fragmented state and hand-copied numbers cost rescore rework

Not a manuscript defect; owner ruled it separate from scientific acceptance. Neon's fix: receipt JSON to a claims
registry to generated `values.tex` and tables, launch-time clean-tree enforcement, deterministic gates, canary
audits. State: Table S6 (2026-12-03) is the first table generated from a data file by a committed producer;
other numbers remain hand-copied.
1. (pick) Generate new tables and values this way from now on; convert existing ones only when a section is
   rewritten.
2. Convert the whole manuscript now (large; no scientific gain before the next lineage).
3. No change.

## Owner rulings (2026-12-03, owner message "LANSA — owner decision recommendations")

F7-F10 and F12 accepted as picked; abstract kept at 271 words; M3 to be completed over the whole manuscript, not
on a sample; remote URL normalized to `git@github.com:HNXJ/jomission.git` after identity check (same `dev` SHA).
Applied: abstract F7 (a)-(c), (e) and F8, 271 words by the stripped-LaTeX rule; F10 ceiling at the first Results
mention (`results.tex:98`). F8 wording says "8 other runs", not "held-out": `results.tex:491` states that those runs
are scored against the selection's prototype and are not held out.
