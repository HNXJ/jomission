# Seal: T8 amplitude decomposition with all arms on vlix (lineage `t8b`), 2026-12-02

Owner order in chat 2026-12-02 (Hamm): "New lineage, all on vlix", answering how T8A proceeds after its runner-port
gate failed (`docs/receipts/t8a_port.md`). T8A stays STOPPED; its seal and receipts are unchanged. Sealed on the
owner's approval in chat 2026-12-02 (Hamm: "yes", to "Seal T8B revision 3 and run it on vlix?"); text as revision 3
(3df62f7) apart from this header. Nothing runs before this seal is pushed. Review: revision 1 (326aca2) REVISE,
revision 2 (bec0f0b) ACCEPT with four minors, each by a reviewer agent other than the writer; revision 3 folds the
minors in.

Why: on vlix, t8_ref s1 rerun with identical construction (equal run records except provenance) differed from the
stored vmac run in every array; r_ab, r_gm, r_proto deltas 0.023, 0.070, 0.045 (OBSERVED). INFERRED: cross-platform
floating point amplified by spiking dynamics, so a vlix rerun is a new realization of the same model. The jax version
of the vmac runs is not recorded (UNKNOWN). A 1e-6 match to vmac verdicts cannot be met on vlix; the decomposition
instead pairs reference and controls realized on one host.

Knowledge at drafting (stated because criteria below are set after it): the agent has seen the vlix port values for
ref s1 (r_ab 0.862, r_gm 0.330, r_proto 0.332) and the stored vmac verdicts of all 15 T8 runs, including the T8 labels
below. No vlix control run exists; no vlix control value has been seen.

## One principal delta from SEAL_T8A

Data source: all five T8 arms (ref, dflat, drev, rflat, rrev), seeds 1-3, are regenerated on vlix. This changes the
reference: SEAL_T8A took T8's vmac reference column as N' (owner Option 1); here N' is the same model realized on vlix,
whose values may differ from T8's (ref s1 r_gm 0.330 on vlix vs 0.400 on vmac). T8's control runs are not reproduced;
check 3 tests only that T8's strong reference-relative effects keep their sign. Consequences of this one delta:
SEAL_T8A's runner-port gate and 1e-6 reproduction gate are replaced by checks 1 and 3 below, and the 15 runs launch
before the synthetic checks (their scores stay unread until those pass). Everything else is SEAL_T8A as pushed at
ae355db, by reference, unchanged:

- Definitions (unit signal, S_uv, K, P, R; measures 1-5; source-amplitude null; e_X, phi_X with thresholds 0.05 and
  0.1; D_u), section "Definitions".
- Decision rule, the descriptive screen and the five-row outcome table, section "Decision rule".
- Known negative and known positive, section "Checks", rerun on the three vlix ref seeds with the same requirements.
- Engine and host, section "Engine and host" (vlix CPU, jomission058 interpreter, JaxFNE 0.5.9 at 351f6048 via
  `JAXFNE_SITE`, `JAXFNE_EDGE_DELIVERY=event`, dt 0.1 ms, 8 s, 2 s discard, at most 11 runs at once, BLAS threads 1).
- Analysis code `scripts/e2_t8a.py` and tests `tests/test_e2_t8a.py` at a69cbfb; runner `scripts/run_e2_scored_vlix.sh`.

## Checks (all after this seal is pushed; replace SEAL_T8A's runner-port and reproduction gates)

Order: launch of the 15 runs (`bash scripts/run_t8a.sh t8b ref dflat drev rflat rrev`, 11 at once), determinism,
synthetic checks, V0/V1, cross-host consistency, decomposition. The runner writes every verdict; the control-arm
verdict, motif and similarity JSONs and figures are not opened, and check 3 and the decomposition are not run, before
the synthetic checks pass and V1 is rendered and looked at.

