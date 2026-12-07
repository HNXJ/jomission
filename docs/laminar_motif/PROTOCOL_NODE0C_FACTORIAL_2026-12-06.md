# Prospective Protocol: Node 0c Orthogonal Operator-Factorization Factorial (`Auth N0c` Candidate, 2026-12-06)

> **Status:** **READY FOR EXACT-SHA AUTHORIZATION (`Auth N0c`).** Zero real-trajectory scoring has been executed.
> **Hard Boundaries:** Zero new spiking simulations. Zero observation-operator optimization against motif `r`. Frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), **Auth C**, `PVE-KIN-2` execution, **`EPH-2`**, sealed [node0_replay/summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/summary.json), sealed [node0b_source_decomp/summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/summary.json), and the omission firewall remain unchanged.

---

## 1. Mathematical Factorization

For a passive multicompartment cable with axial conductance $G_{\mathrm{ax}}$, leak conductance $G_m$, membrane capacitance $C_m$, synaptic current injection $J(\omega)$, extracellular volume-conductor lead $L$, and recording-reference operator $R$:
$$A(\omega) = G_{\mathrm{ax}} + G_m + i\omega C_m, \qquad Y(\omega) = -R\,L\,G_{\mathrm{ax}}\,A(\omega)^{-1} J(\omega).$$
Node 0c ([lansa_node0c_factorial.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_node0c_factorial.py)) isolates five orthogonal operator factors while holding saved neural conductance trajectories (`g_nS`, $V_{\text{ref}} = -65\text{ mV}$) and `AMPA`/`GABA_PV` placement frozen:

| Factor | Object | Levels | Protected Quantities |
|---|---|---|---|
| **`T` Targeting** | $J(\omega)$ spatial | `distal_apical`, `proximal_apical`, `somatic`, `basal` on `D_GABA_SST` (pairwise disjoint, area-weighted, unit-sum) | Input spectrum, integrated conductance, morphology, $G_{\mathrm{ax}}$, $R$ |
| **`K` Kinetics** | $J(\omega)$ temporal | $\tau_{\text{sst}} \in \{8.0, 15.0, 30.0\}\text{ ms}$ via $F(\omega) = \frac{1 + i\omega\cdot 15}{1 + i\omega\tau_{\text{new}}}$ (`F(0) = 1`) | Targeting, integrated conductance $\int g(t)\,dt$, cable, $R$ |
| **`G` Axial Coupling** | $G_{\mathrm{ax}}$ | $R_a \in \{75.0, 150.0, 300.0\}\,\Omega\cdot\text{cm}$ ($G_{\mathrm{ax}} \propto 1/R_a$) | $G_m$, $C_m$, synaptic input, relative targeting, $R$ |
| **`M` Morphology** | $A^{-1}, L$ | `L5E_mean`, `L5E_j4a`, `L5E_oi15rpy4` (at `L5`), `L6E_51-2a` (at `L6`, apical tip below `L1`) | Matched relative targeting (`T`), $G_{\mathrm{ax}}/G_m/C_m$ specifics, trajectories |
| **`R` Reference** | $R$ | `unipolar_inf`, `ref_guide_tube_200um` ($\phi(z) - \phi(-200\,\mu\text{m})$), `ref_pia_0um` ($\phi(z) - \phi(0\,\mu\text{m})$) | Neural trajectories, cable currents |

- **Primary Design:** Balanced `4 × 3 × 3 × 4 × 3 = 432` cell factorial varying deep `D_GABA_SST` targeting/kinetics, axial resistivity, deep pyramidal morphology, and recording reference. Baseline cell `(distal_apical, 15.0, 150.0, L5E_mean, unipolar_inf)` equals the locked Node 0 `primary` operator.
- **Companion Sub-Grid (`36` cells):** `T_all (4) × K_all (3) × R (3)` applied simultaneously to `S_GABA_SST`, `M_GABA_SST`, and `D_GABA_SST` (holding $R_a = 150\,\Omega\cdot\text{cm}$, `L5E_mean`) to test whether uniform all-layer `SST` redistribution differs from deep-only redistribution.

---

## 2. Cohorts, ANOVA Estimator & Prospective Central Falsifier

