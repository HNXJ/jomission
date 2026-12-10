# Jomission-Omission (Paper III) — Mathematical Specification & Minimal Recurrent Substrate

**Date:** 2026-12-09
**Status:** `PROSPECTIVE_SPECIFICATION` (zero spiking/omission simulations executed; `empirical_omission_data_accessed = false`).
**Firewall:** Strictly preserves the `AGENTS.md` omission firewall. Zero empirical NWB omission outcomes are accessed, referenced, or used to tune substrate parameters.
**Reserved Owner Decisions:** `D-OM-1` (training sequence probabilities & violation rate), `D-OM-2` (sensory cue convention), `D-OM-3` (slot timing grid).

---

## 1. Two-Dimensional Boat Plant & Orthogonal External Perturbations

Let $\mathbf{x}(t) = [x(t), y(t)]^\top \in [-10, 10]^2$ and $\dot{\mathbf{x}}(t) = \mathbf{v}(t) \in \mathbb{R}^2$ evolve under the damped second-order boat plant:
$$
M \ddot{\mathbf{x}}(t) + D \dot{\mathbf{x}}(t) = \mathbf{u}(t) + \mathbf{w}(t),
\qquad M = I_2,\quad D = \beta I_2\ (\beta = 0.5\text{ s}^{-1}),
$$
where $\mathbf{u}(t) \in [-6, 6]^2$ is the motor command and $\mathbf{w}(t) \in \mathbb{R}^2$ is an external force perturbation composed of $J$ pulses:
$$
\mathbf{w}(t) = \sum_{j=1}^{J} a_j\, h(t - t_j)\, \mathbf{v}_{s_j},
\qquad s_j \in \{A, B\},
$$
with orthogonal unit external-force vectors at $45^\circ$ and $135^\circ$:
$$
\mathbf{v}_A = \frac{1}{\sqrt{2}} \begin{bmatrix} 1 \\ 1 \end{bmatrix},
\qquad
\mathbf{v}_B = \frac{1}{\sqrt{2}} \begin{bmatrix} -1 \\ 1 \end{bmatrix},
\qquad
\mathbf{v}_A^\top \mathbf{v}_B = 0,
$$
and nonnegative pulse envelope $h(\tau)$ supported on $[0, T_p]$ with $\int_0^{T_p} h(\tau)\,d\tau = 1$ (e.g., half-sine or rectangular pulse) and inter-pulse onset interval $T_{\mathrm{ISI}} = t_{j+1} - t_j = T_p + T_D$.

*(Convention note: $\mathbf{v}_A, \mathbf{v}_B$ denote the **external force** directions acting on the boat; opposing compensation therefore applies $-\mathbf{v}_A$ or $-\mathbf{v}_B$.)*

---

## 2. Candidate Four-Pulse Protocols: Training Expectations vs. Test Violations

Every trial begins with a baseline fixation period `Fx` ($[0, t_1)$) followed by four perturbation slots $j \in \{1,2,3,4\}$ (`P1 | D1 | P2 | D2 | P3 | D3 | P4 | D4`).

### 2.1 Training Expectation Distributions (Candidate Protocols)
1. **Periodic `AAAA` (and symmetric `BBBB`):** All 4 slots deliver identical force direction ($a_1=a_2=a_3=a_4=a_0$, $s_{1:4}=AAAA$), establishing both temporal periodicity and directional expectation.
2. **Alternating/Terminating `AAAB` (and symmetric `BBBA`):** Slots 1–3 deliver direction $A$, slot 4 delivers orthogonal direction $B$, establishing sequential prediction of a terminal orthogonal transition.
3. **Matched-History Random Baseline `R_4`:** Random $s_j \in \{A, B\}$ with matched marginal pulse frequency and matched recent physical stimulation ($s_{1:3}$ matched to $AAA$), removing sequence predictability while matching adaptation and residual plant/neural state.

