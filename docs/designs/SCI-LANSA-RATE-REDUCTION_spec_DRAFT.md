# LANSA rate-level reduction: specification, revision 7 (DRAFT, NOT READY TO FREEZE)

Revision 7 applies the independent review of revision 6 (workflow `wfm0545o5`, two reviewers, both REVISE: math L1–L10 with L1–L4
major; source R-1–R-8 with R-1, R-2 major). The owner decision (keep H_P^full as an approximation pending F6) is in force. Dispositions
in §14. Revision 6 applies the review of revision 5 (workflow `wzr0in0iu`: REVISE, R5-1–R5-8; dispositions in §14). Revision 5 applied the
review of revision 4 (`wg5siezol`: M1, m1–m4, R4-SRC-1–4). The age-invariance finding (M1) makes the refractory factor an approximation.

Revision 4 applies the revision-3 review (reviewer agent `a50f942f7deb9147a`, 2026-11-29, verdict REVISE, 11 findings). Each finding
was verified against source by an independent workflow (`wf_fa32e39b-986`, 11 verifiers): all 11 PARTIAL; the confirmed
corrections are in §2–§9 and the per-finding disposition is in §14. Line citations are JaxFNE v0.5.8 (§1 header).

Status: design only. No simulation, no JaxFNE construct or simulate call, no manuscript edit, no mechanistic claim.
Revision 3 fixes the defects found by the revision-2 reviews (receipt `docs/receipts/lansa_rate_reduction_inputs_2026-11-29.md`,
section "Review of revision 2"). Open items are listed in §14 with their owner or reviewer. Thresholds are CANDIDATES and are
not frozen. Freezing needs (i) the decisions in §12, (ii) a non-writer scientific review of this revision, (iii) a committed
pre-run seal.
Rulings in force (`docs/receipts/lansa_rate_reduction_rulings_2026-11-29.md`): D1 = R-noise with R-mean as mandatory baseline;
D2 = network-level empirical response first, single-cell cross-check; no simulation authorized; D-1 approved (OPEN-80).
Engineering checkpoint `bc5ab98`. `V2_LOCAL_OPERATION = FAIL` is a separate scientific failure, not affected here.
Scope: the manuscript reference `e2_3unit_n4000_dens_k1_kd1_sst15` (`paper/jomission_lansa/sections/methods.tex:38`).

Notation. Time step dt = 0.1 ms. z⁻¹ = exp(−iωdt). Populations P = (unit, type), types E, PV, SOM; nine in total.
p_P(t) = per-step spike probability of P (dimensionless; rate = p/dt). Units: mV, nS, pA, ms.

---

## 1. Reference system (source facts)

Sources as in revision 2 (`caminos_stack.py`, `caminos_e0.py`, `run_e2_stack.py`, `e2_motif_figure.py`, `e2_scorer.py`,
`caminos_analysis.py`; JaxFNE tag v0.5.8 via `/mnt/e/repos/jaxfne`, verify venv byte-identical for the adex files).
Connectivity table: `docs/receipts/lansa_rate_reduction_reference_table.py` → `..._table_2026-11-29.txt`.

### 1.1 Cell model (JaxFNE defaults; Euler, dt = 0.1 ms)

| type | C pF | gL nS | EL mV | VT mV | Δ mV | Vreset mV | a nS | b pA | τw ms | Tref | threshold VT+5Δ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E | 200 | 10 | −65 | −50 | 2.0 | −65 | 4 | 50 | 500 | 5 ms (50 steps) | −40 mV |
| PV | 200 | 10 | −65 | −50 | 0.5 | −65 | 0 | 0 | 500 | 5 ms | −47.5 mV |
| SOM | 200 | 10 | −55 | −50 | 2.0 | −65 | 4 | 80 | 500 | 5 ms | −40 mV |

Each spike sets V = Vreset for the next 50 steps (refractory) and w += b. A cell that spikes is inactive for the following 50 steps,
so the inactive fraction is exactly r̄ = 50·p̄ in stationarity (derived: refractory periods do not overlap).

### 1.2 Reference layout (derived by the script)

| unit | depth | N_E | N_PV | N_SOM | ρ = N_SOM/N_PV | local p | local in-degree from E |
|---|---|---|---|---|---|---|---|
| S | −0.4 | 5785 | 868 | 217 | 0.25 | 0.14000 | 809.9 |
| M | 0.0 | 3668 | 344 | 344 | 1.0 | 0.14000 | 513.5 |
| D | 0.3 | 2547 | 159 | 319 | 2.0 | 0.14001 | 356.6 |

Total 14251 cells; E+PV = 13371. The local in-degree from E is 560 × relative density (kd1), not 560.

### 1.3 Connectivity and weights (K = expected in-degree per target cell; J = K·w in nS)

Local (within unit). SOM→E is GABA_sst (τ = 15 ms) with weight 5 × 8/15 = 2.667 nS (charge preserved, `caminos_stack.py:322-328`).

| target ← source | receptor (τ) | w nS | S: K / J | M: K / J | D: K / J |
|---|---|---|---|---|---|
| E ← E | AMPA (2 ms) | 2.0 | 809.9 / 1619.8 | 513.5 / 1027.0 | 356.6 / 713.2 |
| E ← PV | GABA (8) | 5.0 | 121.5 / 607.6 | 48.2 / 240.8 | 22.3 / 111.3 |
| E ← SOM | GABA_sst (15) | 2.667 | 30.4 / 81.0 | 48.2 / 128.4 | 44.7 / 119.1 |
| PV ← E | AMPA | 3.0 | 809.9 / 2429.6 | 513.5 / 1540.6 | 356.6 / 1069.8 |
| PV ← PV | GABA | 5.0 | 121.5 / 607.6 | 48.2 / 240.8 | 22.3 / 111.3 |
| PV ← SOM | GABA | 5.0 | 30.4 / 151.9 | 48.2 / 240.8 | 44.7 / 223.3 |
| SOM ← E | AMPA | 3.0 | 809.9 / 2429.6 | 513.5 / 1540.6 | 356.6 / 1069.8 |

Self-connections are excluded by default (`connectivity.py:946`), so the realized in-degree is K = p(N−1); the difference is at most
0.6% (D, PV←PV). Absent: PV→SOM, SOM→SOM, external input to SOM.

Inter-unit (adjacent only; AMPA; p = 2·K_INTER/n_nb(target)/N_E(source), K_INTER = 80):

| source → target | p | K | J to E nS | J to PV, SOM nS |
|---|---|---|---|---|
| S → M | 0.01383 | 80 | 160 | 240 |
| D → M | 0.03141 | 80 | 160 | 240 |
| M → S | 0.04362 | 160 | 320 | 480 |
| M → D | 0.04362 | 160 | 320 | 480 |

### 1.4 External drive

560 Poisson sources per E and PV cell (all units), 4 Hz, AMPA 2.5 nS, delay 20 steps. Per-step count mean λ = 0.224
(= 0.056 per Hz of rate change); mean conductance 2.5·0.224/0.05 = 11.2 nS. Counts are Poisson (`emitters_adex.py:904`), so
Var(count) = λ. Realized targets are the cells labelled E or PV (`_construct_adex.py:950-952`). No SOM target, no direct current.

