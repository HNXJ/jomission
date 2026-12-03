# LANSA Neuroanatomy Literature Synthesis & Modeling Constraints (2026-12-03)

Status: **additive read-only literature synthesis and citation checkpoint.** Changes no sealed artifact, manifest, gate threshold, simulation parameter, or manuscript `.tex` prose.

Sources reviewed directly from PDFs:
- **Mulvey et al. (2026-10-31 bioRxiv revision)** — *Conserved Laminar-Cellular Architecture Predicts the Spectrolaminar Motif* (`doi:10.1101/2024.03.27.587084`, `Mulvey2024` in `paper/jomission_lansa/refs.bib`)
- **Glatigny, Geffroy, & van Kerkoerle (2024-10-31 bioRxiv)** — *Comparison of the cortical hierarchy between macaque monkeys and mice based on cell-type specific microcircuits* (`doi:10.1101/2024.10.31.621258`, `Glatigny2024`)
- **Brigande, Krueger, Park, & Disney (2026-10-21 *J. Neurosci.* 46(42):e0192262026)** — *Calcium-Binding Protein Expression Cannot Serve as a General Classifier for GABAergic Neurons in the Macaque Cortex* (`doi:10.1523/JNEUROSCI.0192-26.2026`, `Brigande2026`)

---

## 1. Reagent, Antibody, and Marker Comparison (Mulvey vs. Glatigny)

Both Mulvey et al. and Glatigny et al. target the three calcium-binding proteins (**PV, CR, CB**) in macaque cortex and **neither collects primary SST or VIP immunohistochemistry (IHC) data in macaques** (Glatigny tested 13 SST and 1 VIP antibodies in Table S1—all failed in macaques). They share **no identical primary antibodies, staining chemistries, or excitatory/reference markers**:

| Cell Class | Mulvey et al. (2026 rev.) | Glatigny et al. (2024) | Overlap |
| --- | --- | --- | --- |
| **Excitatory (E)** | **Neurogranin (NG)** IHC (archival MacBrain Resource Center [MBRC] tissue, subject B68) | **Not measured**; stains all neurons with **NeuN** (Millipore mouse monoclonal `MAB377`) for normalization | None |
| **PV** | Swant mouse monoclonal (`AB_10000343`), chromogenic DAB (+ MBRC tissue) | Swant guinea pig polyclonal (`GP72`), Alexa 647 IF (tested Swant mouse PV `235` in Table S1, unused) | Same target & vendor; different antibody/modality |
| **CR** | Swant mouse monoclonal (`AB_10000320`), chromogenic DAB (+ MBRC tissue) | Swant goat polyclonal (`CG1`), Alexa 488 IF | Same target & vendor; different antibody/modality |
| **CB** | Swant mouse monoclonal (`D28k`, `AB_10000347`), chromogenic DAB (+ MBRC tissue) | ThermoFisher rabbit polyclonal (`PA5-50366`), Alexa 350 IF (tested Swant `CB300` in Table S1, unused) | Same target; different vendor, antibody & modality |
| **SST & VIP** | **Not stained**; treats `CB` as colocalizing with `SST` and `CR` with `VIP` | **Not stained in dataset**; uses `CR` as `VIP` proxy and `CB` as partial `SST` proxy; replots mouse transgenic `VIP`/`PV` from Kim et al. (2017) in Fig. S5 (the S5 caption writes "Kim et al. 2019"; the reference list gives Cell 171, 2017) | Both lack primate SST/VIP IHC data |

---

## 2. Methodological Differences and Data Conflicts

1. **Normalization (most consequential difference):**
   - **Mulvey** computes volumetric density ($\text{cells}/\mu\text{m}^3$), then rescales/z-scores **within each area and cell type** across 21 laminar bins (`-0.6` to `+0.4`). This preserves laminar shape while removing across-type ratios (`E:PV:CB:CR`) and inter-areal abundance shifts. *(Integration note: the paper states a z-score over the cell-type dimension and plots "relative density"; per-area, per-type rescaling is inferred from the plots, not stated in the text.)*
   - **Glatigny** computes **percentage of total `NeuN+` neurons** across the column (Fig. 3, S1, S3), per layer (Fig. 4), or per layer over column total (Fig. S2). This preserves areal gradients (~5-fold shift from PV-rich V1 at ~11% PV / ~2% CR to CR-rich vlPFC/ACC at ~2–4.5% PV / ~8–9% CR) and same-slice `PV:CR` ratios (`NeuN + PV + CR` multiplexed on the same 20 µm coronal section).
   - **Consequence:** Mulvey's "conserved across all 11 areas" and Glatigny's "steep V1-to-PFC reversal" are compatible under their respective normalizations, but **the two datasets cannot be pooled naively**.