### 2.2 Test Violation Probes (Evaluated with Plasticity Frozen vs. Active)
1. **Terminal Omission (`AAAO`):** Expected 4th pulse is omitted ($a_4 = 0$ during intact slot $[t_4, t_4 + T_p]$).
2. **Internal Omission (`AAOA`, `AOAA`):** An earlier expected pulse is omitted while subsequent pulses remain intact (separating expectation decay from post-omission reset).
3. **Directional Substitution (`AAAB` probe under `AAAA` training, or `AAAA` probe under `AAAB` training):** Tests directional specificity of prediction error $\mathbf{w}(t) - \widehat{\mathbf{w}}(t)$.
4. **Temporal Jitter (`t_4 + \delta t`):** Tests whether expectation is locked to elapsed interval $T_{\mathrm{ISI}}$ rather than pure cumulative pulse count.
5. **Matched-History Random Omission (`R_3 O`):** Same physical prefix $s_{1:3}=AAA$ drawn from unpredictable `R_4` context followed by $a_4=0$, isolating learned prediction from sensory/motor adaptation.

---

## 3. Primary Behavioral & Neural Estimands

For an omitted or violated 4th slot $[t_4, t_4 + T_w]$ (with $T_w \ge T_p$), define the **omission motor impulse** along channels $A$ and $B$:
$$
E_A^{\mathrm{omit}} = -\mathbf{v}_A^\top \int_{t_4}^{t_4+T_w} \mathbf{u}(t)\,dt,
\qquad
E_B^{\mathrm{omit}} = -\mathbf{v}_B^\top \int_{t_4}^{t_4+T_w} \mathbf{u}(t)\,dt,
$$
and the **matched-history predictive contrast**:
$$
\Delta E_A^{\mathrm{omit}} = E_A^{\mathrm{omit}}(\text{pred } \mathtt{AAAO}) - E_A^{\mathrm{omit}}(\text{rand } \mathtt{R_3O}).
$$
Positive $E_A^{\mathrm{omit}} > 0$ with $E_B^{\mathrm{omit}} \approx 0$ and $\Delta E_A^{\mathrm{omit}} > 0$ demonstrates direction-specific anticipatory compensation opposing the expected $A$ perturbation despite its absence.

Neural population candidates are kept strictly distinct and must not be conflated:
1. Expected disturbance $\widehat{\mathbf{w}}(t)$
2. Disturbance prediction error $\mathbf{w}(t) - \widehat{\mathbf{w}}(t)$
3. Feedforward motor command $\mathbf{u}_{\mathrm{ff}}(t)$
4. Behavioral error $\mathbf{x}(t) - \mathbf{x}^*(t)$
5. Eligibility / reward modulation $e(t), R(t)$

---

## 4. Analytical Theorems

### Theorem 1 (Memoryless Impossibility)
Let $\mathbf{u}(t) = \Phi(\mathbf{x}(t), \dot{\mathbf{x}}(t))$ be any instantaneous (memoryless) state-feedback controller with $\Phi(\mathbf{0}, \mathbf{0}) = \mathbf{0}$.
1. From fixation equilibrium $(\mathbf{x}(t_4), \dot{\mathbf{x}}(t_4)) = (\mathbf{0}, \mathbf{0})$ on an omitted slot ($a_4 = 0$), $\mathbf{x}(t) = \dot{\mathbf{x}}(t) = \mathbf{0}$ for all $t \in [t_4, t_4 + T_w]$, so $E_A^{\mathrm{omit}} = E_B^{\mathrm{omit}} = 0$.
2. Even with nonzero residual state $(\mathbf{x}(t_4), \dot{\mathbf{x}}(t_4)) \neq (\mathbf{0}, \mathbf{0})$ from $s_{1:3} = AAA$, matched physical prefix history produces identical $(\mathbf{x}(t_4), \dot{\mathbf{x}}(t_4))$ in `AAAO` and `R_3 O`, yielding $\Delta E_A^{\mathrm{omit}} = 0$.

*Proof sketch:* On $[t_4, t_4 + T_w]$ with $\mathbf{w}(t) = \mathbf{0}$, the closed-loop ODE $M\ddot{\mathbf{x}} + D\dot{\mathbf{x}} = \Phi(\mathbf{x}, \dot{\mathbf{x}})$ depends only on $(\mathbf{x}(t_4), \dot{\mathbf{x}}(t_4))$. Since $\Phi(\mathbf{0},\mathbf{0})=\mathbf{0}$ is an equilibrium, part (1) follows immediately; since `AAAO` and `R_3 O` share identical physical forcing on $[0, t_4)$ and identical $\Phi$, part (2) follows by uniqueness of solutions. $\square$

