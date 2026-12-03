# Owner decisions after EPH-1 closure (Hamm, chat, 2026-12-03)

Source: owner message "EPH-1 — scientific disposition", on receipt `docs/receipts/eph1_result.md` at dev fb08b3f.
Additive to `DECISIONS_2026-12-02_T8B_REVIEW.md`, whose H01-H07 rows this record updates where stated; that file is
unchanged. Statuses and quotes are the owner's; the "basis" column is the executing agent's.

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

Ids carry the prefix LANSA- in citations: H05, H07, H08 and H11 also name AGSDR feasibility gates (`docs/OPEN.md`).

| id | hypothesis | status | basis |
|---|---|---|---|
| H01 | density organizes superficial gamma field dominance | supported, predominantly amplitude-mediated | 2026-12-02, unchanged |
| H02 | laminar variation in inhibitory cell-type composition contributes to spectral organization within the modeled cortical circuit | supported | wording by owner 2026-12-03; replaces "SST/PV composition organizes laminar frequency balance"; separates calcium-binding-protein distributions from SST/PV cell-type distributions (`LANSA_LITERATURE_CONSTRAINTS_2026-12-03.md` section 1) |
| H03 | density and SST/PV jointly generate the crossover | candidate; joint sufficiency not established | unchanged |
| H04 | cell morphology contributes independently of density | open | unchanged |
| H05 | SST→PV asymmetry organizes frequency regimes | untested within the model (asymmetry fixed in every run) | owner order to reconcile from existing evidence; `docs/receipts/lansa_h05_reconciliation_2026-12-02.md` |
| H06 | ephaptic coupling enhances or stabilizes the motif | NOT TESTED (EPH-1 positive-control STOP) | owner 2026-12-03 |
| H07 | apical dendritic inhibition introduces slower effective modulation | open | unchanged |
| H08 | the crossover survives an SST/PV profile without a deep SST excess (deep ratio <= mid ratio) | proposed | B12, M8, G6; falsifier: motif fails its sealed gate under the flattened or inverted ramp |
| H09 | a mid-layer PV peak (rho_deep <= rho_mid) is compatible with the motif | proposed | M8, G6; falsifier: motif fails with PV density placed per M8/G6 |
| H10 | reassigning a fraction of PV cells to excitatory, at most the V1 GAD1- fraction (5.3-24.5%), leaves the motif's sign unchanged | proposed | B4, B6, B13; falsifier: crossover sign flips within that fraction |
| H11 | sizing modules by NG density instead of the type sum leaves the motif unchanged | proposed | M10, R1; falsifier: gated motif readout changes beyond its sealed tolerance |
| H12 | the model predicts an areal gradient in gamma/alpha-beta balance from the PV/CR areal shift | proposed | G4 (figure values unverified), G6; falsifier: predicted areal ordering disagrees with recorded laminar spectra across areas |

Registration condition (owner): each has a distinct mechanism, literature basis and falsifiable prediction. Check by
the executing agent: H08 (SST deep ramp), H09 (PV laminar peak), H10 (PV transmitter identity), H11 (module sizing
rule) and H12 (areal composition shift) vary distinct model components; each has a source row in
`LANSA_ANATOMY_REFS_VERIFICATION_2026-12-03.md` and a falsifier above. H12's basis is weakest: G4's values are
figure-level and unverified. Each test is a new lineage needing its own seal and authorization; none is authorized.
