#!/usr/bin/env python3
"""E0 sealed-raster controls (SEAL_E0_CONTROLS.md): converter check, estimand check, and rate-matched Poisson null."""
from __future__ import annotations

import hashlib
import json
import multiprocessing
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from jomission.laminar import caminos_analysis as an  # noqa: E402
from jomission.laminar import caminos_e0 as c0  # noqa: E402

COUNTS_DIR = Path("/mnt/f/repo_salvage_2026-11-10/jomission/E_repos__wt_jomission-handoff.loose/results/laminar_e0")
RASTER_DIRS = {
    1: Path("/mnt/d/tmp/_temp_o51_a1/R1"),
    2: Path("/mnt/d/tmp/_temp_o51_a1/R3_s2"),
    3: Path("/mnt/d/tmp/_temp_o51_a1/R3_s3"),
    4: Path("/mnt/d/tmp/_temp_o51_a1/R3_s4"),
    5: Path("/mnt/d/tmp/_temp_o51_a1/R3_s5"),
}
EXPECTED_COUNTS_SHA = {
    1: "ac5a4415af817472262c57bc272657770927ed4ff1382b93c7ff94d2de3966a7",
    2: "f7d2a3b1a68c87ccefa19b374f79de6988053b7c981710d09119661392ac14ae",
    3: "e2b70bdc99ed611e2d732d8fb94a0c40978649f6550a57cfc7821af2bac95e9b",
    4: "9158654942bd56eec654072a26859d24e0409c56783872c0f2a517afdb249be3",
    5: "5549416ecd38032215409bc359573558c0bad98537b269dcf12a3d4814e97ff2",
}
EXPECTED_RASTER_SHA = {
    1: "4d1ec920dac0d7b6e4e6c565e4ab8004b5b076db9aaf46e894a5e6519c7dd28d",
    2: "8e7c83fc00d52b9f87cf74c06263dc965fb5bf82ae3541f324d2ec552274f37b",
    3: "f5d197afa88402709ef47271b40de157fb2fa004a74a6d13dcb96c3c9f1bb00f",
    4: "437145ac689f7920c429314860e280334940760a9fb09e07ec2d01222a84ccc9",
    5: "29d98b0cf26863b41144d2b67964f20e8a7250e5e1ca4d01204b7ecc346172f9",
}
SIZES = {"E": c0.NE, "PV": c0.NPV, "SOM": c0.NSST}
DT = 1e-4
B_DRAWS = 500


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _null_worker(args):
    seed_id, lam, n_steps, child_seed = args
    rng = np.random.default_rng(child_seed)
    cnt = rng.poisson(lam, size=(n_steps, 3)).astype(np.int32)
    out = an.analyze_run(cnt, DT, SIZES)
    return bool(out["oscillates"]), float(out["peak_excess_E"])


