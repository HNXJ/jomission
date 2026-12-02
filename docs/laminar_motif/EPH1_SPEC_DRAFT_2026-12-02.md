# EPH-1 physics and protocol: DRAFT, not sealed (2026-12-02)

Lineage SCI-LANSA-EPH-1, parent SCI-LANSA-T8B (reference = t8b_ref layout, seeds 1-3). Hypothesis H06: ephaptic
coupling enhances or stabilizes the motif. Owner decision 2026-12-02: opt-in coupling in the JaxFNE AdEx kernel
(`EPH1_P0A_CODE_READ_2026-12-02.md`). Order per RESEARCH_SCOPE R5: Q -> Phi under declared geometry, conductivity,
reference and boundaries, then feedback. Every symbol in a box below needs a cited value before sealing; none may be
chosen by a LANSA score.

## 1. Chain (one step, lag 1)

1. Source. For each E cell i and receptor r, the signed synaptic current at the actual membrane potential:
   I_ir(t) = g_ir(t) (E_r - V_i(t)) (pA; positive = inward, depolarizing). Placed as a current dipole along the
   cortical axis z (positive toward pia) between the soma and the receptor's synaptic site:
   p_i(t) = sum_r s_r d_r I_ir(t) (pA um), with separation [d_r] and sign [s_r] per receptor class.
   ASSUMED (standard reduction): only E (pyramidal) cells form dipoles; PV and SOM cells contribute none
   (closed-field geometry). Module dipole moment P_m(t) = sum_{i in E_m} p_i(t).
2. Field. Homogeneous, isotropic, infinite volume conductor of conductivity [sigma] (S/m); no boundaries; reference
   at infinity. Each module m is a disc of radius [R] (um) of z-oriented dipoles at depth [z_m] (um). On the disc axis
   at depth z, with Delta = z - z_m (derivation below):
   E_z(z) = sum_m P_m / (2 pi sigma (R^2 + Delta^2)^{3/2}).
3. Membrane. Cell j at module depth z_j receives an equivalent current
   I_eph,j(t + dt) = alpha * gL_j * [K_c(j)] * E_axis(z_j, t),
   where E_axis is the field component pointing from the apical dendrite to the soma (= -E_z for upright pyramids)
   and [K_c] is the somatic polarization per unit uniform field (mV per V/m) of class c in {E, PV, SOM}. In a
   passive membrane at steady state this shifts V by alpha K_c E_axis. alpha = 1 is the physical coupling; alpha = 0
   is off.

Derivation (to be checked by the reviewer). A z-dipole p at the origin: Phi = p z / (4 pi sigma r^3). A disc of
surface density P / (pi R^2) at Delta below the observer:
Phi(Delta) = P / (2 sigma pi R^2) (sgn Delta - Delta / sqrt(R^2 + Delta^2)). For Delta != 0, using
d/dDelta [Delta / sqrt(R^2 + Delta^2)] = R^2 / (R^2 + Delta^2)^{3/2}:
E_z = -dPhi/dDelta = P / (2 pi sigma (R^2 + Delta^2)^{3/2}), parallel to p on the axis (consistent with a single
dipole's axial field 2p / (4 pi sigma r^3) as R -> 0). The limit Delta -> 0 is finite, P / (2 pi sigma R^3); the jump
in Phi across the layer is a double layer and adds no field off it. Units: P in A m, sigma in S/m, R in m gives V/m.

## 2. Engine primitive requested from JaxFNE (general; physics stays in jomission)

`simulate_adex(..., source_feedback={"R": [M, N, n_r], "C": [N, M], "lag_steps": 1})`:
q_t = sum_r R[:, :, r] @ I_r(t) (M sources), I_fb(t + lag) = C @ q_t (pA per cell), added to the step current
beside I_ext. jomission builds R from (s_r, d_r, module membership) and C from (sigma, R, z_m, K_c, gL, alpha).
Requirements: absent `source_feedback` takes the unchanged code path; C = 0 equals the absent case bit for bit;
the receptor currents use the same V and g as the step's own current; Model-level `Simulation` passes it through;
an analytic test (one cell pair, known C) and a refusal for shape errors.

## 3. Controls (R5) and readouts

| control | construction | expected |
|---|---|---|
| off | alpha = 0 | bitwise equal to the t8b_ref runs at JaxFNE 351f6048 (determinism check as T8B check 1) |
| uniform Phi | add a spatially constant Phi | no change (only E_axis enters) |
| zero gradient | C = 0 with the source readout active | bitwise equal to off |
| no feedback | open loop: inject the recorded I_eph(t) of the alpha = 1 run through I_ext | separates feedback from field presence |
| geometry matched | same E_z amplitude distribution, depths shuffled across modules | separates laminar geometry from field size |

Readouts per arm vs off, n = 3 paired seeds: (a) source amplitude (per-unit gain a_u); (b) spectral composition
(D_u, G, and phi for r_ab, r_gm) from `scripts/e2_t8a.py`; (c) collective dynamics: coherence change dC, band phase
locking of spikes to E_axis, and perturbation recovery (time for band power and coherence to return within the
off-arm seed range after a declared brief silence pulse via `Simulation(silence=...)`); (d) motif organization:
the sealed T8 map scores. T1 stays FAIL whatever the result.

## 4. Open before sealing

| item | status |
|---|---|
| sigma, K_c per class, d_r, s_r, R, z_m (um), cortical thickness | literature sourcing running; UNKNOWN until cited |
| perturbation pulse (populations, onset, length) and recovery criterion | to declare |
| alpha grid (expected: 0, 1, and a declared supra-physical point as a positive control) | to declare |
| JaxFNE feature SHA and its alpha = 0 bitwise check | engine work (jaxfne owner session) |
| decision rule per H06 outcome (enhances / disrupts / no change) | to declare from the four readouts |
