# Receipt: P0 Herrera-Equivalent Spiking vs. RWS/Kernel Diagnostic (2026-12-05)

- **Seal:** `docs/laminar_motif/SEAL_HERRERA_SPIKE_COMPARE.md`
- **Known-answer checks:** K1 PASS (`peak65=50.000000`, `agg_ratio=4.000000000000`, `norm_diff=0.000e+00`), K2 PASS (`21/21` SHA-256 match), K3 PASS (all finite non-negative integer counts, `allow_nan=False`).
- **Primary runs:** `21` distinct non-EPH runs; **Secondary high-n reference:** `10` `eph1_off` seeds (`s1..s10`; note `s1..s3` are bitwise identical to `t8b_ref_s1..s3`, leaving `7` distinct extra seeds).

## 1. Six Reference Runs (`t8_ref` + `t8b_ref`, seeds 1–3): Middle-Unit (`M`) Relative Gamma & `r_gm` Across Tiers

| Observable Tier | `M / max(S,M,D)` 50–80 Hz | `M / max(S,M,D)` 50–150 Hz | Notes |
|---|---|---|---|
| Tier 1a (Herrera aggregate spikes, `(spikes/s)^2`) | 0.343–0.670 | 0.321–0.609 | `D > M > S` (`S`: 0.287–0.553 / 0.256–0.488); unnormalized by cell count |
| Tier 1b (Per-neuron normalized spikes) | 0.167–0.384 | 0.155–0.318 | `D > M > S` (`S`: 0.056–0.122 / 0.050–0.101); controls for `S/M/D` sizes |
| Tier 2 (Unit-level RWS $L_-$) | 0.250–0.332 | 0.291–0.367 | Reverses to `S > M, D` (`S ~ 1.0`) prior to spatial kernel $K$ |
| Tier 2 (Unit-level RWS $L_+$) | 0.560–0.666 | 0.530–0.611 | Additive Mazzoni proxy (`S > M, D`), prior to $K$ |

- **Tier 3 (Kernel-$K$ probe, `t8_ref`+`t8b_ref`):** $r_{gm}$ is `0.137–0.407` in `50–150 Hz` vs. `0.248–0.357` in `50–80 Hz`; mid-depth gamma is `0.231–0.278` (`50–150 Hz`) vs. `0.196–0.271` (`50–80 Hz`).

## 2. Per-Run Diagnostic Table (Primary 21 Runs)

