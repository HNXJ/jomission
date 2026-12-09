# LANSA v2 (`OPEN-81`) Independent OCMA Actor–Critic Deep Peer Review Dossier (2026-12-09)

**Candidate Freeze Status:** **FROZEN** for owner-side scientific assessment (byte-identical preservation of `paper/jomission_lansa_v2/main.pdf` and `paper/jomission_lansa_v2/supplement.pdf`).

| Artifact | Path | Pages | SHA-256 |
|---|---|---:|---|
| **Frozen Paper 1 Candidate (`v2`)** | `paper/jomission_lansa_v2/main.pdf` | 13 | `41d535be717f2a4db975c8115b0257b6c31243fa2df3aaf9d9e970fca5c6467a` |
| **Frozen Supplement (`v2`)** | `paper/jomission_lansa_v2/supplement.pdf` | 3 | `8babc06f73afda144a296442430832bbc0b12997f75172f17a64381c380a8c93` |
| **Frozen Legacy Paper 1 (`b34caa5`)** | `paper/jomission_lansa/main.pdf` | — | `abb150e591655215baf69b32583e7332a62866cc5933d0305bbcc488a841d8f4` |

---

## 1. OCMA Critic Diversity, Independence & Complementarity Summary

Two orthogonal read-only referees evaluated the frozen candidate independently without shared context:

| Referee | Domain Focus | Score (/100) | Verdict | Distinct High-Signal Catches |
|---|---|---:|---|---|
| **Referee 1** (`86c9cf5c`) | Mathematical & Biophysical Rigor | **83 / 100** | `MINOR_REVISION` | `supplement.tex:60` missing quadratic $e\xi^2$ term; `main.tex:159` blending $r_0 \in \{0.08, 0.10, 0.12\}$~mm; $\ell_c^*$ linear secant disclosure; unreferenced SVD/DPI vs referenced LFP; unstated $g_{\mathrm{eff},0}=10\text{ nS}$ |
| **Referee 2** (`efb88b63`) | Systems Neuroscience, Empirical & Statistics | **83 / 100** | `MAJOR_REVISION` | **Fig. 3 (`fig_v2_cl1_t3_communication_and_residuals.png`) A–D panel/caption/text mismatch**; **Fig. 2A `50–150 Hz` vs text `40–100 Hz` gamma conflict**; `432` vs `324` ANOVA cell count; $n=8$ OLS power & `V3/PMD` exclusion rationale; `[OWNER_METADATA_PENDING]` |

---

## 2. Verbatim Referee 1 Report (`86c9cf5c` — Math & Biophysics, 83/100 `MINOR_REVISION`)

- **Rubric:** Scientific question `9/10`, Novelty `9/10`, Math & biophysical rigor `11/15`, Experimental design `13/15`, Results & evidence `13/15`, Robustness/controls `8/10`, Figures `8/10`, Narrative/clarity `8/10`, Reproducibility/refs `4/5` -> **`83/100`**.
- **Typed OCMA Relations:**
  - `Supports`: `lansa_identifiability_and_constraints.json:138-146` & `lansa_noise_and_identifiability.json:50-84` -> `main.tex:159`, `supplement.tex:27-30` ($\kappa(A_{\mathrm{LFP}})=535.82$, $\kappa(A_{\mathrm{CSD}})=14.86$, $\dim\ker=19$, $\|K_{\mathrm{LFP}}I\|_2=1.541\times 10^{-15}$).
  - `Supports`: `lansa_noise_and_identifiability.py:102-120` -> `supplement.tex:35-38` (orthogonal-projector DPI $P \preceq I$, $\mathrm{SNR}_{\mathrm{CSD,w}}/\mathrm{SNR}_{\mathrm{LFP,w}} \in [0.931643, 0.999961] \le 1$).
  - `Contradicts`: `supplement.tex:60` vs `lansa_t4_analytical.py:50-55` (`supplement.tex:60` omits quadratic $e\xi^2$ term in denominator norm; code implements exact derivative).
  - `Contradicts`: `main.tex:159` vs `lansa_identifiability_and_constraints.py:23,79` & `lansa_heterogeneity_and_coherence.py:84,88-94` (blends $r_0=0.10\text{ mm}$ discrete $[-0.10, +0.25]\text{ mm}$ with $\epsilon=0.08\text{ mm}$ `arsinh` $[-0.05, +0.25]\text{ mm}$ in one paragraph).
  - `Qualifies`: `lansa_noise_and_identifiability.py:123-129` -> `main.tex:28,159,180,201` ($\ell_c^* = 0.2005\text{ mm}$ is a 2-point linear secant interpolation between $0.20$ and $0.40\text{ mm}$).
  - `Qualifies`: `supplement.tex:60-62` vs `lansa_identifiability_and_constraints.py:175-176` (`z_hi = z_snk - 0.05` makes actual return span $L_{\mathrm{ap}} - 0.05\text{ mm}$ in `C0–C4`).
  - `DependsOn`: `main.tex:129,151` (`P-SST-1`) -> `prospective_analysis.py:418,444-455` (unstated $g_{\mathrm{eff},0}=10.0\text{ nS}, C_d=100.0\text{ pF}$).
  - `Supports`: `lansa_hierarchy_and_t4_bounds.json:2-214` -> `main.tex:157`, `supplement.tex:60, Table S2` ($0/12$ KKT ceiling).