### 1.5 Discrete dynamics (per step, JaxFNE Euler, `emitters_adex.py:829-919`)

(a) arrivals from sources at t − 20; (b) g(t) = d_r g(t−1) + arrivals, d_r = 1 − dt/τ_r (0.95, 0.9875, 0.993333), external counts
drawn at t − 20 added to AMPA after the decay; (c) I = Σ_r g_r(E_r − V); (d) Euler V and w update, threshold, reset, w += b,
refractory. Effective τ_eff = −dt/ln d_r: 1.9496, 7.9499, 14.9499 ms.

### 1.6 Observation chain (as recorded)

- Recorded: block counts per step; `g_nS` and `lfp_pA` (post-hoc proxies); raster samples. Not recorded: simulator g, w, external
  counts. `V_m` is returned by the public API but not saved by the run.
- g_nS: X = spikes @ W over recurrent edges onto the E cells of each unit (a sum over cells, so it scales with N_E), delayed 20
  steps, exponential filter exp(−dt/τ) (`run_e2_stack.py:83-93`). It is not the simulator conductance (D-2).
- RWS (`e2_motif_figure.py:70-74`): y_u(t) = 65·g_{u,AMPA}(t) − 1.65·15·g_{u,GABA}(t + 60 steps), with g_{u,GABA} the sum over
  receptors of reversal ≤ −40 mV: gaba (8 ms) and gaba_sst (15 ms) in the sst15 layout, each filtered with its own τ (D-19). The absolute value is inert
  (g ≥ 0), so y is linear. The 6 ms advance is a post-hoc transform of the recorded series (ruling P0), not a circuit delay.
- 1 kHz series: mean of 10 consecutive steps, a boxcar with −3.6% at 150 Hz, −0.4% at 50 Hz, and a 4.5-step lag. The sampled
  series aliases content above 500 Hz; the prediction is computed through the same sampling, so the aliasing is included.
- Spectra: 1 s non-overlapping windows; DPSS NW = 2, K = 3; demeaned per window (`e2_motif_figure.py:79-85`). The scorer's
  sum-over-cells row weights a unit's amplitude by N_E and its power by N_E² (measured S:M:D = 33.5M : 13.5M : 6.5M in the
  review, per-unit power).
- Depth map: P_c(f) = Re Σ_uv K_cu K_cv S_uv(f), σ = 0.15 (code: "assumption"), 21 contacts; R_c = P_c / max_c′ P_c′.
- Rate-peak estimator (`caminos_analysis.spectral_peak`): search band 20–80 Hz only. It cannot evaluate a peak above 80 Hz (§6).

### 1.7 Discrepancies

- D-1. Manuscript `methods.tex:73`: H(ω) = (iωI − J)^{-1} omits the 2 ms delay. Approved defect (OPEN-80). Its use is only as an
  explicitly labelled approximation; the effect on the predicted modes is reported (§8 F4).
- D-2. Proxy vs simulator: AMPA DC gain ratio 1.0252 (+2.5%); shot-noise variance ratio 1.0246 (+2.5%). With x = dt/τ_AMPA = 0.05: DC gain ratio x/(1 − e^{−x}) = 1.0252 (+2.5%); its square 1.0511 is the DC power ratio;
  shot-noise variance ratio (2x − x²)/(1 − e^{−2x}) = 1.0246 (+2.5%) for white input. The revision-2 value 1.0508 is none of these
  (it equals 2x/(1 − e^{−2x}) to 10⁻⁹; no source stated); removed (F7).
- D-3. The GABA term of the RWS observable is advanced by 6 ms (§2.5, offline).
- D-4. The proxy excludes external drive; the observable sees the drive only through recurrent spikes.
- D-5. Two estimators (Welch-Hann for rate peaks; DPSS for the LFP map). A falsifier names the estimator of its observable.
- D-6. Per-cell V is available (`V_m`, 4.56 GB). Per-cell w, per-cell conductance and external counts are not available.
- D-7. Version. Reference receipt: JaxFNE 0.5.9. Verify venv: 0.5.8, adex files byte-identical to v0.5.8. The manuscript states
  the T8 reference runs used 351f6048 (version string 0.5.9) with event delivery and the T1 reference level mixes 0.5.9 and 0.5.8
  (`methods.tex:41, :58`). One version must be fixed for reduction runs (§12.2).
- D-8. The scorer's N_E weighting (§1.6).
- D-9. Resolved: realized targets are the E and PV cells (`_construct_adex.py:950-952`).
- D-10. The 1 kHz sampling adds a 0.45 ms lag and −3.6% at 150 Hz (§1.6).
- D-11. Euler τ_eff differs from nominal (§1.5).
- D-12. Revision 1 used the default layout. Corrected in revision 2 and confirmed here.
- D-13. The RWS constants 6 ms and 1.65: the generating code says "origin not verified" (`e2_motif_figure.py:49`); the receipt
  `docs/receipts/lansa_integration_r3_2026-11-28.md` gives no check. Methods text cites a check (reviewer finding; to confirm).
- D-14. Event delivery: `paper/jomission_lansa/data/t8_engine_check.json` and `docs/receipts/lansa_jaxfne_families_2026-11-28.md:45-49`
  record the T8 reference seeds 1–3 (event delivery, 0.5.9) bitwise equal on 22 of 22 arrays to the default route. This is shown
  for the unperturbed reference only; it is not shown for list-route or scheduled runs.
- D-15. Source checkout `/mnt/e/repos/jaxfne` moves: HEAD was f990d42c when read on 2026-11-29 (R5-8) and de3b9e91 on the next read. Cite tags only: v0.5.8 = 11957afa, v0.5.9 = e0160dfc. The cited
  source is the v0.5.8 tag, 11957afa4a25749b42ed52bcb16779fc624c9c56.
- D-16. Refractory feedback is missing from H_P (§2.4). Under the age-invariance assumption (A-age, §2.4; review M1) the
  linearization adds 1/(1 + p̄_act S(q)) (F1). It is an approximation, not an exact linearization.
- D-17. Var g assumes temporally white drive; a cell's refractory period gives negative autocovariance up to lag 50 (§2.7; F8).
- D-18. α_P evaluates the exponential at the mean V; the noise-averaged gain is larger by F_P = E[exp((V−V̄)/Δ)] (§2.4; F3).
- D-19. The RWS GABA term sums two receptors (gaba 8 ms, gaba_sst 15 ms), not one filter (§2.5; F10).
- D-20. §9 C cannot match per-unit rates; the run path has type-level knobs only, and no SOM Poisson input on the baseline (§9; F4).
- D-21. Line citations in this spec are JaxFNE v0.5.8 (adex_step at line 160 in tag v0.5.8 = commit 11957afa, and at 223 in tag v0.5.9 = commit e0160dfc: offset 63). The 0.5.9 citations are on e0160dfc, not on the checkout HEAD, which moves (R-5). Several
  verifier "pointer errors" checked v0.5.9 numbers and are not errors (F2, F4). Version stated per citation where it differs.
