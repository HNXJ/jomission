# Seal: Test 4, RWS Sign Reversal, Spectral Decomposition, and Signed $\rho$ Scan (lineage `rws_scan`), 2026-12-04

## Authority
- **Owner order in chat 2026-12-04 (Hamm):** "D1: Authorize Test 4 preparation, sealing and execution. Compare both relative sign conventions using saved conductances. Decompose spectral power into AMPA, GABA and cross-spectral contributions. Quantify effects on the motif and mechanistic conclusions. Preserve original sealed verdicts."
- **Source text:** `SPEC_DRAFT_LANSA_ANALYSIS_NULLS_2026-12-04.md` Test 4, extended per owner order 2026-12-04 to include both sign conventions ($L_-$ and $L_+$), AMPA/GABA/cross-spectral decomposition, and T8B gain-decomposition sensitivity.
- **Class:** Retrospective sensitivity analysis of saved runs. Every sealed verdict, criterion, and result file remains unchanged; outputs are additive records in `results/lansa_nulls/rws_scan/` and `docs/receipts/null_rws_scan_2026-12-04.md`. No new simulation is run. No omission data; outputs stay out of Pages.

## Inputs: 21 distinct non-EPH `.npz` runs
Identical 21 distinct runs and SHA-256 hashes as `docs/laminar_motif/SEAL_NULL_POISSON.md`:
- 18 runs in `results/laminar_e2/`: `t8_ref_n4000_s{1,2,3}_T8`, `t8b_{ref,dflat,drev,rflat,rrev}_n4000_s{1,2,3}_T8`
- 3 runs in `paper/jomission_lansa/data/weight_runs/`: `e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8`, `e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8`, `e2x_weeM1p68_wesS0p5_wpeM1p5_wepM1p5_kd1p41_n4000_s1_T8`.
- Unchanged scorer functions: `e2_motif_figure.cross_spectra`, `e2_motif_figure.probe_power`, `e2_motif_figure.score`, `e2_scorer.rp_map`, `e2_scorer.band_r`, `e2_mid_gamma.band_means`, `e2_t8a.measures`, `e2_t8a.per_seed`.

## Part A — Sign Reversal & Spectral Decomposition at Baseline ($V_\text{ref}=-65$ mV, $\alpha=1.65$)
With $E_\text{AMPA}=0$ mV and $E_\text{GABA}=-80$ mV:
- Implemented subtractive proxy: $L_-(t) = |I_A(t - 6\,\text{ms})| - 1.65\,|I_G(t)| = 65\,g_A(t - 6\,\text{ms}) - 24.75\,g_G(t)$ pA ($g$ in nS).
- Mazzoni magnitude-equivalent additive proxy: $L_+(t) = |I_A(t - 6\,\text{ms})| + 1.65\,|I_G(t)| = 65\,g_A(t - 6\,\text{ms}) + 24.75\,g_G(t)$ pA.
For each run, compute:
1. Per-unit and per-contact spectral power decomposition in 10--30 Hz (alpha-beta) and 50--150 Hz (gamma):
   $P_\pm(f) = a^2 P_A(f) + b^2 P_G(f) \pm 2ab\operatorname{Re}S_{AG}(f)$, where $S_{AG}$ incorporates the 6 ms AMPA delay, plus effective real coherency $\rho_\text{eff}(f) = \operatorname{Re}S_{AG}(f)/\sqrt{P_A(f)P_G(f)}$ and weighted GABA/AMPA amplitude ratio $b\sqrt{P_G(f)}/(a\sqrt{P_A(f)})$.
2. Motif outcomes under $L_-$ and $L_+$: $r_{ab}$, $r_{gm}$, $r_\text{proto}$, mid-depth gamma (`mid [-0.2,0]`), `crossing_2se`.
3. T8B gain-decomposition sensitivity (`ref`, `dflat`, `drev`, `rflat`, `rrev`, seeds 1--3) under $L_+$ vs $L_-$: $a_u$, $D_u$, $G$, $\varphi_{r_{ab}}$, $\varphi_{r_{gm}}$, $\varphi_G$, and outcome class.

## Part B — Full 42-Point Signed $\rho$ Scan
- Subtractive grid ($s = -1$): $V_\text{ref} \in \{-70, -65, -60, -55\}\text{ mV} \times \alpha \in \{1.0, 1.25, 1.5, 1.65, 2.0\}$ (20 $\rho$ values in $[-0.909, -0.143]$).
- Additive grid ($s = +1$): same $V_\text{ref} \times \alpha$ (20 $\rho$ values in $[+0.143, +0.909]$).
- Boundary limits: pure AMPA ($\rho = 0$) and pure GABA ($\rho = \infty$).
- Outcomes per run and grid point: $r_{ab}$, $r_{gm}$, $r_\text{proto}$, mid-depth gamma, `crossing_2se`.
- Weight-dependence rule (descriptive, no multiplicity correction): "weight-dependent" if in any grid cell $r_{gm} \ge 0.6$ on $\ge 2/3$ seeds of a reference family (`t8_ref` or `t8b_ref`) OR mid-depth gamma $\ge 0.85$; else "not weight-dependent over the grid".

## Known-Answer Checks (failure = STOP)
- **K1:** Baseline subtractive cell ($V_\text{ref}=-65$, $\alpha=1.65$, $L_-$) reproduces every run's stored `<tag>_verdict.json` (`r_ab`, `r_gm`, `r_proto`, `crossing_2se`) to $< 10^{-9}$ across all 21 runs.
- **K2:** Spectral decomposition identity $|P_\pm - (P_{AA} + P_{GG} \pm 2\operatorname{Re}P_{AG})| / \max(P) < 10^{-9}$ at every unit, contact, and frequency.
- **K3:** Synthetic signal with $\rho_\text{eff} = 0.60$ and weighted amplitude ratio $1.00$ recovers $P_+/P_A = 3.20$ and $P_-/P_A = 0.80$ to $< 10^{-6}$.

## Stop States
STOP on: input SHA-256 mismatch; any K1–K3 failure; NaN/Inf in any primary statistic.