### Theorem 2 (Normative Predictive Control & Exact Omission Overshoot)
Consider the combined feedback–feedforward controller
$$
\mathbf{u}^*(t) = -K_p \mathbf{x}(t) - K_d \dot{\mathbf{x}}(t) - \widehat{\mathbf{w}}(t),
$$
with Hurwitz feedback $(K_p, K_d)$ ($K_p, K_d \succ 0$).
1. If $\widehat{\mathbf{w}}(t) = \mathbf{w}(t)$ on an expected pulse, $\mathbf{u}^*(t) + \mathbf{w}(t) = -K_p\mathbf{x} - K_d\dot{\mathbf{x}}$, preserving $(\mathbf{x},\dot{\mathbf{x}}) = (\mathbf{0},\mathbf{0})$ identically.
2. On an `AAAO` omission where $\widehat{\mathbf{w}}(t) = a_0 h(t - t_4)\mathbf{v}_A$ and $\mathbf{w}(t) = \mathbf{0}$ for $t \in [t_4, t_4 + T_p]$, the boat undergoes an opposite-direction impulse in $-\mathbf{v}_A$:
$$
M\ddot{\mathbf{x}} + (D + K_d)\dot{\mathbf{x}} + K_p \mathbf{x} = -a_0 h(t - t_4)\mathbf{v}_A,
$$
producing strictly negative projection $\mathbf{v}_A^\top \mathbf{x}(t) < 0$, orthogonal invariance $\mathbf{v}_B^\top \mathbf{x}(t) = 0$, $E_B^{\mathrm{omit}} = 0$, and positive omission impulse $E_A^{\mathrm{omit}} > 0$ (with $E_A^{\mathrm{omit}} \to a_0$ as $K_p, K_d \to 0$ or over $[t_4, t_4 + T_p]$ before restoring feedback opposes the overshoot).

### Theorem 3 (Minimal Recurrent Temporal Substrate Combining LANSA & Fixation)
To generate $\widehat{\mathbf{w}}(t)$ across an inter-pulse delay $T_D$ without an external clock, a recurrent temporal state $\mathbf{z}(t) \in \mathbb{R}^{d_{\mathrm{mem}}}$ must span both pulse identity ($A$ vs. $B$) and elapsed phase across $T_{\mathrm{ISI}}$:
1. **Minimum state dimension:** Distinguishing $A$ vs. $B$ and timing across $T_{\mathrm{ISI}}$ requires at least $d_{\mathrm{mem}} \ge 2$ linearly independent recurrent modes (e.g., an orthogonal 2-channel damped/oscillatory phase bank $\tau_{\mathrm{mem}} \dot{\mathbf{z}} = A_{\mathrm{rec}}\mathbf{z} + B_{\mathrm{rec}}\mathbf{s}(t)$ with $\tau_{\mathrm{mem}} \gtrsim T_{\mathrm{ISI}}$ so memory trace amplitude $e^{-T_{\mathrm{ISI}}/\tau_{\mathrm{mem}}}$ remains non-negligible at $t_4$).
2. **LANSA–Fixation architectural mapping:**
   - **LANSA laminar recurrent substrate:** Middle/deep ($M/D$) slow recurrent dynamics carry the sequence-phase and identity manifold $\mathbf{z}(t)$, while superficial ($S$) fast dynamics support mismatch comparison $\mathbf{w}(t) - \widehat{\mathbf{w}}(t)$.
   - **Fixation adaptive motor readout:** Plastic opponent readout weights $W_{\mathrm{ff}}$ map $\mathbf{z}(t)$ to $\mathbf{u}_{\mathrm{ff}}(t) = W_{\mathrm{ff}} \mathbf{z}(t)$ in parallel with the Fixation feedback loop $\mathbf{u}_{\mathrm{fb}}(t)$ ($\mathbf{u} = \mathbf{u}_{\mathrm{fb}} + \mathbf{u}_{\mathrm{ff}}$).

---

## 5. Reserved Owner Decisions (Unresolved by Design)

| ID | Decision | Options | Status |
|---|---|---|---|
| `D-OM-1` | Training sequence distribution & violation probability | `AAAA` vs. `AAAB` mixture, violation rate $p_{\mathrm{omit}} \in \{0.10, 0.15, 0.20\}$ | **Owner decision pending** |
| `D-OM-2` | Sensory cue convention | Mechanical force perturbation only vs. predictive/coincident visual/auditory cue | **Owner decision pending** |
| `D-OM-3` | Temporal slot grid | Canonical `531 ms` macaque slot vs. scaled boat dynamical timescale | **Owner decision pending** |
