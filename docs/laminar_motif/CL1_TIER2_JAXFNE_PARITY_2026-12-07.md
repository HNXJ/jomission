# CL1 Tier 2 Runtime vs Canonical JaxFNE Phase A Targeted Parity (2026-12-07)

**Verdict / Rerun Recommendation:** `NO_RERUN_NEEDED` — In the Tier 2 execution regime (`matched_partition`, `ext_delay_steps = 20` from `caminos_e0.DELAY_MS = 2.0 ms`, `dt_ms = 0.1 ms`, `ext_comp = 0`, `receptor_comp`, `step_order = "default"`, `decay = "exp"`), the Tier 2 runtime (`_temp_cl1_adex2comp@c572d5b757e073af628f590f73fae6a4616697fc`) and the canonical Phase A kernel (`_temp_adex2comp_phase_a@db690e40ed9d711db8f0458b5a89bb02d0b42cba`) achieve **exact `0.0` bitwise parity** across `float32` and `float64` (`20` spikes exercised, `0.0` `max_abs_diff` across all 10 trajectory and streaming fields).

---

## 1. Provenance & Verification Scope

- **Tier 2 runtime:** `/mnt/d/repos/_work/_temp_jaxfne_adex2comp/jaxfne/emitters_adex2comp.py` (`c572d5b757e073af628f590f73fae6a4616697fc`).
- **Canonical Phase A kernel:** `/mnt/e/repos/_jaxfne_adex2comp_phase_a/jaxfne/emitters_adex2comp.py` (`db690e40ed9d711db8f0458b5a89bb02d0b42cba`).
- **Parity script & receipt:** `scripts/lansa_cl1_tier2_jaxfne_parity.py` → `results/lansa_nulls/cl1_tier2_parity/parity_summary.json` (`zero_new_biological_simulations = true`, deterministic `N = 4` mixed `E/PV/SOM` micro-kernel tests, `120` steps).

---

## 2. Tier 2 Regime Parity (`T0_dend = (1, 0, 1)` & `T1_soma = (1, 0, 0)`, `float32` & `float64`)

| Condition | Spikes Diff | `V_s_mV` Diff | `V_d_mV` Diff | `v_s/d_mean_mV` Diff | `g_mean_nS` / `gv_mean` Diff | `i_syn_sum_pA` Diff | `i_ax_raw/active_sum_pA` Diff |
|---|---:|---:|---:|---:|---:|---:|---:|
| `float32_T0_dend` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` |
| `float32_T1_soma` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` |
| `float64_T0_dend` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` |
| `float64_T1_soma` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` | `0.0` |

**Production receipt immunity (`n = 64`):** All `64` production `.json` receipts in `outputs/lansa_cl1_tier2/` used `dt_ms = 0.1`, `ext_comp = 0`, `jaxfne_sha = c572d5b757e073af628f590f73fae6a4616697fc`, and `caminos_e0.DELAY_MS = 2.0 ms` (`tier2_ext_delay_steps = 20 >= 1`), so `all_64_runs_immune_to_d0_bug = true`.

---

## 3. Consequential Differences Identified for JaxFNE Phase B

1. **Same-step Poisson drive (`ext_delay_steps = 0`):**
   - `c572d5b7` generated `extc` after `adex2comp_step`, leaving step `0` unperturbed (`step0 max |dV_s| = 8.16e-4 mV` from leak only) vs `db690e40` (`step0 max |dV_s| = 1.122 mV`; `max |V_s diff| = 3.445 mV`).
   - **Impact on Tier 2:** **NONE** (`ext_delay_steps = 20`).
2. **Spike-step axial current (`I_ax_solved` vs `I_ax_raw`):**
   - On spiking steps (`probe_spikes = 5`), `max |I_ax_solved - I_ax_raw| = 574.275 pA`.
   - **Impact on Tier 2:** **NONE** for forward LFP (Tier 2 forward LFP used `i_syn_sum_pA`, not `I_ax`, and `summary.json` explicitly separated `i_ax_raw` vs `i_ax_active`). **Action for Phase B:** `Signals.sources` must use `I_ax_solved` (`KCL`-conserving) rather than `I_ax_raw`.
3. **Per-edge compartment routing (`edge_compartment`):**
   - `db690e40` supports per-edge `edge_compartment` (`0/1`), enabling `FF` vs `FB` `AMPA` compartmental separation without duplicating receptor types; `c572d5b7` only supported per-receptor `receptor_comp`.
4. **Spec-vs-code `gL_exp_nS` reconciliation (`JaxFNE Phase B` action item):**
   - Both `c572d5b7` and `db690e40` (`make_adex2comp_matched_params` and `make_adex2comp_explicit_params(..., gL_exp_nS=None)`) set `gL_exp_nS = gLs + gLd`, whereas `adex2comp_design_spec.md:43` prose writes `g_{L,s,i}`. Reconcile this in JaxFNE Phase B before wiring `_construct_adex2comp.py`.
5. **Fail-closed validation (`db690e40`):**
   - Refuses silent compartment defaults (`alpha_soma=None`/`g_c_nS=None` with `AdExParams`), refuses `step_order='brian2'` with `ext_delay_steps=0`, and enforces `decay='euler'` `tau > dt_ms`.
