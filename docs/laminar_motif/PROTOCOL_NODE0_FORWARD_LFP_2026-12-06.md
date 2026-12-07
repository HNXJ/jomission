# Protocol: Bounded Zero-Simulation `Node 0` Forward-LFP & Burst-Conditioned Replay (2026-12-06)

> **Status:** `SEALED & AUTHORIZED (Auth N0 at 4aed7e60)` — see [SEAL_NODE0_FORWARD_LFP_2026-12-06.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/SEAL_NODE0_FORWARD_LFP_2026-12-06.md). Preserves frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), all sealed artifacts, **Auth C**, **`EPH-2`**, and the omission firewall.

---

## 1. Scientific Ownership & Cross-Repository Coordination

- **LANSA (`jomission`, owner of scientific question & acceptance):** Tests whether the `OBSERVATION_MODEL_SENSITIVE` discrepancy between RWS (`L-`/`L+`) and Route A (`3`-comp `50 um` point-line) reflects a **circuit-dynamical deficiency**, an **observation-model deficiency**, or **intermittent burst-driven dynamics** (`PVE-KIN-1b` + `T8B`), using converged multicompartment biophysics and matched empirical referencing.
- **JaxFNE coordination (`HNXJ/jaxfne` `origin/dev` `v0.5.13`):**
  - Evaluated [kernel_lfp.py](file:///mnt/d/repos/jaxfne/jaxfne/fields/kernel_lfp.py) (`blob a10fdd9cee...`) and [hagen2016_cells.py](file:///mnt/d/repos/jaxfne/jaxfne/fields/hagen2016_cells.py) (`blob c82da2d64b...`) — byte-identical on `/mnt/d/repos/jaxfne` to `origin/dev`.
  - **Test receipt:** `48/48` tests (`test_kernel_lfp.py`, `test_hagen2016_cells.py`, `test_kernel_lfp_band_power.py`) **PASS** on `JAX_PLATFORMS=cpu` (`8.21 s`). On GPU (`RTX A4000` float32 TF32), `test_coherence_radius_of_one_cell_sums_per_cell_powers` fails (`max_rel_diff = 4.11e-4` vs `rtol = 1e-5`), so Node 0 pins **`JAX_PLATFORMS=cpu` and `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`** with `PYTHONPATH=/mnt/d/repos/jaxfne` and `/home/hamm/.venvs/jomission058/bin/python`.
  - **Reuse boundary:** Node 0 reuses `hagen2016_cell`, `CableCell`, `synapse_weights_in_depth_range`, `line_source_matrix`, and the exact `passive_membrane_currents` Laplacian in [lansa_node0_qual.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_node0_qual.py), without re-implementing cable physics or line-source volume conduction.
  - **Validation oracle (`LFPy` absent on `vlix`):** Neither `LFPy` nor `NEURON` is installed in any `~/.venvs/*` on `vlix`. Node 0 mitigates this via a 3-tier mathematical oracle (`Q1` Rall 1959 continuous-cable PDE + `Q2` `kernel_lfp.synapse_kernel` `expm` time-domain equivalence + `Q3` Hagen `merge = 1..8` convergence & Kirchhoff conservation).
- **OCMA coordination (`HNXJ/jynx` `knowledge/collaborations/jomission_lansa_2026-12-06/`):**
  - Avoids duplicating OCMA's `297`-config 3-compartment Tier A study (`Stage2:Ref` `0/297` reach `r >= 0.6`; `Inv1` `97%`, `Inv3` `100%` robust).
  - Integrates OCMA's independently reviewed (`ACCEPT`, `f48c13ba`) **burst-conditioned vs. interburst decomposition** (`sigma = 4.0 ms` smoothed total-E rate, `k = 6 SD = 3.787 Hz`, `min_gap = 50 ms`, `pad = 25 ms`, `10 ms` raised-cosine Parseval partition) directly into the converged Hagen 2016 multicompartment forward operator.

---

## 2. Independently Justified Biophysical Parameters (No Tuning to `PROTO`)

All parameters are fixed from external anatomy/electrophysiology and `eph1.py` before inspecting Node 0 motif scores:

| Axis | Primary Setting (Zero Free Parameters) | Pre-Registered Sensitivity Brackets |
|---|---|---|
| **Morphologies & Discretization** | Hagen et al. (2016) `L23E` (`50` comp), `L4E` (`89` comp), `L5E` (`130` comp) at **`merge = 1`** (`10 um` bins, native resolution) | `L4E` pure pyramidal (`L4E_53rpy1`) vs pure stellate (`L4E_j7_L4stellate`); `L5E` vs `50/50` `L5E/L6E` (`164` comp) deep blend |
| **Layer Boundaries (`T_UM = 1750.0`)** | `TARGET_BOUNDS_HAGEN_1750`: proportional scaling of Hagen `SOURCE_BOUNDS_UM` (`(0.0, 95.7, 688.8, 1081.9, 1372.6, 1750.0)` um below pia) | `TARGET_BOUNDS_EPH1_1750`: `(0.0, 95.7, 743.75, 1356.25, 1553.125, 1750.0)` matching `eph1.py` `SLAB_DEPTH_REL` (`L4` midpoint `1050 um` = `depth 0.0`) |
| **Electrical Constants** | $C_m = 1.0\,\mu\text{F/cm}^2$, $R_m = 20{,}000\,\Omega\cdot\text{cm}^2$ ($\tau_m = 20\text{ ms}$), $R_a = 150\,\Omega\cdot\text{cm}$, $\sigma_e = 0.3\text{ S/m}$, $V_{\text{ref}} = -65\text{ mV}$ | Shunted $R_m = 3{,}400\,\Omega\cdot\text{cm}^2$ ($\tau_{\text{eff}} = 3.4\text{ ms}$, `EPH-1`); $V_{\text{ref}} \in \{-70, -55\}\text{ mV}$ |
| **Synaptic Placement** | `GABA_PV`: soma (`w[0]=1`); `GABA_SST`: upper `25%` apical tuft; `AMPA`: area-weighted dendritic compartments (`idx > 0`) | `AMPA` asymmetric brackets: `70/30` basal/apical vs `30/70` basal/apical (`eph1.py` / oblique sensitivity) |
| **Spatial Distribution** | `eph1.py` column radii (`S: 197.6`, `M: 124.1`, `D: 133.5 um`), `32`-pt equal-area disk (`min_distance = 10 um`), $\sigma_z = 0\text{ um}$ | Sheet disk `R = 400 um`; pial/WM-clamped 11-pt Gauss-Hermite soma scatter $\sigma_z = 75\text{ um}$ |
| **Recording Reference & Boundaries** | **Unipolar** (infinite homogeneous medium, matched to Mendoza-Halliday et al. 2024 `lansa_lfp_Y.json`) | `pia_csf_wm_images` ($\Gamma_\text{pia} = -0.69231$, $\Gamma_\text{WM} = +0.33333$); linear `CAR`, `bipolar`, and `1D CSD` contrasts |

**Anti-Selection Rule:** No observation operator (`R`, $\sigma_z$, morphology, or reference mode) may be selected because it maximizes motif `r`. All primary claims are evaluated on the pre-declared **Primary Unipolar** operator; brackets test robustness only.

---

## 3. Pre-Execution Qualification Receipts (`Q1–Q5`, Observed)

All five checks passed in [qual_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_qual/qual_summary.json) (`all_ok = true`; `6/6` tests pass in [test_lansa_node0_qual.py](file:///mnt/d/repos/_jomission_clone_2/tests/test_lansa_node0_qual.py), `15/15` across `node0_qual + route_a + route_a_packet` in `2.72–3.38 s` with `BLAS=1`):

| Check | Scope & Oracle | Observed Receipt | Status |
|---|---|---|---|
| **`Q1`** | Rall (1959) sealed-cable PDE (`600 um`, `20 & 80 Hz`, `N in {3,15,31,63,127}`) | Monotone convergence: `1.120e-2` (`N=3`) $\to$ `3.716e-4` (`15`) $\to$ `8.516e-5` (`31`) $\to$ `2.041e-5` (`63`) $\to$ **`5.000e-6`** (`127`); `max_kirchhoff_err = 1.63e-13` | **PASS** |
| **`Q2`** | `jaxfne.fields.kernel_lfp.synapse_kernel` (`expm`, `L5E` `66` comp) FFT vs freq-domain | `rel_frobenius_err (1–150 Hz) = 5.374e-5` (`< 1e-4`); `max_kirchhoff_err = 7.58e-14` | **PASS** |
| **`Q3`** | Hagen `L23E/L4E/L5E/L6E` (`merge in {1,2,4,8}` x `3` receptors) | `max_kirchhoff_err = 3.36e-13`; `merge2_below_merge4_and_8 = true` (`12/12`; `L5E SST m=4 0.0846 > m=8 0.0630`); `L4E m=2` delta `7.10%` motivates **`merge = 1`** | **PASS** |
| **`Q4`** | Cross-spectral `P_full` identity, common-mode nulls, OCMA burst Parseval | `P_full` err `<= 4.24e-21`; `CAR/bipolar/CSD` common-mode err `<= 2.02e-13` (vs `unipolar 4.68`); OCMA burst Parseval `rel_err = 3.85e-16` | **PASS** |
| **`Q5`** | Archive SHA-256 inventory & CPU cost benchmark | **`68/68`** self-contained `.npz` verified (`65` distinct SHA-256s; `47` `o38s` on main); `kernel_build = 0.087 s` (`m=2`, `BLAS=1`), `0.125 s/run`, **`9.23 s`** projected (`m=2`) / `~20–40 s` (`m=1`), **`272.2 MB`** peak RSS | **PASS** |

---

## 4. Epistemic Qualifications & Secondary `O38S` Cohort

1. **Archive independence:** `68` on-disk archives, `65` distinct trajectories (`t8b_ref_s1..3 == eph1_off_s1..3`), and `40` `Stage 2` runs are distinct quantities; inferential statistics must use independent simulation units only.
2. **Burst decomposition:** Parseval identity (`Q4`, `3.85e-16`) verifies mathematical linearity of the raised-cosine partition, not biological identification of bursting regimes.
3. **Morphological validity & native discretization:** `Q1`/`Q3` establish numerical convergence on a uniform cylinder and native `10 um` Hagen binning (`merge = 1`, distinct from continuum convergence), not that Hagen 2016 reduced morphologies, synaptic zones, and passive constants adequately represent macaque cortex.
4. **Oracle independence:** `Q2` (`expm` vs frequency-domain `5.374e-5`) can share modeling assumptions; `Q1` (Rall PDE) mitigates this on a uniform cable but does not replace an independent 3D multicompartment simulator (`LFPy`/`NEURON`, absent on `vlix`).
5. **Secondary `O38S` cohort (prospectively fixed):** The `47` read-only `O38S` archives in `/mnt/d/repos/jomission/results/laminar_e2/` (`6` empirical U-shaped `SST/PV` macaque profiles + controls) are reported separately as a secondary cohort to test whether `r_ab < 0` survives converged Hagen 2016 unipolar projection (scientifically motivated, not justified by low compute cost).

---

## 5. Replay Scope, Mechanism Survival, Falsifiers & Decision Matrix

1. **Archives:** `68` self-contained `.npz`/`.json` runs (`15 T8B + 40 Stage 2 + 10 EPH1_off + 3 e2x`); optional read-only toggle on `+47 O38S` archives in `/mnt/d/repos/jomission/results/laminar_e2/`.
2. **Preserved Cross-Spectra & Burst Stratification:**
   - Every run computes `P_full = P_diag + P_cross_within + P_cross_inter` (`9 x 9` $S_{ij}(f)$).
   - Every `Stage 2` run (`n=40`) evaluates **full**, **interburst (burst-excised)**, and **burst-only** spectra through the exact same primary Hagen 2016 unipolar operator.
3. **Mechanism Survival Checklist:** Evaluate `Inv1` (`Stage2:Ref > A1` `r_ab`), `Inv2` (`T8B:ref` vs `dflat/drev` `r_gm`), `Inv3` (`T8B:ref > rflat, rrev` `r_ab`), `A1 <= W1`, `A2` `M`-gamma gain + interburst `r_ab` recovery, and `e2x` collapse.
4. **Pre-Registered Decision Matrix:**
   - **Circuit-Dynamical Deficiency Confirmed:** Under the primary unipolar Hagen 2016 operator (`merge=1`, `eph1.py` radii) and across all anatomical brackets, `Stage2:Ref` fails `r >= 0.6` (`r_ab < 0.6` or `r_gm < 0.6`) while `Inv1`/`Inv3` survive and burst excision restores `A2` `r_ab` toward `Ref` $\implies$ permanently retire `RWS` (`L-`/`L+`) and Route A `3`-comp `50 um` point-lines; attribute the `A1`/`A2` `10–30 Hz` collapse to burst dynamics and `Ref` gamma deficit to the spiking circuit.
   - **Observation-Model Deficiency:** Primary unipolar Hagen 2016 restores `Stage2:Ref` joint `r_ab >= 0.6` AND `r_gm >= 0.6` (or lifts `Ref` `r_ab >= 0.6` and `T8B:drev` `r_gm <= -0.5` where Route A failed) $\implies$ Route A's `50 um` / `3`-comp geometry caused the `Ref` crash.
   - **Reference-Convention Discrepancy:** `unipolar` fails while `CAR`, `bipolar`, or `1D CSD` selectively flips sign/ordering $\implies$ report reference-dependent mismatch without re-selecting the operator.
5. **Stop States:** Any `K2` SHA-256 mismatch, Kirchhoff error `> 1e-12`, non-finite output, or `P_full` decomposition error `> 1e-12` aborts immediately (`NO_SCORE`).

---

## 6. Minimum Necessary Execution Authorization (`Auth N0`)

| Authorization | Exact Scope & Resource Cost | Pre-Execution Gate |
|---|---|---|
| **`Auth N0` (Node 0 Replay)** | Seal `PROTOCOL_NODE0_FORWARD_LFP_2026-12-06.md` and run zero-spiking-simulation Hagen 2016 `merge=1` replay + OCMA burst stratification on the `68` self-contained `.npz` archives (`~1–2 min` CPU, `< 500 MB` RAM, zero GPU, zero new spiking simulations). Optional flag: include `+47` read-only `O38S` archives (`+~15 s` CPU). | `qual_summary.json` `all_ok = true` (**PASS**) + clean tree |
| **`Auth C` & `EPH-2`** | **Remains ON HOLD** (`GEOM-R2` `12 s`, `PVE-KIN-2`, `H03/H05a`, `EPH-2`). | Separate owner decision after Node 0 results |
