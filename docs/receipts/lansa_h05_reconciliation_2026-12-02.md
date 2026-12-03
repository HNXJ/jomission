# LANSA H05 evidence reconciliation (read-only), 2026-12-02

Question: does any existing LANSA evidence test H05, "SST→PV asymmetry organizes frequency regimes"
(`docs/laminar_motif/DECISIONS_2026-12-02_T8B_REVIEW.md:25`, owner status "requires evidence reconciliation")?
Estimand: the change in band power or peak frequency when the within-unit SST→PV asymmetry changes, with SST and PV
counts held fixed. The asymmetry is SST→PV present, PV→SST and SST→SST absent.
Tree: jomission dev 4899b93. No run. Outputs: this receipt and the discussion.tex clause in Consequence 1.

## Result

No existing LANSA run tests H05. The asymmetry is a structural constant of every LANSA module. Every SST/PV
result in the manuscript varies the SST/PV count ratio (H02), not the asymmetry. H05 is untested within the model;
the evidence neither supports nor refutes it.

## Evidence (OBSERVED unless tagged)

| item | finding | source |
|---|---|---|
| module wiring | 7 rules: e_e, e_pv, e_sst, pv_e, pv_pv, sst_e, sst_pv. No PV→SST and no SST→SST rule exists | `jomission/laminar/caminos_e0.py:25-32`; `jomission/laminar/caminos_stack.py:88` |
| manuscript statement | Methods states the module has "no PV→SST or SST→SST edges" | `paper/jomission_lansa/sections/methods.tex:132` |
| weight interventions | the per-rule scale wRUX exists for sp, but no run uses it: the result files hold ee, ep, es and pe scales only. `giX` scales every GABA rule together and is not specific to SST→PV | `caminos_stack.py:121,128`; `ls results/laminar_e2` (rule tags weeM, wepM, wesS/M/D, wpeM; no wsp) |
| E1 rho sweep | SST/PV count ratio 0.25-4 at fixed wiring: f_pk falls with rho, INCONCLUSIVE | `LANSA_SSTPV_PROVENANCE_AUDIT_2026-11-16.md` table |
| T8 rflat, rrev | count-ratio controls at fixed wiring | same table; `SEAL_T8.md:20-21` |
| planned test of the asymmetry | ALLEN_V1_REPLICA_SPEC A0 vs H, "if A0 gives the same laminar motif, one-way SST→PV is not necessary"; the lineage was retired by the owner on 2026-11-17 before any A0 run | `docs/laminar_motif/ALLEN_V1_REPLICA_SPEC.md:89-92,139`; `manifests/todo.json` OPEN38-ALT-ALLEN |
| planned negative control | ITEM03 C4: "SST→PV removed; PV→SST and SST→SST added"; not run | `docs/laminar_motif/ITEM03_SEAL_PROPOSAL.md:96` |

## Consequences

1. Manuscript (C2, limitations): `discussion.tex:13-14` lists the conditions under which the negative result holds:
   densities, ramp, SST→E kinetics, sizes, readout and drive. It omitted the fixed one-way SST→PV wiring. Applied
   as a routine repair, which keeps the claim's strength: "the one-way SST$\to$PV wiring (no PV$\to$SST or SST$\to$SST
   edges)" is now in that list.
2. Hypothesis table: H05 status "untested within the model (asymmetry fixed in every run)". The owner's "requires
   evidence reconciliation" is answered by this receipt. The status itself is the owner's to set.
3. A test needs a new lineage: one principal delta, arm A0 with PV→SST and SST→SST at declared weights, against the
   reference, on the T8 reference layout. It would also need a sealed spec and the owner's authorization. The
   spec sets the seed count; the cost per run equals a T8B arm run at n4000, 8 s.
4. Naming hazard: "H05" also names an unrelated AGSDR feasibility gate, the E-cell CV fraction
   (`docs/OPEN.md` OPEN-26). Cite this hypothesis as LANSA-H05.
