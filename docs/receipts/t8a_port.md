# T8A receipts, 2026-12-02 (vlix): synthetic checks PASS, runner-port gate FAIL, lineage STOPPED

Seal: `docs/laminar_motif/SEAL_T8A.md`, pushed to origin/dev at ae355db before any run. Analysis code and tests at
acaf4bd (`scripts/e2_t8a.py`, `tests/test_e2_t8a.py`: 8 passed; 4/4 planted defects killed).

## Synthetic checks (PASS)

`python scripts/e2_t8a.py checks OUT t8_ref_n4000_s{1,2,3}_T8` -> `{"pass": true}`.

- Known negative, per seed: max |a_u/g_u^2 - 1| 2.7e-15; max |e_X| <= 8.9e-16; max |D_u| <= 8.9e-16; max rho_u
  <= 2.9e-15; max |dC_uv| <= 1.1e-16 (all bounds 1e-9).
- Known positive: D_D 2.130, 2.132, 2.129 (nonzero); e_r_gm -0.311, -0.112, -0.325 (nonzero, negative); e_G 1.874,
  1.874, 1.866 (nonzero, positive); a_D 4.223, 4.230, 4.227 (predicted about 4.2).

## Runner port (FAIL, sealed stop)

`PY=/home/hamm/.venvs/jomission058/bin/python JAXFNE_SITE=/home/hamm/.cache/claude-tmp/jaxfne_site_351f6048
JAXFNE_EDGE_DELIVERY=event bash scripts/run_e2_scored_vlix.sh 1 8 t8a_port_ref_n4000_s1_T8
e2_3unit_n4000_dens_k1_kd1_sst15` -> rc 0, jaxfne 0.5.9, wall 165 s (construct 8.6 s, simulate 150.9 s).

`python scripts/t8a_compare.py t8a_port_ref_n4000_s1_T8 t8_ref_n4000_s1_T8 --npz` -> exit 1:

| | tracked t8_ref s1 (vmac) | port rerun (vlix) | abs delta |
|---|---|---|---|
| r_ab | 0.83855 | 0.86188 | 0.0233 |
| r_gm | 0.39970 | 0.33019 | 0.0695 |
| r_proto | 0.37646 | 0.33165 | 0.0448 |
| crossing_2se | true | true | equal |

All 21 npz arrays differ (counts, g_nS, lfp_pA and every state array). Not bitwise equal and deltas > 1e-6:
the seal's port rule says stop.

Run records (`.json`) are equal in every field except provenance: git_sha 2afef4da (dirty) vs acaf4bd (clean),
jaxfne_file (vmac scratch worktree at 351f6048 vs the vlix side-install, recorded jaxfne_git_sha null because the
side-install is not a git checkout), wall time. Layout, sizes, edges, drives, dt, edge_delivery and seed are equal.

INFERRED: the divergence is platform floating-point (macOS arm64 vs Linux x86_64, jax build) amplified by spiking
dynamics; the jax version of the vmac run is not recorded (UNKNOWN). The port deltas are of the order of T8's ref seed spread:
r_gm 0.330 inside seeds 1-3 (0.400, 0.137, 0.407); r_proto 0.332 inside (0.376, 0.211, 0.396); r_ab 0.862 above
(0.839, 0.857, 0.827). A vlix rerun behaves as a new realization, not a reproduction. By the
same inference the 1e-6 reproduction gate against the stored vmac control verdicts cannot pass on vlix.

Port run outputs (`results/laminar_e2/t8a_port_ref_n4000_s1_T8.*`) stay on vlix disk, untracked: a failed port
check is not a registered lineage result.

Not run: V0/V1, the 12 control regenerations, the reproduction gate, the decomposition. No control score was read.
