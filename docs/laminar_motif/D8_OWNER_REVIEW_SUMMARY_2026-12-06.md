# `D8` Owner Review Summary & Minimum Execution Authorization Packet (2026-12-06)

> **Purpose:** Compact scientific evidence summary and exact PDF/figure verification receipt for Hamm's direct inspection of the integrated `D8` manuscript (`b34caa5`), paired with the minimum execution authorization options. **Simulation hold remains active.**

---

## 1. Integrated `D8` PDF Receipt & Actual Embedded Figures

- **Compiled PDF:** `paper/jomission_lansa/main.pdf` (`dev` @ `b34caa5`, `58` pages, `5,133,684` bytes, SHA-256 `abb150e591655215baf69b32583e7332a62866cc5933d0305bbcc488a841d8f4`).
- **Build & Traceability:** `pdflatex` + `bibtex` exited `0` (`0` Overfull hboxes, `0` citation/reference warnings across `31` cited entries, `0` `"pending:"` stub boxes), `M3_TRACE: total=355 pass=355 defect=0 unknown=0`, `CHECKLIST_CHECK_PASS: rows=157 sum=13339 mean=84.96`, and `764831e` preserved in git history.
- **Actual Embedded Figures (`24` verified PNGs on disk, `pdfimages -list`):**
  - `results.tex` (`9`): `t1_kd1p41_n4000_s1_T8_schema.png`, `sw_n4000_dens_k1_kd1_sst15_s1_T8_block.png`, `t1_kd1p41_n4000_s1_T8.png`, `band_scatter.png`, `e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8.png`, `e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8.png`, `V3_t8_atlas.png`, `probe_summary.png`, `sw_n4000_dens_k1_kd1_sst15_s1_T8_csd.png`.
  - `supplement.tex` (`15`): `4` top-level figures (`seed_diff.png`, `V3_kd_n4000_atlas.png`, `V3_sst_n4000_atlas.png`, `V3_sstd_n4000_atlas.png`), `2` `\cell` figures on p. 48 (`sw_n4000_dens_k1_kd1_sst15_s1_T8_V0_architecture.png`, `sw_n4000_dens_k1_kd1_sst15_s1_T8_refmap.png`), and `9` `\panel` ladder maps on p. 54 (`lfs_n1000_s{1,2,3}_T8_laddermap.png`, `lfs_n2000_s{1,2,3}_T8_laddermap.png`, `sw_n4000_dens_k1_kd1_sst15_s1_T8_laddermap.png`, `lfs_n4000_s{2,3}_T8_laddermap.png`).
  - *Note:* `P0`, `O38S`, `PVE-KIN-1b` (`V0–V3` under `results/viz/pve_kin_1b[_stage2]/`), and `EPH-1` (`results/viz/eph1/`) are integrated in prose; their dedicated figures remain in `results/viz/` pending owner D8 inspection.

---

## 2. Strongest Verified Findings, Unresolved Mechanisms & Benchmark Standing

- **Strongest Verified Findings:**
  1. **Laminar segregation (`T8B`, `O38S`):** Density drives superficial gamma dominance via unit amplitude (`phi_rgm = 1.00–1.02`), whereas `SST/PV` ratio shifts within-unit spectral composition (`r_ab 0.850 -> -0.711/-0.739` in `T8B`; `-0.725..-0.738` across 6 empirical U-shaped profiles in `O38S`, `p = 7.6e-8`).
  2. **Spiking-to-readout inversion (`P0`, `L_-`/`L_+`):** Tier 1b spiking gamma ranks `D > M > S` (`16/16`), yet Tier 2 RWS inverts it to `S > M, D`; the lone Poisson-beating `e2x` run drops `0.643 -> 0.411` under Mazzoni `L_+`.
  3. **Fast `PV->E` kinetics & alpha-beta decomposition (`PVE-KIN-1b`):** Accelerating `M` `PV->E` (`8.0 -> 4.5 / 3.0 ms`) boosts local modulation (`+8.31` to `+12.74 dB` isolated; `+12.65 dB` coupled) and `mid_gamma` (`0.245 -> 0.648`), but collapses `r_ab` (`0.860 -> 0.036 / -0.629`) via `S/M` `10–30 Hz` amplification (`D` rises `1.40e13 -> 1.87e13–7.16e13`) and `max_c P` normalization (`delta_norm = -0.276` in `W1`; `delta_S = -1.528..-1.447`, `diag_interaction = +0.359..+1.057`).
  4. **`EPH-1` sensitivity bound:** `EPH1_POSITIVE_CONTROL_STOP` (`H06 NOT TESTED`) traced analytically to `0.204–0.940 mV/mm` fields $\to$ `0.56–1.02%` `I_fb` $\to$ `g_L/g_tot = 0.168–0.177` shunting (`6.4–28.9 uV` at `80 Hz`) $\to$ `K_eph,I = 0` vs. `85.3–89.0%` GABA RWS variance $\to$ twin decorrelation (`r = 0.164–0.387`).
- **Unresolved Mechanisms:** Biophysical forward-LFP correspondence (Mechanisms 6 & 8), column-wide `PV->E` gradient (`PVE-KIN-2`), `E/I` population ratio (`4a`) & synaptic balance (`4b`), `VIP` / `PV->SST` / `SST->SST` wiring, multi-area FF/FB hierarchy (`Mejias2016`), and physiological `alpha = 1` ephaptic coupling (`EPH-2`, held).
- **Benchmark Standing:** Unlike **Mendoza-Halliday et al. (2024)** (observational 14-area LFP), **Mejias et al. (2016)** (30-area rate model lacking spikes/dendritic LFPs), **Herrera et al. (2026)** (mouse `GLIF3` lacking forward LFPs), and **Hagen et al. (2016) / Rimehaug et al. (2023)** (multicompartment mouse/generic LFP/CSD), LANSA provides causal single-column macaque-density perturbations separating **generation**, **segregation**, and **stability**, but still requires **Route A forward-LFP** and **multi-area $N_\star$** evidence to close the biophysical-field and hierarchical gaps.

---

## 3. Minimum Execution Authorization Packet (Pending Owner Decision)

After your personal inspection of `paper/jomission_lansa/main.pdf`, the minimum scoped authorizations to unblock the next steps are:

| Authorization | Exact Scope & Resource Cost | Pre-Execution Gate |
|---|---|---|
| **Auth A (`GEOM-R2` 1 s parity only)** | Authorize ONLY the `1 s` `P0` seed-7 parity check (`cc33b37` vs `HEAD`, `jaxfne 0.5.8` CPU, ~4 min) via `scripts/r2_compare_runs.py` (no `12 s` scored runs yet). | Clean tree + `project_check.py` |
| **Auth B (Forward-LFP `Route A`)** | Seal [PROTOCOL_FORWARD_LFP_ROUTE_A_2026-12-06.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/PROTOCOL_FORWARD_LFP_ROUTE_A_2026-12-06.md) and run zero-spiking-sim kernel replay on saved `T8B` + `PVE-KIN-1b` `.npz` archives (`seconds–minutes` CPU). | `K1a–K1d` synthetic checks PASS |
| **Auth C (Subsequent campaigns — deferred)** | Separate hold-lift & seal decisions for `GEOM-R2` `12 s` (`s7–s9`), `PVE-KIN-2` (`n = 12` vs `16` seed choice), `H03/H05a`, and `JaxFNE 0.5.13` parity migration. | Completion of Auth A + Auth B + owner D8 review |
