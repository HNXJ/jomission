# LANSA literature constraints and registry proposals (2026-12-03)

Status: proposal for the owner. It changes no hypothesis status, sealed parameter, EPH-1 stage or completed verdict.
Any model revision below is a separately declared lineage. Evidence: the verified claims in
`LANSA_ANATOMY_REFS_VERIFICATION_2026-12-03.md` (ids M*, G*, B*, R*), from the literature added in PR #6
(`LANSA_ANATOMY_REFS_SYNTHESIS_2026-12-03.md`, author K. Wilbur). Assessed independently by Sonnet and Neon
(gemini-4-neon-high); where they differed, the resolution is stated.

Three categories stay distinct throughout: molecular marker (PV, CB, CR, SST, VIP mRNA or protein), inhibitory
identity (GAD1/VGAT expression), and functional class (fast-spiking, Martinotti, disinhibitory). A marker implies
neither of the others.

## 1. Bearing on H01-H07 (registry: `DECISIONS_2026-12-02_T8B_REVIEW.md`)

| id | bearing | evidence |
|---|---|---|
| H01 density -> superficial gamma | context only. Laminar density profiles are conserved across 11 areas, which supports one area-general profile; anatomy does not test a density-to-field mechanism. The model uses the type-summed density as a size proxy only. | M7, R1 |
| H02 SST/PV composition | bears on the anatomical basis of the SST axis (status unchanged; owner's call). CB and CR are not SST and VIP proxies: 4.0% of CBP-ir cells co-express two or more CBPs, overlaps are partial, and CB+ cells are 51-69% GAD1+ and 42-59% VGAT+, against 82% GAD1+ and 62-63% VGAT+ for SST+. The SST/PV ramp is imposed, not derived (results.tex). | B3, B7, B8, R2 |
| H03 joint generation | none | - |
| H04 morphology | none direct. CB labels L2/3 pyramidal cells, so a CB profile mixes excitatory and inhibitory cells. | G5 |
| H05 SST->PV asymmetry | none. The sources give no connectivity. | - |
| H06 ephaptic coupling | none | - |
| H07 apical inhibition | none verified. The NG peak at the L1/L2 border is figure-level and unverified. | M12 |

## 2. Parameter constraints

- Deep SST/PV ratio: Brigande's Discussion states that SST and VIP cells are rarely found in layers 4-6 of macaque
  cortex (B12; a statement, not a laminar count), and PV peaks in L3/L4 (M8, G6).
  These data give a qualitative direction against the imposed deep SST/PV = 2 and no numeric range. Neon proposed a
  numeric ceiling below 2.0; Sonnet found no basis for one. Resolution: direction only, since no source gives deep
  SST and PV counts on one scale.
- PV is not identical to inhibitory: 24.5% of PV+ cells in V1 are GAD1- at a 3-copy cutoff, 5.3% at 6 copies (B4).
  The fraction depends on the threshold. The model treats every PV cell as inhibitory and fast-spiking.
- GABAergic cells are not purely GABAergic: 46-49% of GAD1+/VGAT+ cells co-express VGLUT1 mRNA (B13). mRNA
  co-expression does not establish co-release.
- Marker panels miss part of the inhibitory population: PV/CB/CR leaves 25% (V1) and 33% (V2) of inhibitory cells
  unlabeled; PV/SST/VIP leaves 22% and 30% (B10).
- Density normalization differs across sources: Mulvey reports relative density z-scored on
  the feature dimension (M6, partial); Glatigny normalizes to NeuN (G1). The two are not on one scale.

## 3. Competing mechanisms the literature keeps open

1. Composition gradient carried by PV alone (mid-layer FS peak), with SST not ramping deep (§2).
2. Excitatory or dual-transmitter PV+ cells contributing to the field as excitatory sources (B4, B6, B13).
3. Excitatory-cell density (NG) rather than the type sum setting module size (M10, R1).
4. An areal gradient from PV-rich visual cortex to CR-rich frontal cortex (G4, unverified figure values; G6)
   shifting the fast-spiking versus disinhibitory balance across areas.

## 4. Proposed registry entries (owner registers; none registered here)

| proposed id | hypothesis | falsifier (new lineage) |
|---|---|---|
| H08 | the crossover survives an SST/PV profile without a deep SST excess (deep ratio <= mid ratio) | the motif fails its sealed gate under the flattened or inverted ramp |
| H09 | a mid-layer PV peak (rho_deep <= rho_mid) is compatible with the motif | the motif fails with PV density placed per M8/G6 |
| H10 | reassigning a fraction of PV cells to excitatory, at most the V1 GAD1- fraction (5.3-24.5% at 6- and 3-copy cutoffs, one animal; GAD1- is not excitatory identity, which only 72 VGLUT1+ MERFISH cells support), leaves the motif's sign unchanged | the crossover sign flips within that fraction |
| H11 | sizing modules by NG density instead of the type sum leaves the motif unchanged | the gated motif readout changes beyond its sealed tolerance |
| H12 | the model predicts an areal gradient in gamma/alpha-beta balance from the PV/CR areal shift | predicted areal ordering disagrees with recorded laminar spectra across areas |

## 5. Future plans

Each row above needs its own declaration, seal and visualization stages (V0-V3); none runs inside EPH-1. Order
proposal: H08 and H09 first (they test the imposed ramp directly), then H11, H10, H12.

Superseded in part (owner, 2026-12-03): H08 is folded into H02 as contradicted within the tested model configurations,
H12 is held, and the next lineage centres on H05 and H03 (`DECISIONS_2026-12-03_EPH1_CLOSURE.md`).

## 6. Supersession: `lansa_density_X.json` `mapping_note`

The note "CB maps to SST and CR to VIP by overlap" is superseded for interpretation by Brigande Tables 7-9 (B7, B8):
the overlap is partial and CB+/CR+ cells are not uniformly inhibitory. The data file is unchanged; code reading it
uses the type sum as a size proxy only (R1), so no computed value depends on the note.