2. **Layer 1 warping / boundary artifact (Mulvey) vs. discrete `NeuN` layers (Glatigny):**
   - In Glatigny, `CR` peaks in L1 only when normalized *within* L1 (Fig. 4: 20–40%); as a fraction of total column neurons (Fig. S2), L1 `CR` is `<1%` and peaks in L2/3.
   - In Mulvey, piece-wise linear interpolation onto `[-0.65, 0]` and `[0, 0.45)` (averaging bounds across areas and dropping outer bins `-0.65` and `+0.45`) produces high `CR`, `CB`, and even **high `NG` (pyramidal proxy) density inside bin `-0.55` (L1/L2 border)** despite L1 having sparse pyramidal somata.

3. **PV laminar peak & agranular alignment:**
   - Mulvey reports bimodal L3/L4 `PV` peaking near `-0.10` and aligns **PMD** (dysgranular/agranular) around `mid-L4 = 0`.
   - Glatigny reports a unimodal L4 `PV` peak in granular areas and explicitly separates agranular **ACC** (`area 24a`, flat L2/3–L5 `PV`).

4. **Calbindin (CB) drop across frontal cortex & excitatory labeling:**
   - Mulvey treats `CB` as a conserved inhibitory interneuron (`mean r = 0.70`) and includes `CB` purely in the inhibitory denominator of its `E/I` predictor `NG / (PV + CB + CR)` (in the paper: the z-scored pyramidal distribution divided by the summed inhibitory distributions).
   - Glatigny reports `CB` dropping from ~6% in visual cortex to ~2.7% in areas 8/45 and explicitly flags `CB` labeling of L2/3 pyramidal neurons.

5. **Known reporting errata to guard against if ingesting primary tables:**
   - **Glatigny Table 1** transposes raw `PV` and `CR` counts in several rows relative to Fig. 3A/3C (e.g., macaque V2, V4, TEO, 12/47, ACC; mouse Vlm, mFC); **Fig. S5** caption writes `(PV - CR)/(PV + CR)` while plotting `(CR - PV)/(PV + CR)`.
   - **Mulvey Fig. 1C** x-axis labels `Relative Density (Cells/mm³)` while plotting 0–1 scaled values (text/caption state $\text{cells}/\mu\text{m}^3$).

---

## 3. Brigande, Krueger, Park, & Disney (2026) — Direct Falsification of CBP-Only Classification

Brigande et al. (2026; *J. Neurosci.* 46(42):e0192262026) evaluate `PV`, `CB`, and `CR` across macaque `V1–MT/V5` (triple IF, $n = 12{,}247$ CBP-ir neurons) and `V1–V2` (4-FISH RNAscope, $n = 102{,}934$ cells; MERFISH, $n = 534{,}590$ cells):

1. **Minimal CBP coexpression (Criterion 1 met):** Only 4.0% of CBP-ir neurons (9.3% of CBP+ mRNA neurons) coexpress $\ge 2$ CBPs.
2. **Large non-GABAergic fractions in all three CBPs (Criterion 2 failed):**
   - By 4-FISH (`GAD1-` / `VGAT-`):
     - `PV+`: **24% `GAD1-` / 33% `VGAT-` in V1**; **18% `GAD1-` / 19% `VGAT-` in V2** (24.5% at a 3-copy PV cutoff; raising the cutoff to 6 copies gives 5.3% and reproduces prior `<10%` estimates such as Kelly et al. 2019, because it removes 87.2% of the `GAD1-/PV+` cells but 26.0% of the `GAD1+/PV+` cells. Separately, in MERFISH with a low-sensitivity PV probe that the paper does not use for quantification, the 72 `GAD1-/VGAT-/VGLUT1+/PV+` cells express `VGLUT1` at median 106 copies.)
     - `CB+`: **53% `GAD1-` / 55% `VGAT-` in V1**; **50% `GAD1-` / 48% `VGAT-` in V2** (MERFISH Table 9: `CB+` is only **51% `GAD1+` / 42% `VGAT+`** in V1, **69% `GAD1+` / 59% `VGAT+`** in V2).
     - `CR+`: **49% `GAD1-` / 52% `VGAT-` in V1**; **48% `GAD1-` / 42% `VGAT-` in V2** (MERFISH Table 9: `CR+` is **68% `GAD1+` / 50% `VGAT+`** in V1, **70% `GAD1+` / 47% `VGAT+`** in V2).