1. Determinism on vlix. `scripts/t8a_compare.py t8b_ref_n4000_s1_T8 t8a_port_ref_n4000_s1_T8 --npz`. Pass condition:
   `npz_bitwise_equal` true (every array equal by `np.array_equal`, NaN equal to NaN) and crossing_2se equal; the
   script's exit code and `gate_pass` (1e-6 on r) are not the pass condition. The reference
   `t8a_port_ref_n4000_s1_T8.npz` is on vlix disk, untracked (file sha256 fcad6c7e5a77c499...; the hash identifies the
   file only, since zip metadata may differ). t8b_ref s1 runs under the 11-way load, the port run ran alone. On
   failure, one more solo run `t8b_det_ref_n4000_s1_T8` separates the causes: equal to the port run means results
   depend on load, unequal means vlix runs are not reproducible. Either way the lineage stops and reports which.
2. Synthetic checks: SEAL_T8A known negative and known positive on `t8b_ref` seeds 1-3, unchanged requirements.
3. Cross-host consistency with T8 (replaces the 1e-6 reproduction gate). For each control a and X in {r_ab, r_gm},
   d_s = X_a,s - X_ref,s per seed, on each host. T8's labels (SEAL_T8A screen on the stored vmac verdicts):

   | arm | r_ab: mean d (SD), t, label | r_gm: mean d (SD), t, label |
   |---|---|---|
   | dflat | -0.004 (0.038), -0.2, no consistent difference | -1.143 (0.156), -12.7, nonzero |
   | drev | -0.133 (0.015), -15.2, nonzero | -1.166 (0.155), -13.0, nonzero |
   | rflat | -1.561 (0.013), -209, nonzero | +0.193 (0.150), +2.2, nonzero |
   | rrev | -1.580 (0.015), -183, nonzero | +0.178 (0.154), +2.0, no consistent difference |

   Required: in each of the five cells with T8 |t| >= 3 (dflat r_gm, drev r_ab, drev r_gm, rflat r_ab, rrev r_ab),
   the vlix seed mean of d has T8's sign. The cutoff 3 is set now from the T8 values above, which the agent has seen:
   rflat r_gm (t 2.2, per-seed d 0.125, 0.365, 0.089) is nonzero only at the screen's edge, and a host shift the size
   of the observed ref s1 change (r_gm 0.400 to 0.330) matches its effect, so a sign stop there could come from host
   noise. rflat r_gm and the two cells T8 left unlabelled carry no requirement; their vlix values are reported. The vlix label of all eight cells, the seed
   means, SDs and t on both hosts, and the ref seed means on both hosts are reported descriptively. A sign flip in a
   required cell stops the lineage: the vlix arms do not show T8's effect, so a vlix decomposition would not explain
   T8. Passing is non-rejection of T8's direction, not reproduction of its magnitudes. No band on absolute values is
   used: within-host seed SD does not measure a host shift, and at n = 3 it can be near zero by chance.
4. Decomposition: `python scripts/e2_t8a.py decompose OUT ref=t8b_ref dflat=t8b_dflat drev=t8b_drev rflat=t8b_rflat
   rrev=t8b_rrev`, seed s of each control paired with seed s of the vlix ref; classes per SEAL_T8A.

## Visualization

As SEAL_T8A section "Visualization", rendered from the t8b runs into `results/viz/t8b/` (V0 per arm seed 1 and V1
block per arm seed 1 before any control score is read; V2 block per arm seed 3; V3 atlas of the five seed-mean maps
beside the observed map, plus R, W and null-map panels per control arm). The record's `visualization` block names all
four.

## Stop states

As SEAL_T8A, plus checks 1 and 3 above. No arm, unit, band, cell, contact group, tolerance or rule is chosen after a
vlix control score is read.

## Outputs

Runs `results/laminar_e2/t8b_{arm}_n4000_s{seed}_T8.*` (15) from `scripts/run_t8a.sh`; `results/laminar_e2/
t8b_summary.json` (decomposition, consistency table, every per-seed value, label and class); receipts
`docs/receipts/t8b_*.md`; committed results registered in `manifests/lineage_registry.json`.
