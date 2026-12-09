# Fixation Confirmatory Execution Authorization Package (`D-FIX-1..4`, 2026-12-09)

**Status:** `STAGE_1_DEV_QUALIFICATION_EXECUTED (seed 2025) / SEED_2026_LOCKED_PENDING_OWNER_REVIEW` · **Held-out `seed 2026`:** `LOCKED`

---

## 1. Consolidated Owner Decision Table (`OPEN-83`: `D-FIX-1..4`)

| ID | Decision | Recommended Choice | Unblocks |
|---|---|---|---|
| `D-FIX-1` | Programme scope | Unified 2-stage paper: Stage A (`Case 2/1/3`, `P1/N1`) + Stage B (`S1–S7` + active-probe `Case 3`) | Freezes multi-area & active-probe scope |
| `D-FIX-2` | Calibration & engine | Retire `dev100` (`g_d=24.0`); adopt calibrated `g_d*=2.0` + opponent mean decoder; pin `JaxFNE 0.5.13` (`8e601272`) | Unblocks `R1–R4` & `S4–S7` HDP rules |
| `D-FIX-3` | Plant & timing | Freeze `restoring_k = 0.0`, `beta = 0.5`, `active_duration_s = 1.0 s`, `iti_ms = 2000.0` | Locks confound-free `N1` & `Case 1/3` controls |
| `D-FIX-4` | Two-gate lock | Require Stage 1 (`dev_starts_2025`, `seed 2025`) pass before unlocking single-shot `seed 2026` | Protects held-out `seed 2026` purity |

---

## 2. Stage 0 Development Calibration Receipt (`seed 2025` ONLY, `JaxFNE 0.5.13`)

- **Resting/Responsiveness (`R1–R4`):** At `g_d = 24.0`, `dev-100` fails (`R2 E = 250.0 Hz`, `R4 max = 325.0 Hz`). Calibrated `g_d* = 2.0` passes all four gates (`R1 = 0.0 Hz`, `R2 E = 41.69 Hz`, `R3 diff = 46.0 Hz`, `R4 max = 55.58 Hz <= 100 Hz`), with `V0` schematic & `V1` 1 s raster verified.
- **Closed-Loop `dev_starts_2025` (`n = 20`, `k = 0.0`, `beta = 0.5`, `150` intervals):** `P1` achieves `1.00` (`20/20`) acquisition (`mean_min_r = 0.3251`, `mean_occupancy_tail = 0.2167`) vs. `N1` zero-action `0.00` (`0/20`, `mean_final_r = 5.0000`).
- **Measured GPU Compute Requirement:** Stage 0 eager `stimulus_schedule` median `42.79 s/episode` (`1126.9 s` total for `20` `P1` starts). Replacing eager per-interval `stimulus_schedule` with bit-identical `jax.jit(simulate_lif_edge)` (`max_spike_diff = 0`) cut `500`-interval (`10.0 s`) evaluation to `~1.55 s/episode`, executing the entire `10`-arm Stage 1b `seed 2025` qualification (`7` × `120` train eps + `10` × `20` `10 s` eval eps) in **`854.14 s` (`14.24 min`)** on RTX A4000 (`783.0 s` for Stage 1a diagnostic).

---

## 2b. Stage 1 Development Qualification Receipt (`seed 2025` ONLY, `results/fixation_boat/stage1_dev_qualification_2025.json`)

- **Stage 1a (`k_v = 0.0, eta = 1.80`, `783.0 s` GPU) Diagnostic:** `S4` learned positive gain (`kp_eff = +0.2387 > S5 +0.1204 > S3 +0.0182 > S1 0.0 > S2 -1.6464`), but omitting `-k_v v_t` decoder damping left `S4` at `acq=0.10, sust=0.00, cap=0.079`, and open-loop `Case 3` probing yielded `acq=0.00`.
- **Stage 1b (`k_v = 1.2, eta = 4.50`, `854.14 s` GPU, `10.0 s` eval, `dev_starts_2025` `n = 20`):**
  - `P1`: `acq=1.00`, `sust=1.00`, `occ=0.306`, `esc|acq=0.00`, `RMST=10.00 s` (`31.26 s` GPU).
  - `N1_zero_action`: `acq=0.00`, `sust=0.00`, `occ=0.000`, `RMST=0.00 s` (`29.01 s` GPU).
  - `S4_rpe_homeostatic` (primary): `kp_eff=+0.6259`, `cap=0.066` (`< 0.15`), `acq=0.50`, `sust=0.40`, `occ=0.111`, `esc|acq=0.20`, `rec|esc=0.00`, `RMST=4.311 s` (`58.49 s` train + `30.55 s` eval).
  - `S3_rpe_centered`: `kp_eff=+1.9617` (overshoot), `acq=0.45`, `sust=0.25`, `occ=0.063`, `esc|acq=0.556`, `rec|esc=0.40`, `RMST=2.698 s`.
  - `S5_fast_stdp_20ms`: `kp_eff=+0.3481`, `acq=0.15`, `sust=0.10`, `occ=0.026`, `esc|acq=0.333`, `RMST=1.492 s`.
  - `S1_static`: `kp_eff=0.0000`, `acq=0.00`, `sust=0.00`, `occ=0.000`, `RMST=0.00 s`.
  - `S2_uncentered_hebbian`: `kp_eff=+0.5038`, `acq=0.05`, `sust=0.00`, `occ=0.003`, `esc|acq=1.00`, `RMST=0.134 s`.
  - `S6_case1_unsigned`: `kp_eff=0.0000`, `acq=0.10`, `sust=0.10` (`2/20` quadrant-aligned), `occ=0.020`, `esc|acq=0.00`, `RMST=1.000 s`.
  - `S7_case3_scalar`: `kp_eff=0.0000`, `acq=0.05`, `sust=0.00`, `occ=0.005`, `esc|acq=1.00`, `RMST=0.194 s`.
  - `Case3_active_probe`: `acq=0.05`, `sust=0.00`, `occ=0.003`, `esc|acq=1.00`, `RMST=0.173 s` (`p_holm=1.0` vs `S7`).