| Run | Tier1a dom (S/M/D Hz) | Tier1a M 50–80 / 50–150 | Tier1b M 50–80 / 50–150 | Tier2 $L_-$ M (50–80 / 50–150) | Low-band 10–30 / 15–35 (T1a -> T2 $L_-$) | Tier3 $r_{gm}$ (50–150 / 50–80) |
|---|---|---|---|---|---|---|
| `t8_ref_n4000_s1_T8` | 41/12/13 | 0.611 / 0.549 | 0.301 / 0.267 | 0.285 / 0.316 | D>M>S->M>D>S / D>M>S->M>D>S | 0.400 / 0.357 |
| `t8_ref_n4000_s2_T8` | 45/12/12 | 0.343 / 0.321 | 0.167 / 0.155 | 0.325 / 0.345 | D>M>S->M>D>S / D>M>S->M>D>S | 0.137 / 0.248 |
| `t8_ref_n4000_s3_T8` | 48/11/13 | 0.561 / 0.549 | 0.279 / 0.273 | 0.259 / 0.291 | D>M>S->M>D>S / D>M>S->M>D>S | 0.407 / 0.312 |
| `t8b_ref_n4000_s1_T8` | 44/11/14 | 0.424 / 0.385 | 0.205 / 0.191 | 0.332 / 0.341 | D>M>S->M>D>S / D>M>S->M>D>S | 0.330 / 0.335 |
| `t8b_ref_n4000_s2_T8` | 45/12/13 | 0.412 / 0.394 | 0.199 / 0.190 | 0.309 / 0.367 | D>M>S->M>D>S / D>M>S->M>D>S | 0.316 / 0.326 |
| `t8b_ref_n4000_s3_T8` | 43/12/13 | 0.670 / 0.609 | 0.384 / 0.318 | 0.250 / 0.310 | D>M>S->M>D>S / D>M>S->M>D>S | 0.398 / 0.313 |
| `t8b_dflat_n4000_s1_T8` | 46/11/12 | 0.309 / 0.264 | 0.309 / 0.264 | 0.476 / 0.337 | D>M>S->D>M>S / D>M>S->D>M>S | -0.820 / -0.599 |
| `t8b_dflat_n4000_s2_T8` | 44/11/11 | 0.203 / 0.187 | 0.203 / 0.187 | 0.325 / 0.239 | D>M>S->D>M>S / D>M>S->D>M>S | -0.839 / -0.668 |
| `t8b_dflat_n4000_s3_T8` | 48/11/11 | 0.261 / 0.230 | 0.261 / 0.230 | 0.407 / 0.335 | D>M>S->D>M>S / D>M>S->D>M>S | -0.808 / -0.617 |
| `t8b_drev_n4000_s1_T8` | 44/11/12 | 0.180 / 0.127 | 0.440 / 0.315 | 0.078 / 0.057 | D>M>S->D>M>S / D>M>S->D>M>S | -0.852 / -0.707 |
| `t8b_drev_n4000_s2_T8` | 39/12/13 | 0.144 / 0.132 | 0.358 / 0.327 | 0.102 / 0.084 | D>M>S->D>M>S / D>M>S->D>M>S | -0.851 / -0.705 |
| `t8b_drev_n4000_s3_T8` | 42/12/12 | 0.141 / 0.109 | 0.342 / 0.267 | 0.082 / 0.062 | D>M>S->D>M>S / D>M>S->D>M>S | -0.852 / -0.707 |
| `t8b_rflat_n4000_s1_T8` | 11/11/12 | 0.627 / 0.562 | 0.724 / 0.703 | 0.292 / 0.250 | S>M>D->S>M>D / S>M>D->S>M>D | 0.510 / 0.354 |
| `t8b_rflat_n4000_s2_T8` | 12/12/37 | 0.423 / 0.426 | 0.546 / 0.637 | 0.289 / 0.264 | S>M>D->S>M>D / S>M>D->S>M>D | 0.502 / 0.363 |
| `t8b_rflat_n4000_s3_T8` | 12/12/40 | 0.557 / 0.520 | 0.708 / 0.721 | 0.303 / 0.280 | S>M>D->S>M>D / S>M>D->S>M>D | 0.514 / 0.356 |
| `t8b_rrev_n4000_s1_T8` | 13/13/38 | 0.141 / 0.123 | 0.341 / 0.303 | 0.102 / 0.088 | S>M>D->S>M>D / S>M>D->S>M>D | 0.496 / 0.308 |
| `t8b_rrev_n4000_s2_T8` | 10/12/41 | 0.127 / 0.108 | 0.315 / 0.268 | 0.080 / 0.064 | S>M>D->S>M>D / S>M>D->S>M>D | 0.497 / 0.312 |
| `t8b_rrev_n4000_s3_T8` | 12/12/49 | 0.154 / 0.131 | 0.373 / 0.322 | 0.112 / 0.087 | S>M>D->S>M>D / S>M>D->S>M>D | 0.491 / 0.312 |
| `e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8` | 4/4/7 | 0.823 / 0.741 | 0.683 / 0.573 | 0.713 / 0.715 | M>D>S->M>S>D / M>D>S->M>S>D | 0.643 / 0.654 |
| `e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8` | 50/10/14 | 0.789 / 0.830 | 0.451 / 0.476 | 0.318 / 0.525 | D>M>S->M>D>S / D>M>S->M>S>D | 0.542 / 0.391 |
| `e2x_weeM1p68_wesS0p5_wpeM1p5_wepM1p5_kd1p41_n4000_s1_T8` | 47/30/14 | 0.172 / 0.181 | 0.083 / 0.087 | 0.272 / 0.329 | D>M>S->D>M>S / D>M>S->M>D>S | 0.468 / 0.365 |

## 3. Secondary High-n Check (`eph1_off`, n = 10) & Discrimination Verdict

- **Secondary `eph1_off` (`n=10`):** `M` dominant firing-rate frequencies span `10–34 Hz` (0/10 in `50–80 Hz` or `50–150 Hz`); Tier 1a `M / max(S,M,D)` is `0.295–0.670` (`50–80 Hz`) and `0.312–0.609` (`50–150 Hz`); Tier 1b is `0.142–0.384` (`50–80 Hz`) and `0.151–0.318` (`50–150 Hz`). `M > S` holds in `10/10` Tier 1b seeds, `7/10` Tier 1a `50–80 Hz` seeds, and `9/10` Tier 1a `50–150 Hz` seeds (`D` leads `max(S,M,D)`).
- **Discrimination verdict (Hypothesis 1 vs. Hypothesis 2):** **Hypothesis 1 (missing local `M` gamma dynamics)** is supported on the current reference substrate. In all 6 primary reference runs (`M` dominant frequency `11–12 Hz`) and all 10 `eph1_off` seeds, `M` lacks a `50–80 Hz` or `50–150 Hz` firing-rate peak and remains below `max(S, M, D)` (`D` leads: `D > M > S` in 6/6 ref runs in Tier 1a and Tier 1b, reversing to `S > M, D` in Tier 2 RWS). Thus, RWS/kernel is not hiding an existing dominant `M` gamma oscillation, though RWS does invert the relative `S` vs. `D/M` gamma ranking.