3. **Staining-intensity cutoffs fail:** IF fluorescence intensity for `CB` and `CR` is unimodal (Hartigan's dip $p = 0.99$ for both), Fig. 7 shows intensely stained `CB-ir` `GABA-` cells, and Bayes 3:1 cutoffs on MERFISH ground truth achieve only AUC `0.635–0.700` (TPR ~0.33–0.40 at FPR ~0.05–0.15).
4. **Partial overlap between CBPs and peptides (Tables 7–9):**
   - In V1 4-FISH: **62% of `CB+` are `SST+`** and **36% of `SST+` are `CB+`**; **62% of `CR+` are `VIP+`** and **54% of `VIP+` are `CR+`**.
   - In V2 4-FISH: **54% of `CB+` are `SST+`** and **39% of `SST+` are `CB+`**; **51% of `CR+` are `VIP+`** and **75% of `VIP+` are `CR+`**.
   - Colabeled **`SST+/CB+` (94–97% `GAD1+`)** and **`VIP+/CR+` (93% `GAD1+`)**, or **`SST+` (82%)** and **`VIP+` (85–88%)** directly, are strongly inhibitory—unlike `CB+` or `CR+` alone. By `VGAT` the fractions are lower: `SST+/CB+` 80–83%, `VIP+/CR+` 70–74%, `SST+` 62–63%, `VIP+` 66–67%.
5. **Coverage & macaque-specific motif caveats:**
   - Both `PV/CB/CR` (25% V1, 33% V2) and `PV/SST/VIP` (22% V1, 30% V2) leave ~20–33% of `GAD1+` cells unaccounted for; the Discussion reports, from **unpublished data**, that putatively inhibitory VIP-expressing neurons (the sentence names CB+; CR+ is likely meant) do not express `5-HT3R`, so the mouse `PV/SST/5-HT3R` partition of Rudy et al. 2011 would not port to macaque. This is not a published measurement.
   - `SST` and `VIP` neurons are **rare in macaque layers 4–6** (Brigande p. 14), limiting direct portability of superficial mouse `VIP → SST → E` motifs to deep layers.
   - **46–49%** of `GAD1+`/`VGAT+` neurons in V1/V2 coexpress `VGLUT1` mRNA (Table 6).

---

## 4. Direct Implications for `jomission-lansa` and `E/PV/SST/VIP` Columns

1. **Preserve the provenance boundary in `lansa_density_X.json`:** `lansa_density_X.json` carries Mulvey's within-area-normalized `PV/CB/CR/NG` profiles and is used in `jomission/laminar/caminos_stack.py` to scale module size $N_E$ (`dens`, `e2_21bin`) and, through $p = K/N_E$ and the `kdB` modifier, local in-degree; the density summed over PV, CB, CR and NG is a size proxy only (`methods.tex`). Its `mapping_note` ("CB maps to SST and CR to VIP by overlap") overstates the overlap that Brigande measures (Tables 7–9); the data file is left unchanged and the correction is recorded in `LANSA_LITERATURE_CONSTRAINTS_2026-12-03.md`. `CB != SST` and `CR != VIP`: the current LANSA SST/PV ramp (`0.25/1/2`, deep-heavy) is an imposed CAMINOS assumption that runs opposite to Mulvey's superficial `CB` peak, and the built `PV` profile (`868 -> 344 -> 159`) disagrees with the L4 `PV` peak in both Mulvey and Glatigny (`paper/jomission_lansa/sections/results.tex:20-41`).
2. **Do not build 4-class `E/PV/SST/VIP` macaque counts from CBP IHC alone:** Future anatomical constraints for multi-area `E/PV/SST/VIP` columns (`V1 -> V4 -> FEF -> PFC`) require macaque spatial transcriptomics (`Chen2023`, `GarciaReyes2026`) for true laminar `PVALB/SST/VIP` counts, paired with `Glatigny2024` for macro-areal `NeuN`-normalized gradients (`V1` vs. `PFC`), rather than treating `CB = SST` or `CR = VIP` 1:1.
3. **Evaluate `PMD` and L1 carefully in `SCI-LANSA-GEOM-R2`:** In Mulvey's 11-area LOAO set, `PMD` (dysgranular/agranular) is aligned to `mid-L4 = 0`, and bin `-0.55` exhibits warped `NG` spillover; area-resolved LOAO inspection should keep these alignment properties in view.

---

## Verification at integration (2026-12-03)

Each claim above was checked against the source texts (Mulvey v2 and Glatigny v1 full-text HTML; Brigande PMC full
text) and every bibliography entry against Crossref: `LANSA_ANATOMY_REFS_VERIFICATION_2026-12-03.md`. Claims resting
only on figures, figure axis labels or supplementary tables (Table S1-S3 antibody details, Fig 6 fractions other than
PV V1 GAD1-, Glatigny percentages, Table 1 transpositions, Mulvey Fig 1C axis and the bin -0.55 NG spillover) were
read by the author from the PDFs and are not independently verified. Corrections made at integration are marked
above or listed in that file.

## 5. Added Bibliography Entries (`paper/jomission_lansa/refs.bib`)

Added verified entries (without modifying manuscript `.tex` files or sealed artifacts):
- `Brigande2026`, `Glatigny2024`, `GarciaReyes2026`, `Major2026`, `Nejat2026`, `Chen2023`, `Kooijmans2020`, `Medalla2023`, `Kelly2019`, `Constantinople2009`, `Ichinohe2004`, `Kondo1999`, `TorresGomez2020`, `Krienen2020`, `Smith2019`, `FroudistWalsh2023` (plus `Mulvey2024` note updated for the 2026-10-31 bioRxiv revision).