- D-22. A static single-type external rate is realizable in v0.5.8 through the single mapping. A time-varying single-type rate
  needs 0.5.9 `rate_schedule_hz` in a mapping entry. Simultaneous multi-type rates need 0.5.9 list entries (§3; V5; R4-SRC-1).
- D-23. A held-out family with two or more list entries uses per-entry PRNG streams, so its external noise stream differs from
  calibration; one entry uses the mapping route; within one seed its draws are keyed by position over the family's own target count (R5-1), so
  held-out seeds differ from calibration, so the drive key differs (`run_e2_stack.py:62`, `:67`; v0.5.8 `_construct_adex.py:965`). Within one seed the cell map is: H-E position p = S-E cell p for p < 5785; H-PV position p carries the calibration draw of S-E cell p for p < 1371, so no H-PV cell keeps its own calibration draw (R-1, R-3). Cell order is unit-major, then by type (`caminos_stack.py:275-282`), and targets are taken in index order (v0.5.8 `_construct_adex.py:950-952`), so later positions draw other cells (§7; F11; R4-SRC-2; R5-1).

---

## 2. Reduction

### 2.1 States

Per unit: E has V̄, w, and conductance means g_AMPA, g_GABA, g_GABA_sst; PV has V̄ and g_AMPA, g_GABA; SOM has V̄, w, g_AMPA. Per population
P the open-loop response depends only on its own input (§2.4).

### 2.2 Input

Injected channels b_k(ω) (known, §5): direct currents (pA) on PV and SOM (ipv, isom); external-rate modulation on E and PV
(b_P = (0 − V̄_P)·2.5·0.056·F_A(z) z^{−20} per Hz, F_A(z) = 1/(1 − d_A z⁻¹)). The total input to P is
u_P = b_P + (G p)_P, with G from §2.3. Units: pA.

### 2.3 Loop operator (derived)

G_PQ(z) = (E_r(Q,P) − V̄_P) · J_PQ · z^{−20}/(1 − d_r z⁻¹), r = AMPA for Q ∈ E, GABA or GABA_sst otherwise; J from §1.3.
Units: pA per unit probability. Zero blocks: SOM←PV, SOM←SOM. Inter-unit blocks nonzero for adjacent units only.

### 2.4 Open-loop population operator H_P (derived; κ_P unknown)

Definitions: κ_P = ∂p_P(t)/∂V_c,P(t), where V_c is the candidate potential before reset (`emitters_adex.py:209-210`). The reset is
first order: E[V(t)] = V_c − p(V_c − Vreset), so δV(t) = β_P δV_c(t), β_P = 1 − p̄_act,P − R_P κ_act,P (active-cell convention, matching the active-only V̄_P of §4; review m1). The unconditional form
1 − p̄_P − R_P κ_P differs by −(r̄/(1 − r̄))(p̄ + Rκ). The reset term is the derivative of the spike probability over a shifted
candidate distribution (F2, unconditional form: ∂_m E[spike(V_c + m)·(V_c + m − V_reset)] = p + κR at threshold; L5), R_P = V_thr,P − Vreset (25 mV for E and SOM,
17.5 mV for PV, §1.1). Let c = 1 − dt/τ_w, q = z⁻¹, and α_P = 1 − (dt/C)[gL + ḡ_P − gL exp((V̄_P − VT)/Δ)], with ḡ_P the total
mean conductance (§4), including external AMPA for E and PV.

δV_c(z)(1 − α_Pβ_P q) = (dt/C)δu_P − (dt/C) q δw; δw(z)(1 − c q) = [a_P β_P (dt/τ_w) q + b_P κ_act,P] δV_c(z).

Result: δp_P(z) = H_P(z) δu_P(z), with

H_P(q) = κ_P (dt/C)(1 − c q) / D_P(q), D_P(q) = (1 − α_Pβ_P q)(1 − c q) + (dt/C) q [a_P β_P (dt/τ_w) q + b_P κ_act,P].
Convention (R5-2): the numerator carries κ_P = (1 − r̄)κ_act,P, the unconditional derivative, because refractory cells emit no spikes; every
κ inside β_P, D_P and the w-equation is the active-cell derivative κ_act,P, because V and w are active-cell means (§4).

PV (a = b = 0): H_PV = κ_PV (dt/C)/(1 − α_PVβ_PV q). Setting β = 1 recovers the no-reset form.

Refractory feedback (revision 4; F1, checked on `adex_step` (probe `f2`: refractory identity, 0 mismatches over 2000 cells × 20000 steps; probe `f1` is a Bernoulli toy and checks only the algebra with constant p_act); and the DC
derivative equals (1 − r̄)² κ_act to 10⁻¹¹). With p̄_act = p̄/(1 − 50p̄) and S(q) = Σ_{k=1}^{50} q^k = q(1 − q⁵⁰)/(1 − q), the
linearized spike probability of P is δp_P = H_P(q) δu_P(q)/(1 + p̄_act,P S(q)), with κ_P the unconditional derivative of §2.4 (the numerator; κ_P = (1 − r̄)κ_act,P) and κ_act,P the active-cell derivative used elsewhere in H_P.
Full open-loop operator: H_P^full(q) = H_P(q)/(1 + p̄_act,P S(q)).
A-age (review M1, observed by probe `f6`): the hazard of an active cell depends on its age since the last spike. Under external
drive at 34 Hz with adaptation off, hazard/p_act is 0 for ages 51–100 steps, about 0.01 at 100–150, 0.33 at 150–200, 3.6 at 300–499 and 4.5 at 500–999 steps; ages
51–150 hold 40% of active cell-steps and almost no spikes. A single κ_act for all ages is therefore an assumption, and H_P^full is
an approximation. The age-resolved (renewal) linearization is the general form under a renewal description of the cell; it is not derived here. Falsifier F6 (§8) tests A-age
before any closure claim that depends on it. Size: 1/|1 + p_act S(e^{iωdt})| (p_act ≡ p̄_act at the operating point; L6) equals 0.867 at 30 Hz,
0.956 at 80 Hz and 1.040 at 150 Hz; the DC factor is 1 − r̄ = 0.85 at 30 Hz, so the total DC of dp/dp_act is (1 − r̄)² = 0.7225 (review m4). The factor is frequency dependent and not a scalar.
It adds 50 delay states per population (450 in total), so §6's state count changes. Refractory terms in the w channel are not
included (open item, §14). The algebra was checked on a
toy system against the recursion (algebra check, §13). Validity: the first-order expansion of the reset is adequate while R_P κ_act,P is small. The reset is kept in full in the
formula; the second-order size is untested. Rκ = 0.0125 for κ = 5 × 10⁻⁴ mV⁻¹ (assumed); Rκ is dimensionless and is not
compared with a rate. A second-order check is a validation item (L9).

