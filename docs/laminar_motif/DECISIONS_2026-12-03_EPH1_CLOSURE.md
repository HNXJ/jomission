# Owner decisions after EPH-1 closure (Hamm, chat, 2026-12-03)

Source: owner message "EPH-1 — scientific disposition", on receipt `docs/receipts/eph1_result.md` at dev fb08b3f.
Additive to `DECISIONS_2026-12-02_T8B_REVIEW.md`, whose H01-H07 rows this record updates where stated; that file is
unchanged. The "set by" column says whose each status is: "owner" is the owner's word in that message; "agent" is
the executing agent's proposal, pending owner ratification. Non-writer review: Sonnet, 2026-12-03 (82/100, ACCEPT
WITH CHANGES; its findings are applied here).

## EPH-1 disposition (owner)

| question | disposition |
|---|---|
| engine implementation | qualified within tested scope |
| positive-control sensitivity | FAIL |
| H06 motif enhancement or stabilization | NOT TESTED |
| ephaptic contribution at physiological coupling | UNKNOWN |
| pulse-versus-sham supplementary analysis | deferred |

Closure accepted as UNRESOLVED; the sealed STOP and lineage are preserved. "Do not increase coupling arbitrarily
until a measurable effect appears." Diagnostics of the STOP are exploratory and change no verdict
(`docs/receipts/eph1_diag/eph1_diagnostics.md`).

## Hypothesis registry (within model), current

Every id H01-H12 also names an AGSDR objective or feasibility gate (`manifests/agsdr_local_objectives.json`,
`manifests/agsdr_local_harness.json`, `docs/OPEN.md`): always cite these as LANSA-H01 to LANSA-H12.

| id | hypothesis | status | set by | basis |
|---|---|---|---|---|
| H01 | density organizes superficial gamma field dominance | supported, predominantly amplitude-mediated | owner 2026-12-02 | unchanged |
| H02 | laminar variation in inhibitory cell-type composition contributes to spectral organization within the modeled cortical circuit | supported | wording owner 2026-12-03; status carried from 2026-12-02 (owner) | wording separates calcium-binding-protein distributions from SST/PV cell-type distributions (`LANSA_LITERATURE_CONSTRAINTS_2026-12-03.md` section 1); evidence for "supported": T8B rflat and rrev, r_ab 0.850 to -0.711 and -0.739 (`docs/receipts/t8b_result.md`, decomposition table) |
| H03 | density and SST/PV jointly generate the crossover | candidate; joint sufficiency not established | owner 2026-12-02 | unchanged |
| H04 | cell morphology contributes independently of density | open | owner 2026-12-02 | unchanged |
| H05 | SST→PV asymmetry organizes frequency regimes | untested within the model (asymmetry fixed in every run) | agent, on the owner's order to reconcile from existing evidence | `docs/receipts/lansa_h05_reconciliation_2026-12-02.md` |
| H06 | ephaptic coupling enhances or stabilizes the motif | NOT TESTED (EPH-1 positive-control STOP) | owner 2026-12-03 | `docs/receipts/eph1_result.md` |
| H07 | apical dendritic inhibition introduces slower effective modulation | open | owner 2026-12-02 | unchanged |
| H08 | the crossover survives an SST/PV profile without a deep SST excess | not registered as proposed: existing evidence bears on it (owner decides) | agent | T8B already ran this contrast with PV+SOM per unit kept: rflat (SOM/PV 0.794 in every unit) and rrev (S 2, M 1, D 0.25) moved r_ab from 0.850 to -0.711 and -0.739, sealed label nonzero (`docs/receipts/t8b_result.md`; `SEAL_T8.md` arms). Within the model this contradicts H08 and is the evidence behind H02, so H08 has no mechanism distinct from H02 |
| H09 | a PV density peak in the middle module (PV cells per unit volume, D <= M) is compatible with the motif, with E and SOM counts held at the T8 reference | proposed | agent, under the owner's conditional registration | M8, G6; falsifier, against the T8 reference with the same seeds: r_ab or r_gm changes sign relative to the reference |
| H10 | reassigning a fraction of PV cells to excitatory, at most the V1 GAD1- fraction, leaves the motif's sign unchanged | proposed | agent, under the owner's conditional registration | B4, B6, B13; the fraction is 5.3-24.5% at 6- and 3-copy cutoffs in one animal; GAD1- is not excitatory identity, which only 72 VGLUT1+ MERFISH cells support. Falsifier: crossover sign flips within that fraction, against the T8 reference |
| H11 | sizing modules by NG density instead of the type sum leaves the motif unchanged | proposed | agent, under the owner's conditional registration | M10 (OBSERVED, approximate), R1 (internal code, DERIVED, incomplete; not literature). Falsifier: the gated readout changes beyond a tolerance to be sealed in the lineage |
| H12 | the model predicts an areal gradient in gamma/alpha-beta balance from the PV/CR areal shift | held: literature basis unverified | agent | G4 is UNVERIFIED (figure values), G6 verified; the model has laminar units, not areas, and no recorded multi-area laminar dataset is named for the falsifier |

Registration condition (owner): each has a distinct mechanism, literature basis and falsifiable prediction. Outcome
(agent, checked by the Sonnet review): H09, H10 and H11 meet it as written above; H08 fails distinctness (it is the
H02 contrast, already run); H12 fails the literature-basis condition until G4 is verified and a dataset is named.
Each proposed test is a new lineage needing its own seal and authorization; none is authorized.