- **Major Criticisms (preserved verbatim in substance):** (1) `supplement.tex:60` false simplified $r(\xi)$ formula; (2) $r_0 \in \{0.08, 0.10, 0.12\}\text{ mm}$ inconsistency blended in `main.tex:159`; (3) unreferenced point-source kernel in SVD/DPI vs referenced network LFP ($\eta^2 = 0.6485$).
- **Minor Criticisms:** (1) $\ell_c^*$ secant disclosure; (2) unnormalized channel count in raw SNR ($21$ vs $19$); (3) unstated $g_{\mathrm{eff},0}=10\text{ nS}, C_d=100\text{ pF}$ in `P-SST-1`; (4) $L_{\mathrm{ap}}-0.05\text{ mm}$ span labeling; (5) `[OWNER_METADATA_PENDING]`.

---

## 3. Verbatim Referee 2 Report (`efb88b63` — Neuroscience & Stats, 83/100 `MAJOR_REVISION`)

- **Rubric:** Scientific question `9/10`, Novelty `9/10`, Math & biophysical rigor `14/15`, Experimental design `13/15`, Results & evidence `12/15`, Robustness/controls `9/10`, Figures `7/10`, Narrative/clarity `7/10`, Reproducibility/refs `3/5` -> **`83/100`**.
- **Typed OCMA Relations:**
  - `Supports`: `node0c_factorial/summary.json:60-82` -> `main.tex:65`; `cl1_tier2_2comp/summary.json:31-35` & `cl1_tier2_decomp/decomp_summary.json:7-11` -> `main.tex:77`; `cl1_tier3_stage{1,2a,2b,2b_residuals}` -> `main.tex:82-96`; `lansa_hierarchy_and_t4_bounds.json` / `lansa_noise_and_identifiability.json` / `lansa_identifiability_and_constraints.json` -> `main.tex:157-161`, `supplement.tex:26-88`.
  - `Contradicts`: `fig_v2_cl1_t3_communication_and_residuals.png` (rendered A=Stages 1&2A, B=Stage 2B, C=Part A, D=Part B) vs `main.tex:84,86,91,96` (which cite B=Stage 2A, C=Stage 2B, D=Part A+B).
  - `Contradicts`: `fig_v2_forward_lfp_closure.png` Panel A legend (`gamma r_gm (50-150 Hz)`) vs `main.tex:28,32` (`40-100 Hz`).
  - `Qualifies`: `node0c_factorial/summary.json:26866-26875` & `fig_v2_forward_lfp_closure.png` Panel B (`432-Cell` ANOVA including `108` somatic controls) vs `main.tex:65` (`324` admissible dendritic cells).
  - `Qualifies`: `chen2023_summary.json:33-162` (`V4` `0.4068` coverage, `n=1` `monkey_f001`) -> `main.tex:119`; `lansa_heterogeneity_and_coherence.json:194-225` ($n=8$ OLS ~30% power) -> `main.tex:161`.
  - `DependsOn`: `main.tex:184-198` (`Table 3` working assumptions); `main.tex:20,209` (`[OWNER_METADATA_PENDING]`).
