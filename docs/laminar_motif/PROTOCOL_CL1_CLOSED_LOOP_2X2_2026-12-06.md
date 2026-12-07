# Prospective Protocol: Minimal Closed-Loop `2 × 2` Factorial (`CL1`, `P0-A` Candidate, 2026-12-06)

> **Status:** **QUALIFIED FOR EXACT-SHA AUTHORIZATION (`Auth CL1` Candidate).** Zero new spiking simulations executed.
> **Reference Provenance (`P0-B`):** Uses the independently verified unipolar guide-tube convention (`ref_guide_tube_200um` + `unipolar_inf` bound; [EMPIRICAL_REFERENCE_PROVENANCE_2026-12-06.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/EMPIRICAL_REFERENCE_PROVENANCE_2026-12-06.md)).
> **Preserved Holds:** `Auth C` (`GEOM-R2` `12 s` / `PVE-KIN-2` execution), `EPH-2`, frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), sealed `node0_replay/` / `node0b_source_decomp/` / `node0c_factorial/`, and the omission firewall remain **ON HOLD / UNCHANGED**.

---

## 1. `2 × 2` Factorial Design & Interaction Contrast

Evaluates **Drive Balance (`D0/D1`) × Dendritic Inhibitory Targeting (`T0/T1`)** in [lansa_cl1_closed_loop_2x2.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_cl1_closed_loop_2x2.py):

| | **`T0`: Canonical (`distal_apical`)** | **`T1`: Alternative Dendritic (`basal`)** |
|---|---|---|
| **`D0`: Canonical (`N0` / `Stage2:Ref`)** | `Q_00`: Frozen reference | `Q_01`: Spatial intervention |
| **`D1`: Balanced Deep/Sup (`isomSm20_isomD20`)** | `Q_10`: Dynamical intervention | `Q_11`: Joint intervention |

For each observable $Q$ across seed-paired simulations, compute the interaction contrast and main effects:
$$\mathcal{I}_Q = Q_{11} - Q_{10} - Q_{01} + Q_{00}$$
evaluated separately across five observables:
1. **Alpha–beta generation:** population spike spectra (`10–30 Hz`, DPSS multitaper) per `(S, M, D) × (E, PV, SOM)`.
2. **Gamma generation:** population spike spectra (`50–150 Hz`) per `(S, M, D) × (E, PV, SOM)`.
3. **Compartmental current distribution:** `P_S, P_M, P_D, P_inter` shares (`10–30 Hz`, `50–150 Hz`) and `P_D / P_S`.
4. **Burst occupancy:** OCMA `k = 6 SD` burst duty and burst vs. interburst power share (`lansa_node0_qual.py`).
5. **Laminar field organization:** `r_ab`, `r_gm`, `mid_gamma` under locked `unipolar_inf` and `ref_guide_tube_200um`.

---

## 2. Architectural Tiers (Owner Authorization Choice: `Tier 1` vs `Tier 2`)

| Tier | Engine / Model | What $\mathcal{I}_Q$ Captures | Scope & Cost |
|---|---|---|---|
| **Tier 1 (`CL1-AdEx`, ready on `jaxfne 0.5.8`)** | Point-neuron `AdEx` (`D0 = e2_3unit_n4000_dens_k1_kd1_sst15`, `D1 = ..._isomSm20_isomD20`, `record_v=True`) + locked $H_\psi$ | Exact closed-loop somatic realized charge ($Q_{\text{real}}$ vs $Q_{\text{ref}}$), dynamical spike spectra, and $\mathcal{I}_{r_{\text{ab}}}, \mathcal{I}_{r_{\text{gm}}}, \mathcal{I}_{P_D/P_S}$. Under point `AdEx`, $\mathcal{I}_{\text{spike}} \equiv 0$ and $\mathcal{I}_{\text{burst}} \equiv 0$ identically because $H_\psi$ does not feed back onto point spikes. | `10` new `8 s` CPU runs (`D1` seeds `1..10`; `D0` reuses `Stage2:Ref` + optional `record_v=True` replay) |
| **Tier 2 (`CL1-2Comp`, dendritic-shunting)** | 2-compartment somatic–dendritic `E` neuron (absent from `jaxfne 0.5.8` `AdEx`) | Non-zero $\mathcal{I}_{\text{spike}}$ and $\mathcal{I}_{\text{burst}}$ plus separate dendritic $V_d(t)$ vs somatic $V_s(t)$ realized charge | Requires bounded 2-comp `AdEx` emitter or parity migration to `JaxFNE >= 0.5.13` (`HHMorphology`) |

---

## 3. All Eight Required Scientific Controls (`C1–C8`)

1. **Frozen `N0` baseline (`C1`):** `D0` is `e2_3unit_n4000_dens_k1_kd1_sst15` (`Stage2:Ref`).
2. **Seed-paired simulations (`C2`):** Exact paired seeds across all four `2 × 2` cells (`n = 5` per split).
3. **Fixed integrated conductance (`C3`):** `D1` uses symmetric `isomSm20_isomD20` (`-20 pA` on `S:SOM`, `+20 pA` on `D:SOM`, zero net current offset), conserving all synaptic weights, `tau_sst = 15 ms`, and receptor definitions (`test_cl1_tier1_caminos_layout_preserves_integrated_conductance`).
4. **Realized synaptic charge (`C4`):** `compute_realized_synaptic_charge` compares $Q_{\text{real}} = \sum_t g(t)(E_r - \bar{V}_E(t))\,\Delta t$ against $Q_{\text{ref}}$ ($V_{\text{ref}} = -65\text{ mV}$) using `record_v=True`.
5. **Population spike spectra (`C5`):** `compute_population_spike_spectra` isolates dynamical `10–30 Hz` and `50–150 Hz` generation from field projection.
6. **Compartment-resolved currents (`C6`):** `6`-block (`P_S, P_M, P_D, P_inter`) + synaptic/return (`K_syn`, `K_ret`) decomposition.
7. **Fixed observation operator (`C7`):** Locked `unipolar_inf` and `ref_guide_tube_200um` only (zero fitting/selection).
8. **Independent confirmation (`C8`):** `verify_discovery_confirmation_split` enforces disjoint `DISCOVERY_SEEDS = (1, 2, 3, 4, 5)` and `CONFIRMATION_SEEDS = (6, 7, 8, 9, 10)` prospectively.

- **Synthetic Qualification Receipts:** [test_lansa_cl1_closed_loop_2x2.py](file:///mnt/d/repos/_jomission_clone_2/tests/test_lansa_cl1_closed_loop_2x2.py) (`5 passed in 0.35 s`, zero spiking simulations).
- **Visualization Contract:** Before any scoring, `D1` must produce `V0` schematic and `V1` `1 s` raster (`manifests/visualization_contract.json`), followed by `V2` final raster and `V3` summary figures.
