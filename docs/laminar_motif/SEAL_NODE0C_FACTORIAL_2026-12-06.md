# Sealed Pre-Execution Specification: Node 0c Orthogonal Operator-Factorization Factorial (`Auth N0c`, 2026-12-06)

> **Authorization:** `Auth N0c` approved at `8948a18b238d6cdb03889f048da2dc2a86ba6a92` (2026-12-06).
> **Protocol:** [PROTOCOL_NODE0C_FACTORIAL_2026-12-06.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/PROTOCOL_NODE0C_FACTORIAL_2026-12-06.md).
> **Hard Boundaries:** Zero new spiking simulations. Zero observation-operator optimization against motif `r`. Frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), **Auth C**, `PVE-KIN-2` execution, **`EPH-2`**, sealed [node0_replay/summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/summary.json), sealed [node0b_source_decomp/summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/summary.json), and the omission firewall remain unchanged.

---

## 1. Pre-Seal Qualifications (Locked Before Execution)

1. **Factorial orthogonality is not physical independence:** Morphology (`M`) changes cable structure ($A^{-1}$) and lead-field geometry ($L$) simultaneously. Balanced factor assignment enables exact orthogonal statistical decomposition ($\eta^2$) but does not eliminate physical coupling.
2. **DC conservation is not charge conservation:** $F(0) = 1$ preserves the integral of the filtered input conductance kernel ($\int g(t)\,dt$). Actual synaptic charge depends on the membrane driving force ($E_r - V(t)$).
3. **Anatomical admissibility (`somatic` SST control):** `somatic` SST targeting (`T = "somatic"`) is a **mechanistic control**, not anatomically admissible unless independently justified for the modeled SST interneuron population.
   - Primary `432`-cell grid is partitioned strictly into **`admissible_dendritic_324`** (`T in {distal_apical, proximal_apical, basal}`) and **`somatic_control_108`** (`T == "somatic"`).
   - Companion `36`-cell all-layer grid is partitioned strictly into **`admissible_27`** (`T != "somatic"`) and **`somatic_control_9`** (`T == "somatic"`).
4. **Selection versus confirmation:** Any configuration passing the central falsifier is an **exploratory candidate reconstruction**, not independent confirmation; evaluating `432 + 36` configurations on the same frozen trajectories does not establish out-of-sample validation.
5. **Unnormalized higher-order remainder:** The five main effects and ten two-way interactions do not necessarily exhaust factorial variance. The unnormalized `higher_order_eta2` (and `three_way_eta2` in the companion grid) is preserved verbatim rather than renormalizing reported contributions.

---

## 2. Prospective Outcome Disposition Matrix (Evaluated Strictly on `admissible_dendritic_324`)

| Outcome Disposition | Criterion (`admissible_dendritic_324`) | Scientific Disposition |
|---|---|---|
| `CANDIDATE_JOINT_RECONSTRUCTION` | `n_pass_ab_gm060_ord >= 1` (`r_ab >= 0.60`, `r_gm >= 0.60`, all `Inv1–Inv3`, `A2`, `O38S` orderings) | Candidate forward-model reconstruction; independent confirmation required |
| `PARTIAL_AB_GAMMA_PRESERVED_030` | `n_pass_ab_gm060_ord == 0` and `n_pass_ab_gm030_ord >= 1` (`r_gm >= 0.30` but `< 0.60`) | Partial recovery, not full joint reconstruction |
| `AB_RECOVERED_GAMMA_DISRUPTED` | `n_pass_ab_gm030_ord == 0` and `n_pass_ab_gamma_disrupted >= 1` (`r_ab >= 0.60`, `r_gm < 0.30`) | Spatial redistribution insufficient for joint organization |
| `SENSITIVE_NO_ADMISSIBLE_RECOVERY` | `max_r_ab_admissible < 0.60` and `max_r_ab_admissible >= 0.0` | Transition to closed-loop circuit revision (prioritized by ANOVA $\eta^2$) |
| `NEGATIVE_NULL_FACTORIAL` | `max_r_ab_admissible < 0.0` across all `324` admissible cells | Transition to closed-loop circuit revision |
| `STOP_GATE_FAILURE` | Any `C1–C5`, `tau_sst_e_ms == 15.0`, `K2` SHA-256, `VmHWM < 1000 MB`, or baseline parity fails | Fail-closed stop |

**Strategic Boundary:** Close the passive forward-model investigation after Node 0c unless a specific unresolved mechanism warrants an additional bounded test. Prioritize subsequent closed-loop mechanistic experiments based on the resulting evidence.
