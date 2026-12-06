# `SCI-LANSA-GEOM-R2` 1-Second `P0` Parity Re-Verification Receipt (2026-12-06)

> **Scope & Hold:** Executed under **Auth A** (`GEOM-R2` `1 s` `P0` parity re-verification only). `GEOM-R2` remains **UNSEALED** and `12 s` scored runs (`s7–s9`) remain **ON HOLD** (`Auth C`).

---

## 1. Runs & Environment

- **Interpreter & Engine:** `/home/hamm/.venvs/jomission058/bin/python`, `jaxfne 0.5.8`, `JAX_PLATFORMS=cpu`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `JAXFNE_EDGE_DELIVERY` unset (`default` route).
- **Layout & Seed:** `e2_3unit_n4000_dens_k1` (`P0`), `SEED = 7`, `T_s = 1.0` s (`10,000` steps at `0.1 ms`).
- **Baseline (`cc33b37`):** clean `git archive cc33b37` tree under `~/.cache/claude-tmp/r2_parity_20261206/cc33b37_tree`; wall `218.70 s` (`construct 10.30 s`, `simulate 206.89 s`).
- **Candidate (`HEAD = 093ebe4`):** `/mnt/d/repos/_jomission_clone_2` writing to `~/.cache/claude-tmp/r2_parity_20261206/head_out`; wall `219.22 s` (`construct 10.43 s`, `simulate 207.18 s`).

---

## 2. Bitwise Comparison (`scripts/r2_compare_runs.py`)

| Check | Result | Details |
|---|---|---|
| `cc33b37` vs. `HEAD` (`093ebe4`) | **`EQUAL`** (`exit 0`) | `22/22` `.npz` arrays bitwise equal (`counts (10000, 9)`, `g_nS (10000, 6)`, `lfp_pA (10000, 3)`, all `18` raster arrays), `10/10` JSON `FIELDS` equal, `spikes_a = 48491`, `devices = ['cpu:0']`, `jaxfne = 0.5.8` |
| 1-bit negative control (`g_nS[5000, 0]` LSB flipped) | **`DIFFERENT`** (`exit 1`) | Non-vacuous detector check confirmed |

**Conclusion:** `P0` execution at `HEAD` (`093ebe4`) is bitwise identical to the Y-free `cc33b37` baseline. `GEOM-R2` sealing and `12 s` runs remain held pending explicit owner Auth C.