α_P caveat (F3): α_P is the drift linearization at the mean potential, exact for σ_V → 0. For Gaussian subthreshold V with
standard deviation σ_V, E[exp((V − V_T)/Δ)] = exp((V̄ − V_T)/Δ)·F_P with F_P = exp(σ_V²/2Δ²); replace the exponential term by
F_P times it. F_P is measured from the V_m distribution of active steps (§4), not assumed. Example, PV (Δ = 0.5 mV), σ_V = 0.25 mV:
F_P = 1.13, τ_eff +15% at V̄ = V_T (gbar = gL assumed); negligible at V̄ ≤ V_T − 2.5 mV.

Held fixed in open loop: the mean conductances ḡ_P (operating point), the external mean, the direct current. Not held fixed: V, w, the
spike response, the reset.

Identification does not require κ_P separately: the network estimator (§5) identifies H_P(ω) directly. κ_P enters only the
single-cell cross-check and the closure criteria.

### 2.5 Observation operator (derived)

Let Y_u(z) be the recorded-series observable of §1.6: Ŷ_c(ω) = Σ_uv K_cu K_cv S_uv(ω), S the spectrum of the sampled 1 kHz series
y_u(t) = 65·ĝ_{u,AMPA}(t) − 24.75·ĝ_{u,GABA}(t + 60), ĝ_{u,GABA} = Σ_{r ∈ {gaba, gaba_sst}} ĝ_{u,r} (each receptor its own τ_r, D-19), with
ĝ_{u,r} = N_E,u · F^proxy_r(z)·Σ_{Q: receptor r} J_PQ p_Q (N_E weighting from the
sum over cells; F^proxy_r = z^{−20}/(1 − e^{−dt/τ_r} z⁻¹)). The boxcar and the 1 kHz sampling are part of the operator.
Y maps p to the observed series and is linear. The external drive enters the observable only through p (D-4).

### 2.6 Closed loop and population identity

From here, H_P denotes the full open-loop operator H_P^full of §2.4 (with refractory feedback). The formulas below use it unchanged.

Closed loop (R-mean), p = H(b + G p) ⇒ p = (I − HG)^{−1} H b.

Per-population relation under the H^full closure (replaces the revision-2 inversion, which was not valid as the primary estimator; L8): for every population P,

p_P = H_P u_P, with u_P = b_P + (G p)_P,

and all nine p_Q are measured. So each H_P(ω) is determined by its own row given G. The inversion H = (T⁻¹ + G)⁻¹ needs a full-rank
T and is not needed. The diagonality of H (§2.4) and the exactness of G are tested by over-identification (§5).

### 2.7 Noise: R-noise and the variance term

Per post cell and receptor, with independent presynaptic cells (B6) and each cell's own spike autocovariance (F8, derived from the
refractory rule; probe in §13):
Var A_P,r = Σ_Q K_PQ w_PQ² v_r(p_Q), v_r(p) = p(1 − p) − 2p² D_r, D_r = Σ_{m=1}^{50} d_r^m;
Var g_P,r = Var A_P,r/(1 − d_r²)  (the 1/(1 − d_r²) form holds for white drive; the D_r term is the lag ≤ 50 correction).
Lags m > 50 are not included: their sign is not fixed for a non-Poisson cell (open, §14). Size: the correction is
2p Σ_m d^m relative to p(1 − p), i.e. 0.70 r̄ (AMPA, 2 ms), 1.47 r̄ (GABA, 8 ms), 1.69 r̄ (GABA_sst, 15 ms); Var g is overestimated
by that fraction without the term.
External: Var(2.5·count) = 6.25·λ per step; Var g_ext = 6.25λ/(1 − d_A²).

Closure validity (B6): presynaptic pairs correlated with coefficient ρ give Var A = K w² p(1−p)[1 + (K−1)ρ]. The independence closure
holds only if ρ ≪ 1/(K−1) (1.24·10⁻³ for S E←E; 1.95·10⁻³ for M; 2.81·10⁻³ for D). Within-cell correlation is not modelled. ρ is unknown
and is measurable from the raster sample (§12.5); the closure is not validated until it is.

Current variance σ²_P = Σ_r (E_r − V̄_P)² Var g_P,r + (0 − V̄_P)² Var g_ext for E and PV (external AMPA; L10).

R-noise model: δp_P = H_P δu_P + Hσ_P δσ²_P, Hσ_P = ∂p_P/∂σ²_P (static; units prob/pA²), with

δσ²_P = Σ_Q S_PQ(z) δp_Q + S^ext_P(z) δλ_P, S_PQ(z) = Σ_r (E_r − V̄_P)² K_PQ w_PQ² (1 − 2p̄_Q − 4p̄_Q D_r) z^{−20}/(1 − d_r² z⁻¹) (units pA² per prob). The z-form is an assumption: the DC limit is derived, and the time-varying covariance −p(t)p(t+j) is not a single d²-filter (L7).

Closed loop (R-noise): M(z) = I − H(z) G(z) − diag(Hσ) S(z); dimensionless (diag: Hσ_P scales row P of S, so Hσ S carries no H, L1). (Revision 2 added a dimensionless term to H·N; corrected here.)
A frequency-dependent Hσ(z) is allowed by the same form; the static Hσ is an assumption to be tested.

Nested models: R-mean (Hσ = 0) is the mandatory baseline; R-noise is admitted only if it beats R-mean on held-out families (§7).

### 2.8 Adaptation

Adaptation has an uncoupled timescale 1/τ_w = 2 s⁻¹. The reduction does not claim a mode at −1/τ_w; slow modes are roots of det M = 0.

---

## 3. Identification (corrected; §2.6 identity)

Channels, reference layout (verified in source; reviewer-confirmed):

| channel | route | static | time-varying |
|---|---|---|---|
| shared E+PV external rate | run path: scalar `rate_hz` (`caminos_e0.py:59`, passed by `run_e2_stack.py:67`); run path: no. 0.5.9 mapping entry with `rate_schedule_hz`: yes (derived, R-4, R-7) | yes | no (run path); yes (0.5.9 mapping) |
| E-only or PV-only rate, one type per simulation | static: 0.5.8 and 0.5.9 single `poisson_drive` mapping, scalar `rate_hz`, `target_cell_types=[type]` (v0.5.8 `_construct_adex.py:900-910, 950-958`); time-varying: 0.5.9 mapping entry with `rate_schedule_hz` (`_construct_adex.py:1263-1267, 1300-1306`; derived from code, not run; R4-SRC-1) | yes | 0.5.9 only |
| simultaneous multi-type rates (§9 C) | JaxFNE 0.5.9 list entries (`extm_`); refused in v0.5.8 (`adex_external_drive_kwargs`, `:863-867`; V5) | yes | not needed here: no family or ablation in this spec drives several types with time-varying rates |
| per-unit external rate | not on the run path (no unit selector); direct kernel call with `ext_lambda` [n_steps, M] | yes | yes (direct call only) |
| ipv (PV), isom (SOM), per unit | layout tokens (`caminos_stack.py:209-225`) | yes | direct kernel call with `I_ext` [n_steps, N] (`emitters_adex.py:811-820`), not on the run path |
| E direct current | no layout token (`caminos_stack.py:215` hard-codes PV, SOM); builder accepts E by code reading (`_adex_triple_drive_pA` has no cell-type filter; derived, no build run) | not on run path | direct kernel call only (needs its own receipt) |
| SOM external rate | builder accepts SOM targets (`_construct_adex.py:900-910`); changes the operating point | yes | 0.5.9 mapping entry with `rate_schedule_hz` |
| grouped static rates over contiguous index blocks (0.5.8, `_grouped_drive_specs`, `:800-839`) | not per type; G must divide 560 and 13371 (v0.5.8 `:817`, `:828`), so only G = 1 is admissible and no block split is realizable | — | no block split |

