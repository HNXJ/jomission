# Receipt: P0 Herrera-Equivalent Spiking vs. RWS/Kernel Diagnostic (2026-12-05)

- **Seal:** `docs/laminar_motif/SEAL_HERRERA_SPIKE_COMPARE.md` (see Audit Amendment Log)
- **Known-answer checks (non-vacuous):** K1 PASS (`peak_freq_hz=65.0`, `power_at_65hz=50.000000` vs `expected=50.0`; neg-ctrl 20 Hz -> `neg_peak=20.0`, `neg_power_65=1.211e-29`; `agg_ratio=4.000000000000`, `norm_diff=0.000e+00`; Poisson floor `obs=29807.4` vs `exp=30000.0`, `rel_err=0.006`), K2 PASS (`21/21` SHA-256 match), K3 PASS (`assert_all_finite`, `allow_nan=False`).
- **Lineage dependence accounting:** `t8_ref` (`n=3`, macOS historical, seeds 1–3) and `t8b_ref` (`n=3`, Linux clean, seeds 1–3) share seeds and are reported separately (never pooled as 6 independent realizations). In `eph1_off` (`n=10`, Linux), `s1..s3` (`eph1_off_n4000_s1_T8, eph1_off_n4000_s2_T8, eph1_off_n4000_s3_T8`) are bitwise SHA-256 identical to `t8b_ref_s1..s3`, leaving `n=7` non-overlapping seeds (`s4..s10`).

## 1. Lineage-Separated Reference Comparison Across Tiers

| Cohort (`n`) | Tier 1a `M` 50–80 / 50–150 | Tier 1b `M` 50–80 / 50–150 | Tier 2 $L_-$ / $L_+$ `M` 50–150 | Tier 3 $r_{gm}$ (50–150 / 50–80) & `mid_gamma` |
|---|---|---|---|---|
| `t8_ref` (`n=3`, macOS s1–s3) | 0.343–0.611 / 0.321–0.549 | 0.167–0.301 / 0.155–0.273 | 0.291–0.345 / 0.530–0.585 | 0.137–0.407 / 0.248–0.357 (mid `0.231–0.264`) |
| `t8b_ref` (`n=3`, Linux s1–s3) | 0.412–0.670 / 0.385–0.609 | 0.199–0.384 / 0.190–0.318 | 0.310–0.367 / 0.578–0.611 | 0.316–0.398 / 0.313–0.335 (mid `0.239–0.278`) |
| `eph1_off` unique (`n=7`, Linux s4–s10) | 0.295–0.603 / 0.312–0.581 | 0.142–0.322 / 0.151–0.296 | 0.259–0.332 / 0.443–0.581 | 0.308–0.457 / 0.285–0.354 (mid `0.198–0.263`) |

- **Gamma ordering & dominant frequency:** Across all `6/6` `t8_ref` + `t8b_ref` runs, `M` peaks at `11–12 Hz` (`10–34 Hz` across `eph1_off` `n=10`, `0/10` in `50–150 Hz`) and follows `D > M > S` in Tier 1a/1b (`S`: `0.349–0.553` Tier 1a / `0.068–0.122` Tier 1b in `t8b_ref`), reversing to `S > M, D` in Tier 2 RWS ($L_-$ and $L_+$), supporting **Hypothesis 1** (missing dominant `M` gamma dynamics, though RWS inverts `S` vs `D/M`).

## 2. Weaker Gamma-Mode Check in `M` (Poisson White-Noise Floor & 1/f Residual)

- **`t8_ref` (`n=3`):** `M` mean/max ratio to Poisson floor $2\Lambda\cdot\text{ENBW}$ is `24.20–29.32` (max `42.01–52.50`) in `50–80 Hz` and `13.12–14.90` (max `42.01–52.50`) in `50–150 Hz`; peak residual over 1/f background is `3.33–4.36 dB` (`50–80 Hz`) and `3.33–4.36 dB` (`50–150 Hz`).
- **`t8b_ref` (`n=3`):** `M` mean/max ratio to Poisson floor is `22.56–25.96` (max `37.94–48.87`) in `50–80 Hz` and `11.57–13.54` (max `37.94–48.87`) in `50–150 Hz`; 1/f residual is `3.48–4.11 dB` (`50–80 Hz`) and `3.48–4.11 dB` (`50–150 Hz`).
- **`eph1_off` unique (`n=7`):** `M` mean/max ratio to Poisson floor is `17.69–26.53` (max `31.95–55.23`) in `50–80 Hz` and `9.91–14.41` (max `31.95–55.23`) in `50–150 Hz`; 1/f residual is `2.60–4.97 dB` (`50–80 Hz`) and `2.60–4.97 dB` (`50–150 Hz`).
- **Interpretation:** A `11–12 Hz` dominant frequency does not by itself exclude a weaker gamma mode; the Poisson-floor and 1/f residual metrics above quantify the actual sub-dominant gamma excess in `M` directly.

## 3. Per-Run Diagnostic Table (Primary 21 Runs)

