# Fixation Confirmatory Execution Authorization Package (2026-12-08)

**Status:** `AWAITING_SINGLE_OWNER_SIGNATURE` · **Held-out `seed 2026`:** `LOCKED` · **Zero new spiking simulations executed.**

---

## 1. Consolidated Owner Decision Table (`OPEN-83`: `D-FIX-1..4`)

| ID | Decision | Recommended Choice | Scope & Unblocking Consequence |
|---|---|---|---|
| `D-FIX-1` | Programme scope | Unified 2-stage paper (Stage A `Case 2/1/3` + Stage B `S1–S7` + active-probe `Case 3`) | Freezes multi-area (`V1 -> V4 -> LIPd -> 8Ad -> 46d`) & active-probe scope |
| `D-FIX-2` | Calibration & engine | Retire `dev100`; calibrate `g_d` + opponent mean decoder; pin `JaxFNE >= 0.5.13` | Unblocks `R1–R4` resting gates & `S4–S7` HDP rules |
| `D-FIX-3` | Plant & timing | Freeze `restoring_k = 0.0`, `beta = 0.5`, `active_duration_s = 1.0 s`, `iti_ms = 2000.0` | Locks confound-free `N1` & `Case 1/3` symmetry controls |
| `D-FIX-4` | Two-gate lock | Require `dev_starts_2025` + `V0/V1` pass before unlocking single-shot `seed 2026` | Preserves held-out `seed 2026` statistical purity |

**Single-Signature Owner Sign-Off:** Approving `D-FIX-1..4` authorizes **only** the 3-stage pipeline below under the locked falsifiers, statistical protocol, and STOP rules.

---

## 2. Locked Pre-Execution Parameters, Randomization & Falsifiers

- **Closed-loop plant & decoding:** `dt = 0.02 s`, `restoring_k = 0.0`, `beta = 0.5 s^-1`, `u_max = 6.0`, `[-10, 10]^2` workspace, `r_acq = 1.0`, `active_duration_s = 1.0 s`, `iti_ms = 2000.0`, opponent mean decoder.
- **Eligibility & homeostasis:** Nominal `tau_e = 0.40–0.80 s` (matching analytical trace optimum `tau_e** = 0.5656 s` at `tau_loop = 0.06 s` and reduced behavioral peak `0.80 s`, distinct from `0.04 s` gain peak). Engaged row-norm homeostasis invariant (`cap_engagement_fraction > 0.15` without over-tight suppression; calibrated at `w_row_cap = 0.60` in the `4x4` rate proxy and scaled to spiking `JaxFNE` weight norms in Stage 0).
- **Statistical inference (design-based exchangeability):** Paired randomization on `dev_starts_2025` (`n = 20`, `m = 7` Holm contrasts, `alpha = 0.05`) using exact/MC paired sign-flip permutation + Holm (`B = 10,000` confirmatory resamples, Phipson–Smyth `+1` floor `0.0007`), reporting `RMST` over `10 s` alongside `acquisition_rate`, `mean_occupancy`, and `kp_eff_restoring` as distinct outcomes.
- **Locked Pre-Execution Falsifiers:**
  - `F-FIX-LEARN-1`: Uncentered positive Hebbian (`S2`) induces drift (`kp_eff <= 0`) without restoring gain.
  - `F-FIX-LEARN-2`: RPE-centered + engaged homeostasis (`S4`, `tau_e = 0.40 s`) outperforms `S1/S2`.
  - `F-FIX-LEARN-3`: Fast STDP (`S5`, `tau_e = 0.02 s`) degrades learning relative to lag-matched `S4`.
  - `F-FIX-LEARN-4`: Memoryless `Case 1` (`S6`) and `Case 3` (`S7`) yield zero directional restoring gain.
  - `F-FIX-PHASE-1..3`: At fast `tau_e = 0.02 s`, acquisition/occupancy remain degraded (`acq < 0.50, occ < 0.25`) even if delayed RPE correlations inflate raw `kp_eff`; positive `kp_eff` can occur without dwell when off-diagonal terms dominate or `tau_loop` approaches `tau_max(kp_eff, 0, beta)`; behavioral acquisition/occupancy peaks inside the joint lag-bridging and delay-stable window before collapsing at `tau_e >= 2.0 s` due to ITI bleed-through.

---

## 3. Shortest Defensible 3-Stage Execution & Publication Path

1. **Stage 0 — Resting & Decoder Calibration (`seed 2025` family only):** Implement `S1–S7` + active-probe `Case 3` on `JaxFNE >= 0.5.13`; generate `V0` schematic & `V1` 1 s raster; pass `R1–R4` resting gates (`R2` E mean `< 30 Hz`, `R4` max `< 80 Hz`, `100%` `git_head` provenance).
2. **Stage 1 — Development Qualification (`dev_starts_2025`, `seed 2025` family):** Execute `P1/N1` + `S1–S7` (`n = 20`), verify `MDE_80 <= 0.1852` and engaged homeostasis (`cap_engagement_fraction > 0.15`), seal receipts, and generate `V2` raster.
3. **Stage 2 — Single-Shot Confirmatory Run (`seed 2026`) & Submission:** Unlock `seed 2026` **once** only after Stages 0–1 pass; run frozen `S1–S7` contrast battery on the fixed `20` radial start positions (`dev_starts_2025`) with fresh `seed 2026` network/noise realization + `V3` atlas; integrate into `paper/jomission_fixation_v1/main.tex` regardless of positive or null outcome (`null-publication commitment`), run independent critic, and submit to bioRxiv.

**Mandatory STOP Rules:** STOP immediately if `R1–R4` fail, `N1` fails (`> 0/20` zero-action acquisition), `git_head` provenance is missing, or any Stage 0–1 gate fails—do not touch `seed 2026`.
