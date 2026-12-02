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

## 4. Calibration (sources: `EPH1_CALIBRATION_SOURCES_2026-12-02.md`)

| symbol | proposed value at alpha = 1 | basis | status |
|---|---|---|---|
| sigma | 0.3 S/m, isotropic | inside 0.26-0.40 (Anastassiou 2011 resistivity) | cited range; point value a choice |
| K_E | 0.12 mV per V/m | Bikson 2004 mean; inside Radman's L2/3 (-0.05 to 0.13) and L5/6 (-0.03 to 0.49) ranges | cited; per-module values (S from L2/3, D from L5/6) need class means, NOT FOUND |
| K_PV, K_SOM | 0 | Radman interneurons -0.29 to 0.14, FS example -0.02; no class mean | assumption; sensitivity arm at the range ends |
| thickness T | 1750 um (bracket 1500-2000) | macaque V1 in vivo 1.5-2.0 mm (Zhang, Li, Callaway 2024 bioRxiv) | cited range; point value a choice |
| z_m | depth_rel_L4 x T: S -700, M 0, D +525 um | the layout's depth is a fraction of cortical depth around mid-L4 (`lansa_density_X.json` units) | DERIVED |
| R_m | sqrt(N_m / (pi n_A f_m)): S 198, M 124, D 134 um | n_A 200,000 neurons/mm^2, f 28/45/27% (O'Kusky & Colonnier 1982) | DERIVED (`scripts/eph1_field_scale.py`) |
| d_r, s_r | net per receptor; not chosen | rat L5 E->E contacts 63% basal at 82 +/- 35 um, 27% apical oblique at 145 +/- 59 um (Markram 1997): net about -12 um; PV dendritic contacts 82.5 +/- 50 um plus somatic (Kubota 2015); SST on tuft, apical and basal shafts (Wang 2004), no distance distribution | owner ruling needed |

Field scale (DERIVED by `scripts/eph1_field_scale.py` on t8b_ref s1, 2-8 s; recurrent conductances only at fixed
V_ref, so a scale estimate): a module's own field fluctuates with SD 0.04-0.26 mV/mm and 99th-percentile |AC|
0.12-1.0 mV/mm per um of net soma-synapse separation; the field from another module is 50-100 times smaller. So
(i) at this geometry the coupling acts mainly within a module; (ii) the in vivo median peak 2.36 mV/mm corresponds
to a net separation of roughly 2-20 um, while an unbalanced 100 um gives 10-100 mV/mm (STOP range); (iii) at
alpha = 1 the polarization is about K E = 0.12 x 2.4 = 0.3 mV at DC and about 0.05 mV at gamma after the membrane
low-pass (INFERRED). A null at alpha = 1 is therefore the expected outcome unless the network amplifies it; the
alpha grid needs supra-physical points as the positive control.

Checks against physical observables (declared as checks, not fitted): the alpha = 1 field E_axis at each module
must fall in the in vivo range (median peak 2.36 mV/mm, Fröhlich 2010; typical under 5 mV/mm, Anastassiou 2011);
the injected-current form must attenuate the polarization at 50-60 Hz by about the measured 0.4 (Deans 2007),
which the AdEx membrane low-pass sets. A field more than 10 times outside the in vivo range is a STOP, not a reason
to retune K or sigma.

Frequency transfer (DERIVED, ADEX_CELL_TYPE_DEFAULTS at 351f6048: C 200 pF, gL 10 nS for E, PV and SOM, so
tau_m = 20 ms at rest): a passive point membrane passes 1 / sqrt(1 + (2 pi f tau_m)^2) of the DC polarization,
0.157 at 50 Hz and 0.132 at 60 Hz, against about 0.4 measured (Deans 2007). The equivalent-current form therefore
under-transmits gamma-band fields 2.5-3 times at rest (less in the high-conductance state, where the effective tau
is shorter; not computed). The measured ratio reflects dendritic cable transfer (Aspart 2016 ball-and-stick B(f)).
Choice for the owner: (a) accept and declare that gamma coupling is underestimated; (b) add a declared linear
filter matching the cable transfer, which needs an engine filter on q (not in the section 2 request).

## 5. Open before sealing

| item | status |
|---|---|
| d_r, s_r (net dipole per receptor) | owner ruling; options: from the cited contact distributions, or set so the alpha = 1 field matches the in vivo amplitude (a calibration to a physical observable, never to LANSA) |
| K_E per module, K_PV, K_SOM | class means NOT FOUND; proposal above needs owner ruling |
| gamma under-transmission (0.16 vs 0.4 at 50 Hz) | owner choice (a) or (b) |
| perturbation pulse (populations, onset, length) and recovery criterion | to declare |
| alpha grid (expected: 0, 1, and a declared supra-physical point as a positive control) | to declare |
| JaxFNE feature SHA and its alpha = 0 bitwise check | engine work (jaxfne owner session) |
| decision rule per H06 outcome (enhances / disrupts / no change) | to declare from the four readouts |
