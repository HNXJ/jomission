# Pre-Execution Protocol: Fixation Three-Part Learning Rule & Component Ablations (`T0–T4`)

**Date:** 2026-12-10
**Scope & Holds:** Development `seed 2025` ONLY; $k_v = 0.0$ strictly (autonomous damping, zero external velocity decoder damping). Held-out `seed 2026` remains strictly **LOCKED**. Existing frozen Stage 1 acceptance criteria remain **UNCHANGED**; the `50%` sustained-fixation target is explicitly an **intermediate development target**, not a replacement acceptance criterion.

---

## 1. Pre-Registered Experimental Arms (`120` Training Episodes, `150` Intervals/Ep, `dev-100` $g_d^* = 2.0$)

All five arms share identical initial weights ($0.30$ masked to axis-segregated `4x8` topology), identical `seed = 2025 + 35 = 2060` noise/start sequence, `JitLifRunner` bit-equivalence (`max_spike_diff == 0`), and `20` `seed 2025` evaluation starts (`10 s = 500` intervals) at checkpoints `{40, 80, 100, 120}`:

| Arm | `w_norm_target` | Modulation $\mathcal{N}(R_t)$ | Learning-Rate Consolidation $\eta(q_n)$ | Mechanism Isolated |
|---|---|---|---|---|
| `T0_baseline_L0` | `1.60` | Raw unbounded `mod` | Constant $\eta_0 = 4.50$ | Exact replay parity vs. sealed `L0` ($\le 10^{-9}$) |
| `T1_headroom_only` | `3.20` | Raw unbounded `mod` | Constant $\eta_0 = 4.50$ | Differential gain headroom alone |
| `T2_headroom_plus_bounded_mod` | `3.20` | $R_0 \tanh(\mathrm{mod}/R_0)$, $R_0 = 2.0$ | Constant $\eta_0 = 4.50$ | Headroom + bounded modulation (no $\Delta c = 0$ projection) |
| `T3_headroom_plus_consolidation` | `3.20` | Raw unbounded `mod` | Behavior-observable slow $q_n$ + hysteresis | Headroom + competence consolidation |
| `T4_full_three_part_rule` | `3.20` | $R_0 \tanh(\mathrm{mod}/R_0)$, $R_0 = 2.0$ | Behavior-observable slow $q_n$ + hysteresis | Full 3-part rule |

### Behavior-Observable Consolidation Specification (`T3`, `T4`; zero privileged Jacobian access)
At the end of each training episode $n$:
- $C_n = \frac{1}{50}\sum_{t=101}^{150} \mathbf{1}(\|p_{n,t}\|_2 \le 1.0)$ (fraction of final $1.0$~s spent inside `ACQ_RADIUS = 1.0`).
- $q_n = 0.90\,q_{n-1} + 0.10\,C_n$ ($q_0 = 0$).
- $q_{\mathrm{peak},n} = \max(0.98\,q_{\mathrm{peak},n-1},\, q_n)$ (slow hysteresis decay).
- $\eta_{\mathrm{eff},n+1} = \eta_0 \max\!\left(0.10,\; 1.0 - 0.90 \min\!\left(1.0,\, q_{\mathrm{peak},n} / 0.35\right)\right)$.

---

## 2. Pre-Registered Primary Estimands
For every arm and checkpoint (`{40, 80, 100, 120}`):
- Acquisition rate and sustained-fixation rate ($n_{\mathrm{comp}} \ge 1$) with 95% Wilson CI.
- Retention ratio `sust_120 / max(sust_100, 1e-6)` and normative cost `J`.
- Stability occupancy `Occ(S)` and first-exit time $\tau_{\mathcal{S}}$ across all 25 probes (`ep = 0, 5, ..., 120`).
- Max row L2 norm, minimum boundary proximity $h_{\min}$, and late differential diffusion $\|\Delta d_n\|_F$ (`ep 80..120`).