- **Inference & Gate Status:** `S4` beats `S1, S2, S7` on `occupancy` (`p_holm = 0.0189, 0.0189, 0.0235`) and `RMST` (`p_holm = 0.0189, 0.0189, 0.0235`), while `S4 vs S3/S5/S6` are `p_holm = 0.1004` (`n=20`), `cap = 0.066 < 0.15`, and `Case3_active_probe` is `0.05` — **`seed 2026` stays LOCKED** under `D-FIX-4` pending owner review of `OPEN-83`.

---

## 2c. Stage 1 Mechanistic Dissection (`seed 2025` ONLY, `results/fixation_boat/stage1_mechanistic_dissection_2025.json`, `1,887.57 s` GPU)

- **Why `S4` beats `S3` (`2x2` Counterfactual + Spiking Jacobian):** `S3` develops `2.76x` higher rotational curl (`1.081` vs `0.391`), `30.8%` actuator clipping (vs `0.78%`), `30.9%` firing `>100 Hz` (vs `0.0%`), and `18.75%` weight pinning at `3.0`. Scaling `S3` down to `S4`'s gain fails (`acq=0.20, sust=0.20, occ=0.042`), whereas symmetrizing off-diagonal weights (`S3_sym`, `S4_sym`) lifts BOTH to `acq=1.00, sust=1.00` (`occ=0.306, 0.281`).
- **Learned Control vs. External `k_v` Damping:** At `k_v=0.0`, `P1`, `S4_raw`, and `S3_raw` all collapse to `sust=0.00`. Training at `k_v=0.0` strictly yields `kp=0.2247, sust=0.35, occ=0.045` (`S4_pos_only_kv0`) and destabilizing `kd=-0.3438, acq=0.00` (`S4_neural_vel_kv0`). Thus, three-factor spiking plasticity learns restoring position gain within an engineered `-k_v v_t` decoder rather than autonomous velocity-damped stabilization.

---

## 3. Experimental Arms, Distinct Estimands, Acceptance Criteria & Stopping Rules

- **Exact Arms (`n = 20` starts each, `m = 7` Holm contrasts vs. `S4`, `alpha = 0.05`):**
  1. `S1_static` (no plasticity baseline) · 2. `S2_uncentered_hebbian` (drift control) · 3. `S3_rpe_centered` (no homeostasis) · 4. `S4_rpe_homeostatic` (`tau_e = 0.40 s`, engaged homeostasis, primary arm) · 5. `S5_fast_stdp_20ms` (`tau_e = 0.02 s` lag-mismatch control) · 6. `S6_case1_unsigned` (symmetry null) · 7. `S7_case3_scalar` (scalar null) · 8. `Case3_active_probe` (finite-memory symmetry-breaking arm) + `P1`/`N1` controls.
- **Distinct Primary Estimands (never conflated):**
  1. `kp_eff_restoring` (learned antisymmetric restoring gain) · 2. `acquisition_rate` (fraction reaching `r <= 1.0`) · 3. `mean_occupancy` (fraction of active steps inside `r <= 1.0`) · 4. `10 s` right-censored Kaplan–Meier `RMST`.
- **Prospective Plasticity–Stability Prediction (`F-FIX-PHASE-1..3`):** Fast `tau_e = 0.02 s` remains behaviorally degraded (`acq < 0.50, occ < 0.25`) even if delayed RPE correlations inflate raw `kp_eff`; positive `kp_eff` can occur without dwell near `tau_max(kp_eff, 0, beta)` (shifted by cortical `k_d > 0`); sustained fixation peaks inside the joint lag-bridging and delay-stable window before collapsing at `tau_e >= 2.0 s`.
- **Acceptance Criteria & Stopping Rules:** Paired sign-flip permutation + Holm (`B = 10,000` confirmatory resamples), `R1–R4` pass, `N1 = 0/20`, `cap_engagement_fraction > 0.15` (without over-tight suppression), and `V0–V3` artifacts. **STOP** immediately if `R1–R4` fail, `N1 > 0/20`, `git_head` is missing, or Stage 1 fails—do not unlock `seed 2026`. Stage 2 runs `seed 2026` once on `dev_starts_2025` with a strict null-publication commitment.