Consequences:
- Under the row identity (§2.6), one channel that drives E or PV identifies all nine H_P, because SOM receives E input through G.
  The revision-2 claim that H_SOM(ω) is not identifiable is withdrawn.
- Precision, not identifiability, limits SOM: u_SOM = G p_E is measured with the same noise as p_E. The precision is to be computed
  from the replicate floor (§5, §11).
- Over-identification and the diagonality test need at least two channels with different response patterns (E-only and PV-only
  on 0.5.9; or the direct-call SOM current).
- R-noise: the row system Y_P = H_P r_P + Hσ_P s_P (r_P = u_P, s_P = S-input) is identified per row if [r_P s_P] has rank 2. The
  reviewer found this full rank for E and PV with the E-only and PV-only channels (condition 2.7·10² to 1.9·10⁴) and collinear for
  SOM (rows proportional, because SOM has a single AMPA input). So Hσ_SOM is not identified with the current channels, and
  Hσ_E, Hσ_PV are identified only with two channels.

Options for the owner (§12.1): (1) E-only and PV-only schedules (time-varying: 0.5.9 mapping entries with `rate_schedule_hz`, which need a change to the run script, since
`run_e2_stack.py` uses only the mapping route; static single-type rates already work in 0.5.8. Realizable with a new run script; identifies H_E, H_PV and,
via G, H_SOM; needs a version decision, §12.2); (2) a direct kernel call with a time-varying SOM current (no model change; needs its
own receipt); (3) SOM external rate (changes the operating point).

---

## 4. Operating point

Estimated from the calibration seeds only (§7):
- p̄_P: from block counts, 2 s discard (4τ_w).
- ḡ_P,AMPA = Σ_Q J_PQ p̄_Q/(1 − d_A) + 11.2 nS for E and PV (the external term was missing in revision 2; reviewer B2: 26–44% of
  the AMPA conductance). ḡ_P,GABA = Σ_{Q: gaba} J_PQ p̄_Q/(1 − d_8) + Σ_{Q: gaba_sst} J_PQ p̄_Q/(1 − d_15), one term per receptor with its own d (only E has two GABA receptors; L2; no external term).
- V̄_P: from `V_m` averaged over active steps only (the candidate potential used in α_P and in the reversal factors). Refractory
  steps clamp to Vreset and are excluded (reviewer m6: 15% at 30 Hz).
- w̄_P (E and SOM): w̄ = a[(1 − r̄)(V̄_P,act − EL) + r̄(Vreset − EL)] + b τ_w p̄_P/dt, with r̄ = 50 p̄_P (exact, §1.1). This is the all-cell balance (refractory cells included). §2.4 uses active-cell means, and the active-cell w̄ differs by a term not derived here, so S1 uses the active-cell w̄ measured on calibration seeds (L3); the all-cell formula is an approximation. w is not
  recorded (D-6); the closure value is checked when a recording change is made (§12.3).
- F_P (α_P caveat, §2.4): E[exp((V − V̄)/Δ)] over the V_m distribution of active steps, per population.
- Stationarity: difference of first and second half windows within 2 standard errors (SE from the autocorrelation time). Candidate.
- Closure (S1): Φ_P(ḡ, V̄, w̄) reproduces p̄_P within the replicate spread. Φ_P is numerical (no closed form).

---

## 5. Estimator and validation of the transfer functions

- Estimator (IV form, per population P, per frequency ω): the known modulation s_k(ω) of channel k is the instrument.
  Ĥ_P(ω) = Σ_k p_P,k(ω) s_k(ω)* / Σ_k u_P,k(ω) s_k(ω)*, with u_P,k = b_P,k + (G p_k)_P. Equivalent to the cross-spectral ratio
  S_{p_P, s}/S_{u_P, s}. The injection is exogenous, so the regressor's noise does not bias the estimate; the SOM case uses s from
  an E-driving channel.
- Over-identification: with ≥ 2 channels, Ĥ_P from each channel must agree within the replicate floor (S7). Disagreement falsifies
  the diagonality of H or the exactness of G.
- Injection: modulation amplitude ε ≤ 5% (candidate); frequencies 2–200 Hz, log-spaced; with replicate seeds. The modulation is
  binned exactly as the observation (1 kHz) or its 0.45 ms lag is calibrated first (D-10).
- Linearity: Ĥ at ε and 2ε must agree within the replicate spread (S2).
- Replicates: ≥ 10 independent seeds for the replicate floor (§7, §11), because a 3-seed SD is too noisy (reviewer M4: a χ² range of
  0.52× to 6.29× at n = 3, against 0.69× to 1.83× at n = 10).
- Cross-check (D2, independent): single-cell numerics for κ_P and the closure. Not run here.

---

## 6. Eigenmodes and observability

- Characteristic equation: det M(z) = 0, M(z) = I − H G − diag(Hσ) S (R-mean: Hσ = 0; L1). H_P rational in z⁻¹ (fit to the estimated H_P(ω) on the
  unit circle, validated on held-out frequencies).
- Completeness by construction: write the closed loop as a finite linear state-space system (states: V_c, w per unit; conductances;
  delay buffers of 20 steps for spike and external sources). Its eigenvalues are the roots of det M(z) = 0 for the rational H, with
  z = 0 eigenvalues from the nilpotent delay part excluded. The revision-3 count of 213 states omitted the refractory memory (50 states per population, 450 in total; F1): the dimension is
recomputed in code. Eigenvalue accuracy is checked by the residual ‖M(z_k)ψ_k‖ of §11, not by a singular-value ratio (L9). The state dimension is
recomputed in code.
- Root region: bounded (F9). The roots are the eigenvalues of the finite closed-loop state matrix A_cl, so there are finitely many,
each with |z| ≤ ‖A_cl‖ for any induced norm; the search is over that disc. Counting completeness also needs no cancellation between
the open-loop realization of H and the closed loop (checked in code; not assumed). Convergence criteria: §11. Roots with |z| > 1 are reported; a root with |z| > 1 at the estimated operating point is an instability
  and stops the interpretation (S-rule, §10).
- Participation and observability from the eigenvectors of the realization: right eigenvector ψ_k (population composition), left
  eigenvector φ_k. Excitation by channel k: φ_kᴴ H b_k. Observation: Y ψ_k (§2.5). Residue near z_k: ψ_k(φ_kᴴ H u)/[φ_kᴴ M′(z_k) ψ_k (z − z_k)],
  with M′ the derivative of M; the residue form was checked on the toy system (algebra check 6). A mode yields a peak only if the
  product of excitation and observation exceeds the noise floor of the same estimator.
