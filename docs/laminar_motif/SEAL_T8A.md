# Seal: T8 amplitude decomposition (lineage `t8a`), 2026-12-02

Owner approval in chat 2026-12-02 (Hamm): "Seal, vlix", answering "Seal T8A revision 3 with the five reviewer minors
folded in, running on vlix?". Text: draft revision 3 (f0a62e2) plus the five reviewer minors, folded in below.
Reviews, each by a reviewer agent other than the writer: revision 1 (9d23a3f) REVISE, revision 2 (c24032b) REVISE,
revision 3 (f0a62e2) ACCEPT; this seal text was reviewed against revision 3 and its visualization section corrected
(a NOT_A_MODEL_LINEAGE exemption was invalid for a rerun). The runner port changes the shell as well as the
interpreter. Committed and pushed before any run of this lineage.

Owner order in chat 2026-12-02 (Hamm, Option 1): T8's reference column is the mechanistic reference N' for new
lineages; T1's sealed criteria and FAIL are unchanged; replication acceptance and mechanistic reference eligibility are
separate predicates. H01 (density) and H02 (SOM/PV) are candidate mechanisms with confounded evidence. This lineage
separates the three mechanisms the owner named: source amplitude, spectral composition, collective dynamics. Both
depth-normalized and within-depth measures are kept; neither replaces the other.

Why (INFERRED from SEAL_T8 results and t8_summary.json): the T8 record states that each control lets one unit
dominate the map at most frequencies (density arms D, ratio arms S). One-unit dominance at all frequencies alone would
give the observed sign pattern: D dominant gives r_ab > 0, r_gm < 0 (dflat 0.82 to 0.87 and -0.83; drev 0.70 to 0.71
and -0.85); S dominant gives the reverse (rflat -0.72 and 0.50 to 0.53; rrev -0.74 and 0.49). The control-arm spectra
are not on disk, so the dominance claim is not re-verifiable until the runs are regenerated.

## Data state (observed 2026-12-02)

- Reference npz `results/laminar_e2/t8_ref_n4000_s{1,2,3}_T8.npz` are tracked (465149d).
- Control-arm npz (`t8_{dflat,drev,rflat,rrev}_n4000_s{1,2,3}_T8.npz`) are absent from the repo, /mnt/d, /mnt/e,
  /mnt/f and ~/workspace. `~/.cache/claude-tmp/mid/clean_e2/` holds 15 t8 npz symlinks, all dangling (targets under
  /mnt/d/cowork/jomission, which does not exist). Only verdict files and figures remain; the 12 runs are regenerated.
- Cost: t8_ref s1 took 322 s wall (construct 19 s, simulate 271 s). Control arms with other unit sizes may differ.
- Unit depths (t8_ref json `depth_rel_L4`): S -0.4, M 0.0, D 0.3. CHANNELS: -0.6 to 0.4 in 0.05 steps, index
  i = 0..20 (`e2_motif_figure.py:50`).

## Definitions

Scorer objects, unchanged (`scripts/e2_scorer.py`): unit signal x_u(t) = `rws` of g_nS, the sum-over-cells row
(`unit_spectra`; the per_cell_mean row of `model_maps` is not used), at dt 0.1 ms, then 2 s discard and 1 ms bin
means; window-mean unit cross-spectra S_uv(f) (1 s windows, 1 Hz bins); kernel K(c, u) (sigma 0.15); contact power
P(c, f) = (K S K^T)(c, c). Bands: ab 10-30 Hz, gm 50-150 Hz (the verdict bands). Units S, M, D.

Measures:

1. Depth-normalized map (the scored map): R(c, f) = P(c, f) / max_c P(c, f); r_ab, r_gm = `band_r(R)` against PROTO.
2. Within-depth band ratio: W(c) = log( sum_{f in ab} P(c, f) / sum_{f in gm} P(c, f) ), no normalization across
   contacts. Scalar G = mean_{i in 0..6} W(c_i) - mean_{i in 15..20} W(c_i): contact groups of `e2_mid_gamma.py:20`
   by index, S group [-0.6, -0.3] minus D group [0.15, 0.4]. Model-only: the observed data give no un-normalized map,
   so G is compared between arms, not against Y.
