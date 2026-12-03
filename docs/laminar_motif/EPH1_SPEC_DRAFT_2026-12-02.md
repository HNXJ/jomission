# EPH-1 physics and protocol: DRAFT, not sealed (2026-12-02)

Lineage SCI-LANSA-EPH-1, parent SCI-LANSA-T8B (reference = t8b_ref layout, seeds 1-3). Hypothesis H06: ephaptic
coupling enhances, stabilizes, disrupts or leaves unchanged the motif. Owner decision 2026-12-02: opt-in coupling in
the JaxFNE AdEx kernel (`EPH1_P0A_CODE_READ_2026-12-02.md`); owner rulings in section 6. Order per RESEARCH_SCOPE R5:
Q -> Phi under declared geometry, conductivity, reference and boundaries, then feedback. No symbol may be chosen by a
LANSA score. Symbol note: the polarization gain is K_eph,c (code `K_E` in `caminos_stack.py` is the E in-degree).
Revision 2 (2026-12-02) applies the Gemini Neon review (41/100, REVISE; findings verified by the lead, receipts in
the revision log at the end).

## 1. Chain (one step, lag 1)

Axis: z positive toward the pia everywhere in this file; z = -depth_rel_L4 x T (depth_rel_L4 is negative superficial).
Apical offsets d > 0, basal d < 0.

1. Source. For each E cell i and receptor r, the signed synaptic current at the actual membrane potential:
   I_ir(t) = g_ir(t) (E_r - V_i(t)) (pA; positive = inward, depolarizing), using the cell's whole conductance on
   that receptor channel, recurrent and external Poisson input alike. I_ir leaves the extracellular space at the
   synaptic planes z_soma + d (weights w, section 4, "Synaptic planes") and returns at the soma plane: a sink of
   w I_ir at each synaptic plane and a source of I_ir at the soma (inhibitory currents, I < 0, swap them with no
   extra sign). Far from the planes this is the dipole p_i = -sum_r sum_planes w d I_ir (p points from sink to
   source). ASSUMED (standard reduction): only E (pyramidal) cells form sources; PV and SOM form none.
2. Field. Homogeneous, isotropic, infinite volume conductor of conductivity [sigma] (S/m); no boundaries; reference
   at infinity. Sources: each plane of module m is a thin uniform disc of radius [R_m] at z_m + d (somata at z_m;
   ASSUMED thin sources) with current density s = Q / (pi R_m^2), s > 0 for a source. On the axis, with
   Delta = z_obs - z_disc:
   Phi(Delta) = (s / 2 sigma)(sqrt(R^2 + Delta^2) - |Delta|),
   E_z(Delta) = -dPhi/dz_obs = (s / 2 sigma)(sgn Delta - Delta / sqrt(R^2 + Delta^2)), discontinuous by s / sigma.
   Observers: cells of module k are spread uniformly over the slab [a_k, b_k] (thickness h_k, section 4); the field a
   cell receives is the slab average, exact for this kernel: mean E_z = (Phi(a_k) - Phi(b_k)) / h_k summed over all
   discs (ASSUMED: uniform depth spread, on-axis field for all cells of a module).
3. Membrane. E cell j of module k receives the equivalent current
   I_eph,j(t + lag) = alpha gL_j K_eph,E E_axis,k(t), E_axis = -E_z (the component from the apical dendrite toward
   the soma; a pial-anode field, pointing down, depolarizes the soma, Radman 2009). K_eph,c is the somatic
   polarization per unit uniform field (mV per V/m = mm). In a passive membrane at rest this shifts V by
   alpha K_eph E_axis; with total conductance G_tot by alpha K_eph E_axis gL / G_tot. alpha = 1 is the physical
   coupling; alpha = 0 is off. PV and SOM: K_eph = 0 (section 4).

Far-field limit (valid for |Delta| much larger than d, i.e. between modules only; inside a slab d of about 80 um is
comparable to R_m of 124-198 um). A disc carrying dipole moment P (A m) per pi R^2 at Delta below the observer gives
E_z = P / (2 pi sigma (R^2 + Delta^2)^{3/2}) along p, the single-dipole axial field 2p / (4 pi sigma r^3) as
R -> 0. Its Delta -> 0 value is not the field inside the module: there the planes act separately.

