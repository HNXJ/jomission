# Seal: P0 Herrera-Equivalent Spiking vs. RWS/Kernel Diagnostic (lineage `herrera_spikes`), 2026-12-05

## Authority
- **Class:** Retrospective zero-simulation diagnostic on saved trajectories (`results/lansa_nulls/herrera_spikes/summary.json`, `docs/receipts/herrera_spike_compare_2026-12-05.md`). Preserves `764831e` scientific fidelity baseline and all existing sealed verdicts. No new simulation is run. No omission data; outputs stay out of Pages.

## Primary Inputs (21 Distinct Non-EPH `.npz` Runs)
Identical 21 distinct runs and SHA-256 hashes as `docs/laminar_motif/SEAL_NULL_POISSON.md`:
- 18 runs in `results/laminar_e2/`: `t8_ref_n4000_s{1,2,3}_T8`, `t8b_{ref,dflat,drev,rflat,rrev}_n4000_s{1,2,3}_T8`.
- 3 runs in `paper/jomission_lansa/data/weight_runs/`: `e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8`, `e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8`, `e2x_weeM1p68_wesS0p5_wpeM1p5_wepM1p5_kd1p41_n4000_s1_T8`.

## Secondary High-$n$ Check (Reported Separately)
- 10 reference seeds in `results/laminar_e2/`: `eph1_off_n4000_s{1..10}_T8.npz` (local gitignored).

## Estimator (Matching Herrera et al. 2026 Methods p. 32, lines 637–641)
- Bin `0.1 ms` `counts` into `2 ms` bins (`20` steps/bin, `fs = 500 Hz`), convert to `spikes/s` (`* 500.0`), discard first `2.0 s` (`1000` bins -> `3000` bins = `6.0 s`, matching LANSA `discard_s = 2.0`).
- Compute `scipy.signal.welch(..., fs=500.0, nperseg=500, noverlap=250, scaling="spectrum")` (1 Hz frequency grid `0..250 Hz`; evaluated on `1..150 Hz` matching LANSA `sc.F`, units `(spikes/s)^2`).

## Four Observable Tiers Compared on Identical Trajectories
1. **Tier 1a (Herrera aggregate firing rate, `(spikes/s)^2`):** Layer total `E+PV+SOM` per module (`S, M, D`) and per cell type (`E, PV, SOM`), cross-module normalized by `max` over `{S, M, D}` at each frequency.
2. **Tier 1b (Per-neuron-normalized firing rate, `(spikes/s/neuron)^2`):** Layer total divided by $N_u$ and per cell type divided by $N_{u,t}$, cross-module normalized by `max` over `{S, M, D}` at each frequency.
3. **Tier 2 (Unit-level RWS synaptic-current spectra $L_-$ and $L_+$ from `g_nS`, prior to kernel $K$):** Cross-module normalized by `max` over `{S, M, D}` at each frequency.
4. **Tier 3 (Kernel-$K$ probe spectra `e2_scorer.rp_map`):** `r_ab`, `r_gm`, `r_proto`, `mid_gamma` evaluated in both LANSA bands (`10–30 Hz`, `50–150 Hz`) and Herrera-matched bands (`15–35 Hz`, `50–80 Hz`).

## Discrimination Criteria (Hypothesis 1 vs. Hypothesis 2)
- Report per-unit dominant frequency, `M / max(S, M, D)` relative band power in `50–80 Hz` and `50–150 Hz` across Tiers 1a, 1b, 2 (`L_-`, `L_+`), and 3 (`mid_gamma`), and `S/M/D` ordering in `10–30 Hz` and `15–35 Hz`.
- **Hypothesis 1 (missing local M gamma dynamics):** Supported on the current substrate if `M` lacks a `50–80 Hz` or `50–150 Hz` gamma peak and remains below `max(S, M, D)` in BOTH Tier 1a and Tier 1b across reference runs.
- **Hypothesis 2 (observation-operator suppression):** Isolated to RWS (Tier 1 -> Tier 2) or spatial kernel $K$ (Tier 2 -> Tier 3) if `M` dominates (`M == max(S, M, D)`) or peaks in `50–80 Hz` / `50–150 Hz` in Tier 1a/1b but drops in Tier 2 or Tier 3. (Amended 2026-12-05 post-audit: replaced initial `below S` phrasing with `below max(S, M, D)`, since `D > M > S` in Tier 1a/1b while `S > M, D` in Tier 2.)

## Known-Answer Checks (Failure = STOP)
- **K1:** Synthetic `2 ms` binned signal with planted `65 Hz` cosine of amplitude `A` in `M` recovers exact `65 Hz` peak (`A^2 / 2` to `< 1e-6`), and doubling neuron count `N` at fixed per-neuron rate scales aggregate power by `4.0` while leaving per-neuron power invariant (`< 1e-12`).
- **K2:** All 21 primary `.npz` files match their `SEAL_NULL_POISSON.md` SHA-256 hashes.
- **K3:** All counts are non-negative integers and all primary statistics are finite (zero NaN/Inf).

## Audit Amendment Log (2026-12-05)
1. **Criterion wording clarification (`7048454` -> `2447f79`):** Initial draft at `7048454` wrote `below S` for `M` in Tiers 1a/1b; post-audit review (`157e40ac`) observed `D > M > S` in Tier 1a/1b (`6/6` ref runs) reversing to `S > M, D` in Tier 2 RWS, so the criterion was clarified to `below max(S, M, D)`. No numerical threshold (`50–80 Hz`, `50–150 Hz`, `r_gm`) or sealed manuscript verdict was changed.
2. **Methodological hardening (`v2`):** Upgraded K1 to report `power_at_65hz` + `peak_freq_hz`, added a `20 Hz` negative control and analytical/empirical Poisson white-noise floor check ($2\Lambda\cdot\text{ENBW}$), separated `t8_ref` (`n=3` macOS), `t8b_ref` (`n=3` Linux), and `eph1_off` (`n=7` unique Linux seeds `s4..s10`) so shared seeds are never pooled as 6 independent realizations, and added weaker-mode Poisson-floor and 1/f residual metrics.
