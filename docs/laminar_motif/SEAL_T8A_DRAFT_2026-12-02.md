# Seal draft: T8 amplitude decomposition (lineage `t8a`), 2026-12-02. NOT SEALED.

Owner order in chat 2026-12-02 (Hamm, Option 1): T8's reference column is the mechanistic reference N' for new
lineages; T1's sealed criteria and FAIL are unchanged. H01 (density) and H02 (SOM/PV) are candidate mechanisms with
confounded evidence: each T8 control lets one unit dominate the map at most frequencies, and a one-unit broadband
dominance alone predicts the observed sign pattern (D dominant: r_ab > 0, r_gm < 0; S dominant: the reverse). This
lineage separates the three mechanisms the owner named: source amplitude, spectral composition, collective dynamics.
Both depth-normalized and within-depth measures are kept; neither replaces the other.

## Data state (observed 2026-12-02)

- Reference npz `results/laminar_e2/t8_ref_n4000_s{1,2,3}_T8.npz` are in the repo (465149d).
- Control-arm raw outputs (`t8_{dflat,drev,rflat,rrev}_n4000_s{1,2,3}_T8.npz`) are not in the repo and were not found
  on /mnt/d, /mnt/e, /mnt/f, ~/workspace or ~/.cache/claude-tmp. Only verdict files and figures remain. They must be
  regenerated (UNKNOWN whether a copy survives on vmac).
- Cost: 322 s wall per run (t8_ref s1 log, construct 19 s, simulate 271 s); 12 control runs.

## Question and estimands

Question: is the change in the laminar map between ref and each T8 control explained by a frequency-independent change
in each unit's source gain, or does the control also change spectral composition within units?

The map (`e2_motif_similarity.model_maps`) is P = K S K^T from the unit cross-spectra S(f), normalized per frequency
by its maximum over channels. A frequency-independent unit gain a_u therefore changes the map only through the
relative gains between units.

Per control arm c, seed s, unit u in {S, M, D}:

1. Gain null. a_u = P_u^c(tot) / P_u^ref(tot), the ratio of the unit auto-spectrum summed over 1-150 Hz
   (`scripts/e2_unit_power.py` convention). Null cross-spectra S_uv^null(f) = sqrt(a_u a_v) S_uv^ref(f). Map and
   score through the unchanged scorer: r_ab^null, r_gm^null. Residual e_X = X^c - X^null for X in {r_ab, r_gm}.
2. Within-unit composition: gm_frac_u and ab_frac_u (`e2_unit_power.py`), and B_u = log(P_u(ab) / P_u(gm)).
   Difference D_u = B_u^ref - B_u^c.
3. Depth-normalized view: the existing T8 r_ab and r_gm (reported, unchanged).

## Decision rule (proposed; T8's descriptive screen, unchanged)

For each quantity Y with per-seed values y_s (s = 1, 2, 3): "nonzero" if all three y_s share a sign and |mean| >
2 SD / sqrt(3) (sample SD, ddof 1); otherwise "no consistent difference". Descriptive at n = 3, no multiplicity
correction, reported as such.

- Gain-explained (for arm c, outcome X): e_X "no consistent difference" and D_u "no consistent difference" for all u.
- Composition change: D_u "nonzero" for some u.
- Gain-explained with composition change: report both; the claim is limited to what each measure shows.
- Collective dynamics is not identified by this lineage; it needs a perturbation of coupling at fixed composition.

## Checks before any score is read

- Reproduction gate: each regenerated control run's scorer verdict equals the stored
  `results/laminar_e2/t8_{arm}_n4000_s{seed}_T8_verdict.json` exactly (r_ab, r_gm, r_proto, crossing_2se). Any
  difference blocks the lineage and is reported.
- Known negative: ref spectra scaled by arbitrary gains (a = 0.3, 1, 3.7 for S, M, D) must give e_X = 0 to float
  precision and D_u = 0.
- Known positive: ref spectra with one unit's auto-spectrum frequency-shifted by a factor 1.5 must give D_u nonzero
  for that unit.

## Engine and runner

As SEAL_T8: JaxFNE 0.5.9 at 351f6048, `JAXFNE_EDGE_DELIVERY=event`, dt 0.1 ms, seeds 1-3, 8 s, 2 s discard, same
layouts. `scripts/run_e2_scored.sh` hard-codes `/usr/local/bin/python3` and zsh (vmac paths); on vlix the interpreter
is absent. A runner port is a pre-seal item: same commands with an explicit interpreter, verified bitwise on t8_ref s1
against the stored npz.

## Stop states

As SEAL_T8. Any failed check above stops the lineage. No arm, unit, band or rule is chosen after results.

## Open before sealing (owner)

- Approve or amend the decision rule and the two synthetic checks.
- Runner host: vlix CPU (11 workers) or vmac.
