# Empirical Recording-Reference Provenance Resolution (`P0-B`, 2026-12-06)

> **Resolution Status:** **RESOLVED (Cryptographic & Primary-Source Verified).**
> **Source Chain:** `aidanmulvey-17/LANSA` (`bf5efb3` / `95457ec` / `81a059f`) $\to$ `spectrolaminar_data.mat` (`SHA-256 = aad7f7020569dd83b5937ca998ae61de8dc2421c12cf8e7399c41533a0a9ebef`) $\to$ [lansa_lfp_Y.json](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/data/lansa_lfp_Y.json) (`max_abs_diff = 5.00e-7`, 6-decimal JSON rounding) $\leftrightarrow$ `PMC10917659` (Mendoza-Halliday et al. 2024, *Nature Neuroscience* 27:547–560).

---

## 1. Cryptographic & Pipeline Provenance (`OBSERVED`)

1. **Upstream Source (`aidanmulvey-17/LANSA`):**
   - Commit `81a059f` (`README.md`) explicitly states that `spectrolaminar_data.mat` (`21 laminar bins × 150 Hz × 11 areas`, `ephys_data`) derives from **Mendoza-Halliday et al. (2024), *Nat Neurosci* 27, 547–560**.
   - Commits `bf5efb3` / `95457ec` store `spectrolaminar_data.mat` (`258,364` bytes, `SHA-256 = aad7f7020569dd83b5937ca998ae61de8dc2421c12cf8e7399c41533a0a9ebef`).
   - Direct comparison of `ephys_data` (`(21, 150, 11) float64`) against `Y` in [lansa_lfp_Y.json](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/data/lansa_lfp_Y.json) yields `max_abs_diff = 5.000e-7` (exact match within JSON 6-decimal formatting).
2. **Zero Re-Referencing in `LANSA_Analysis_Pipeline.m`:**
   - Full inspection of `LANSA_Analysis_Pipeline.m` (`801` lines) confirms `ephys_data` is loaded directly at line `44` and used only for averaging, `zscore`, `permTestMeanR`, and `plsregress` — with **zero** `CAR`, `bipolar`, or `CSD` re-referencing applied.

---

## 2. Area-by-Area Reference Convention (`11` LANSA Areas in `PMC10917659`)

| LANSA Areas | `PMC10917659` Cohort / Source | Probe & Spacing | Recording Reference (`OBSERVED`) | Remaining `UNKNOWN` |
|---|---|---|---|---|
| `V4, 7A, PFC` (`LPFC`) | Macaque Study 1 (`Par55–56`, monkeys Se, Lu, Bo) | Plexon U/V-probe (`16/24/32` ch, `100–200 um`) | **Unipolar referenced to reinforcement / outer guide tube** (`Par55`, `Par43` *"top of cortex"*, `Ext. Data Fig. 9`) | Exact per-session guide-tube height above pia |
| `MT, MST, LIP, PFC` (`LPFC`) | Macaque Study 2 (`Par55–56`, monkeys St, Sh) | Plexon U/V-probe (`16/24/32` ch, `100–200 um`) | **Unipolar referenced to reinforcement / outer guide tube** (`Par55`) | Exact per-session guide-tube height above pia |
| `V1, V3, PMD` | Macaque additional areas (`Par58`) | Plexon laminar probe (`Par55`) | **Unipolar referenced to reinforcement / outer guide tube** (`Par55`: *"For all monkeys..."*) | Exact per-session guide-tube height above pia |
| `TEO, 8A` | Macaque cohort (`Par7`, `Par56` extended sample `n=942`) | Plexon laminar probe (`Par55`) | **Unipolar referenced to reinforcement / outer guide tube** (`Par55`) | Exact per-session guide-tube height above pia; area-specific probe counts not itemized in `Par58` |

- `Extended Data Fig. 9` (`Par57`) explicitly contrasts the main unipolar guide-tube maps against `bipolar` and `CSD` maps (where peak relative power shifted to superficial layers across all frequencies).

---

## 3. Forward-Model Reference Implication

- Empirical [lansa_lfp_Y.json](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/data/lansa_lfp_Y.json) is **unipolar, outer-guide-tube / reinforcement-tube referenced** across all `11` areas — **not** `CAR`, `bipolar`, or `1D CSD`.
- Consequently, `ref_guide_tube_200um` (with `unipolar_inf` as asymptotic far-field bound) is the physically justified fixed reference pair for closed-loop evaluation, while `ref_pia_0um` is an idealized zero-distance upper bound.