## 2. Engine primitive requested from JaxFNE

JaxFNE owns the implementation of the primitive; jomission owns the geometry (R and C), the intervention and the
interpretation (owner ruling, section 6).

`simulate_adex(..., source_feedback={"R": [M, N, n_r], "C": [N, M], "lag_steps": 1})`, M = source channels, one
per (module, plane): the soma plane and each synaptic plane of each module (3 modules x up to 6 planes).
q(t) = sum_r R[:, :, r] @ I_r(t) (A, extracellular source current per channel; R carries +1 at the soma plane and
-w at each synaptic plane for the cell's module, 0 elsewhere). I_fb(t + lag) = C @ q(t) - D * I(t), with
D[j, r] = sum_m C[j, m] R[m, j, r] (static, O(N n_r) per step), the cell's own contribution removed, using the same
I(t) that formed q(t). C[j, m] = alpha gL_j K_eph,c(j) x (slab-averaged E_axis at cell j's module per unit q_m),
from (sigma, R_m, plane depths z_m + d, h_k). I_fb is added to the step current beside I_ext.

Requirements:
- `source_feedback` absent: unchanged code path, bitwise equal to the current engine (bit patterns; guard 0 x inf,
  NaN and -0.0 rather than rely on finite inputs).
- "R without C" mode (C absent or zero): q computed and returned, no feedback, bitwise equal to absent in every
  other array.
- `q_replay` mode: a supplied q trace [n_steps, M] replaces the computed q in the feedback (open-loop control,
  section 3), so no [n_steps, N] input is needed.
- Recorded output: q[n_steps, M] (new Signals field) only; I_fb per cell is not recorded.
- Model-level `Simulation` passes all modes through.
- Analytic source-receiver fixture: sign, units and magnitude for one disc and one observer; a lone cell receives
  zero feedback; lag_steps >= 1 only ("causal").
- Convergence: zero-lag closed-loop limit; two-cell case kept subthreshold, dt 0.1, 0.05, 0.025 ms, norm
  max |V - V_ref| over the run, first order (ratio about 2 per halving).
- No regression on existing AdEx routes; refusal for shape errors; traced C, so the alpha grid does not recompile.

Offline, jomission recomputes the module fields from q (C @ q without the self term, an O(1/N_m) difference,
declared).

## 3. Controls (R5)

| control | construction | expected |
|---|---|---|
| off | `source_feedback` absent | bitwise equal to the t8b_ref npz (351f6048), as T8B check 1 |
| record only | R present, C = 0 | bitwise equal to off in every array; q gives the alpha = 0 field |
| uniform Phi | C-builder unit test: a constant added to every Phi leaves C unchanged (only gradients enter) | no simulation arm |
| open loop | alpha = 1, `q_replay` with the q trace of the alpha = 1 closed-loop run of seed s' = s mod 3 + 1, into seed s | same field statistics, no causal loop: separates feedback from field presence |
| geometry shuffled | alpha = 1, rows of C permuted among all E cells across modules (seed 101) | same multiset of coupling rows, laminar mapping destroyed: separates laminar geometry from field size |
| interneuron sensitivity | alpha = 1, K_eph,PV = K_eph,SOM = +0.14 and -0.29 mm (Radman 2009 interneuron range ends), two arms | bounds the K = 0 assumption |

Same-seed replay would reproduce the closed loop (deterministic run), so it is not used.

## 4. Calibration (sources: `EPH1_CALIBRATION_SOURCES_2026-12-02.md`)

| symbol | value at alpha = 1 | basis | status |
|---|---|---|---|
| sigma | 0.3 S/m, isotropic | inside 0.26-0.40 (Anastassiou 2011 resistivity) | cited range; point value a choice |
| K_eph,E | 0.12 mm | owner ruling (section 6); Bikson 2004 mean (rat CA1 slice); alternatives 0.18 (Deans 2007), 0.27 (Radman 2009 L5 example), 0.25-0.32 (Fröhlich 2010, 0.49 +/- 0.12 mV at 2 mV/mm and 1.29 +/- 0.20 mV at 4 mV/mm, ferret slice infragranular neurons, n 11, ratio DERIVED) | ruled |
| K_eph,PV, K_eph,SOM | 0 | Radman interneurons -0.29 to 0.14 mm, FS example -0.02; no class mean | ASSUMED, not ruled; sensitivity arms in section 3 |
| thickness T | 1750 um (bracket 1500-2000) | macaque V1 in vivo 1.5-2.0 mm (Zhang, Li, Callaway 2024 bioRxiv) | cited range; point value a choice |
| z_m | -depth_rel_L4 x T: S +700, M 0, D -525 um | Mulvey et al. 2024 (bioRxiv 10.1101/2024.03.27.587084v1) Methods 4.7: depth = (cell depth - mid-L4 depth) / total thickness, pia to white matter = 1, negative superficial; the axis -0.6..+0.4 spans 1, so mid-L4 lies at 0.6 of depth and S, M, D at 0.2, 0.6, 0.9 (L2/3, L4, L6) | INFERRED; conflict: `scripts/import_lansa_density.py` labels the source "uniform space", which Methods 4.11 defines as +-0.5 rescaled separately above and below L4 and which cannot hold -0.6; confirm which space `standard_edges` in `LANSA_processed_cyto.mat` uses |
| slab [a_k, b_k], h_k | module bins of `scripts/lansa_module_density.py` (S -0.6..-0.2, M -0.15..0.15, D 0.2..0.4 bin centers), tiled at the half-bin (+-0.025) and clipped to the cortex -0.6..0.4: S [-0.6, -0.175], M [-0.175, 0.175], D [0.175, 0.4] of T, so h = 744, 612, 394 um (DERIVED, T 1750) | declared before any field value | DERIVED from a sealed declaration; slab centers -0.39, 0, 0.29 differ from z_m by at most 0.0125 T (22 um) |
| R_m | sqrt(N_m / (pi n_A f_m)): S 198, M 124, D 134 um | n_A 200,000 neurons/mm^2, f 28/45/27% (O'Kusky & Colonnier 1982) | arithmetic DERIVED; equating model cell counts with a real-density patch is a choice |

Synaptic planes (owner ruling: from the cited contact distributions; DERIVED where arithmetic, ASSUMED where marked).
Contact distances are path distances along dendrites; the vertical offset is d = c x path, c the mean vertical
projection (ASSUMED bracket: apical oblique c_ap in [0.5, 1], upward; basal c_b in [0, 0.5], downward).

| receptor | plane | weight w | path (um) | d (um) | source |
|---|---|---|---|---|---|
| ampa (E->E) | basal | 0.70 | 82 +/- 35 | -41 to 0 | Markram 1997: 63% basal, 27% apical oblique (renormalized over the 90% placed) |
| ampa (E->E) | apical oblique | 0.30 | 145 +/- 59 | +73 to +145 | same |
| gaba (PV->E) | soma | 0.10-0.37 | 0 | 0 (cancels the return plane) | basket axo-somatic share 10-37% in rat frontal cortex (Kawaguchi & Kubota 1998, cited in Kubota et al. 2016); 12% of inhibitory contacts in monkey V1 (Beaulieu et al., cited there) |
| gaba (PV->E) | dendritic | 0.63-0.90 | 82.5 +/- 50 | -41 to 0 (ASSUMED basal side; split NOT FOUND) | Kubota et al. 2015 |
| gaba_sst (SOM->E) | tuft, apical, basal | NOT FOUND | NOT FOUND | NOT FOUND | Wang 2004 names targets only |

Net AMPA moment per unit inward current, -sum w d: from +6.8 um (c_b 0.5, c_ap 0.5) to -43.5 um (c_b 0, c_ap 1)
(DERIVED); its sign rests on the projection assumption, while the plane model keeps the planes apart. Gaps before C
can be built: the SOM->E planes, the PV apical/basal split, and c_ap, c_b.

Field scale (to redo with the plane model and slab average, `scripts/eph1_field_scale.py`). The far-field values that
script prints at Delta = 0 are invalid inside a module and the ratios built on them are withdrawn. Order of magnitude
only (INFERRED): with a field of a few mV/mm at alpha = 1 the polarization is K E of order 0.3 mV at DC and less at
gamma, so a null at alpha = 1 is plausible; alpha = 3 is the positive control.

Checks against physical observables (not fitted; d comes from the contact distributions, so the in vivo check is
independent): per module, the 99th percentile of |E_axis - mean| over 2-8 s of the alpha = 1 seed-1 run (from
recorded q) must lie in [0.236, 23.6] mV/mm, ten times either side of the in vivo median peak 2.36 mV/mm (Fröhlich
2010, ferret slow oscillation; typical under 5 mV/mm, Anastassiou 2011; no gamma-band amplitude found). Outside is a
STOP, not a reason to retune K, sigma or d.

Frequency transfer (DERIVED, ADEX_CELL_TYPE_DEFAULTS at 351f6048: C 200 pF, gL 10 nS, tau_m 20 ms at rest): a
passive point membrane passes 1 / sqrt(1 + (2 pi f tau_m)^2) of the DC polarization, 0.157 at 50 Hz and 0.132 at
60 Hz, against about 0.4 measured (Deans 2007): gamma under-transmitted 2.5-3 times at rest (less in the
high-conductance state; not computed). Ruled option (a), section 6: declared, never compensated through alpha.

## 5. Readouts and decision rules (stationary and perturbation analysed apart)

Runs: alpha grid 0, 0.25, 0.5, 0.75, 1, 3 plus the section 3 arms; seeds 1-3 paired (n per the precision target
below); vlix, CPU, float32, `JAXFNE_EDGE_DELIVERY=event`, dt 0.1 ms, 8 s, 2 s discard; engine at the feature SHA
with the off arm bitwise equal to t8b_ref.

Stationary readouts per arm vs off, per paired seed: (a) source amplitude a_u (`scripts/e2_t8a.py`); (b) spectral
composition D_u, G, gain share phi for r_ab and r_gm (T8B decomposition); (c) coherence change dC; spike phase
locking: PLV of each module's E spikes to its E_axis band-passed 10-30 and 50-150 Hz (Hilbert phase); (d) motif:
the sealed scorer on `sum_over_cells` (`scripts/e2_motif_similarity.py`): primary r_proto (mean over f of r over
the 21 bins against the area-mean map; the "LANSA composite" of the ruling, agent mapping to confirm), secondary
r_ab, r_gm, mid-depth gamma, crossing_2se, rates, band power.

Perturbation: excitatory pulse to S E cells through `rate_schedule_hz` (availability at the feature SHA to check),
20 ms (provisional, ruled), amplitude set at alpha = 0 only, as the smallest step on a declared ladder whose S E rate
change over the pulse exceeds 3 SD of its pre-pulse 20 ms windows and stays below saturation (to declare);
onset at the same alpha-beta phase of S's signal in every arm (phase-triggered onset, method to declare), 10 pulses
per run at least 500 ms apart after the discard. Recovery time: from pulse offset until S band power (both bands)
re-enters +-2 SD of the same arm's own pre-pulse distribution; censored at the next pulse.

Decision rule (H06), primary r_proto, effect = paired mean difference (alpha - off) with its 95% t interval:
enhances if the interval lies above +delta, disrupts if below -delta, no change if inside +-delta, inconclusive
otherwise; delta to declare. t8b_ref r_proto per seed 0.332, 0.305, 0.381 (vlix, sum_over_cells; SD 0.039, OBSERVED
from the untracked similarity files); taking SD_d = SD x sqrt(2) = 0.054 (conservative, ASSUMED), the interval
half-width is 0.134 at n 3, 0.067 at n 5, 0.045 at n 8 (t_{n-1} SD_d / sqrt n, DERIVED). Positive control: alpha = 3
passes if the paired a_u or r_proto difference exceeds the off arm's cross-seed SD in every seed with one sign; a
fail is a STOP (the term does not act at the tested scale). T8 stays the uncoupled reference N'; T1 stays FAIL.

Visualization contract (AGENTS.md): V0 schematic of planes, slabs and C before any run; V1 1 s raster of each new
arm, seed 1, before any score is read; V2 final rasters; V3 atlas.

## 6. Owner rulings (Hamm, chat, 2026-12-02)

Proposed in chat as "proposed rulings for owner approval"; asked whether they stand with a positive-control point,
Hamm answered "Yes, add alpha 3". The table is therefore ruled, with the alpha grid 0, 0.25, 0.5, 0.75, 1, 3
(alpha = 3 the supra-physical positive control required by the todo procedure). K_eph,PV and K_eph,SOM were not
ruled.

| item | ruling | agent note |
|---|---|---|
| engine | `source_feedback` in JaxFNE AdEx, target 0.5.11+; JaxFNE owns the physics implementation, jomission the geometry, intervention and interpretation | the jaxfne session still needs Hamm's word there |
| d_r, s_r | published contact distributions | keeps the in vivo field amplitude an independent check |
| K_E (K_eph,E) | 0.12 nominal, subject to dimensional verification | mV per V/m = mm; 0.12 mm as in Bikson 2004 |
| gamma transfer | option (a): accept and declare the underestimate (0.16/0.40 = 0.40 at 50 Hz); never compensate through alpha; frequency correction is a separate lineage | a null on superficial gamma has limited interpretability, declared in advance |
| z_m | resolve against the original density source (Mulvey et al. 2024), mandatory before sealing | Methods 4.7 read 2026-12-02; one confirmation left (section 4) |
| alpha grid | 0, 0.25, 0.5, 0.75, 1, 3; alpha = 3 is the positive control | |
| perturbation | transient excitatory input to S, 20 ms provisional, amplitude calibrated independently (measurable, nonsaturating), timing matched across arms with the initial oscillation phase controlled; primary LANSA composite; secondary recovery time, band power, rates, crossover; unit = paired seed; decision by effect intervals against prospectively declared meaningful-effect thresholds; stationary and perturbation analyses kept separate | made operational in section 5 |
| engine acceptance | exact legacy behavior when off; sign, dimensions and magnitude against an analytic source-receiver fixture; causal feedback without self-interaction; convergence as dt decreases; independent control of field generation, recording and feedback; no regression on existing AdEx routes | section 2 |
| interpretation | T8 stays the uncoupled reference N'; T1 stays FAIL | |

## 7. Open before sealing (one list)

| item | owner |
|---|---|
| z_m: which space `standard_edges` uses (4.7 vs 4.11) | Hamm (private tree) |
| SOM->E planes, PV apical/basal split, projection factors c_ap, c_b: new sources or a declared assumption | agent proposes, Hamm rules |
| plane-model field scale and V0 schematic (`scripts/eph1_field_scale.py`), then the in vivo check | agent |
| delta (meaningful effect on r_proto) and n (precision target) | Hamm |
| "LANSA composite" = r_proto | Hamm confirms |
| pulse ladder, saturation bound, phase-trigger method | agent proposes |
| K_eph,PV = K_eph,SOM = 0 with two sensitivity arms | Hamm rules |
| engine feature SHA, `q_replay` and `rate_schedule_hz` on it, off-arm bitwise check | jaxfne session, after Hamm's word |
| `manifests/todo.json` SCI-LANSA-EPH-1 `frozen` still lists the engine; amend to "engine except the source_feedback bump, off arm bitwise equal to T8" | agent, with the seal |

## Revision log

- Rev 2 (2026-12-02), Gemini Neon review (agy, gemini-4-neon-high) of 9a0402d, 41/100 REVISE; each major finding
  checked by the lead: dipole sign (p from sink to source, so p = -sum w d I; fixed, section 1); z axis (section 1
  pia-positive vs z_m = +depth_rel_L4 x T, positive deep; fixed to z = -depth_rel_L4 x T); rank-M module channels
  cannot express the plane model (fixed: channels per (module, plane), d in C) and the self term needs I(t) at the
  q step (fixed); slab average undefined (fixed: exact Phi difference over declared slabs); same-seed open-loop
  replay is deterministic, hence vacuous (fixed: cross-seed q replay); geometry control undefined (fixed: C row
  permutation); uniform Phi vacuous as a run (moved to a unit test); off and zero gradient duplicated (now absent vs
  record only); readouts, recovery, STOP metric, alpha = 3 criterion and decision rule undefined (section 5);
  K_PV, K_SOM shown as ruled (corrected); the far-field ratios were relative to the invalid Delta = 0 value and
  direction-dependent (withdrawn); K_E collided with the in-degree symbol (renamed K_eph); V0-V3 and runtime freeze
  missing (added).