| Run | Tier1a dom (S/M/D Hz) | Tier1a M 50–80 / 50–150 | Tier1b M 50–80 / 50–150 | `M` Pois excess (50–80 mean/max) | Tier2 $L_-$ M (50–80 / 50–150) | Low-band 10–30 / 15–35 (T1a -> T2 $L_-$) | Tier3 $r_{gm}$ (50–150 / 50–80) |
|---|---|---|---|---|---|---|---|
| `t8_ref_n4000_s1_T8` | 41/12/13 | 0.611 / 0.549 | 0.301 / 0.267 | 29.32 / 52.50 | 0.285 / 0.316 | D>M>S->M>D>S / D>M>S->M>D>S | 0.400 / 0.357 |
| `t8_ref_n4000_s2_T8` | 45/12/12 | 0.343 / 0.321 | 0.167 / 0.155 | 24.20 / 42.01 | 0.325 / 0.345 | D>M>S->M>D>S / D>M>S->M>D>S | 0.137 / 0.248 |
| `t8_ref_n4000_s3_T8` | 48/11/13 | 0.561 / 0.549 | 0.279 / 0.273 | 25.78 / 50.64 | 0.259 / 0.291 | D>M>S->M>D>S / D>M>S->M>D>S | 0.407 / 0.312 |
| `t8b_ref_n4000_s1_T8` | 44/11/14 | 0.424 / 0.385 | 0.205 / 0.191 | 22.56 / 37.94 | 0.332 / 0.341 | D>M>S->M>D>S / D>M>S->M>D>S | 0.330 / 0.335 |
| `t8b_ref_n4000_s2_T8` | 45/12/13 | 0.412 / 0.394 | 0.199 / 0.190 | 25.33 / 44.84 | 0.309 / 0.367 | D>M>S->M>D>S / D>M>S->M>D>S | 0.316 / 0.326 |
| `t8b_ref_n4000_s3_T8` | 43/12/13 | 0.670 / 0.609 | 0.384 / 0.318 | 25.96 / 48.87 | 0.250 / 0.310 | D>M>S->M>D>S / D>M>S->M>D>S | 0.398 / 0.313 |
| `t8b_dflat_n4000_s1_T8` | 46/11/12 | 0.309 / 0.264 | 0.309 / 0.264 | 30.83 / 52.27 | 0.476 / 0.337 | D>M>S->D>M>S / D>M>S->D>M>S | -0.820 / -0.599 |
| `t8b_dflat_n4000_s2_T8` | 44/11/11 | 0.203 / 0.187 | 0.203 / 0.187 | 26.56 / 59.45 | 0.325 / 0.239 | D>M>S->D>M>S / D>M>S->D>M>S | -0.839 / -0.668 |
| `t8b_dflat_n4000_s3_T8` | 48/11/11 | 0.261 / 0.230 | 0.261 / 0.230 | 28.31 / 54.84 | 0.407 / 0.335 | D>M>S->D>M>S / D>M>S->D>M>S | -0.808 / -0.617 |
| `t8b_drev_n4000_s1_T8` | 44/11/12 | 0.180 / 0.127 | 0.440 / 0.315 | 32.11 / 48.18 | 0.078 / 0.057 | D>M>S->D>M>S / D>M>S->D>M>S | -0.852 / -0.707 |
| `t8b_drev_n4000_s2_T8` | 39/12/13 | 0.144 / 0.132 | 0.358 / 0.327 | 19.40 / 32.57 | 0.102 / 0.084 | D>M>S->D>M>S / D>M>S->D>M>S | -0.851 / -0.705 |
| `t8b_drev_n4000_s3_T8` | 42/12/12 | 0.141 / 0.109 | 0.342 / 0.267 | 26.68 / 59.86 | 0.082 / 0.062 | D>M>S->D>M>S / D>M>S->D>M>S | -0.852 / -0.707 |
| `t8b_rflat_n4000_s1_T8` | 11/11/12 | 0.627 / 0.562 | 0.724 / 0.703 | 17.99 / 30.41 | 0.292 / 0.250 | S>M>D->S>M>D / S>M>D->S>M>D | 0.510 / 0.354 |
| `t8b_rflat_n4000_s2_T8` | 12/12/37 | 0.423 / 0.426 | 0.546 / 0.637 | 14.17 / 25.39 | 0.289 / 0.264 | S>M>D->S>M>D / S>M>D->S>M>D | 0.502 / 0.363 |
| `t8b_rflat_n4000_s3_T8` | 12/12/40 | 0.557 / 0.520 | 0.708 / 0.721 | 19.86 / 41.53 | 0.303 / 0.280 | S>M>D->S>M>D / S>M>D->S>M>D | 0.514 / 0.356 |
| `t8b_rrev_n4000_s1_T8` | 13/13/38 | 0.141 / 0.123 | 0.341 / 0.303 | 18.41 / 36.77 | 0.102 / 0.088 | S>M>D->S>M>D / S>M>D->S>M>D | 0.496 / 0.308 |
| `t8b_rrev_n4000_s2_T8` | 10/12/41 | 0.127 / 0.108 | 0.315 / 0.268 | 21.28 / 40.87 | 0.080 / 0.064 | S>M>D->S>M>D / S>M>D->S>M>D | 0.497 / 0.312 |
| `t8b_rrev_n4000_s3_T8` | 12/12/49 | 0.154 / 0.131 | 0.373 / 0.322 | 21.54 / 54.88 | 0.112 / 0.087 | S>M>D->S>M>D / S>M>D->S>M>D | 0.491 / 0.312 |
| `e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8` | 4/4/7 | 0.823 / 0.741 | 0.683 / 0.573 | 240.80 / 720.44 | 0.713 / 0.715 | M>D>S->M>S>D / M>D>S->M>S>D | 0.643 / 0.654 |
| `e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8` | 50/10/14 | 0.789 / 0.830 | 0.451 / 0.476 | 50.61 / 89.29 | 0.318 / 0.525 | D>M>S->M>D>S / D>M>S->M>S>D | 0.542 / 0.391 |
| `e2x_weeM1p68_wesS0p5_wpeM1p5_wepM1p5_kd1p41_n4000_s1_T8` | 47/30/14 | 0.172 / 0.181 | 0.083 / 0.087 | 12.99 / 20.76 | 0.272 / 0.329 | D>M>S->D>M>S / D>M>S->M>D>S | 0.468 / 0.365 |