- Peak estimator above 20–80 Hz: the rate-peak estimator cannot evaluate 80–150 Hz (reviewer F3). A separate estimator is fixed here
  before any data are read: the same definition as `spectral_peak` with search band 5–150 Hz, applied identically to the predicted and
  the measured RWS spectrum; presence = peak excess ≥ 4 (existing constant, reused). The 20–80 Hz rate estimator is kept for rate
  peaks only.
- Noise floor S_ξ: from the R-mean closure of §2.7 (predicted), or from the calibration seeds. Not from the scored held-out record.
- Resolution: Lorentzian half width |Re s_k|·1000/(2π) Hz, with s_k = ln(z_k)/dt_ms (1/ms; L9); the DPSS half bandwidth (2 Hz) limits separation of neighbouring modes.

---

## 7. Validation

- Calibration seeds: at least 10 seeds of the reference configuration (replicates; they supply the floor and the calibration fit).
  Note: the reference records for seeds 1–3 (`results/laminar_e2/{sw_n4000_dens_k1_kd1_sst15_s1, lfs_n4000_s2, lfs_n4000_s3,
  t8_ref_n4000_s1..s3}_T8.json`) are calibration seeds and cannot score held-out predictions (reviewer F5).
- Held-out seeds: at least 5 seeds disjoint from calibration (candidate). Held-out OP is not used: predictions use the calibration OP
  (S1 tests the closure instead). Each held-out family fixes its JaxFNE route and entry count before scoring: one nonzero-rate
  mapping entry, or a one-entry list that delegates to it, is the mapping route (held-out seeds differ from calibration, so the key differs, R-1; within a seed the draws are keyed by position, D-23); two or more entries use per-entry PRNG streams (D-23) and need a
  statistical reference check on the unperturbed reference (acceptance: per-population rate and spectrum agreement within the replicate floor, fixed before the run).
- Calibration channel: the shared E+PV channel only. Held-out families, each scored separately:
  - H-E: E-only external modulation (one-type mapping entry with `rate_schedule_hz`, 0.5.9);
  - H-PV: PV-only external modulation (one-type mapping entry with `rate_schedule_hz`, 0.5.9);
  - H-SOM: SOM current (direct kernel call), if §12.1 option 2 is chosen; otherwise not evaluated, and that is recorded as UNKNOWN.
- Metrics: the predicted closed-loop response p̂ = (I − HG)^{−1} H b for each held-out family, compared with the measured response
  p_meas computed from the held-out run's rates and injection (not from a fitted H). Gain error |p̂/p_meas − 1| and phase error per
  population and band (5–150 Hz).
- Failure criterion (replaces the revision-2 pooled rule): a family fails if the fraction of (population, band) cells with error
  within k × floor is below 0.9. k is set by Monte Carlo on the calibration null, so that an exact model passes with probability ≥ 0.95
  (leave-one-seed-out, replicate against replicate). The floor is the replicate SD over ≥ 10 seeds. Candidate.
- R-noise admission: R-noise passes only if its held-out failure fraction is lower than R-mean's by more than the replicate floor. If
  not admitted, the report states R-mean and marks R-noise "not admitted". If a population is not identified for R-noise (Hσ_SOM), the
  report marks it UNKNOWN, not passed.

---

## 8. Falsifiers

Each is fixed before the run; an unevaluated falsifier is UNKNOWN and stops interpretation (§10).

- F1 (existing peaks): per unit, predicted and measured presence and frequency of peaks in 5–150 Hz (§6 estimator), on held-out seeds.
  Frequency match within 2 Hz (candidate); presence agreement required.
- F2 (50–150 Hz mode): predicted presence of a mode in 50–150 Hz agrees with measured presence (§6 estimator) on held-out seeds.
  Disagreement in either direction rejects any gamma attribution to a mode.
- F3 (decomposition, §9): the predicted mode-frequency and damping changes of comparisons A→B and A→C agree within the replicate floor, in
  both sign and band. Sign and band are defined as the signs of Δf and Δ Re s and the band in which they lie (5–20, 20–80, 80–150 Hz).
- F4 (delay effect; report, not pass/fail): the change in predicted modes when the delay is omitted, i.e. the effect of the
  manuscript's delay-free form on the reference. Reported in any case; the manuscript correction (OPEN-80) is approved regardless.
- F5 (observation, deterministic positive control): feed the recorded block counts through the §2.5 operator and compare with the
  recorded RWS series computed from g_nS. They must agree to numerical precision, with the control operator built on realized per-cell out-degrees and realized weights (not expected K·w): with expected K·w the residual Σ_c (outdeg_c − mean)·w·s_c(t−20) is nonzero and S5 fires for a reason unrelated to the observation chain (L4). This tests the observation chain, not the dynamics.
- F6 (age invariance, review M1; before freezing): linear response of an AdEx population (real `adex_step`, about 34 Hz,
  sinusoidal modulation of the external rate, the input channel of b_P; compared with H_P^full(ω) b_P(ω), with the age-resolved hazard reported). Noise is the kernel's Poisson external drive (ext_targets, time-varying ext_lambda [n_steps, M], ext_weight, ext_receptor = a declared AMPA index, ext_delay_steps = 20, key = PRNGKey(seed)), with the seed varying across replicates; without it the kernel is deterministic and the replicate floor is undefined (R-2). Per-step state (V, w, ref, spikes) comes from the adex_step loop (v0.5.8 `emitters_adex.py:160`, returns ((V, w, ref), spk)); simulate_adex (`:501-532`) returns final state only (R-6). The ext_lambda schedule and receptor declaration are to be verified by the F6 probe. Disagreement beyond the replicate
  floor rejects the age-invariant form; then the age-resolved linearization is required before any closure claim.

---

## 9. Subsystem test (matched operating points)

Hypothesis (not assumed): the E–PV loop generates the 50–150 Hz activity; the E–SOM loop generates the 10–30 Hz activity.
- A (full): modes at the full operating point.
- B (structural, mathematical): in M(z), zero the blocks G_E←PV, G_PV←PV (PV feedback) or G_E←SOM, G_PV←SOM (SOM feedback). H, V̄, ḡ, w̄ held at
  the full operating point. Change in modes = structural contribution.
- C (physical, rate-matched spiking ablation): the same blocks removed in the spiking model with the w-token weight modifiers, which exist
  for every unit and rule: `wpeS0`, `wpeM0`, `wpeD0` (PV→E), `wppS0`, `wppM0`, `wppD0` (PV→PV), `wseS0`, `wseM0`, `wseD0` and
  `wspS0`, `wspM0`, `wspD0` (SOM→E and SOM→PV; `caminos_stack.py:88-103`). E, PV and SOM rates are held within 5% of baseline by a
  static scalar entries on the 0.5.9 list route (one each for E, PV, SOM; a new run script). Rates are matched per cell type
  only (type-level knobs; D-20). The per-unit rates of S, M and D are not matched and are reported as observed. The baseline uses
  the mapping route, so the baseline is re-run on the list route before comparison. SOM has no Poisson input on the baseline, so
  a SOM rate match needs a SOM channel the baseline lacks; the choice is open (§12.10). The ablation is a new run, not part of this phase.