- **Cohorts (Strictly Separate):** Primary (`68` archives = `65` distinct SHA-256s; `t8b_ref == eph1_off` unpooled; `e2x` `n=1`) and Secondary `O38S` (`45` distinct archives = `9` arms $\times$ `5` seeds; `o38s_ref_s1` and `o38s_nc_s1` excluded).
- **Balanced 5-Way ANOVA (`compute_balanced_anova_5way`):** Computes exact orthogonal $\eta^2 = \text{SS} / \text{SS}_{\text{total}}$ for all `5` main effects, all `10` two-way interactions, and `higher_order_residual` ($\sum \eta^2 = 1.0$, residual `< 1e-12`) on `Stage2:Ref` and `O38S:pc_ref` (`r_ab`, `r_gm`).
- **Central Falsifier:** Evaluate whether any anatomically admissible factorial cell simultaneously satisfies:
  1. `Stage2:Ref` `r_ab >= 0.60`;
  2. Gamma preservation: `Stage2:Ref` `r_gm >= 0.30` (weak) / `>= 0.60` (joint);
  3. Surviving Node 0 orderings: `Stage2:Ref > A1 (r_ab)`, `T8B:ref > drev (r_gm)`, `T8B:ref > rrev (r_ab)`, `A2 > Ref (mid_gamma)`, and separately `O38S:pc_ref > 8 non-ramp arms (r_ab)`.
- **Deterministic Outcome Matrix:**
  - `RECONSTRUCTED_WITHIN_DESIGN`: `n_cells_pass_joint_gm060 >= 1` (`r_ab >= 0.60` and `r_gm >= 0.60` + all orderings).
  - `PARTIAL_AB_ONLY`: `n_cells_pass_joint_gm030 >= 1` and `n_cells_pass_joint_gm060 == 0`.
  - `SENSITIVE_NO_RECONSTRUCTION`: `max(r_ab) < 0.60` despite significant main/interaction $\eta^2$.
  - `NEGATIVE_NULL_FACTORIAL`: `max(r_ab) < 0.0` across all `432 + 36` cells.
  - `STOP_GATE_FAILURE`: any `C1–C5` parity/Kirchhoff/SHA/`VmHWM` check fails.

---

## 3. Synthetic Qualification Receipts (`C1–C6`) & Cost Projection

Executed via [test_lansa_node0c_factorial.py](file:///mnt/d/repos/_jomission_clone_2/tests/test_lansa_node0c_factorial.py) (`6 passed in 13.33 s`, zero real-trajectory scoring):
- **`C1` Targeting Orthogonality:** All 4 `T_LEVELS` on `L23E`, `L4E`, `L5E_mean`, `L5E_j4a`, `L5E_oi15rpy4`, `L6E_51-2a` are non-empty, unit-sum (`< 1e-14`), pairwise orthogonal (`0.0` dot product), and `distal_apical` matches `_hagen_synapse_weights(..., "GABA_SST")` (`< 1e-15`).
- **`C2` Kinetics DC Conservation:** `F(0) == 1.0`, `F(tau=15) == 1.0`, and `K`-scaling vs. `S`-scaling equivalence `< 1e-14`.
- **`C3` Axial Scaling:** $G_{\mathrm{ax}}(75) = 2\,G_{\mathrm{ax}}(150) = 4\,G_{\mathrm{ax}}(300)$ (`< 1e-14`) with bit-identical `c_nF` and `gl_uS`.
- **`C4` Qualified Morphologies:** `L5E_mean`, `L5E_j4a`, `L5E_oi15rpy4` reach L1; `L6E_51-2a.CNG` terminates below `L1|L2/3`.
- **`C5` Reference & Node 0b Parity:** Baseline `(distal_apical, 15.0, 150.0, L5E_mean, unipolar_inf)` matches Node 0b `primary` (`< 1e-12`); `pia0` contact-0 `< 1e-15`; common-mode nulls `< 1e-12`.
- **`C6` Balanced 5-Way ANOVA:** Exact $\sum \eta^2 = 1.0$ (`< 1e-12`) and `1.0` single-factor / 2-way recovery.
- **Projected Cost (Synthetic Benchmark):** Kernel build `11.07 s`; 1-archive 468-cell scoring `0.537 s`; projected 113-archive total **`~89.8 s`**; observed synthetic `VmHWM = 658.2 MB` (`< 1000.0 MB` gate).
