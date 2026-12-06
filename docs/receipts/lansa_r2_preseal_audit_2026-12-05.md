# Independent Pre-Seal Audit of `SCI-LANSA-GEOM-R2` (2026-12-05)

- **Subject:** `docs/laminar_motif/GEOMETRY_R2_SPEC_2026-11-25.md` (draft 7), `docs/laminar_motif/GEOMETRY_PHASE1_PROTOCOL_2026-11-25.md`, and the `P0` execution path at `dev` `HEAD` (`9706a2c`).
- **Scope & Hold:** Zero-simulation static & git-history audit (`manifests/current_state.json:245` still names `SCI-LANSA-GEOM-R2` as `next_authorized_task`).
- **Verdict:** **`REVERIFY_P0_PARITY_REQUIRED`** *(plus minor spec/receipt text updates before any seal commit)*.

---

## 1. Commit Ancestry & `46899e2..HEAD` Diff

`46899e2` is present in local `dev` history (first parent of merge `2138fe0`). Across `46899e2..9706a2c`:
- `docs/laminar_motif/GEOMETRY_R2_SPEC_2026-11-25.md`: **unchanged** (`0` lines)
- `docs/laminar_motif/GEOMETRY_PHASE1_PROTOCOL_2026-11-25.md`: **unchanged** (`0` lines)
- `scripts/r2_compare_runs.py`: **unchanged** (`0` lines)
- `jomission/laminar/caminos_e0.py`: **unchanged** (`0` lines)
- `jomission/laminar/caminos_stack.py`: **86 lines changed** (`25247b7`)
- `scripts/run_e2_stack.py`: **124 lines changed** (`e60e028`, `7e4ca54`, `f5f2559`, `6f8494b`, `25247b7`)

---

## 2. Why `REVERIFY_P0_PARITY_REQUIRED` Applies

1. **Direct edits on the executed `P0` call path:**
   - In `scripts/run_e2_stack.py`, `25247b7` extracted the inline `g_nS` loop into `_compute_g_nS(spikes, model, rows, names, n_steps)` (`scripts/run_e2_stack.py:40-86`, called at `:168`), added `tau_pv_e` / `delay_pv_e` calls (`:107-108,115`), shifted `runtime_kw` from `:40-47` to `:89-96`, and added `"tau_pv_e_ms": None, "delay_pv_e_ms": None` to output JSON `rec` (`:196`). Earlier commits (`e60e028..6f8494b`) added `EPH1_SF` (`:119-132`) and `EPH1_PULSE` (`:135-147`) environment hooks.
   - In `jomission/laminar/caminos_stack.py`, `25247b7` modified `variant()` (`:146-168`), `build_config()` (`:337-391`), and `construct()` (`:415-425`) to support `tau_pv_e_ms` and `delay_pv_e_ms`.
2. **Broken carry-over invariant:** Static inspection indicates the `P0` branch (`e2_3unit_n4000_dens_k1`, `JAXFNE_EDGE_DELIVERY` unset, `EPH1_SF`/`EPH1_PULSE` unset) remains algebraically identical. However, `docs/receipts/lansa_r2_preseal_2026-11-26.md:12` and `docs/receipts/lansa_r2_spec_rev7_review_2026-11-26.md:19` carried the `a4b9a89` parity receipt over to `46899e2` solely on `"jomission/ and scripts/run_e2_stack.py are unchanged"`. That invariant no longer holds at `HEAD`, and `GEOMETRY_R2_SPEC_2026-11-25.md:57-62` requires bitwise parity against `cc33b37` **at the seal commit** (`AGENTS.md` H2).
3. **Fresh seal gate required:** `docs/receipts/lansa_r2_seal_gate_2026-11-26.md` verified `project_check.py` at `46899e2` (`261` tier-0 tests); a fresh seal-gate run is required at the actual seal SHA.

---

## 3. Stale Text & Manifest Notes to Clean Up Before Sealing

- `docs/laminar_motif/GEOMETRY_R2_SPEC_2026-11-25.md:1-5`: still reads `draft 7 (not sealed)` / `Status: DRAFT`; `:108-109` cites `runtime_kw, lines 40-47` in `scripts/run_e2_stack.py` (now `:89-96`).
- `docs/receipts/lansa_r2_preseal_2026-11-26.md:12`: stale claim that `jomission/` and `scripts/run_e2_stack.py` are unchanged since `a4b9a89`.
- `manifests/current_state.json:3,7,19,244` and `docs/HANDOFF_CURRENT.md:12,36,43,152`: carry pre-existing stale header/parenthetical references (`main be0db96`, `(SCI-AGSDR-CALIBRATION, open)`, `E:\repos\jomission`), though `next_authorized_task` (`SCI-LANSA-GEOM-R2`) is current.

---

## 4. Static Pre-Seal Qualification & Pending Parity Protocol (`PENDING — Simulation Hold Active`)

Static inspection of all sections of `docs/laminar_motif/GEOMETRY_R2_SPEC_2026-11-25.md` (draft 7) and `docs/laminar_motif/GEOMETRY_PHASE1_PROTOCOL_2026-11-25.md` confirms:
- **Owner items (`§9`):** All decided (`P0 = e2_3unit_n4000_dens_k1`, `sigma_alt = 0.25`, `D1` CPU, `jaxfne 0.5.8`, `§7` support/falsification rule `r_gm >= 0.6` and `r_ab >= 0.6` and `G1 > K1`, `next_authorized_task = SCI-LANSA-GEOM-R2`).
- **Stale parity carry-over prohibited:** Prior parity receipts (`a4b9a89`, `46899e2`) **cannot** be carried forward because `scripts/run_e2_stack.py` and `jomission/laminar/caminos_stack.py` were subsequently modified.
- **Exact pending parity re-verification (`PENDING`, simulation hold active):**
  1. Build a clean `git archive cc33b37` tree and run `P0` (`e2_3unit_n4000_dens_k1`, seed `7`, `T = 1 s`, `jaxfne 0.5.8` CPU, `JAXFNE_EDGE_DELIVERY` unset, `OMP/OPENBLAS/MKL_NUM_THREADS=1`).
  2. Run the identical `1 s` `P0` command at the seal-candidate `HEAD` and compare via `scripts/r2_compare_runs.py` (must report `EQUAL` across all `22` arrays, `10` fields, and `48,491` spikes).
  3. Update `GEOMETRY_R2_SPEC_2026-11-25.md` (`runtime_kw` line ref `:89-96`, draft $\to$ seal header), run a fresh `project_check.py` seal gate on the clean seal SHA, and obtain independent non-writer `ACCEPT` before launching `r2_smoke_p0_n4000_s7_T1` or `s7–s9` (`12 s`).

---

## 5. Auth A Parity Re-Verification Update (`2026-12-06`, `EQUAL`)

Under owner **Auth A**, steps 1–2 above were executed at `093ebe4` (`docs/receipts/lansa_r2_parity_reverify_2026-12-06.md`): `cc33b37` vs. `093ebe4` returned **`EQUAL`** across all `22/22` `.npz` arrays, `10/10` JSON `FIELDS`, and `48,491` spikes (`exit 0`; 1-bit negative control returned `DIFFERENT`, `exit 1`). `GEOM-R2` sealing and `12 s` runs (`s7–s9`) remain **ON HOLD** under Auth C.