3. Within-unit composition: B_u = log( S_uu(ab) / S_uu(gm) ), band sums of the unit auto-spectrum.
4. Full-shape composition residual: rho_u = RMS over f = 1..150 of log( S_uu^c(f) / (a_u S_uu^ref(f)) ). It covers
   1-9 and 31-49 Hz and within-band shape, which B_u misses. Descriptive (non-negative, no sign screen).
5. Inter-unit coherence: C_uv = band mean over ab, and separately over gm, of |S_uv|^2 / (S_uu S_vv), for the pairs
   SM, SD, MD. Any per-unit gain, even frequency-dependent, leaves C_uv unchanged. Change dC_uv = C_uv^ref - C_uv^c.

Source-amplitude null (one frequency-independent gain per unit):

- a_u = exp( mean_{f = 1..150} log( S_uu^c(f) / S_uu^ref(f) ) ), the log-space least-squares constant gain. This
  is not dominated by the band that holds most power. The 1-150 Hz power ratio is reported beside it, descriptively.
- S_uv^null(f) = sqrt(a_u a_v) S_uv^ref(f). The null map and W are built through the unchanged scorer functions
  (`rp_map`, `band_r`), giving X^null for X in {r_ab, r_gm, G}.
- a_u lumps the cell-count change n_E (density arms) with the per-cell change. The ratio n_E^c / n_E^ref is reported
  beside a_u, and no exponent is assumed: independent cells would give power proportional to n_E, synchronous cells
  n_E^2.

Per arm c and seed s: residual e_X = X^c - X^null; fraction explained phi_X = (X^ref - X^null) / (X^ref - X^c),
reported when |X^ref - X^c| > 0.05 for X in {r_ab, r_gm} and > 0.1 for G (log units; value set by the agent at
sealing, not by a reviewer or the owner; it gates reporting only, no label or class); D_u = B_u^ref - B_u^c.

## Decision rule (T8's descriptive screen, unchanged)

For a quantity with per-seed values y_s (s = 1, 2, 3): "nonzero" if all three share a sign and |mean| > 2 SD/sqrt(3)
(sample SD, ddof 1); otherwise "no consistent difference". This is t of about 2 at df 2, so the screen is liberal.
"No consistent difference" at n = 3 is non-rejection, not equivalence, and absence of a nonzero D_u does not show
unchanged composition. Every label is reported with its y_s, with phi_X and with rho_u. There is no multiplicity
correction (dC_uv alone is screened over 3 pairs x 2 bands x 4 arms); it is reported as such.

Outcome classes per arm, for each X in {r_ab, r_gm, G}. Every row reports the e_X label, phi_X and rho_u. The rows are
exhaustive and non-overlapping:

| e_X | D_u (any unit) | dC_uv (any pair, band) | Class |
|---|---|---|---|
| no consistent difference | none nonzero | none nonzero | amplitude-consistent: unit gains suffice (not proven equivalent) |
| any | some nonzero | any | composition change in the named unit(s) |
| nonzero | none nonzero | some nonzero | coherence change that the gain null misses: the collective-dynamics candidate |
| no consistent difference | none nonzero | some nonzero | coherence flag only: unit gains already reproduce X |
| nonzero | none nonzero | none nonzero | unexplained by gain, band ratio or coherence (read with rho_u) |

Collective dynamics is not identified by this lineage. A coherence change only flags it for a later lineage that
perturbs coupling at fixed composition.

## Checks (all after this seal is pushed)

Order: runner port, synthetic checks, regeneration of the control runs, reproduction gate, then decomposition. No
control score is read before the synthetic checks pass.

- Runner port. `scripts/run_e2_scored.sh` hard-codes `/usr/local/bin/python3` and zsh (vmac); vlix has neither. The
  port changes only the interpreter and shell. Rerun t8_ref s1 as tag `t8a_port_ref_n4000_s1_T8` and compare with the
  tracked npz and verdict. Bitwise
  equal: reported, continue. Not bitwise equal: reported with the number of differing arrays; continue only if r_ab,
  r_gm and r_proto are within 1e-6 absolute of the tracked verdict and crossing_2se is equal; otherwise stop.