- Matched tuple reported for each ablation: E, PV and SOM rates, V̄, ḡ, w̄. A condition not met is reported as not matched.
- Interpretation: A − B = structural contribution; B − C = operating-point shift. Decomposition supported only if a subsystem in B
  reproduces a mode of A and C agrees with B within the replicate floor. Otherwise the ablation changes the operating point in a way the
  reduction does not capture.

---

## 10. Stopping rules

Any one ends the mechanistic interpretation. A rule that is not evaluated counts as a stop (UNKNOWN).
- S1 Operating point: not stationary, or closure fails (§4).
- S2 Linearity: Ĥ at ε and 2ε differ beyond the replicate spread.
- S3 Held-out: any family in §7 fails, or is not evaluated, or is not admitted for a claim made.
- S4 Peaks: any F1 mismatch or F2 disagreement.
- S5 Observation: F5 fails.
- S6 Version: calibration on one JaxFNE version and the held-out check on another disagree, or the reference recursion differs across
  versions (D-7). Not evaluated if only one version is used; then S6 is UNKNOWN and stops the claim of cross-version validity only.
- S7 Diagonality and exactness of G: over-identified estimates from two channels disagree beyond the replicate floor (§5). Floor
  defined as the replicate SD of Ĥ_P.
- S8 Identification: a claim about a population or channel not identified by §3.
- S9 Instability: a root with |z| > 1 at the estimated operating point (§6).
- S10 Root search incomplete: the state-space eigenvalues disagree with the rational-H root search, or the realization is not built.
- S11 Closure of the independence assumption: ρ not measured or ρ ≥ 1/(K−1) for the populations involved (§2.7).

Pass path: only if S1–S11 pass and F1, F2, F3, F5 hold (F4 is reported), the reduction may be called a local approximation around the
stated operating point. That establishes no mechanism. It supports the decomposition hypothesis as a candidate to discriminate.

---

## 11. Threshold candidates (none frozen)

| criterion | candidate | calibration (independent of LANSA outcomes) |
|---|---|---|
| stationarity | half-window difference within 2 SE | autocorrelation time of replicate rates |
| closure | Φ_P reproduces p̄_P within the replicate spread | replicate seeds |
| injection amplitude | ε ≤ 5% | linearity sweep on replicates |
| linearity | Ĥ(ε) vs Ĥ(2ε) within the replicate spread | same sweep |
| gain / phase | error within k × floor, k from Monte Carlo (§7) | replicate SD over ≥ 10 seeds |
| family coverage | fraction ≥ 0.9 | leave-one-seed-out null, replicate against replicate |
| peak frequency | within 2 Hz | estimator resolution and peak SE on replicates |
| rate matching | within 5% | replicate SE of rates |
| mode matching | f and ζ matched by continuation in a control parameter | eigenvalue-crossing tests on the realization |
| closure ρ | ρ ≪ 1/(K−1) | pairwise correlation in the raster sample |
| root residual (F9) | candidate: ‖M(z_k)ψ_k‖ ≤ 10⁻⁸ relative (no iterative solver is specified; a method must be fixed before the run) | residuals on the realization |
| F_P, α caveat (F3) | measured per population; no threshold, reported | V_m distribution of active steps |

The held-out data never set a threshold. Thresholds come from replicate spread and the estimator's own noise, fixed before any
held-out prediction is scored.

---

## 12. Decisions for the owner and reviewer (ranked)

1. Identification route (§3): option 1 (E-only and PV-only one-type mapping entries with `rate_schedule_hz`, 0.5.9, recommended first; a run-script change; identifies all nine H_P
   under the row identity), option 2 (direct kernel call for a SOM current; needs a receipt), or option 3 (SOM external rate; shifts the
   operating point).
2. One JaxFNE version and event-delivery mode for every reduction run, including the reference (D-7, D-14, D-15). S6 cannot be evaluated
   otherwise.
3. Recording for the operating point: w̄ (public API does not return it; §4) and external counts (needed for an exogenous noise
   instrument; §5). Each is a change with its own receipt.
4. R-noise: admitted for E and PV on two channels; Hσ_SOM unidentified (§3). Decide whether R-noise is tested for E and PV only.
5. Closure ρ: measure from the raster sample before using the independence closure (S11).
6. Seeds: ≥ 10 calibration seeds and ≥ 5 held-out seeds (§5, §7).
7. Manuscript cycle for D-1 (OPEN-80): replace the delay-free formula or label it an approximation, with a non-writer review. The
   OPEN-80 row cites §1.7 (corrected).
