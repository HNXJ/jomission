"""Mutation check for jomission/laminar/eph1_readouts.py: each single-line rule mutant must fail
tests/test_eph1_readouts.py. Restores the module in every case. Usage: python scripts/eph1_mutation_check.py [repo]
(default: this checkout). Exit 0 only when every mutant is killed."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
MOD = ROOT / "jomission/laminar/eph1_readouts.py"
MUT = [
    ("start = max(t_peak, off)", "start = off"),
    ("MAX_CENSORED = 5 ", "MAX_CENSORED = 6 "),
    ("y = sosfilt(_sos(band)", "y = sosfiltfilt(_sos(band)"),
    ("k = int(round((on + DRIVE_DELAY_MS) / dt_ms))", "k = int(round(on / dt_ms))"),
    ("alpha = 0.05 / (len(modules) + 1)", "alpha = 0.05"),
    ("if len(free) >= PC_MIN_FREE:", "if len(free) >= 0:"),
    ("            if lo > 0 or hi < 0:\n                acting", "            if lo > 0:\n                acting"),
    ("return {\"pass\": False, \"reason\": f\"non-finite", "pass  # {\"pass\": False, \"reason\": f\"non-finite"),
    ("    if off_stop:\n", "    if False:\n"),
    ("return 0.5 ** k if k > 0", "return 0.5 ** (k - 1) if k > 0"),
    ("if not (set(log_a_a3) == set(stopped_a3) == set(stopped_off) == set(PC_SEEDS)):",
     "if not (set(log_a_a3) == set(PC_SEEDS)):"),
    ("win = (t_ms >= onset_ms + ARRIVAL_MS)", "win = (t_ms >= onset_ms)"),
    ("ARRIVAL_MS = 6.0", "ARRIVAL_MS = 8.0"),
    ("and n_exc[i] >= LADDER_MIN_EXC", "and True"),
    ("mean_rate[i + 1] >= LADDER_MARGIN * mean_rate[i]", "mean_rate[i + 1] > mean_rate[i]"),
    ("not stopped[i] and ", ""),
    ("n_censored[i] < MAX_CENSORED", "True"),
    ("    if ref_stopped:\n        return None", "    if False:\n        return None"),
    ("    if len(d_vs_control) < 2 or any", "    if False and any"),
    ("phi = np.angle(hilbert(sosfiltfilt(_sos(band), np.asarray(x_stationary",
     "phi = np.angle(hilbert(sosfilt(_sos(band), np.asarray(x_stationary"),
    ("t_ms[0] + PHASE_EDGE_MS <= onset_ms", "t_ms[0] <= onset_ms"),
    ("any(v > STOP_HI_HZ for", "any(v >= STOP_HI_HZ for"),
    ("e_rate_hz[deep] < STOP_LO_HZ", "min(e_rate_hz.values()) < STOP_LO_HZ"),
    ("np.asarray(x, dtype=np.float64)[k0:], fs=fs", "np.asarray(x, dtype=np.float64), fs=fs"),
    ("bool(stop) and bool(acting)", "bool(acting)"),
    ("    if len(rec_off) != len(rec_a1):", "    if False:"),
    ("if lo > delta:", "if m > delta:"),
    ("(lo > 0 if d_main_sign > 0 else hi < 0)", "(lo > 0)"),
    ("phi[k0:]", "phi[:c.size]"),
    ("max(v[\"ms\"] for v in b.values())", "min(v[\"ms\"] for v in b.values())"),
]


def main() -> int:
    orig = MOD.read_bytes()
    survivors = []
    try:
        for a, b in MUT:
            src = orig.decode()
            if src.count(a) != 1:
                raise SystemExit(f"mutant anchor not unique or missing: {a!r}")
            MOD.write_bytes(src.replace(a, b).encode())
            rc = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider",
                                 "tests/test_eph1_readouts.py"], cwd=ROOT, capture_output=True).returncode
            print(f"{'KILLED' if rc else 'SURVIVED'}  {a!r} -> {b!r}")
            if not rc:
                survivors.append(a)
    finally:
        MOD.write_bytes(orig)
    print(f"mutants {len(MUT)} survivors {len(survivors)}")
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main())
