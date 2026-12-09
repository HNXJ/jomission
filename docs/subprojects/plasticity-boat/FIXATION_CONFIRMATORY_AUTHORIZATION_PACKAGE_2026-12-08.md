# Fixation Confirmatory Execution Authorization Package (`D-FIX-1..4`, 2026-12-09)

**Status:** `STAGE_0_DEV_CALIBRATED (seed 2025) / AWAITING_OWNER_SIGNATURE_FOR_STAGE_1_2` · **Held-out `seed 2026`:** `LOCKED`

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
- **Measured GPU Compute Requirement:** Steady median `42.79 s/episode` (`1126.9 s` total for `20` `P1` starts on RTX A4000, `150` intervals = `3.0 s` each); an `8`-arm × `20`-start battery (`160` `150`-interval episodes) projects `6,846 s` (`~1.90 h`) per stage (`~3.80 h` total for Stages 1 + 2; `+0.48 h` per stage if `P1/N1` are re-run, and scaling proportionally if `500`-interval `10.0 s` rollouts are used).

---

## 3. Experimental Arms, Distinct Estimands, Acceptance Criteria & Stopping Rules

- **Exact Arms (`n = 20` starts each, `m = 7` Holm contrasts vs. `S4`, `alpha = 0.05`):**
  1. `S1_static` (no plasticity baseline) · 2. `S2_uncentered_hebbian` (drift control) · 3. `S3_rpe_centered` (no homeostasis) · 4. `S4_rpe_homeostatic` (`tau_e = 0.40 s`, engaged homeostasis, primary arm) · 5. `S5_fast_stdp_20ms` (`tau_e = 0.02 s` lag-mismatch control) · 6. `S6_case1_unsigned` (symmetry null) · 7. `S7_case3_scalar` (scalar null) · 8. `Case3_active_probe` (finite-memory symmetry-breaking arm) + `P1`/`N1` controls.
- **Distinct Primary Estimands (never conflated):**
  1. `kp_eff_restoring` (learned antisymmetric restoring gain) · 2. `acquisition_rate` (fraction reaching `r <= 1.0`) · 3. `mean_occupancy` (fraction of active steps inside `r <= 1.0`) · 4. `10 s` right-censored Kaplan–Meier `RMST`.
- **Prospective Plasticity–Stability Prediction (`F-FIX-PHASE-1..3`):** Fast `tau_e = 0.02 s` remains behaviorally degraded (`acq < 0.50, occ < 0.25`) even if delayed RPE correlations inflate raw `kp_eff`; positive `kp_eff` can occur without dwell near `tau_max(kp_eff, 0, beta)` (shifted by cortical `k_d > 0`); sustained fixation peaks inside the joint lag-bridging and delay-stable window before collapsing at `tau_e >= 2.0 s`.
- **Acceptance Criteria & Stopping Rules:** Paired sign-flip permutation + Holm (`B = 10,000` confirmatory resamples), `R1–R4` pass, `N1 = 0/20`, `cap_engagement_fraction > 0.15` (without over-tight suppression), and `V0–V3` artifacts. **STOP** immediately if `R1–R4` fail, `N1 > 0/20`, `git_head` is missing, or Stage 1 fails—do not unlock `seed 2026`. Stage 2 runs `seed 2026` once on `dev_starts_2025` with a strict null-publication commitment.
