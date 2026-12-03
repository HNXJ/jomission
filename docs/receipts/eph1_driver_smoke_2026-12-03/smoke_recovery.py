"""Crash smoke of eph1_analysis.recovery_pair and the ladder rate path on the real 8 s smoke pair (rec vs off, no
pulse): the 'pulsed' run equals the stationary one, so the false-excursion count equals the pulse excursion count."""
import sys
from pathlib import Path

import numpy as np

root = Path("/mnt/d/repos/_jomission_clone_2")
sys.path.insert(0, str(root / "scripts"))
import eph1_analysis as an  # noqa: E402
from jomission.laminar import eph1_readouts as er  # noqa: E402

rd = root / "results/laminar_e2"
st, pt = "eph1smoke_off_n4000_s1_T8", "eph1smoke_rec_n4000_s1_T8"
r = an.recovery_pair(st, pt, rd)
print({k: r[k] for k in ("scalar_ms", "n_censored", "n_no_excursion", "n_exc", "false_excursions", "onset_phase_rad")})
print("reference", r["reference"])
assert r["n_exc"] == r["false_excursions"], "identical runs: pulse and false excursion counts must agree"
c, n = an.unit_counts(st, rd, "S")
pr = er.pulse_window_rates(c, n)
print("S E pulse-window rates (no pulse)", np.round(pr, 2), "z", round(er.ladder_z(pr, c / (n * er.DT_MS / 1000.0)), 3))
print("stopped", an.stopped(st, rd), an.e_rates(st, rd))
