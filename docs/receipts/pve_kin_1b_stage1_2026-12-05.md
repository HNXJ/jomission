# Receipt: `PVE-KIN-1b` Stage 1 — Isolated-`M` `PV->E` Kinetics Gate (2026-12-05)

- **Seal:** `docs/laminar_motif/SEAL_PVE_KIN_1B_STAGE1.md`
- **Gate 1 Verdict:** **`PASS_ADVANCE_STAGE2`** (best contrast: `A2_tau3p0_rm vs Ref_isoM`, $\Delta M_{\text{mod}} = +12.7441$ dB, $p_{\text{Holm}} = 0.007812$)
- **Provenance:** `jaxfne 0.5.9` (`351f6048`, `/mnt/d/repos/_work/_temp_jaxfne_351f6048`), `cpu:0`, `edge_delivery=event`, `60/60` runs verified (`git_dirty=False`, `triple_drive=None`, all finite, `all_runs_stable=True`).
- **K1 Synthetic Check:** PASS (`rate_invariance_diff=0.1066 dB`, `p_mono=0.001953`, `p_null=1.000000`, `holm_m4=0.007812`).
- **Visualization Contract (`V0–V3`):**
  - `V0`: `results/viz/pve_kin_1b/jaxfne_network_hspice.png`
  - `V1`: `results/viz/pve_kin_1b/raster_initial_1000ms.png`
  - `V2`: `results/viz/pve_kin_1b/raster_final.png`
  - `V3`: `results/viz/pve_kin_1b/atlas/index.html` (`results/viz/pve_kin_1b/atlas/stage1_spectra_and_gate.png`)

## 1. Pilot Rate-Matching Calibration (`s901, s902`, `ipvM = 0`)

| Arm | `wpeM` | Pilot `M_E` (Hz) | Target Arm | Rel. Diff |
|---|---|---|---|---|
| `Ref_isoM` | `1.0` | `0.8638` | `Ref_isoM` | `+0.00%` |
| `A1_tau4p5_rm` | `1.427` | `0.8593` | `Ref_isoM` | `-0.53%` |
| `A2_tau3p0_rm` | `2.269` | `0.8840` | `Ref_isoM` | `+2.34%` |
| `C1_delay1p0_rm` | `0.94` | `0.8436` | `Ref_isoM` | `-2.34%` |
| `A1_tau4p5_Q40` | `1.0` | `2.3565` | `A1_tau4p5_Q40` | `+0.00%` |
| `W1_tau8_matchA1` | `0.731` | `2.3517` | `A1_tau4p5_Q40` | `-0.20%` |

## 2. Stage 1 Arm Summary (`s11..s20`, `n = 10` Paired Seeds)

| Arm | `M_E` / `PV` / `SOM` (Hz) | $M_{\text{mod}}(50\text{--}80)$ (dB) | $M_{\text{mod}}(50\text{--}150)$ (dB) | Pois Ratio (50–80) | 1/f Peak (50–80, dB) | Dom Freq (Hz) |
|---|---|---|---|---|---|---|
| `Ref_isoM` | `0.819` / `11.52` / `5.71` | `-19.308 ± 0.464` | `-23.128` | `12.81x` | `+5.10` | `10–12` |
| `A1_tau4p5_rm` | `0.814` / `13.86` / `6.40` | `-10.996 ± 0.478` | `-13.050` | `80.78x` | `+4.33` | `6–45` |
| `A2_tau3p0_rm` | `0.767` / `13.95` / `4.89` | `-6.564 ± 1.096` | `-8.102` | `217.36x` | `+3.12` | `5–51` |
| `C1_delay1p0_rm` | `0.814` / `11.86` / `5.48` | `-17.881 ± 0.403` | `-21.444` | `17.28x` | `+6.44` | `12–14` |
| `A1_tau4p5_Q40` | `2.091` / `16.86` / `10.67` | `-7.108 ± 0.496` | `-8.966` | `505.10x` | `+3.36` | `9–11` |
| `W1_tau8_matchA1` | `2.154` / `15.17` / `14.07` | `-13.142 ± 0.290` | `-15.986` | `129.24x` | `+6.39` | `14–14` |

## 3. Primary Contrasts ($M_{\text{mod}}(50\text{--}80)$ dB, Exact Sign-Flip $m = 4$ Holm)

| Contrast | Mean $\Delta$ (dB) | SD (dB) | 95% Boot CI (dB) | Exact $p$ | Holm $p$ | Gate 1 (`>=+1.0 dB` & $p_{\text{Holm}}<0.05$) |
|---|---|---|---|---|---|---|
| `A1_tau4p5_rm vs Ref_isoM` | `+8.3115` | `0.6265` | `[+7.9599, +8.6932]` | `0.001953` | `0.007812` | `PASS` |
| `A2_tau3p0_rm vs Ref_isoM` | `+12.7441` | `1.1475` | `[+12.0738, +13.4242]` | `0.001953` | `0.007812` | `PASS` |
| `C1_delay1p0_rm vs Ref_isoM` | `+1.4269` | `0.4897` | `[+1.1472, +1.7263]` | `0.001953` | `0.007812` | `PASS` |
| `A1_tau4p5_Q40 vs W1_tau8_matchA1` | `+6.0336` | `0.4689` | `[+5.7586, +6.3092]` | `0.001953` | `0.007812` | `PASS` |