- Reproduction gate. For each regenerated control run, r_ab, r_gm and r_proto are within 1e-6 absolute of the stored
  `t8_{arm}_n4000_s{seed}_T8_verdict.json`, and crossing_2se is equal. Exceeding this stops the lineage and is
  reported (the stored verdicts come from another host; 1e-6 is untested for tightness, a risk recorded here).
- Known negative (implementation check only). Scale x_u, the `rws` output at dt 0.1 ms, by amplitude gains
  g = (0.55, 1, 1.92) for (S, M, D), power gains g^2 = (0.3025, 1, 3.6864), in each ref seed. Pass the scaled series
  through the same 2 s discard, 1 ms binning, `cross_spectra`, `rp_map` and `band_r` as a "control". Required for all
  three seeds: a_u = g_u^2 to 1e-9 relative, |e_X| < 1e-9, |D_u| < 1e-9, rho_u < 1e-9, |dC_uv| < 1e-9. This tests the
  null code, not the regenerated runs.
- Known positive. Replace x_D with x_D + 2 * bandpass_{50-150 Hz}(x_D) in each ref seed. The bandpass is a zero-phase
  Butterworth of order 4 (`scipy.signal.butter(4, (50, 150), "bandpass", fs=10000, output="sos")`, `sosfiltfilt`),
  applied to the `rws` output at fs 10 kHz before the discard and binning. This keeps S positive semidefinite (a real
  series). Predicted: a_D about 4.2 (9^(101/150) = 4.4 less band-edge roll-off), so the null overpredicts D in ab and
  underpredicts it in gm. Required, with the screen above: D_D "nonzero"; e_{r_gm} "nonzero" and negative (more deep
  gamma than the null); e_G "nonzero" and positive (lower W at the D contacts than the null). If any requirement
  fails, the null cannot detect a composition change and the lineage stops. The three ref seeds replicate seed noise
  only, not the manipulation.

## Engine and host (owner: vlix)

As SEAL_T8: JaxFNE 0.5.9 at 351f6048, `JAXFNE_EDGE_DELIVERY=event`, dt 0.1 ms, seeds 1-3, 8 s, 2 s discard, same
layouts and runner chain (`run_e2_stack.py`, `e2_motif_figure.py`, `e2_motif_similarity.py`, `e2_scorer.py`).
Host vlix CPU: interpreter `/home/hamm/.venvs/jomission058/bin/python`, `JAXFNE_SITE` a directory holding only the
`jaxfne` package at 351f6048, its files hash-equal to the installed 351f6048 package. At most 11 runs at once, BLAS
threads 1.

## Visualization

This lineage reruns simulations, so the NOT_A_MODEL_LINEAGE exemption does not apply
(`manifests/visualization_contract.json`, exemption premise_check; reruns comply with V0-V3). Visualization follows
SEAL_T8's scheme, rendered from the regenerated runs into `results/viz/t8a/`: V0 architecture and details per arm
(seed 1, `scripts/e2_paper_block.py`); V1 block with 1 s raster of each arm, seed 1, rendered and looked at before
any control score is read; V2 block of each arm, seed 3; V3 atlas of the seed-mean maps of the five arms beside the
observed map, plus one panel per control arm of R, W and the null map. The record's `visualization` block names all
four.

## Stop states

As SEAL_T8. Any failed check above stops the lineage. No arm, unit, band, contact group or rule is chosen after a
control score is read.

## Outputs

`results/laminar_e2/t8a_summary.json` (every per-seed value, label and class), regenerated control runs under
`results/laminar_e2/t8a_{arm}_n4000_s{seed}_T8.*`, the port rerun as `t8a_port_ref_n4000_s1_T8.*`, the port and
check receipts in `docs/receipts/t8a_*.md`. New tags because the runner skips any tag whose verdict file exists and the
stored `t8_*` verdicts are the reproduction targets; no `t8_*` file is overwritten. Analysis code
`scripts/e2_t8a.py`, runner port `scripts/run_e2_scored_vlix.sh`.
