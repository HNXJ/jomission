# Seal draft: T8 amplitude decomposition with all arms on vlix (lineage `t8b`), 2026-12-02 (UNSEALED)

Owner order in chat 2026-12-02 (Hamm): "New lineage, all on vlix", answering how T8A proceeds after its runner-port
gate failed (`docs/receipts/t8a_port.md`). T8A stays STOPPED; its seal and receipts are unchanged. This lineage needs
the owner's approval of this text before it is sealed and pushed; nothing runs before that.

Why: on vlix, t8_ref s1 rerun with identical construction (equal run records except provenance) differed from the
stored vmac run in every array; r_ab, r_gm, r_proto deltas 0.023, 0.070, 0.045 (OBSERVED). INFERRED: cross-platform
floating point amplified by spiking dynamics, so a vlix rerun is a new realization of the same model. A 1e-6 match to
vmac verdicts cannot be met on vlix; the decomposition instead pairs reference and controls realized on one host.

Knowledge at drafting (stated because criteria below are set after it): the agent has seen the vlix port values for
ref s1 (r_ab 0.862, r_gm 0.330, r_proto 0.332) and the stored vmac verdicts of all 15 T8 runs. No vlix control run
exists; no vlix control value has been seen.

## One principal delta from SEAL_T8A

Data source: all five T8 arms (ref, dflat, drev, rflat, rrev), seeds 1-3, are regenerated on vlix and the reference
N' is the vlix ref. Everything else is SEAL_T8A as pushed at ae355db, by reference, unchanged:

- Definitions (unit signal, S_uv, K, P, R; measures 1-5; source-amplitude null; e_X, phi_X with thresholds 0.05 and
  0.1; D_u), section "Definitions".
- Decision rule, the descriptive screen and the five-row outcome table, section "Decision rule".
- Known negative and known positive, section "Checks", rerun on the three vlix ref seeds with the same requirements.
- Engine and host, section "Engine and host" (vlix CPU, jomission058 interpreter, JaxFNE 0.5.9 at 351f6048 via
  `JAXFNE_SITE`, `JAXFNE_EDGE_DELIVERY=event`, dt 0.1 ms, 8 s, 2 s discard, at most 11 runs at once, BLAS threads 1).
- Analysis code `scripts/e2_t8a.py` and tests `tests/test_e2_t8a.py` at a69cbfb; runner `scripts/run_e2_scored_vlix.sh`.

## Checks (all after this seal is pushed; replace SEAL_T8A's runner-port and reproduction gates)

Order: determinism, synthetic checks, V0/V1, cross-host consistency, decomposition. No control score is read before
the synthetic checks pass and V1 is rendered and looked at.

1. Determinism on vlix. Run `t8b_ref_n4000_s1_T8` with the same command as the T8A port run. Its npz must be bitwise
   equal, every array (`scripts/t8a_compare.py t8b_ref_n4000_s1_T8 t8a_port_ref_n4000_s1_T8 --npz`), to
   `t8a_port_ref_n4000_s1_T8.npz` (on vlix disk, untracked; file sha256 fcad6c7e5a77c499...; the file hash only
   identifies the reference, since zip metadata may differ), with r_ab, r_gm, r_proto within 1e-6 and crossing_2se
   equal. Otherwise stop: vlix realizations are not reproducible and no seed pairing is meaningful.
2. Synthetic checks: SEAL_T8A known negative and known positive on `t8b_ref` seeds 1-3, unchanged requirements.
3. Cross-host consistency with T8 (replaces the 1e-6 reproduction gate). For each arm a and X in {r_ab, r_gm}, let
   m_v, s_v and m_m, s_m be the seed mean and sample SD (ddof 1, n = 3) of X on vlix (t8b) and on vmac (stored T8
   verdicts). Required for every arm and X:
   - the reference-relative sign is kept: sign(mean_s(X_a,s - X_ref,s)) equal on both hosts, for the four controls;
   - |m_v - m_m| <= 2 sqrt((s_v^2 + s_m^2) / 3), for all five arms.
   This is the T8 screen's liberal t of about 2, applied to a host difference; passing is non-rejection, not
   equivalence. Failure stops the lineage: the vlix arms do not show T8's pattern, so a vlix decomposition would not
   explain T8. Every value, delta and band is reported whether or not it passes.
4. Decomposition: `python scripts/e2_t8a.py decompose OUT ref=t8b_ref dflat=t8b_dflat drev=t8b_drev rflat=t8b_rflat
   rrev=t8b_rrev`, seed s of each control paired with seed s of the vlix ref; classes per SEAL_T8A.

## Visualization

As SEAL_T8A section "Visualization", rendered from the t8b runs into `results/viz/t8b/` (V0 per arm seed 1 and V1
block per arm seed 1 before any control score is read; V2 block per arm seed 3; V3 atlas of the five seed-mean maps
beside the observed map, plus R, W and null-map panels per control arm). The record's `visualization` block names all
four.

## Stop states

As SEAL_T8A, plus checks 1 and 3 above. No arm, unit, band, contact group, tolerance or rule is chosen after a vlix
control score is read.

## Outputs

Runs `results/laminar_e2/t8b_{arm}_n4000_s{seed}_T8.*` (15), launched with `scripts/run_t8a.sh` generalized to a lineage
prefix and the ref arm; `results/laminar_e2/t8b_summary.json` (decomposition, consistency table, every per-seed
value, label and class); receipts `docs/receipts/t8b_*.md`; committed results registered in
`manifests/lineage_registry.json`.
