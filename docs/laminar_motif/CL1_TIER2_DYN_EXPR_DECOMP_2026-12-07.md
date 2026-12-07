# CL1 Tier 2 Zero-New-Simulation Dynamics vs Spatial Expression Decomposition (2026-12-07)

**Frozen Primary Outcome Preserved:** `CL1_T2_NULL_OR_UNREPLICATED` (`0` recovery cells; `0` of `m = 4` frozen primary `D × T` interaction contrasts Holm-significant in both splits; `burst_duty = 0.0` across all 64 runs under the pre-sealed `6 SD` `Q00` threshold, which is a threshold floor and **not** equivalence).  
**Inference Tier:** `SECONDARY_DESCRIPTIVE` — zero new spiking simulations (`64` existing `.npz` trajectories from `outputs/lansa_cl1_tier2/`).  
**Physical-Validity Verdict:** Algebraically exact (`max_algebraic_err = 1.110e-16`), **not** a physically realizable causal separation (`physically_separable_causal_claim = false`). The `(I_dyn, H_expr)` swap is a bounded counterfactual sensitivity diagnostic because `I_dyn` and `H_expr` are coupled through closed-loop driving-force shifts (`V_d` vs `V_s`), state-dependent dendritic shunting (`|Z_sd(10 Hz)|` shifts `2.25×`–`2.27×`), and recurrent firing-rate attractor changes.

---

## 1. Provenance, Gates & Figure

- **Script & Receipt:** `scripts/lansa_cl1_tier2_decomp.py` → `results/lansa_nulls/cl1_tier2_decomp/decomp_summary.json` (`schema = jomission.cl1_tier2_decomp.v1`).
- **Figure:** `results/viz/lansa_cl1_tier2/fig4_tier2_dyn_vs_expr_decomp.png` (`fig4_text_overlaps = 0`).
- **Integrity Gates:** `max_kirchhoff_err = 3.360e-13`, `max_algebraic_err = 1.110e-16`, `max_decomp_rel_err = 2.117e-15`, `max_block6_rel_err = 1.100e-15`, `all_ok = true`.

---

## 2. 2×2 Counterfactual `(I_dyn, H_expr)` Shapley & Path Decomposition (`gt200`, `drive_avg`, Secondary Descriptive)

Evaluating `(I_0, I_1)` from `T0_dend` (`Q00/Q10`) and `T1_soma` (`Q01/Q11`) against locked Hagen 2016 kernels `H_0` (`distal_apical` SST) and `H_1` (`somatic` SST):

| Observable (`gt200`) | Split | `F(I_0, H_0)` | `F(I_1, H_1)` | `Delta_tot` | `Shapley_Dyn (I_dyn)` (`p_perm`) | `Shapley_Expr (H_expr)` (`p_perm`) | `Delta_path` (`p_perm`) |
|---|---|---:|---:|---:|---:|---:|---:|
| `r_ab` | Discovery (`s1..8`) | `-0.6074` | `-0.0558` | `+0.5516` | `+0.2441` (`0.0078125`) | `+0.3075` (`0.0078125`) | `-0.1640` (`0.0078125`) |
| `r_ab` | Confirmation (`s9..16`) | `-0.6028` | `-0.0504` | `+0.5525` | `+0.2277` (`0.0078125`) | `+0.3248` (`0.0078125`) | `-0.1703` (`0.0078125`) |
| `r_gm` | Discovery (`s1..8`) | `+0.5075` | `+0.3826` | `-0.1249` | `-0.0240` (`0.0078125`) | `-0.1009` (`0.0078125`) | `+0.1152` (`0.0078125`) |
| `r_gm` | Confirmation (`s9..16`) | `+0.5059` | `+0.3828` | `-0.1231` | `-0.0196` (`0.0078125`) | `-0.1034` (`0.0078125`) | `+0.1173` (`0.0078125`) |
| `P_D / P_S` (`10–30 Hz`) | Discovery (`s1..8`) | `+0.4669` | `+0.7980` | `+0.3311` | `+0.0527` (`0.0078125`) | `+0.2784` (`0.0078125`) | `-0.0331` (`0.171875`) |
| `P_D / P_S` (`10–30 Hz`) | Confirmation (`s9..16`) | `+0.5206` | `+0.7973` | `+0.2767` | `+0.0138` (`0.7421875`) | `+0.2629` (`0.0078125`) | `-0.0138` (`0.578125`) |

- **Observation (bounded sensitivity):** Under the Shapley split, both `H_expr` (`+0.3075` Disc / `+0.3248` Conf) and `I_dyn` (`+0.2441` / `+0.2277`) contribute positively to the `r_ab` shift (`+0.5516` / `+0.5525`), whereas `P_D / P_S` shifts almost entirely via `H_expr` (`+0.2784` / `+0.2629`), and `r_gm` drops primarily via `H_expr` (`-0.1009` / `-0.1034`) with strong path-interaction cancellation (`Delta_path = +0.1152` / `+0.1173`).

---

## 3. Within-Trajectory Attribution (Fixed Kernel, `gt200`)

- **Inter-module coherence removal (`zero_inter_module`):**
  - `Q00` at `H_0`: `r_ab` shifts `-0.6099 -> -0.6055` (Disc, `delta = +0.0044`) and `-0.6051 -> -0.6039` (Conf, `delta = +0.0012`).
  - `Q01` at `H_1`: `r_ab` shifts `-0.0497 -> -0.0519` (Disc) and `-0.0457 -> -0.0516` (Conf, `delta = -0.0059`).
  - Inter-module cross-spectra account for `< 0.006` of `r_ab` in both arms.
- **Counterfactual receptor masking (`SST_only` vs `AMPA_PV_only`):**
  - `Q00` at `H_0`: `r_ab` is `-0.5246` (Disc) with `SST_only` vs `-0.2760` with `AMPA_PV_only` (both negative; full `-0.6099`).
  - `Q01` at `H_1`: `r_ab` is `+0.1416` (Disc) / `+0.1441` (Conf) with `SST_only` vs `-0.0590` (Disc) / `-0.0580` (Conf) with `AMPA_PV_only`.

---

## 4. Physical-Validity Audit (Why Causal Separation Fails)

1. **Non-additive path dependence (`|Delta_path| / |Delta_tot|` in `D0`, `gt200`):** `0.2942` (Disc) / `0.3047` (Conf) for `r_ab`, and **`0.9333` (Disc) / `0.9371` (Conf)** for `r_gm`, vs `0.0241` / `0.0218` for `P_D / P_S`.
2. **Compartmental driving-force mismatch:** Hypothetically moving `Q00` `g_SST` from `V_d` to `V_s` at fixed conductance shifts per-cell `I_SST` by **`-345.77 pA`** (Disc) / **`-347.28 pA`** (Conf); moving `Q01` `g_SST` to `V_d` shifts `I_SST` by **`-157.83 pA`** (Disc) / **`-151.76 pA`** (Conf).
3. **State-dependent shunting mismatch:** Fixed passive `H_expr` ignores endogenous dendritic shunting: realized `|Z_sd(10 Hz)|` in `D_E` shifts **`2.250×`** (`6.044 -> 13.594 MOhm`, Disc) and **`2.274×`** (`6.039 -> 13.729 MOhm`, Conf) between `Q00` and `Q01`.
4. **Recurrent attractor shift:** `D_E / S_E` firing-rate ratio drops from `3.925` (`Q00`) to `2.521` (`Q01`) in Discovery (`3.924 -> 2.495` in Confirmation).
