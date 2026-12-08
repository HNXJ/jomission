# Fixation / Plasticity Boat: Consolidated Mathematical Foundations, Receipt Audit & Owner Decision Packet (2026-12-08)

**Status:** `ZERO_SIMULATION_FOUNDATION_COMPLETE / AWAITING_OWNER_DECISIONS`  
**Code & Tests:** [env.py](file:///mnt/d/repos/_jomission_clone_2/jomission/fixation_boat/env.py), [stats.py](file:///mnt/d/repos/_jomission_clone_2/jomission/fixation_boat/stats.py), [test_fixation_boat_env.py](file:///mnt/d/repos/_jomission_clone_2/tests/test_fixation_boat_env.py) (`6 passed`, dev `seed 2025` only, held-out `seed 2026` untouched).  
**Receipt Audit:** [audit_fixation_boat_receipts.py](file:///mnt/d/repos/_jomission_clone_2/scripts/audit_fixation_boat_receipts.py), [receipt_integrity_audit.json](file:///mnt/d/repos/_jomission_clone_2/results/fixation_boat/receipt_integrity_audit.json).

---

## 1. Exact Mathematical Foundations (`DERIVED` & Numerically Verified)

### 1.1 Restoring-Force Confound Theorem (`B03 / B09 / B10`)
For the 2D boat plant $\ddot{p} + \beta\dot{p} + K p = a(t)$ with passive restoring stiffness $K > 0$, damping $\beta > 0$, zero neural control $a(t) \equiv 0$, initial radius $r(0) = r_0$, and $\dot{p}(0) = 0$:
- The Lyapunov energy $V(p, v) = \frac{1}{2}\|v\|^2 + \frac{K}{2}\|p\|^2$ satisfies $\dot{V} = -\beta\|v\|^2 \le 0$, proving global asymptotic convergence to $(0, 0)$ with zero neural control.
- At the reported browser-artifact parameter $(K=1.0,\ \beta=2.0,\ r_0=5.0)$, the system is critically damped ($\lambda = -1$), giving the closed-form trajectory:
  $$r(t) = 5(1 + t)e^{-t} \implies r(20\text{ s}) = 105\,e^{-20} = 2.164 \times 10^{-7}.$$
- **Consequence:** Any nonzero $K > 0$ invalidates fixation acquisition or occupancy as evidence of learned control unless paired against matched zero-drive and $K = 0$ ablation controls (`test_passive_restoring_force_confound_matches_analytic`).

### 1.2 Case 1 / Case 3 Observability-Symmetry Theorem (`B05`)
Let $g_{\mathrm{Case1}}(x,y) = (|x|, |y|)$ and $g_{\mathrm{Case3}}(x,y) = \sqrt{x^2+y^2}$. Both encoders are strictly invariant under antipodal reflection $(x, y) \mapsto (-x, -y)$. Consequently, for **any** memoryless static policy $a = \pi(g(p))$ and any antipodal pair $\{p, -p\}$:
$$\langle a(p), \hat{p} \rangle + \langle a(-p), -\hat{p} \rangle = \langle \pi(g(p)) - \pi(g(p)), \hat{p} \rangle = 0.$$
Thus any memoryless controller has identically zero mean radial restoring force across isotropic starts (`test_case1_case3_observability_symmetry_null`), proving that `Case 1` and `Case 3` strictly require history/recurrence/exploration to acquire fixation, motivating the `Case 2 -> Case 1 -> Case 3` ablation ladder.

---

## 2. Read-Only Receipt Integrity Audit (`OBSERVED`)

From [receipt_integrity_audit.json](file:///mnt/d/repos/_jomission_clone_2/results/fixation_boat/receipt_integrity_audit.json):
- **Verified Frozen Specs & `dev100` v1:** `criteria_v1_frozen.md` (`d57fd981...`), `criteria_v2.md` (`2b610a9b...`), `dev100_model.py` (`233a263f...`). `P1 = 20/20`, `N1 = 0/20`, `T05 = 20/20`; `R1` PASS (`0.0 Hz`), `R2` FAIL (`E = 250.0 Hz`), `R3` PASS (`297.5 Hz`), `R4` FAIL (`325.0 Hz`).
- **V0 Regression:** `start_00` in `v1` and `v2` is bitwise-identical (`600` errors, `601` positions), **but** `V0_source_0.5.9.log` records no `jaxfne` git SHA (`G6`), `dev100_closed_loop.py` SHA (`0b84388b...`) drifted from the `v1` receipt post-migration, and 10-neuron `EX-28` raw receipts live outside tracked paths.

---

## 3. Concrete Transfer Map from `JaxFNE v0.5.13` & `LANSA`

1. **`JaxFNE` `dev@36164e0d` (`v0.5.13`, pending `D1` pin ruling):**
   - `jaxfne/paradigm.py:954-1196` already merges `SailorConfig`, `sailor_step`, `sailor_decode`, `sailor_neural_rollout`.
   - `jaxfne/hdp_rule.py` provides native JIT/CUDA-verified `eligibility_trace_gain` (`:497-533`, scaffold for `S4–S7`), `trace_stdp`/`trace_ltp`/`trace_ltd` (`:536-656`, scaffold for `S8`), and `superpose_hdp_rules` (`:659-833`).
2. **LANSA `H_CL1_T3` Discipline:** Adopt pre-execution seal + synthetic positive/negative oracles + `V0–V3` visualization contract + paired Holm inference before any confirmatory `seed 2026` run.

---

## 4. Prospective 100-Point Quality Rubric (`PROPOSED`, Freeze Before Confirmatory Runs)

- **Scientific validity (40):** positive, zero-drive, and `K=0` restoring-force controls pass (`15`); pre-registered estimand & falsifiers (`15`); competing explanations & limitations (`10`).
- **Evidence & reproducibility (35):** hashed receipts + pinned `jaxfne` SHA (`15`); held-out `seed 2026` single-use purity (`10`); negative/null results preserved (`10`).
- **Manuscript quality (25):** bioRxiv narrative & Methods (`10`); `V0–V3` + main/supplement figures (`10`); clean build & metadata (`5`). Hard-gate caps (`DEFECT <= 49`, `UNKNOWN <= 89`, `UNKNOWN = 0` points).

---

## 5. Minimal Irreducible Owner Decision Table (`OPEN-83`, Consolidated to 4 Decisions)

Previously fragmented items (`B05` symmetry, `U4–U7` bootstrap tie/stream/distinctness options, `E5` HDP defaults) are mechanically resolved in `jomission/fixation_boat/{env,stats,theory}.py` and `results/fixation_boat/closed_loop_theory_and_qualification.json`. Only **4 genuine scientific/architectural decisions** remain for Hamm:

| ID | Decision Needed | Ranked Options (Recommended First) | Consequences / Blocks |
|---|---|---|---|
| **`D-FIX-1`** | **Programme & Manuscript Scope** (reconcile `Plasticity Boat` `S1–S8` vs. `Solmind Fixation Boat` `Case 2/1/3` + `V1->V4->LIPd->8Ad->46d`) | **(1) Recommended — Unified 2-stage paper:** Stage A qualifies `Case 2 -> Case 1 -> Case 3` + `2000 ms` ITI on the factorized Chen 2023 hierarchy; Stage B runs `S1–S8` plasticity competition on the qualified closed-loop circuit. **(2)** `S1–S8` 100-neuron only. **(3)** Two separate papers. | Freezes target architecture, `Case 1/3` active-probe inclusion, and `paper/jomission_fixation_v1/` scope. |
| **`D-FIX-2`** | **Baseline Calibration & Engine Pin** (`dev100` `R2/R4` epileptic saturation `250/325 Hz` + sum-vs-mean decoder + `JaxFNE` version) | **(1) Recommended — Retire `dev100` v1/v2 (`g_d=24`), calibrate `g_d` (`~4`) + opponent mean decoder (`kappa`), and pin `JaxFNE >= 0.5.13` (`36164e0d`+)** for Boat lineage (keeping LANSA `0.5.8` separate). **(2)** Keep `0.5.8` without `SailorConfig`. | Unblocks `R1–R4` resting pass and `S4–S8` `eligibility_trace_gain`/`trace_stdp`. |
| **`D-FIX-3`** | **Plant Confound & Trial-Timing Freeze** (passive restoring `K` and active hold duration) | **(1) Recommended — Freeze `K = 0.0` baseline and `active_duration_s = 1.0 s` (`50` steps, `10.0 s` timeout)**; allow `K > 0` only as an explicit sensitivity control. **(2)** Nonzero `K` baseline (invalidates zero-action controls per Theorem 1). | Locks confound-free negative controls (`N1`) and state-machine acceptance criteria. |
| **`D-FIX-4`** | **Two-Gate Confirmatory Authorization** (`dev_starts_2025` tuning vs. single-shot `seed 2026` lock) | **(1) Recommended — Authorize Stage-A/B development on `dev_starts_2025` (`n=20`) first, requiring `P1, N1, R1–R4, V0–V1` green before unlocking single-shot `seed 2026` (`m=7` Holm, $\alpha=0.05$).** **(2)** Unlock `seed 2026` immediately (risks burning held-out seed on uncalibrated `dev100`). | Protects single-shot held-out `seed 2026` purity and enforces `V0–V3` contract. |

---

## 6. Chen et al. (2023) Anatomical Constraints & GDSS Audit (2026-12-08)

- **Manuscript vs. Programme Separation:** Fixation bioRxiv manuscript quality is **`NOT SCORABLE (N/A; 0% manuscript completion)`**; Programme Maturity is **48/100** following the Chen et al. (2023) anatomical audit (`CHEN2023_ANATOMICAL_AUDIT_AND_REFINEMENTS_2026-12-08.md`).
- **GDSS Audit of JaxFNE Scaffolds:** `jaxfne/builders.py` (`L1 50% E`, `L6 0% PV`) and `jaxfne/_construct_population.py` (`L1 75% E`, `L4 25% E`, `L6 10% E / 50% VIP`) are contradicted by Chen et al. (2023) `mmc5.xlsx` (`E = 80.19%–87.90%` across 143 regions; `VIP_total = 1.76%–2.95%` of neurons; substantial `PV` in `L5/L6`).
- **Transferred Area Constraints (`jaxfne/anatomy_chen2023.py`):** Provides normalized `CC BY 4.0` `mmc5.xlsx` compositions for the Fixation hierarchy `V1` (`87.90% E`, `4.07% PV`, `4.26% SST`, `1.76% VIP`) → `V4` (`85.84% E`, `4.05% PV`, `5.03% SST`, `2.35% VIP`) → `LIPd` (`84.67% E`, `4.24% PV`, `5.21% SST`, `2.57% VIP`) → FEF `8Ad/8Av` (`83.88%/83.63% E`, `4.97%/4.92% PV`, `5.02%/5.00% SST`, `0.322%/0.327% CHC`) → dlPFC `46d/46v` (`85.17%/85.29% E`, `4.19%/4.11% PV`, `4.91%/4.89% SST`, `0.312%/0.305% CHC`).
- **Non-Inference Boundary:** Transcriptomic compositions constrain population fractions only; synaptic weights, compartment targeting, and `GRIN2B` (NMDA GluN2B) timescale lengthening remain separate modeling hypotheses.
