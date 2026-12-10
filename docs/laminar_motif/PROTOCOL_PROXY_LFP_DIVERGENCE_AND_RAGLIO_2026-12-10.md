# Pre-Execution Protocol: Proxy–LFP Divergence Decomposition & Raglio et al. (2026) Causal Kernel Test (Lane B)

**Date:** 2026-12-10  
**Scope:** Systematic mechanistic decomposition of why empirical LFP resembles the local synaptic proxy more closely than conservation-closed forward LFP, combined with Raglio et al. (2026) causal spike-to-LFP FIR kernel and AdEx adaptation analyses.  
**Authority:** Owner directive (2026-12-10), `AGENTS.md`, `docs/laminar_motif/PROTOCOL_EMERGENCE_SPECTRUM_BLIND_2026-12-10.md`.  
**Holds:** All frozen LANSA manuscripts (`orig..v2_7`) remain untouched; Fixation `seed 2026` remains locked; zero omission outcome access.

---

## 1. Raglio et al. (2026) Reference Framework

- **Source:** Raglio, S., Mazzara, C., Bardella, G., Galluzzi, A., Mattia, M., & Ferraina, S. (2026), *"Predicting local field potentials from spiking activity reveals state-dependent cortical dynamics"*, *iScience* 29(12), 118219 (`DOI: 10.1016/j.isci.2026.118219`); Zenodo data `15466548` (macaque PMc/PFc Utah-array MUA+LFP); Zenodo code `20795462`→`20795463` (`SofiaRaglio/AR-model`).
- **Method:** Causal spatiotemporal FIR linear kernel $\hat{\phi}_z(t+1) = \sum_{u,k=0}^{K-1} \alpha_{z,u,k}\,x_u(t-k\Delta t)$ fit via pseudoinverse/ridge on a training segment and evaluated strictly out-of-sample on a held-out future segment (`RhoTest`, $R^2$), decomposing fast synaptic (`0–30 ms`) vs. slow adaptation (`30–300 ms`) kernel energy across behavioral states.

---

## 2. Part B1 — Frozen-Activity 7-Rung Divergence Ladder (`Stage2:Ref`, $n = 10$)

Holding the exact `Stage2:Ref` ($n = 10$) spiking/conductance archives (`results/lansa_nulls/forward_lfp_route_a/summary.json`), `2.0 s` discard, DPSS multitaper (`rws.dpss_rfft`), and per-seed correlation averaging strictly constant:

| Rung | Transformation | Isolates |
|---|---|---|
| **0** | RWS proxy `Lminus_s015` ($\sigma=0.15$~mm, $65 g_A - 24.75 g_G$) | Baseline proxy (`r_ab = 0.859535` parity `< 1e-12`) |
| **1** | Unsigned (`Lplus_s015`, $65 g_A + 24.75 g_G$) vs. weighted (`Lminus_s015`) vs. biophysical signed ($65 g_A - 15 g_G$) | Signed vs. unsigned synaptic summation on identical $\sigma=0.15$~mm kernel |
| **2** | Unconserved $1/r$ monopole volume conduction ($r_0 = 0.10$~mm) | Spatial volume-conduction spread without return currents |
| **3** | Conservation-closed compact dipole ($I_{m,s} + I_{m,d} = 0$, unipolar $\infty$): `somatic` vs. `distal_apical` | Source–return cancellation and synaptic compartment targeting |
| **4** | Exact coherence decomposition $P_{\mathrm{full}} = P_{\mathrm{diag}} + P_{\mathrm{cross,within}} + P_{\mathrm{cross,inter}}$ | Within-layer and cross-layer source coherence (algebraic err `< 1e-12`) |
| **5** | Distributed apical return ($L_{\mathrm{ap}} \in \{0.15, 0.30, 0.60, 1.00\}$~mm) on identical frozen currents | Extended dendritic return geometry without fitting |
| **6** | Electrode referencing (`unipolar_inf`, `200 um` guide tube, `0 um` pia, `CAR`, `bipolar`, `1D CSD`) | Reference-geometry gating |

---

## 3. Part B2 — Current-Component Decomposition & Raglio Causal Kernel Test (AdEx, $n = 3$ seeds)

Using the independent AdEx column (`N = 1200`, `T = 8.0 s`, `2.0 s` discard, `2 ms` bins, $n = 3$ seeds) recording simultaneous `spikes(t)`, `V(t)`, `w(t)` (AdEx adaptation), and `g_r(t)`:

1. **Frozen-activity current replay** (holding endogenous spikes/conductances identical):
   - $I_{\mathrm{syn}}(V_0 = -65\text{ mV})$ (fixed-voltage synaptic proxy)
   - $I_{\mathrm{syn}}(V(t))$ (dynamic-voltage synaptic current)
   - $+ I_{\mathrm{leak}}(V(t))$, $+ I_{\mathrm{cap}}(t) = C dV/dt$, $+ I_{\mathrm{adapt}}(t) = -w(t)$
2. **Interactive adaptation ablation:** Run identical column with $a = 0\text{ nS}, b = 0\text{ pA}$ (where removing adaptation alters endogenous spiking dynamics) and elevated-drive state ($1.5\times$ drive).
3. **Raglio causal FIR kernel (`lags = 0..300 ms`, `60` lags at `5 ms` bin):** Fit on first `60%` of post-discard window, evaluated strictly out-of-sample on final `40%` (with `>= 300 ms` buffer gap) predicting RWS proxy and physical LFP from: (i) firing rates alone, (ii) +synaptic currents, (iii) +adaptation $w(t)$, (iv) +all transmembrane currents; quantify out-of-sample `RhoTest`, $R^2$, and `0–30 ms` vs. `30–300 ms` kernel energy share across baseline and $1.5\times$ drive states.
