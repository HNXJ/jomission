# EPH-1 driver crash smokes, 2026-12-03 (before any EPH-1 run)

Structure checks of `scripts/eph1_analysis.py` on real 8 s runs; no value here is a readout of any EPH-1 arm.
Inputs: `eph1smoke_off_n4000_s1_T8` and `eph1smoke_rec_n4000_s1_T8` (alpha 0, no pulse; off bitwise equal to t8b_ref
seed 1, rec its record-only twin), local and gitignored.

- `smoke_recovery.py` -> `smoke_recovery.txt`: `recovery_pair` with the record-only run as the "pulsed" run. Identical
  runs, so the pulse excursion count equals the false-excursion count (7 = 7, asserted). These values are the
  "Knowledge at sealing" observation in `docs/laminar_motif/SEAL_EPH1.md`.
- `smoke_descriptive.py SCRATCH_DIR` -> `smoke_descriptive.txt`: `descriptive` over symlinks that map off, a100,
  open and donor seeds 1-2 onto the two smoke runs. Every readout key is produced; PLV differences are 0 and donor
  equals host because the linked files are the same runs.

Run from the canonical checkout with `~/.venvs/jomission058/bin/python` and `JOMISSION_CHECKOUT` set.
