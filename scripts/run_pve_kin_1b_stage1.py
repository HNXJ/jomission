"""PVE-KIN-1b Stage 1 isolated-M execution driver (wpeM effective-inhibition rate-matching, ipvM=0).

Enforces:
- jaxfne 0.5.9 (351f6048) via JAXFNE_SITE
- vlix CPU (JAX_PLATFORMS=cpu), edge_delivery=event
- BLAS threads = 1, max_workers <= 11
- outputs stored in gitignored outputs/pve_kin_1b_stage1/
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PY = "/home/hamm/.venvs/jomission058/bin/python"
JAXFNE_SITE = "/mnt/d/repos/_work/_temp_jaxfne_351f6048"
OUT_ROOT = ROOT / "outputs" / "pve_kin_1b_stage1"
PILOT_DIR = OUT_ROOT / "pilot"
CALIB_PATH = PILOT_DIR / "calibration.json"

BASE_LAY = "m_iso_kd1_sst15"
PILOT_SEEDS = (901, 902)
PROD_SEEDS = tuple(range(11, 21))
T_S = 8.0
DISCARD_S = 2.0
DT_MS = 0.1
EXPECTED_STEPS = int(round(T_S * 1000.0 / DT_MS))
MAX_WORKERS_CAP = 11
WPE_MIN, WPE_MAX = 0.25, 5.0

ARM_BASES = {
    "Ref_isoM": BASE_LAY,
    "A1_tau4p5_rm": f"{BASE_LAY}_pveM4p5",
    "A2_tau3p0_rm": f"{BASE_LAY}_pveM3p0",
    "C1_delay1p0_rm": f"{BASE_LAY}_dpveM1p0",
    "A1_tau4p5_Q40": f"{BASE_LAY}_pveM4p5",
    "W1_tau8_matchA1": BASE_LAY,
}
CAL_SPECS = {
    "A1_tau4p5_rm": ("Ref_isoM", 1.45),
    "A2_tau3p0_rm": ("Ref_isoM", 1.90),
    "C1_delay1p0_rm": ("Ref_isoM", 0.94),
    "W1_tau8_matchA1": ("A1_tau4p5_Q40", 0.78),
}


def fmt_wpe_token(val: float) -> str:
    rounded = round(val, 3)
    if abs(rounded - 1.0) < 1e-9:
        return ""
    s = f"{rounded:.3f}".rstrip("0").rstrip(".").replace(".", "p")
    return f"_wpeM{s}"


def arm_layout(arm: str, wpe: float) -> str:
    return f"{ARM_BASES[arm]}{fmt_wpe_token(wpe)}"


def _validate_run(
    tag: str,
    out_dir: Path,
    expected_lay: str | None = None,
    expected_seed: int | None = None,
) -> float:
    """Validate provenance + stop states (0.1 <= M_E <= 100 Hz, finite arrays) and return M_E firing rate."""
    rec = json.loads((out_dir / f"{tag}.json").read_text(encoding="utf-8"))
    if rec.get("jaxfne_version") != "0.5.9":
        raise RuntimeError(f"{tag}: jaxfne_version={rec.get('jaxfne_version')} != 0.5.9")
    if not str(rec.get("jaxfne_file", "")).startswith(JAXFNE_SITE):
        raise RuntimeError(f"{tag}: jaxfne_file={rec.get('jaxfne_file')} not under {JAXFNE_SITE}")
    if rec.get("edge_delivery") != "event":
        raise RuntimeError(f"{tag}: edge_delivery={rec.get('edge_delivery')} != 'event'")
    if rec.get("jax_devices") != ["cpu:0"]:
        raise RuntimeError(f"{tag}: jax_devices={rec.get('jax_devices')} != ['cpu:0']")
    if rec.get("git_dirty") is not False:
        raise RuntimeError(f"{tag}: git_dirty={rec.get('git_dirty')} != False")
    if rec.get("triple_drive") is not None:
        raise RuntimeError(f"{tag}: triple_drive={rec.get('triple_drive')} != None (ipvM must be 0)")
    if rec.get("T_s") != T_S:
        raise RuntimeError(f"{tag}: T_s={rec.get('T_s')} != {T_S}")
    if expected_lay is not None and rec.get("layout") != expected_lay:
        raise RuntimeError(f"{tag}: layout={rec.get('layout')} != {expected_lay}")
    if expected_seed is not None and rec.get("seed") != expected_seed:
        raise RuntimeError(f"{tag}: seed={rec.get('seed')} != {expected_seed}")

    with np.load(out_dir / f"{tag}.npz") as z:
        for req_k in ("counts", "g_nS", "lfp_pA", "M_E_t", "M_E_c", "M_PV_t", "M_PV_c", "M_SOM_t", "M_SOM_c"):
            if req_k not in z.files:
                raise RuntimeError(f"{tag}: missing key {req_k} in npz")
        for arr_k in ("counts", "g_nS", "lfp_pA"):
            arr = z[arr_k]
            if not np.isfinite(arr).all():
                raise RuntimeError(f"{tag}: non-finite values in {arr_k}")
        counts = z["counts"]
        if counts.shape[0] != EXPECTED_STEPS:
            raise RuntimeError(f"{tag}: counts rows={counts.shape[0]} != {EXPECTED_STEPS}")
        keys = [str(k) for k in z["block_keys"]]

    i0 = int(round(DISCARD_S * 1000.0 / DT_MS))
    idx_e = keys.index("M_E")
    n_e = int(rec["sizes"]["M"]["E"])
    dur_s = (counts.shape[0] - i0) * (DT_MS / 1000.0)
    me_hz = float(counts[i0:, idx_e].sum() / (n_e * dur_s))
    if me_hz < 0.1 or me_hz > 100.0:
        raise RuntimeError(f"{tag}: stop state M_E={me_hz:.4f} Hz outside [0.1, 100.0] Hz")
    return me_hz


def _run_one(seed: int, tag: str, lay: str, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    npz_p = out_dir / f"{tag}.npz"
    json_p = out_dir / f"{tag}.json"
    if npz_p.is_file() and json_p.is_file():
        me_hz = _validate_run(tag, out_dir, expected_lay=lay, expected_seed=seed)
        return {"tag": tag, "skipped": True, "rc": 0, "M_E_hz": round(me_hz, 4)}
    env = os.environ.copy()
    env.pop("EPH1_SF", None)
    env.pop("EPH1_PULSE", None)
    env.update(
        {
            "JAXFNE_SITE": JAXFNE_SITE,
            "JAXFNE_EDGE_DELIVERY": "event",
            "JAX_PLATFORMS": "cpu",
            "XLA_PYTHON_CLIENT_PREALLOCATE": "false",
            "OMP_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
            "NUMEXPR_NUM_THREADS": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "RUN_E2_OUT_DIR": str(out_dir),
        }
    )
    cmd = [PY, "-u", str(ROOT / "scripts" / "run_e2_stack.py"), str(seed), str(T_S), tag, lay]
    log_p = out_dir / f"{tag}.log"
    t0 = time.time()
    with log_p.open("w", encoding="utf-8") as fh:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=fh, stderr=subprocess.STDOUT, text=True)
    dt = time.time() - t0
    if proc.returncode != 0 or not (npz_p.is_file() and json_p.is_file()):
        tail = log_p.read_text(encoding="utf-8", errors="ignore")[-800:]
        raise RuntimeError(f"Run {tag} failed (rc={proc.returncode}):\n{tail}")
    me_hz = _validate_run(tag, out_dir, expected_lay=lay, expected_seed=seed)
    return {"tag": tag, "skipped": False, "rc": 0, "wall_s": round(dt, 2), "M_E_hz": round(me_hz, 4)}


def _run_wave(jobs: list[tuple[int, str, str, Path]], workers: int) -> list[dict]:
    if not jobs:
        return []
    w = min(max(1, workers), MAX_WORKERS_CAP, len(jobs))
    results = []
    with ThreadPoolExecutor(max_workers=w) as ex:
        futs = {ex.submit(_run_one, s, t, l, d): t for s, t, l, d in jobs}
        for fut in as_completed(futs):
            res = fut.result()
            print(json.dumps(res), flush=True)
            results.append(res)
    return results


def _pilot_tag(arm: str, wpe: float, seed: int) -> str:
    tok = fmt_wpe_token(wpe).lstrip("_") or "wpeM1"
    return f"pilot_{arm}_{tok}_s{seed}"


def _next_wpe_probe(pts: list[tuple[float, float, dict[int, float]]], tgt: float, wave_idx: int) -> float:
    """Choose next 3-decimal wpeM probe via tightest opposite-sign bracket (secant/bisection alternating)."""
    seen = {round(p[0], 3) for p in pts}
    pts_s = sorted(pts, key=lambda p: p[0])
    # Look for tightest adjacent opposite-sign pair (or fallback to outer opposite-sign pair)
    pairs = [(a, b) for a, b in zip(pts_s[:-1], pts_s[1:]) if (a[1] - tgt) * (b[1] - tgt) <= 0]
    if not pairs:
        below = [p for p in pts_s if p[1] <= tgt]
        above = [p for p in pts_s if p[1] >= tgt]
        if below and above:
            pairs = [(min(above, key=lambda p: p[0]), min(below, key=lambda p: p[0]))]
    if pairs:
        p0, p1 = min(pairs, key=lambda pr: abs(pr[1][0] - pr[0][0]))
        x0, y0, _ = p0
        x1, y1, _ = p1
        if wave_idx % 2 == 1 or abs(y1 - y0) <= 1e-6:
            x_new = round(0.5 * (x0 + x1), 3)
        else:
            x_new = round(x0 + (tgt - y0) * (x1 - x0) / (y1 - y0), 3)
        if x_new in seen or not (min(x0, x1) <= x_new <= max(x0, x1)):
            x_new = round(0.5 * (x0 + x1), 3)
        if x_new in seen:
            # Step 0.001 inward from midpoint if 3-decimal bracket still has interior grid points
            lo_g, hi_g = int(round(min(x0, x1) * 1000)), int(round(max(x0, x1) * 1000))
            for k in range(lo_g + 1, hi_g):
                cand = round(k / 1000.0, 3)
                if cand not in seen:
                    return cand
            raise RuntimeError(f"Bracket [{x0}, {x1}] exhausted at 3-decimal resolution without reaching +-5%")
        return x_new

    # Unbracketed: expand toward target (higher wpeM -> lower M_E)
    if all(p[1] > tgt for p in pts_s):
        cand = round(min(WPE_MAX, pts_s[-1][0] * 1.35), 3)
    else:
        cand = round(max(WPE_MIN, pts_s[0][0] * 0.72), 3)
    if cand in seen:
        raise RuntimeError(f"Hit wpeM bound [{WPE_MIN}, {WPE_MAX}] without bracketing {tgt:.4f} Hz")
    return cand


def run_pilot(workers: int) -> dict:
    PILOT_DIR.mkdir(parents=True, exist_ok=True)
    # Wave 1 (12 runs across 11-worker pool): both targets + all 4 calibrated arm initial probes
    wave1 = [
        (s, _pilot_tag("Ref_isoM", 1.0, s), arm_layout("Ref_isoM", 1.0), PILOT_DIR) for s in PILOT_SEEDS
    ] + [
        (s, _pilot_tag("A1_tau4p5_Q40", 1.0, s), arm_layout("A1_tau4p5_Q40", 1.0), PILOT_DIR) for s in PILOT_SEEDS
    ] + [
        (s, _pilot_tag(arm, init_x, s), arm_layout(arm, init_x), PILOT_DIR)
        for arm, (_, init_x) in CAL_SPECS.items()
        for s in PILOT_SEEDS
    ]
    _run_wave(wave1, workers)

    ref_rates = {
        s: _validate_run(_pilot_tag("Ref_isoM", 1.0, s), PILOT_DIR, arm_layout("Ref_isoM", 1.0), s)
        for s in PILOT_SEEDS
    }
    ref_mean = float(np.mean(list(ref_rates.values())))
    a1q_rates = {
        s: _validate_run(_pilot_tag("A1_tau4p5_Q40", 1.0, s), PILOT_DIR, arm_layout("A1_tau4p5_Q40", 1.0), s)
        for s in PILOT_SEEDS
    }
    a1q_mean = float(np.mean(list(a1q_rates.values())))
    targets = {"Ref_isoM": ref_mean, "A1_tau4p5_Q40": a1q_mean}
    print(f"PILOT targets: Ref_isoM={ref_mean:.4f} Hz, A1_tau4p5_Q40={a1q_mean:.4f} Hz", flush=True)

    cal: dict[str, dict] = {
        "Ref_isoM": {"wpeM": 1.0, "target_arm": "Ref_isoM", "target_hz": ref_mean, "mean_M_E_hz": ref_mean, "per_seed_hz": ref_rates, "rel_diff": 0.0},
        "A1_tau4p5_Q40": {"wpeM": 1.0, "target_arm": "A1_tau4p5_Q40", "target_hz": a1q_mean, "mean_M_E_hz": a1q_mean, "per_seed_hz": a1q_rates, "rel_diff": 0.0},
    }

    hist: dict[str, list[tuple[float, float, dict[int, float]]]] = {}
    for arm, (_, init_x) in CAL_SPECS.items():
        rates = {
            s: _validate_run(_pilot_tag(arm, init_x, s), PILOT_DIR, arm_layout(arm, init_x), s)
            for s in PILOT_SEEDS
        }
        hist[arm] = [(round(init_x, 3), float(np.mean(list(rates.values()))), rates)]

    # Iterative parallel wave calibration (up to 10 waves)
    for wave_idx in range(10):
        pending_jobs: list[tuple[str, float]] = []
        for arm, (tgt_arm, _) in CAL_SPECS.items():
            if arm in cal:
                continue
            tgt = targets[tgt_arm]
            best_x, best_y, best_seeds = min(hist[arm], key=lambda item: abs(item[1] - tgt))
            if abs(best_y - tgt) / tgt <= 0.03:
                cal[arm] = {
                    "wpeM": best_x,
                    "target_arm": tgt_arm,
                    "target_hz": tgt,
                    "mean_M_E_hz": best_y,
                    "per_seed_hz": best_seeds,
                    "rel_diff": (best_y - tgt) / tgt,
                }
                continue
            x_new = _next_wpe_probe(hist[arm], tgt, wave_idx)
            pending_jobs.append((arm, x_new))

        if not pending_jobs:
            break
        jobs = [
            (s, _pilot_tag(arm, x_new, s), arm_layout(arm, x_new), PILOT_DIR)
            for arm, x_new in pending_jobs
            for s in PILOT_SEEDS
        ]
        _run_wave(jobs, workers)
        for arm, x_new in pending_jobs:
            rates = {
                s: _validate_run(_pilot_tag(arm, x_new, s), PILOT_DIR, arm_layout(arm, x_new), s)
                for s in PILOT_SEEDS
            }
            hist[arm].append((x_new, float(np.mean(list(rates.values()))), rates))

    for arm, (tgt_arm, _) in CAL_SPECS.items():
        if arm not in cal:
            tgt = targets[tgt_arm]
            best_x, best_y, best_seeds = min(hist[arm], key=lambda item: abs(item[1] - tgt))
            rel = (best_y - tgt) / tgt
            if abs(rel) > 0.05:
                raise RuntimeError(f"PILOT {arm} calibration failed: wpeM={best_x}, M_E={best_y:.4f} Hz ({rel:+.2%})")
            cal[arm] = {
                "wpeM": best_x,
                "target_arm": tgt_arm,
                "target_hz": tgt,
                "mean_M_E_hz": best_y,
                "per_seed_hz": best_seeds,
                "rel_diff": rel,
            }
        print(
            f"PILOT {arm}: calibrated wpeM={cal[arm]['wpeM']} -> M_E={cal[arm]['mean_M_E_hz']:.4f} Hz "
            f"({cal[arm]['rel_diff']:+.2%} vs {cal[arm]['target_arm']})",
            flush=True,
        )

    payload = {"pilot_seeds": list(PILOT_SEEDS), "targets_hz": targets, "arms": cal}
    CALIB_PATH.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {CALIB_PATH}", flush=True)
    return payload


def _load_calib() -> dict[str, float]:
    doc = json.loads(CALIB_PATH.read_text(encoding="utf-8"))
    arms = doc.get("arms", {})
    missing = [a for a in ARM_BASES if a not in arms]
    if missing:
        raise RuntimeError(f"{CALIB_PATH}: missing arms {missing}")
    out: dict[str, float] = {}
    for arm in ARM_BASES:
        info = arms[arm]
        wpe = round(float(info["wpeM"]), 3)
        if not (WPE_MIN <= wpe <= WPE_MAX):
            raise RuntimeError(f"{CALIB_PATH}: {arm} wpeM={wpe} outside [{WPE_MIN}, {WPE_MAX}]")
        if abs(float(info["rel_diff"])) > 0.05:
            raise RuntimeError(f"{CALIB_PATH}: {arm} rel_diff={info['rel_diff']} exceeds +-5%")
        out[arm] = wpe
    return out


def run_v1(workers: int) -> None:
    wpe = _load_calib()
    jobs = [
        (11, f"pve_kin1b_s1_{arm}_s11", arm_layout(arm, wpe[arm]), OUT_ROOT)
        for arm in ("Ref_isoM", "A1_tau4p5_rm", "A1_tau4p5_Q40")
    ]
    _run_wave(jobs, workers)


def run_prod(workers: int) -> None:
    wpe = _load_calib()
    jobs = [
        (s, f"pve_kin1b_s1_{arm}_s{s}", arm_layout(arm, wpe[arm]), OUT_ROOT)
        for s in PROD_SEEDS
        for arm in ARM_BASES
    ]
    _run_wave(jobs, workers)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=("pilot", "v1", "prod"), required=True)
    ap.add_argument("--workers", type=int, default=MAX_WORKERS_CAP)
    args = ap.parse_args()
    if args.workers < 1 or args.workers > MAX_WORKERS_CAP:
        raise SystemExit(f"--workers must be in [1, {MAX_WORKERS_CAP}]")
    if args.phase == "pilot":
        run_pilot(args.workers)
    elif args.phase == "v1":
        run_v1(args.workers)
    else:
        run_prod(args.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
