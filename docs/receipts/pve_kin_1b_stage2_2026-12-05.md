# Receipt: `PVE-KIN-1b` Stage 2 — Coupled 3-Unit Column `S-M-D` & Readout Discrimination (2026-12-05)

- **Seal:** `docs/laminar_motif/SEAL_PVE_KIN_1B_STAGE2.md` (Stage 1 preserved separately at `60d0d2a`)
- **Stage 2 Outcome:** **`GAMMA_RECOVERED_AB_DETERIORATED`** — Tier 3 r_gm improved significantly (>= +0.15, p_Holm < 0.05) while r_ab dropped below 0.6.
- **Provenance:** `jaxfne 0.5.9` (`351f6048`, `/mnt/d/repos/_work/_temp_jaxfne_351f6048`), `cpu:0`, `edge_delivery=event`, `40/40` runs verified (`git_dirty=False`, `triple_drive=None`, all finite, `all_stable=True`).
- **K1 Synthetic Check:** PASS (`planted_good_r_gm=0.619`, `planted_bad_r_gm=-0.848`, `holm_m3_first=0.005859`).
- **Visualization Contract (`V0–V3`):**
  - `V0`: `results/viz/pve_kin_1b_stage2/jaxfne_network_hspice.png`
  - `V1`: `results/viz/pve_kin_1b_stage2/raster_initial_1000ms.png`
  - `V2`: `results/viz/pve_kin_1b_stage2/raster_final.png`
  - `V3`: `results/viz/pve_kin_1b_stage2/atlas/index.html` (`results/viz/pve_kin_1b_stage2/atlas/stage2_slm_and_tiers.png`)

## 1. Pilot Calibration (`s901, s902`) & Held-Out `s11..s20` 9-Block Firing Rates (Hz)

| Arm | `wpeM` | $Q$ (nS·ms) | `S` (`E`/`PV`/`SOM`) | `M` (`E`/`PV`/`SOM`) | `D` (`E`/`PV`/`SOM`) |
|---|---|---|---|---|---|
| `Ref` | `1.0` | `40.00` | `0.40/5.7/4.7` | `0.719/11.7/6.7` | `1.45/22.2/9.1` |
| `A2_tau3p0_rm` | `2.245` | `89.80` | `0.53/6.8/5.6` | `0.725/14.6/6.2` | `1.98/23.3/8.8` |
| `A1_tau4p5_Q40` | `1.0` | `40.00` | `0.85/8.5/8.2` | `2.128/17.3/12.2` | `3.71/26.7/11.7` |
| `W1_tau8_matchA1` | `0.734` | `29.36` | `0.29/6.5/8.9` | `2.257/15.7/15.0` | `1.91/25.2/12.8` |

## 2. Multi-Tier Readouts: Absolute/Normalized Spiking vs. RWS ($L_-/L_+$) vs. Kernel-$K$ ($\sigma = 0.15, 0.20$)

| Arm | Tier 1 `M_E` $M_{\text{mod}}$ (50–80 dB) / $P_{\text{raw}}$ | Tier 1a `M` rel / `M=max` | Tier 2 $L_-$ / $L_+$ `M` rel | Tier 3 $L_-$ ($\sigma=0.15$) $r_{gm}$ / $r_{ab}$ / `mid_gm` / `pass` | Tier 3 $L_+$ ($\sigma=0.15$) $r_{gm}$ |
|---|---|---|---|---|---|
| `Ref` | `-18.82` / `100087.78` | `0.465` / `0/10` | `0.271` / `0.546` | `0.365` / `0.860` / `0.245` / `0/10` | `0.261` |
| `A2_tau3p0_rm` | `-6.17` / `1783028.37` | `0.748` / `2/10` | `0.994` / `0.986` | `0.361` / `0.036` / `0.648` / `0/10` | `0.345` |
| `A1_tau4p5_Q40` | `-7.61` / `10643308.59` | `0.618` / `0/10` | `0.523` / `0.458` | `0.576` / `-0.629` / `0.373` / `0/10` | `0.267` |
| `W1_tau8_matchA1` | `-13.20` / `3330728.35` | `0.991` / `10/10` | `0.863` / `0.775` | `0.427` / `-0.241` / `0.627` / `0/10` | `0.394` |

## 3. Primary Contrasts ($m = 3$ Exact Sign-Flip & Holm–Bonferroni)

| Contrast | Tier 1 $\Delta M_{\text{mod}}(50\text{--}80)$ ($p_H$) | Tier 3 $\Delta r_{gm}$ 50–150 ($p_H$) | Tier 3 $\Delta r_{gm}$ 50–80 ($p_H$) | Tier 3 $\Delta r_{ab}$ ($p_H$) | Tier 3 $\Delta\text{mid\_gm}$ ($p_H$) |
|---|---|---|---|---|---|
| `A2_tau3p0_rm vs Ref` | `+12.650` (`0.0059`) | `-0.0037` (`0.9238`) | `+0.1796` (`0.0059`) | `-0.8237` (`0.0059`) | `+0.4033` (`0.0059`) |
| `A1_tau4p5_Q40 vs W1_tau8_matchA1` | `+5.583` (`0.0059`) | `+0.1490` (`0.0059`) | `+0.0460` (`0.0156`) | `-0.3883` (`0.0059`) | `-0.2534` (`0.0059`) |
| `A1_tau4p5_Q40 vs Ref` | `+11.201` (`0.0059`) | `+0.2113` (`0.0059`) | `+0.1737` (`0.0059`) | `-1.4888` (`0.0059`) | `+0.1286` (`0.0059`) |

## 4. Cross-Module Coherence & RWS/Kernel Sensitivity ($\sigma = 0.15$ vs $0.20$)

| Arm | Spk Coh (50–80) `S-M` / `M-D` | Spk Coh (10–30) `M-D` | `D_E` 10–30 $P_{\text{raw}}$ | $L_-$ ($\sigma=0.20$) $r_{gm}$ | $L_+$ ($\sigma=0.20$) $r_{gm}$ |
|---|---|---|---|---|---|
| `Ref` | `0.087` / `0.084` | `0.189` | `1258818.28` | `0.536` | `0.520` |
| `A2_tau3p0_rm` | `0.539` / `0.534` | `0.538` | `11398536.76` | `0.467` | `0.445` |
| `A1_tau4p5_Q40` | `0.372` / `0.549` | `0.668` | `62142677.14` | `0.828` | `0.476` |
| `W1_tau8_matchA1` | `0.122` / `0.544` | `0.768` | `13818560.05` | `0.629` | `0.574` |
