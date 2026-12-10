# Pre-Execution Protocol: Controlled Fixation Learning-Stability Interventions (`L0`–`L4`, `seed 2025`, `k_v = 0.0`)

**Status:** **SEALED BEFORE EXECUTION** (`dev`, `seed 2025` development only; held-out `seed 2026` remains strictly locked).

---

## 1. Opponent-Pair $(c, d)$ Coordinate Geometry

For each axis-segregated opponent motor pool pair $(W_+, W_-)$ (same-axis inputs on $(+x/-x)$ or $(+y/-y)$):
$$c = \frac{W_+ + W_-}{2}, \qquad d = \frac{W_+ - W_-}{2}.$$
Because synapses are nonnegative ($W_+, W_- \ge 0$), admissible weights satisfy $c \ge |d|$. Consequently, the common-mode weight energy fraction satisfies the exact mathematical lower bound:
$$\frac{\|W_{\mathrm{cm}}\|_F^2}{\|W\|_F^2} = \frac{\sum c^2}{\sum (c^2 + d^2)} \ge \frac{1}{2} \quad (50\%),$$
with excess common-mode energy fraction $\frac{2\sum W_+ W_-}{\|W\|_F^2} \ge 0$ vanishing if and only if $W_+ W_- = 0$ on every opponent pair. Away from the $c = |d|$ boundary, common-mode changes ($\Delta c \neq 0, \Delta d = 0$) preserve differential control $d$ until nonnegative clipping ($W = 0$), upper clipping ($W = 3.0$), row-norm capping ($\|W_i\|_2 \le 1.60$), or spiking nonlinearity couples the two modes.

---

## 2. Frozen Intervention Arms (`seed 2025`, `k_v = 0.0` Strictly)

All 5 arms share identical initialization ($W_0 = 0.30 \cdot M_{\mathrm{axis}}$, $4\times 8$ axis-segregated mask), plant ($\beta = 0.5, k = 0.0, k_v = 0.0$ strictly), reward (`lyap_av0p15`, $\alpha_v = 0.15$), eligibility timescale ($\tau_e = 0.80\text{ s}$), delay ($3$ steps $= 60\text{ ms}$), decorrelated training initial velocities ($v_0 \sim \mathcal{U}[-3.0, 3.0]^2$), row-norm cap ($1.60$), training horizon ($120$ episodes, $150$ intervals/ep), and paired RNG seed (`seed = 2025 + 35 = 2060`):

1. **`L0_baseline_replay`:** Exact deterministic replay of `lyap_av0p15__tau_0p8` ($\eta_0 = 4.50$, $\sigma_{\xi,0} = 0.85$, standard independent updates). Must match sealed `stage1_timescale_factorial_2025.json` (`max_abs_diff < 1e-6`).
2. **`L1_opponent_paired_plasticity`:** Projects each raw 3-factor update $\Delta W_{\mathrm{raw}} = \eta\,\Delta t\,\mathrm{mod}\cdot \mathrm{elig}$ onto the differential opponent subspace: $\Delta d = \frac{1}{2}(\Delta W_+ - \Delta W_-)$, applied as $(+\Delta d, -\Delta d)$ prior to $[0, 3]$ clipping and row-norm capping ($\eta = 4.50, \sigma_\xi = 0.85$ unchanged).
3. **`L2_settling_plasticity_anneal`:** Computes per-episode terminal settling score $s_{\mathrm{ep}} = \exp(-\bar{r}_{\mathrm{last50}} / 2.5)$ and EMA $\bar{s} \leftarrow 0.85\,\bar{s} + 0.15\,s_{\mathrm{ep}}$ ($\bar{s}_0 = 0.0$), scaling learning rate $\eta_{\mathrm{eff}} = \eta_0(1 - 0.85\,\bar{s})$ (floor $0.15\,\eta_0$; $\sigma_\xi = 0.85$ and standard updates unchanged).
4. **`L3_settling_exploration_anneal`:** Uses the identical settling EMA $\bar{s}$ to scale motor exploration noise $\sigma_{\xi,\mathrm{eff}} = \sigma_{\xi,0}(1 - 0.85\,\bar{s})$ (floor $0.15\,\sigma_{\xi,0}$; $\eta = 4.50$ and standard updates unchanged).
5. **`L4_combined_intervention`:** Applies `L1 + L2 + L3` jointly with the exact same frozen formulas.

---

## 3. Pre-Registered Estimands (Logged at Every Episode `0..120` & Jacobian Probed Every `5` Episodes `0, 5, ..., 120`)

1. **Stability occupancy:** Fraction of probed checkpoints $n \in \{5, 10, \dots, 120\}$ inside $\mathcal{S} = \{\theta : \alpha(A(\theta)) < 0\}$.
2. **First-exit time $\tau_{\mathcal{S}}$ & dwell duration:** $\tau_{\mathcal{S}} = \inf\{n > n_{\mathrm{enter}} : \alpha(A(\theta_n)) \ge 0\}$ (right-censored at `120`) and dwell $\tau_{\mathcal{S}} - n_{\mathrm{enter}}$.
3. **Stability margin:** Mean and terminal $-\alpha(A(\theta))$ across probed checkpoints.
4. **Differential-mode diffusion:** Episode-wise $\mathrm{SD}(\Delta d)$, Péclet $\mathrm{Pe}_d = |\mu_{\Delta d}|/\mathrm{SD}(\Delta d)$, and late-training (`ep 80..120`) mean $\|\Delta d_n\|_F$ and $\|\Delta W_n\|_F$.
5. **Common-mode & excess common-mode energy:** $\|W_{\mathrm{cm}}\|_F^2 / \|W\|_F^2$ ($\ge 50\%$) and excess fraction $\frac{2\sum W_+ W_-}{\|W\|_F^2}$.
6. **Boundary & clipping dynamics:** Fraction of interval-synapse steps hitting $W=0$ or $W=3.0$, row-norm cap engagement, and **boundary-return count** (number of episodes where a weight at $W \le 10^{-6}$ rebounds to $W > 10^{-3}$, distinguishing reflecting vs. absorbing boundary behavior).
7. **Autonomous $k_v = 0.0$ fixation performance (`dev_starts_2025`, $n=20, 10.0\text{ s}$):** `acquisition_rate`, `sustained_fixation_rate`, `mean_occupancy`, `rmst_10s_s`, and `normative_J_mean` (vs. CARE LQR $J^* = 40.16$).

---

## 4. Exploratory Qualification & Holds

- An intervention qualifies as improving learning stability on `seed 2025` if it raises stability occupancy and dwell duration $\tau_{\mathcal{S}} - n_{\mathrm{enter}}$ over `L0`, reduces late differential diffusion $\|\Delta d_n\|_F$ or excess common-mode energy, and lowers normative cost $J$ (or increases `sustained_fixation_rate`) at $k_v = 0.0$.
- **Hold:** Held-out `seed 2026` remains strictly locked regardless of `seed 2025` outcomes.
