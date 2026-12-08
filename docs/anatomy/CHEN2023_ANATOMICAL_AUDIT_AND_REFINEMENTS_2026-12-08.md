# Chen et al. (2023) Anatomical Audit, Model Comparison & Prospective Refinements (2026-12-08)

**Source:** Ao Chen et al., *"Single-cell spatial transcriptome reveals cell-type organization in the macaque cortex"*, *Cell* **186**(17):3726–3743 (2023), DOI: [`10.1016/j.cell.2023.06.009`](https://doi.org/10.1016/j.cell.2023.06.009) (**CC BY 4.0**, p. 3726).  
**Provenance & Accessions:**
- `chen2023_cell.pdf` (`sha256 5be473574c621d7a181fcac8a8524a769befb79cada0e0d3b98893160e09a261`, identical to Drive `124dfNeZm8jijU-UG5CVGhHg9IZBwuXKy`).
- `mmc5.xlsx` (`sha256 7903754359423734665db961af564b747c103afb6bb75ffd6759a79cd4102fa3`, identical to Drive `1awgzynTjoHFt3cBMHLbltNch3WwWTr_E`), alongside `mmc1..3.xlsx` (`CC BY 4.0`).
- Raw data: CNGBdb [`CNP0002035`](https://db.cngb.org/search/project/CNP0002035); STOmicsDB `STDS0000140` (`MB_3_Region2.h5ad`); Portal `https://macaque.digital-brain.cn/spatial-omics` (`monkey_f001`, 119 sections, `n = 1` animal); BSDC 3-monkey processed TSV `DOI 10.12412/BSDC.1685411291.30001` (**CC BY-NC-ND 4.0, login-gated; `OPEN-84`**).
- **Biological replication in `mmc3.xlsx`:** 161 Stereo-seq coronal sections across 3 adult male *Macaca fascicularis* (#1: 119 sections, #2: 19 sections, #3: 23 sections); 1,493,240 snRNA-seq nuclei + 42,076,954 spatially typed cells across 143 regions.
- **Extractor & Receipt:** [chen2023.py](file:///mnt/d/repos/_jomission_clone_2/jomission/anatomy/chen2023.py), [extract_chen2023_anatomy.py](file:///mnt/d/repos/_jomission_clone_2/scripts/extract_chen2023_anatomy.py), [chen2023_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/anatomy/chen2023_summary.json) (`6/6` tests passing in [test_chen2023_anatomy.py](file:///mnt/d/repos/_jomission_clone_2/tests/test_chen2023_anatomy.py)).

---

## 1. Taxonomy & Workbook Integrity Findings

1. **264 vs. 257 Cell Types:** `mmc2.xlsx` defines **264** clusters (`122` `GLU`, `108` `GABA`, `34` `NonNeuron`; sum `264`). `mmc5.xlsx` spatially assigns **257/264** types across 143 regions (`PV_CHC.1..5` in `mmc2` appear as `CHC.1..5` in `mmc5`); only **7** types are absent (`ASC.17`, `ASC.18`, `L2.10`, `L2.11`, `L2/3.22`, `L2/3.25`, `L4/5.17`), and **0** GABAergic types are absent from `mmc5.xlsx`.
2. **Sheet-Placement Defect Guarded (`mmc5.xlsx` Sheet 2):** Sheet `"2. GABAergic cell types"` physically contains non-neuronal rows (`MG`, `OLG`, `OPC`, `VLMC`) whose `Class` column is `"NonNeuron"`. Filtering strictly by `Class` restores exact neuronal simplex conservation (`sum == 1.0` to `1e-12` across all 143 regions).

---

## 2. Area-Specific Neuronal Compositions (`mmc5.xlsx`, 3 Monkeys Pooled, CC BY 4.0)

Global range across all 143 regions: `E/(E+I) = 80.19%–87.90%` (median `84.20%`), `SST/PV = 0.771–1.718` (median `1.233`), total cell density `374.8–1690.1 cells/mm²` (median `843.1`).

| Area | Group | Total Dens (`/mm²`) | `E` (%) | `PV` (%) | `SST` (%) | `VIP_tot` (%) | `CHC` (%) | `LAMP5` (%) | `RELN` (%) | `E/I` | `SST/PV` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **V1** | Visual | 1690.1 | 87.90 | 4.07 | 4.26 | 1.76 | 0.083 | 0.88 | 1.04 | 7.27 | 1.048 |
| **V2** | Visual | 1230.3 | 86.04 | 3.86 | 5.16 | 2.34 | 0.097 | 1.00 | 1.50 | 6.16 | 1.338 |
| **V4** | Visual | 1041.0 | 85.84 | 4.05 | 5.03 | 2.35 | 0.132 | 1.08 | 1.52 | 6.06 | 1.243 |
| **MT** | Visual | 1054.2 | 84.69 | 4.65 | 5.12 | 2.47 | 0.124 | 1.09 | 1.85 | 5.53 | 1.100 |
| **MST** | Visual | 1041.1 | 84.95 | 4.62 | 5.14 | 2.33 | 0.116 | 1.12 | 1.73 | 5.64 | 1.114 |
| **TEO** | Visual | 1074.4 | 84.01 | 4.57 | 5.33 | 2.95 | 0.167 | 1.11 | 1.86 | 5.25 | 1.168 |
| **LIPd** | Fixation | 1061.3 | 84.67 | 4.24 | 5.21 | 2.57 | 0.146 | 1.13 | 2.03 | 5.52 | 1.228 |
| **LIPv** | Fixation | 1018.4 | 84.35 | 4.63 | 4.99 | 2.67 | 0.174 | 1.12 | 2.07 | 5.39 | 1.076 |
| **8Ad** | Fixation/FEF | 828.9 | 83.88 | 4.97 | 5.02 | 2.37 | 0.322 | 1.20 | 2.23 | 5.20 | 1.010 |
| **8Av** | Fixation/FEF | 857.8 | 83.63 | 4.92 | 5.00 | 2.55 | 0.327 | 1.15 | 2.43 | 5.11 | 1.015 |
| **46d** | Fixation/PFC | 906.4 | 85.17 | 4.19 | 4.91 | 2.41 | 0.312 | 1.03 | 1.98 | 5.74 | 1.174 |
| **46v** | Fixation/PFC | 930.7 | 85.29 | 4.11 | 4.89 | 2.39 | 0.305 | 1.03 | 1.99 | 5.80 | 1.190 |
| **F1** | Motor | 751.7 | 83.46 | 5.36 | 5.05 | 2.34 | 0.225 | 1.39 | 2.19 | 5.04 | 0.943 |
| **F2** | Agranular | 702.5 | 83.34 | 5.40 | 5.06 | 2.37 | 0.299 | 1.38 | 2.14 | 5.00 | 0.937 |
| **F7** | Agranular | 675.5 | 83.49 | 5.45 | 5.16 | 2.30 | 0.313 | 1.20 | 2.08 | 5.06 | 0.948 |

*7A/7B candidates (`PF`, `PFG`, `PG`, `Opt`) are kept unpooled (`CONFLICT_7A`) in `chen2023_summary.json`.*

---

## 3. Joint Area × Module (`S/M/D`) GABA Distributions (`monkey_f001`, `n = 1` Provisional)

Cross-check across 24 target areas between `monkey_f001` area-summed `SST/PVALB` and 3-monkey `mmc5.xlsx` `SST/PV`: **Pearson `r = 0.9634`, Spearman `rho = 0.9530`, `max_abs_diff = 0.1480`**. Between-animal biological uncertainty for layer-resolved ratios remains **`UNKNOWN`** (`OPEN-84`).

| Area | `R_S` (`L2+L3`) | `R_M` (`L4`) | `R_D` (`L5+L6`) | `Δ = log2(R_D/R_S)` | Profile | Note |
|---|---:|---:|---:|---:|---|---|
| **V1** | 1.688 | 0.558 | 1.584 | −0.093 | U-shaped | L4 PVALB excess |
| **V4** | 1.498 | 0.815 | 1.227 | −0.288 | U-shaped | Partial layer sum (`0.407`) |
| **MT** | 1.280 | 0.599 | 1.014 | −0.336 | U-shaped | |
| **TEO** | 1.409 | 0.695 | 1.153 | −0.289 | U-shaped | |
| **LIPd** | 1.268 | 0.742 | 1.261 | −0.008 | U-shaped | |
| **8Ad** | 1.046 | 0.720 | 0.961 | −0.122 | U-shaped | |
| **46d** | 1.201 | 0.981 | 1.128 | −0.090 | U-shaped | Shallow L4 dip |
| **F2 / F7** | 0.902 / 0.951 | **MISSING** | 0.854 / 0.963 | −0.079 / +0.018 | Agranular | Never interpolated as 0 |

---

## 4. GDSS Audit: Existing Assumptions vs. Chen et al. (2023)

| Claim / Model Component | Class | Source / Value | Audit Verdict |
|---|---|---|---|
| **LANSA `E/I = 8000:1500` (`84.21% E`)** | `ASSUMPTION` vs `MEASURED` | `caminos_stack.py` vs `mmc5` median `84.20%` (`V1 87.90%`) | Consistent on global median; V1 is more excitatory (`E/I = 7.27` vs `5.33`). |
| **LANSA `RHO = {S: 0.25, M: 1.0, D: 2.0}`** | `ASSUMPTION` vs `MEASURED` (`n=1`) | `caminos_stack.py` vs `monkey_f001` U-shaped (`1.69 / 0.56 / 1.58` in V1) | **Contradicted in `n=1` monkey #1:** `M` is lowest (`PVALB` excess), `S >= D`, `|Δ| < 1`. |
| **JaxFNE `CANONICAL_LAYER_CELL_TYPE_FRACTIONS`** | `ASSUMPTION` vs `MEASURED` | `builders.py`: L1 `50% E`, L2/L3 `50% I`, L6 `0% PV` | **Contradicted:** Chen 2023 `E` is `80–88%` across areas; L1 is `EC/VLMC/ASC/RELN/VIP/LAMP5` (`<1%` E); L6 has substantial `PV` (`R_D ~ 1.0–1.6`). |
| **JaxFNE `_SUITE2_LAYER_CELL_TYPES_V1`** | `ASSUMPTION` vs `MEASURED` | `_construct_population.py`: L1 `75% E`, L4 `25% E`, L6 `10% E / 50% VIP` | **Contradicted:** `VIP` is `1.8–3.0%` of neurons globally and peaks in L2/3 (`0.56–0.76%` of all cells in L5/L6), never `50%` in L6. |
| **Synaptic weights, targeting, dipole geometry** | **`UNKNOWN` (non-inferable)** | Chen 2023 p. 3738 refs. 63–67; `Brigande2026` | **Never inferred from transcriptomic abundance** (RNA $\ne$ protein/synaptic conductance). |

---

## 5. Smallest Anatomically Grounded Refinements & Falsifiable Predictions

1. **`P-T4-1` (`CL1-T4` & Deep-Layer Geometry, Paper 2):** Replacing LANSA's `RHO = {0.25, 1.0, 2.0}` with U-shaped `SST/PV` (`1.69, 0.56, 1.58`) alone reduces deep `SST` dominance (`1.58 < 2.0`) and will **not** shift `D` `z_pk` from `+0.10 mm` to `+0.30 mm`. Deep alpha–beta dipole recovery requires explicit multi-compartment apical dipole geometry (`L5 PT` / `L5/6` complexity, Fig. 2I).
2. **`P-SST-1` (SST `G1`/`G2` Heterogeneity & Frequency-Selective Capacitive Buffering):** Chen 2023 Fig. 5C & S5H show `G1` (`SST.1,2,4,5,7,8,11,16,22,26,28,29`, **L2+L5** bimodal, prefrontal/cingulate-enriched) vs `G2` (`SST.3,9,12,13,14,18,30,31`, **L2**-peaking, occipital/parietal-enriched). Combined with our Stage 2A measurement ($\Delta g_{\mathrm{SST}} = +12.822$~nS), at `80 Hz` $\omega C_d = 50.27$~nS buffers dendritic shunting (`p_holm = 1.0`), whereas at **`20 Hz`** $\omega C_d = 12.57$~nS is matched by $\Delta g_{\mathrm{SST}}$, predicting a **frequency-selective (`20 Hz` > `80 Hz`) dendritic SST gating effect** stronger in `8Ad/46d` (`G1`) than `V1` (`G2`).
3. **`P-M-1` (Middle-Layer `L4` Organization):** Granular `L4` exhibits `PVALB` excess (`R_M = 0.56–0.70`), `CHC.1/2` L4 AIS co-localization (Fig. 5F–H), and 6 primate-specific `L4/5 IT` types (`RORB/FOXP2/EPHA3/DCC`, Fig. 7), whereas agranular `F2/F7` lack `L4` (`M = None`).
4. **`P-FIX-1` (Fixation `V1 -> V4 -> LIPd/v -> 8Ad/8Av -> 46d/46v`):** Replace JaxFNE artificial scaffolds (`L1 50–75% E`, `L6 0% PV`) with Chen 2023 area compositions (`jaxfne/anatomy_chen2023.py`), and test hierarchical `GRIN2B` (NMDA GluN2B, Fig. 4J) timescale lengthening separately as an explicit modeling assumption.