8. Commission the non-writer scientific review of this revision (the owner's item 4). The review of record is not done here.
9. Freeze thresholds (§11) after 6–8 and the review.
10. §9 C SOM knob (D-20): SOM has no Poisson input on the baseline. Options: a SOM list entry (adds an input to the ablation only,
    so the baseline must gain it too), or a static `isomUV` pA current, which needs the same token on baseline and ablation.
    Also fix the route and entry count of each held-out family (D-23).
11. Refractory terms in the w channel (§2.4 note) and the lag > 50 autocovariance (§2.7): both need a derivation or a measurement
    before a closure claim that depends on them.

---

## 13. Verification record (for traceability)

- Algebra on a toy system (7 checks; negative controls fail as designed): closed-loop identity; time-domain recursion; single-cell
  closed form (with the spike term at V_c, §2.4); boxcar; root set and companion eigenvalues; residue formula; variance identities.
  Scripts are in the session scratch, not the repository (recorded in the review receipt).
- Reviews of revision 2: `docs/receipts/lansa_rate_reduction_inputs_2026-11-29.md`, section "Review of revision 2".
- Connectivity table reproducible from `docs/receipts/lansa_rate_reduction_reference_table.py`.
- Revision 4 verification (workflow `wf_fa32e39b-986`, 11 read-only verifiers, each finding checked against source): all PARTIAL.
  Probes run by path: refractory identity and DC derivative (F1), α_P Monte Carlo (F3), D-2 closed forms (F7), dead-time
  autocovariance renewal train (F8). Probe copies are committed under `docs/receipts/lansa_rate_reduction_probes/` (no run in the
  repo; the cited numbers come from the verifier runs). Review probes (revision 5; reviewers of workflow `wg5siezol`): `f6_age_hazard_probe.py`
  (A-age, real `adex_step`), `f2_adex_identity_probe.py` (refractory identity on `adex_step`), `f4_sensitivity_probe.py` (onset-window
  sensitivity), `d23_shape_probe.py` (position-keyed draws, D-23; run with jomission058 python, jax 0.10.2, CPU: prefix agreement
  12000/12000 by position; the per-cell identity holds only for the S-E block, R5-1).

## 14. Open items and dispositions

Labels: F1–F11 in §1.7, §2–§7 and below are the revision-3 verifier findings (workflow `wf_fa32e39b-986`), V5 is the verifier F5
of that workflow. F1–F6 in §8 are falsifiers. R3-, R4-, R5- are review findings (workflows `wg5siezol` and `wzr0in0iu`).

| finding | disposition in rev 3 |
|---|---|
| math F1 (SOM identifiability) | fixed: §2.6, §3 |
| math F2 (noise units) | fixed: §2.7 |
| math F3 (R-noise and identity) | fixed: §2.6 and §7; identity restricted to R-mean for the inversion, replaced by the row identity |
| math F4 (root region, completeness) | fixed: §6 (state-space realization) |
| math m1 (κ convention, reset) | fixed: §2.4 |
| math m2–m10 | m2, m3, m5, m6, m7, m8, m9 fixed; m4 (§1.6 windows, alias) in §1.6 and §5; m10 (OPEN-80 section) fixed in `docs/OPEN.md` (§1.7) |
| methods F1 (route via direct kernel call) | fixed: §3 |
| methods F2 (noise units) | fixed: §2.7 |
| methods F3 (sealed estimator above 80 Hz) | fixed: §6 |
| methods F4 (replicate floors, n = 3) | fixed: §5, §7, §11 |
| methods F5 (leakage, in-sample scoring, S_ξ) | fixed: §6, §7 |
| methods F6 (silent bypass of rules) | fixed: §10 |
| methods F7 (§9 comparison not like-for-like) | fixed: §9 (PV blocks aligned) |
| critic B1 (reset) | fixed: §2.4 |
| critic B2 (ḡ external term) | fixed: §4 |
| critic B3 (per-population identity) | fixed: §2.6, §5 |
| critic B4 (per-unit channel) | fixed: §3 (not on the run path) |
| critic B5 (D-2 number) | fixed: D-2 |
| critic B6 (noise closure validity) | fixed: §2.7 and S11 |
| critic M2 (aliasing) | fixed: §1.6 |
| critic M3 (continuous form for F4) | fixed: F4 reports the delay-free effect; no continuous form needed |
| critic M5 (C matches E only) | fixed: §9 |
| critic M6 (RWS origin) | D-13 |
| critic M7 (version pin) | D-15 |
| open: thresholds, seeds, route, version, recording | §12 |
| open: non-writer review of rev 3 | done: REVISE (agent `a50f942f7deb9147a`); verified rev-4 dispositions below |
| R3-F1 refractory feedback in H_P | PARTIAL, verified: term added (§2.4); DC factor 1−r̄ with κ unconditional; frequency dependent; w-channel open (item 11) | §2.4, D-16 |
| R3-F2 β and the −p̄ term | PARTIAL, verified: −p̄ added; reviewer's R definition refuted (threshold R kept); citation is v0.5.8 | §2.4 |
| R3-F3 α at mean V | PARTIAL, verified: caveat with F_P; no "exact" claim in the text | §2.4, §4, D-18 |
| R3-F4 §9 C matching | PARTIAL, verified: per-unit impossible, per-type executable on the list route; SOM knob open | §9, D-20, item 10 |
| R3-F5 static routes | PARTIAL, verified: static single-type in 0.5.8 via mapping; list route 0.5.9 only | §3, D-22 |
| R3-F6 E current acceptance | PARTIAL, verified: accepted by code reading, not built | §3 |
| R3-F7 D-2 numbers | PARTIAL, verified: 1.0252, 1.0511, 1.0246; 1.0508 removed | D-2 |
| R3-F8 Var g autocovariance | PARTIAL, verified: correction 0.70–1.69 r̄ (reviewer's "up to r̄" understated); lags > 50 open | §2.7, D-17, item 11 |
| R3-F9 root region | PARTIAL, verified: bounded, no-cancellation condition, convergence method open | §6, §11 |
| R3-F10 GABA receptors | PARTIAL, verified: two receptors, two τ | §2.5, D-19 |
| R3-F11 mapping vs list | PARTIAL, verified: one entry = same route; ≥ 2 entries differ | §7, D-23 |
| R3 citation versions | Reviewer and verifiers partly checked v0.5.9 HEAD numbers; the spec cites v0.5.8 (offset 63) | D-21 |
| R4-M1 age invariance of κ | confirmed by probe (hazard/p_act 0 at ages 51–100, about 4 by 500 steps): A-age stated, D-16 "approximate", F6 | §2.4, §8, D-16 |
| R4-m1 β convention | fixed: active convention p_act, κ_act | §2.4 |
| R4-m2 leak ratio | fixed: g_L/C = 0.05 ms⁻¹; Rκ dimensionless, not compared with a rate | §2.4 |
| R4-m3 identity evidence | fixed: probe f2 on `adex_step`; f1 described as a toy | §2.4, §13 |
| R4-m4 DC value | fixed: (1 − r̄)² = 0.7225 stated | §2.4 |
| R4-SRC-1 time-varying routes | fixed: one-type mapping with `rate_schedule_hz` (0.5.9); list only for simultaneous multi-type | §3, D-22, §3 options, §7, §12.1 |
| R4-SRC-2 position-keyed draws | fixed: same key and seed, not the same per-cell draws; statistical reference check with an acceptance rule | §7, D-23 |
| R4-SRC-3 grouped rates | fixed: contiguous index blocks, not types | §3 |
| R4-SRC-4 checkout | fixed: HEAD 62802086; cited source is the v0.5.8 tag 11957afa | D-15 |
| R5-1 D-23 per-cell draws | confirmed by reading `neuron_rows` and the v0.5.8 target loop: only the S-E block (positions 0–5784) coincides per cell | §7, D-23 |
| R5-2 κ convention in H_P | fixed: numerator κ_P = (1 − r̄)κ_act; β, D_P and the w-equation use κ_act | §2.4 |
| R5-3 f2 step count | fixed: 20000 steps | §2.4 |
| R5-4 A-age bins; F6 rate | fixed: bins 3.6 (300–499), 4.5 (500–999); F6 about 34 Hz | §2.4, §8 |
| R5-5 "not needed"; "list entry" wording | fixed: reason given; §7 uses mapping entry | §3, §7 |
| R5-6 validity clause | fixed: dangling leak clause and duplicate sentence removed | §2.4 |
| R5-7 label collisions | legend added; route finding renamed V5 | §14, §3, D-22 |
| R5-8 checkout HEAD | fixed: dated f990d42c read 2026-11-29 | D-15 |
| R5-review of rev 6 (math) | L1 M(z) with diag(Hσ): fixed; L2 ḡ_GABA per receptor: fixed; L3 w̄ all-cell vs active: labelled, S1 uses measured active w̄; L4 F5 realized out-degree: fixed; L5–L10: fixed (L7 z-form labelled assumption) | §2.4, §2.6, §2.7, §4, §6, §8 |
| R6-review of rev 6 (sources) | R-1 held-out seed differs, key differs: fixed; R-2 F6 stochastic (Poisson ext_*, seed per replicate): fixed; R-3 cell map within a seed: fixed; R-4 time-varying shared channel: fixed; R-5 0.5.9 cited on tag e0160dfc: fixed; R-6 simulate_adex vs adex_step: fixed; R-7 rate citation: fixed; R-8 G = 1 only: fixed | §3, §7, §8, D-15, D-21, D-23 |
| open: F6 contract, probe and review of rev 7 | §12.8; F6 steps 2–5 of the owner sequence |