def main() -> int:
    ss = np.random.SeedSequence(2026120402)
    child_seeds = ss.spawn(5 * B_DRAWS)

    per_seed = {}
    total_osc = 0
    max_excess_all = 0.0

    # Two-seed check
    rng_a = np.random.default_rng(np.random.SeedSequence(2026120402))
    rng_b = np.random.default_rng(np.random.SeedSequence(2026120403))
    assert not np.array_equal(rng_a.poisson([1.0, 1.0, 1.0], size=(100, 3)),
                              rng_b.poisson([1.0, 1.0, 1.0], size=(100, 3)))

    for s in range(1, 6):
        cpath = COUNTS_DIR / f"e0_seed{s}_counts.npy"
        rpath = RASTER_DIRS[s] / f"e0_seed{s}_raster.npz"
        assert sha256_file(cpath) == EXPECTED_COUNTS_SHA[s], f"Counts SHA mismatch seed {s}"
        assert sha256_file(rpath) == EXPECTED_RASTER_SHA[s], f"Raster SHA mismatch seed {s}"

        counts = np.load(cpath)
        rz = np.load(rpath)
        # Reconstruct full spike matrix from raster.npz keys
        # Inspect keys: either 'spikes' or 't_step'/'cell'
        if "spikes" in rz:
            sp = rz["spikes"]
        else:
            sp = np.zeros((counts.shape[0], c0.N), dtype=bool)
            sp[rz["step"], rz["cell"]] = True
        conv = c0.spikes_to_counts(sp, SIZES)
        k1_ok = bool(np.array_equal(conv, counts))
        assert k1_ok, f"K1 converter mismatch on seed {s}"

        est = an.analyze_run(counts, DT, SIZES)
        rec = json.loads((ROOT / "results" / "laminar_e0" / f"e0_seed{s}.json").read_text(encoding="utf-8"))["analysis"]
        k2_err = max(
            abs(est["peak_freq_E_Hz"] - rec["peak_freq_E_Hz"]),
            abs(est["lag_PV_SOM_ms"] - rec["lag_PV_SOM_ms"]),
            *(abs(est["rates_Hz"][k] - rec["rates_Hz"][k]) for k in ("E", "PV", "SOM")),
        )
        assert k2_err < 1e-12 and est["oscillates"] == rec["oscillates"], f"K2 mismatch seed {s}: {k2_err}"

        # K3: rate-matched Poisson null at exact per-seed rates
        lam = np.array([
            est["rates_Hz"]["E"] * c0.NE * DT,
            est["rates_Hz"]["PV"] * c0.NPV * DT,
            est["rates_Hz"]["SOM"] * c0.NSST * DT,
        ], dtype=np.float64)
        tasks = [(s, lam, counts.shape[0], child_seeds[(s - 1) * B_DRAWS + i]) for i in range(B_DRAWS)]
        with ProcessPoolExecutor(max_workers=10, mp_context=multiprocessing.get_context("spawn")) as ex:
            res = list(ex.map(_null_worker, tasks, chunksize=25))
        n_osc = sum(1 for o, _ in res if o)
        max_exc = max(e for _, e in res)
        total_osc += n_osc
        max_excess_all = max(max_excess_all, max_exc)
        print(f"seed {s}: K1={k1_ok} K2_err={k2_err:.2e} null_osc={n_osc}/500 max_exc={max_exc:.4f}", flush=True)
        assert n_osc == 0, f"K3 failed on seed {s}: {n_osc} null draws oscillated!"

        per_seed[str(s)] = {
            "k1_converter_equal": k1_ok,
            "k2_max_estimand_err": float(k2_err),
            "B": B_DRAWS,
            "n_oscillates": n_osc,
            "max_peak_excess_E": float(max_exc),
            "observed_peak_excess_E": float(est["peak_excess_E"]),
        }

    out_json = {
        "schema": "jomission.e0_controls.v1",
        "seal": "docs/laminar_motif/SEAL_E0_CONTROLS.md",
        "B_per_seed": B_DRAWS,
        "total_null_draws": 5 * B_DRAWS,
        "total_oscillates": total_osc,
        "max_null_peak_excess_E": float(max_excess_all),
        "all_pass": total_osc == 0,
        "per_seed": per_seed,
    }
    (ROOT / "results" / "laminar_e0" / "e0_controls_2026-12-04.json").write_text(
        json.dumps(out_json, indent=1) + "\n", encoding="utf-8"
    )
    lines = [
        "# Receipt: E0 Sealed-Raster Controls (2026-12-04)",
        "",
        "Seal `docs/laminar_motif/SEAL_E0_CONTROLS.md` governs. Additive receipt; `results/laminar_e0/e0_result.json` unchanged.",
        "",
        f"- **K1 (Converter on full reconstructed rasters):** `5/5` seeds bitwise equal to sealed `e0_seed{{1..5}}_counts.npy`.",
        "- **K2 (Estimands):** `5/5` seeds match `results/laminar_e0/e0_seed{1..5}.json` to `< 1e-12`.",
        f"- **K3 (Rate-matched Poisson null, B=500/seed, total 2,500 draws):** `{total_osc}/2500` draws oscillated (max null `peak_excess_E` = `{max_excess_all:.4f}`, threshold `4.0`).",
        "",
        "| Seed | K1 Equal | K2 Max Err | Null Oscillates (B=500) | Max Null Excess | Obs Excess |",
        "|---|---|---|---|---|---|",
    ]
    for s in range(1, 6):
        d = per_seed[str(s)]
        lines.append(f"| {s} | {d['k1_converter_equal']} | {d['k2_max_estimand_err']:.2e} | {d['n_oscillates']}/500 | {d['max_peak_excess_E']:.4f} | {d['observed_peak_excess_E']:.4f} |")
    (ROOT / "docs" / "receipts" / "e0_controls_2026-12-04.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"E0_CONTROLS_PASS: total_osc={total_osc}/2500 max_null_excess={max_excess_all:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
