# `H_CL1_T3` Stage 2B Pre-Execution Seal: `2 × 2` (`Factor A: FF Routing` × `Factor B: FB Routing` at baseline `C0`) (2026-12-07)

**Status:** `SEALED_PRE_EXECUTION / AUTHORIZED_AUTONOMOUS_CHAIN`  
**Parent Evidence & Runtime:** [CL1_T3_STAGE1_EVIDENCE_PACKET_2026-12-07.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/CL1_T3_STAGE1_EVIDENCE_PACKET_2026-12-07.md) (`STAGE1_FF_ENHANCEMENT_SUPPORTED`), [CL1_T3_STAGE2A_EVIDENCE_PACKET_2026-12-07.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/CL1_T3_STAGE2A_EVIDENCE_PACKET_2026-12-07.md) (`STAGE2A_NO_SHIELDING_INTERACTION_NULL`), canonical JaxFNE execution-path emitter code SHA `3153d973b49503f512409839d6431c306ce12f90` (`git diff --stat 3153d973..HEAD -- jaxfne/emitters_adex2comp.py jaxfne/emitters_adex.py jaxfne/_construct_adex.py` is empty; Stage 2B `dev` HEAD `a8b820263679957e72f8a87e404b5ab8dc3e63b4`).  
**Driver & Qualification Receipt:** [lansa_cl1_t3_stage2b_run.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_cl1_t3_stage2b_run.py), [stage2b_qual_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_tier3_stage2b_qual/stage2b_qual_summary.json) (`gates.all_ok = true`).  
**Visualization Contract (`V0` & `V1`):**  
- `V0`: [jaxfne_network_hspice.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2b/jaxfne_network_hspice.png) (`text_overlaps = 0`)  
- `V1`: [raster_initial_1000ms.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2b/raster_initial_1000ms.png) (`text_overlaps = 0`)  
- `V2`, `V3`: Generated upon Stage 2B completion.

---

## 1. Frozen `2 × 2` Design, Nomenclature Mapping & `1.0 s` Qualification

- **Nomenclature Mapping (resolving `H_CL1_T3_PROSPECTIVE_DESIGN_2026-12-07.md` vs Stage 1 `B0`):**
  - **`B_dend` (`fb_comp = 1`):** `FB` rules (`x_S_M_e_{e,pv,som}`, `x_D_M_e_{e,pv,som}`) target **dendrite (`1`)**. Implemented by **16 reused sealed Stage 1 runs** (`A0_B0_C0` and `A1_B0_C0` × `s1..s8`).
  - **`B_soma` (`fb_comp = 0`):** `FB` rules flipped to **soma (`0`)** at matched nominal weights (`0.0` `edge_weight_nS` diff). Implemented by **16 new Stage 2B runs** (`A0_Bsoma_C0` = `CTRL_SWAP` wiring `ff=1, fb=0`, and `A1_Bsoma_C0` `ff=0, fb=0` × `s1..s8`).
- **Frozen Execution Parameters (`32` total runs):** Paired seeds `s1..s8`, `T = 8.0 s` (`2.0 s` discard, `6.0 s = 15 × 0.4 s` periods), `dt = 0.1 ms`, `A_tone = 2.5 pA` orthogonal multisine (`0.0` probe diff across all 4 cells), baseline `C0` (`+0 pA` on `S_SOM`), `edge_delivery = "event"`, `ext_comp = 0`.
- **`1.0 s` Qualification (`seed = 1`, `gates.all_ok = true`):**
  - `A0_Bsoma_C0`: `S_E = 0.9453 Hz`, `M_E = 4.9260 Hz`, `D_E = 3.7858 Hz`, `M_E g_AMPA_soma = 1.5161 nS`, `M_E AMPA_soma = +89.4204 pA/cell`.
  - `A1_Bsoma_C0`: `S_E = 0.9378 Hz`, `M_E = 2.1844 Hz`, `D_E = 5.9781 Hz`, `M_E g_AMPA_soma = 2.1972 nS`, `M_E AMPA_soma = +137.2365 pA/cell`.
  - Synthetic `T_{Iax,M <- r_S}` dipole phase controls: `180 deg` inverted `cos_dphi = -0.99999` (`dphi = +179.86 deg`); `0 deg` in-phase `cos_dphi = +0.99999` (`dphi = +0.03 deg`).
  - `max_probe_diff_pA = 0.0`, `max_cov_identity_rel_err = 8.25e-7 < 1e-4`.

