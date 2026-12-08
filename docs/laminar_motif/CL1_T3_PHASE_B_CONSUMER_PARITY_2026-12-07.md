# JaxFNE Phase B Consumer Parity & Pre-Migration Qualification (2026-12-07)

**Status:** `CONSUMER_PARITY_VERIFIED / PRE_MIGRATION_RECONCILIATION_RECORDED` (zero edits to JaxFNE; zero large-scale simulations).  
**Provenance:** `Phase B` isolated branch `_temp_adex2comp_phase_a@ddeca0a9ecc6cb43f9caa02c694d196cf9504ae8` (with JaxFNE session's live uncommitted OCMA `I_ax_solved` patch in `emitters_adex2comp.py`, untouched by `jomission`) vs `Tier 2` runtime `_temp_cl1_adex2comp@c572d5b757e073af628f590f73fae6a4616697fc`.  
**Script & Receipt:** `scripts/lansa_cl1_t3_phase_b_parity.py` → `results/lansa_nulls/cl1_tier3_prep/phase_b_consumer_parity.json` (`gates.all_ok = true`).

---

## 1. End-to-End Phase B API Consumer Parity (`N = 12` `S/M/D` Micro-Network, `120` Steps)

Using `ddeca0a9`'s official `Configuration.emitter(family="adex2comp")` + `target_compartment="soma"/"dendrite"` + `Simulation(..., axial_source_mode="i_ax_solved")` + `model.simulate(sim)`:
- **Spikes exercised:** `total_spikes = 9`, `has_V_d = true`, `has_I_ax_solved = true`, `sources_equals_I_ax_solved = true` (`0.0` diff).
- **`model.simulate` vs direct `simulate_adex2comp`:** `0.0` `max_abs_diff` across `spikes`, `V_m`, `V_d`, and `I_ax_solved`.
- **Historical `Tier 2` (`c572d5b7`) vs `Phase B` (`ddeca0a9`) on matched `receptor_comp = (1, 0, 1)`:** `0.0` `max_abs_diff` across `spikes`, `V_s_mV`, and `V_d_mV`.

---

## 2. OCMA Stiff-Coupling `I_ax_solved` Algebraic Correction Audit

Comparing naive `gc * (Vd_solved - Vs_solved)` vs OCMA's cancellation-free algebraic identity `gc * (a11 * b_d - a22 * b_s) / det` (live in `_jaxfne_adex2comp_phase_a` working tree) in `float32` against exact `float64` (including `I_exp`, `V_s = V_d = -65.0 mV`, `C_s = C_d = 100 pF`, `g_{L,s} = g_{L,d} = 5 nS`):

| `g_c` (`nS`) | `I_ax` (`f64`, `pA`) | Naive `f32` Abs Err (`pA`) | Naive `f32` Rel Err | OCMA Alg `f32` Abs Err (`pA`) | OCMA Alg `f32` Rel Err |
|---:|---:|---:|---:|---:|---:|
| `20` (LANSA) | `-6.381368` | `9.753e-6` | `1.528e-6` | `7.379e-7` | `1.156e-7` |
| `1000` | `-111.199194` | `7.689e-4` | `6.915e-6` | `1.359e-5` | `1.222e-7` |
| `1,000,000` | `-167.186960` | `0.6597` | `3.946e-3` | `9.295e-6` | `5.560e-8` |

- **Consumer conclusion:** At `g_c = 20 nS`, OCMA's algebraic correction differs from naive `gc * (Vd_solved - Vs_solved)` by only `9.753e-6 pA` (`1.528e-6` rel err), confirming **zero material alteration** of intended LANSA consumer behavior while eliminating `float32` subtractive cancellation in stiff regimes (`>70,000×` error reduction at `g_c = 10^6 nS`, eliminating the `2.837%` cancellation at `C_s = C_d = 200 pF, g_c = 10^6 nS` documented in OCMA's audit).

---

## 3. `gL_exp_nS` Semantic Reconciliation

At `alpha_soma = 0.5`, `Delta_T = 2.0 mV`, `g_c = 10^6 nS`, `I_ext = 250 pA` (`2.0 s`):
- **1-comp `AdEx` baseline:** `9` spikes.
- **`gL_exp_nS = gLs + gLd = 10.0 nS` (`c572d5b7` & `ddeca0a9` code default):** `9` spikes (**exact isopotential reduction**).
- **`gL_exp_nS = gLs = 5.0 nS` (`adex2comp_design_spec.md:43` prose):** `7` spikes (breaks `g_c -> inf` reduction via an analytical effective threshold shift of `Delta_T * ln(2) = 1.3863 mV`).
- **Pre-migration requirement:** Update `adex2comp_design_spec.md:43` prose from `g_{L,s,i}` to `g_{L,\mathrm{exp},i} = g_{L,s,i} + g_{L,d,i}` (code semantics are correct and must not be changed to `g_{L,s}`).