- **Major Criticisms:** (1) Fig. 3 A–D panel/caption/text misalignment; (2) `40-100 Hz` vs `50-150 Hz` gamma definition inconsistency; (3) $n=8$ OLS low-power framing & missing explicit exclusion of `V3` and `PMD` alongside `7A`; (4) `H_CL1_T3` $n=8$ exact sign-flip floor ($2^{-7}=0.0078125$) leaving Stage 2A `95% CI = [-0.331, +0.255]` reliant on biophysical admittance; (5) `[OWNER_METADATA_PENDING]` blocks.
- **Minor Criticisms:** (1) `432` vs `324` cell ANOVA & `O38S` ($\eta^2=0.7158$) omission; (2) `V4` partial coverage caveat in Fig. 4B; (3) ~390-word abstract & dense §2 notation; (4) `Table 1` internal status strings.

---

## 4. Structured Actor (Author) Response & Action Classification (Candidate Remains Frozen)

Per owner instruction, the candidate PDFs (`main.pdf` `41d535be...`, `supplement.pdf` `8babc06f...`) remain **frozen** for owner-side review; no post-review edits were made. Each criticism is classified below:

1. **Confirmed Production/Notation Defects in Frozen `v2` (Fixable in a `v2.1` Pre-Submission Patch if Authorized by Owner):**
   - **Fig. 3 panel/caption/text mapping (`main.tex:84,86,91,96`):** Confirmed — `fig_v2_cl1_t3_communication_and_residuals.png` groups Stages 1 & 2A in Panel A, Stage 2B in Panel B, Part A in Panel C, and Part B in Panel D. Trivial text/caption remap (zero re-simulation).
   - **Gamma band label (`main.tex:28,32` vs Fig. 2A):** Confirmed — `node0c` evaluates `50–150 Hz` (`r_gm`) whereas `main.tex:28,32` state `40–100 Hz`. Needs explicit per-layer band disclosure.
   - **`supplement.tex:60` coherence-envelope formula:** Confirmed — replace simplified linear-norm typo with exact quadratic-norm derivative matching `lansa_t4_analytical.py:50-55`.
   - **Parameter & method disclosures (`main.tex:65,129,151,159,161`):** Disclose $r_0 \in \{0.08, 0.10, 0.12\}\text{ mm}$ per sub-analysis, $\ell_c^*$ 2-point secant interpolation, `g_eff,0 = 10 nS / C_d = 100 pF` for `P-SST-1`, `432`-cell ANOVA vs `324` dendritic subset, `V3/PMD` + `7A` exclusion in `n=8` OLS (~30% power), and `n=8` sign-flip floor in Stage 2A.
2. **Unresolved Scientific & Epistemic Boundaries (Preserved Open, Not Claimed Solved):**
   - Isotropic volume conduction ($\sigma = 0.30\text{ S/m}$) & unreferenced SVD/DPI vs referenced network LFP.
   - Uniform effective synaptic delay (`OPEN-80`; AdEx2Comp omits $1$–$3\text{ ms}$ axonal delays).
   - `n=1` laminar Stereo-seq (`monkey_f001`, `V4` `0.4068` coverage) and `n=8` cross-area OLS power.
   - Nonlinear 3-compartment `H_CL1_T4` refitting (strictly held for Paper 2, `OPEN-82`).
3. **Owner-Reserved Decisions (`OPEN-81`):**
   - Authorize superseding frozen `paper/jomission_lansa/main.pdf` (`abb150e5...`), optionally authorize a `v2.1` errata/cleanup pass on the 4 confirmed production/notation items above, and supply `[OWNER_METADATA_PENDING]` (`main.tex:19-20, 209`; `supplement.tex:14-15`).

---

## 5. Review & Computational Cost Accounting

- **Candidate Build & Verifier:** `build_lansa_v2_supplement.py` + LaTeX builds + `VERIFY_LANSA_V2_M3_PASS` (`< 30 s` CPU, zero simulations).
- **Independent Deep Peer Review:** 2 orthogonal `research` subagents (`86c9cf5c`, `efb88b63`, read-only audit against sealed JSONs, scripts, and PDFs).