---

## 2. Primary `2 × 2` Estimands (`m = 3` Holm–Bonferroni `alpha = 0.05`)

Minimum attainable exact two-sided paired sign-flip p-value at `n = 8` is `p_min = 2/2^8 = 0.0078125` (attainable significance does not establish statistical power).

1. **`Delta_G_FB_ab` (predicted `< 0`):** `0.5 * ((|G_{S->M}|_ab(A0, Bdend) - |G_{S->M}|_ab(A0, Bsoma)) + (|G_{S->M}|_ab(A1, Bdend) - |G_{S->M}|_ab(A1, Bsoma)))`.
2. **`Delta_DAI_SM_ab` (predicted `< 0`):** `0.5 * ((DAI_{S->M,ab}(A0, Bdend) - DAI_{S->M,ab}(A0, Bsoma)) + (DAI_{S->M,ab}(A1, Bdend) - DAI_{S->M,ab}(A1, Bsoma)))`, where `DAI_{S->M} = -DAI_G`.
3. **`Cos_Dipole_Flip_ab` (predicted `< 0`, Falsifier F2):** `0.5 * (cos_dphi_ab(A0) + cos_dphi_ab(A1))` from complex instrumental transfer `T_{Iax,M <- r_S}(f)` over `F_S_ab = (12.5, 15.0, 22.5, 25.0) Hz` (`cos(Delta phi) < 0` tests `|Delta phi| > 90 deg` axial dipole polarity inversion between `B_dend` and `B_soma`).
- **Manipulation Check (`m_soma_ampa_ok`):** `M_E` `AMPA_soma` current (`B_soma - B_dend`, where `B_dend == 0.0`) `> 0` with `p_perm_exact <= 0.05` in both `A0` and `A1`.
- **Co-Reported Controls:** Simple effects `B_dend - B_soma` within `A0` and `A1`, `A × B` interactions, `gamma` (`50–100 Hz`) transfer & dipole phase, closed-loop `|T_{S->M}|` and `|T_{M->S}|`, `M_E` `V_s/V_d` and `AMPA_soma/AMPA_dend`, and 9-ch / 12-ch dual-reference LFP (`r_ab`, `r_gm`, `P_D/P_S`).

---

## 3. Deterministic Outcomes, Scope Boundary & Stop States

- `STAGE2B_FB_ATTENUATION_AND_DIPOLE_FLIP_SUPPORTED`: all 3 primary contrasts `< 0` (`p_holm <= 0.05`) and `m_soma_ampa_ok`.
- `STAGE2B_FB_ATTENUATION_NO_DIPOLE_FLIP`: `Delta_G_FB_ab < 0` and `Delta_DAI_SM_ab < 0` (`p_holm <= 0.05`), `Cos_Dipole_Flip_ab` not significant `< 0`.
- `STAGE2B_DIPOLE_FLIP_ONLY`: `Cos_Dipole_Flip_ab < 0` (`p_holm <= 0.05`), neither `FB` communication contrast significant `< 0`.
- `STAGE2B_PARTIAL_FB_EFFECT`: exactly one of `{Delta_G_FB_ab, Delta_DAI_SM_ab}` passes `< 0` (`p_holm <= 0.05`).
- `STAGE2B_FB_ROUTING_NULL`: none of the communication contrasts or dipole flip pass Holm `<= 0.05`.
- `STAGE2B_STOP_STATE_TRIGGERED`: any run fails rate (`[0.1, 100] Hz`), voltage (`[-95, -30] mV`), or finiteness bounds, OR `not m_soma_ampa_ok`.
- **Preserved Holds:** `Auth C`, `PVE-KIN-2`, `EPH-2`, `D8`, omission firewall, `JaxFNE v0.5.13` release stop, `G-0` freeze, no `Ca²⁺`/bAP expansion, and `paper/jomission_lansa/main.pdf`.
