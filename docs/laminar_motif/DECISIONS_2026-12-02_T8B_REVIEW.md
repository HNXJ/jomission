# Owner decisions after the T8B scientific review (Hamm, chat, 2026-12-02)

Source: owner message "LANSA T8B — scientific review", on receipt `docs/receipts/t8b_result.md` (dev 2c722f4). Not
independently re-executed by the owner; T1 remains FAIL. The statuses, rulings and quotes are the owner's; the
"disposition" column and the EPH-1 todo reference are the executing agent's.

## Mechanism reading

| component | owner reading |
|---|---|
| density | amplitude-mediated |
| SST/PV | mixed |
| within-unit spectral change | genuine |
| collective dynamics | UNKNOWN |
| ephaptic coupling | UNKNOWN |

## Hypothesis statuses (within model)

| id | hypothesis | status |
|---|---|---|
| H01 | density organizes superficial gamma field dominance | supported, predominantly amplitude-mediated |
| H02 | SST/PV composition organizes laminar frequency balance | supported |
| H03 | density and SST/PV jointly generate the crossover | candidate; joint sufficiency not established |
| H04 | cell morphology contributes independently of density | open |
| H05 | SST→PV asymmetry organizes frequency regimes | requires evidence reconciliation |
| H06 | ephaptic coupling enhances or stabilizes the motif | next proposed intervention |
| H07 | apical dendritic inhibition introduces slower effective modulation | open |

## Closure rulings and their disposition

| item | ruling | disposition |
|---|---|---|
| V1 deviation | generate the start-up raster from existing arrays if available; no rerun for visualization | done: `results/viz/t8b/V1_t8b_startup_0_1000ms.png`, receipt addendum |
| local-only evidence | preserve raw outputs in durable storage with checksums and retrieval instructions; git not mandatory | done: `docs/receipts/t8b_raw_storage.md` |
| cross-host seed spread | a numerical reproducibility question; investigate before pooling hosts, not before vlix-only interventions | recorded; interventions run on vlix only until resolved |
| outcome classification | preserve the sealed classification; use continuous gain shares for mechanistic interpretation | sealed classes unchanged; phi carries interpretation |

## Direction

Next priority: an ephaptic lineage (todo SCI-LANSA-EPH-1) that separates effects on source amplitude, spectral
composition, collective dynamics (phase, coherence, perturbation recovery) and motif organization, reusing the T8B
decomposition (`scripts/e2_t8a.py`). "Do not spend another optimization cycle merely increasing the empirical
correlation."
