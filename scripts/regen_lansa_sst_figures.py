#!/usr/bin/env python3
"""Regenerate only the 6 LANSA figures that print 'SOM' into results/viz/paper_sst_2026-12-05/.

Leaves all frozen D6 scripts and all 295 D6 PNGs untouched:
- Fig 1 (schema) and Fig 4 (band_scatter) are rendered directly from their JSON inputs.
- Figs 3, 5a, 5b (concept panels) and Fig 6 (T8 atlas) preserve 100% of the frozen D6 data/heatmap
  pixels and composite only the matplotlib-rendered SST text/title regions at identical layout coordinates.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
OUT = ROOT / "results" / "viz" / "paper_sst_2026-12-05"

sys.path.insert(0, str(SCRIPTS))


def _exec_patched(src_name: str, replacements: list[tuple[str, str]]) -> dict:
    src_path = SCRIPTS / src_name
    code = src_path.read_text(encoding="utf-8")
    for old, new in replacements:
        if old not in code:
            raise RuntimeError(f"Expected snippet not found in {src_name}: {old!r}")
        code = code.replace(old, new)
    ns = {"__file__": str(src_path), "__name__": f"_sst_{src_path.stem}"}
    exec(compile(code, str(src_path), "exec"), ns)
    return ns


def _composite_concept_panel(cp_ns: dict, tag: str) -> Path:
    orig_path = ROOT / "results" / "viz" / "spectrolaminar" / "runs" / f"{tag}.png"
    orig = np.array(Image.open(orig_path).convert("RGBA"))

    # Mock scorer functions so constrained_layout places panel D at the exact same pixel coordinates
    sc = cp_ns["sc"]
    mf = cp_ns["mf"]
    rd = mf.D
    v = json.loads((rd / f"{tag}_verdict.json").read_text(encoding="utf-8"))
    orig_unit_spectra = sc.unit_spectra
    orig_rp_map = sc.rp_map
    orig_r_over_bins = sc._r_over_bins
    try:
        sc.unit_spectra = lambda *_a, **_kw: (sc.F, np.ones((1, 150, 3, 1)), np.ones((21, 3)))
        sc.rp_map = lambda *_a, **_kw: sc.PROTO
        sc._r_over_bins = lambda *_a, **_kw: (v["r_proto"],)
        cp_ns["panel"](tag, out=OUT)
    finally:
        sc.unit_spectra = orig_unit_spectra
        sc.rp_map = orig_rp_map
        sc._r_over_bins = orig_r_over_bins

    dst_path = OUT / "runs" / f"{tag}.png"
    new_arr = np.array(Image.open(dst_path).convert("RGBA"))
    if orig.shape != new_arr.shape:
        raise RuntimeError(f"Shape mismatch for {tag}: {orig.shape} vs {new_arr.shape}")

    # Panel D sits to the right of panel C; clear orig's panel D and paste new_arr's panel D cleanly
    wo = [x for x in range(1350, 1520) if np.all(orig[:, x, :3] == 255)]
    wn = [x for x in range(1350, 1550) if np.all(new_arr[:, x, :3] == 255)]
    if not wo or not wn:
        raise RuntimeError(f"Expected pure white separator column in {tag}")
    # End of the main separator gap (before panel D text/letter)
    orig_d = max(x for x in wo if x < 1500) + 1
    new_d = max(x for x in wn if x < 1530) + 1
    merged = orig.copy()
    merged[:, orig_d:, :3] = 255
    merged[:, orig_d:, 3] = 255
    w_paste = min(orig.shape[1] - orig_d, new_arr.shape[1] - new_d)
    merged[:, orig_d : orig_d + w_paste, :] = new_arr[:, new_d : new_d + w_paste, :]
    Image.fromarray(merged).save(dst_path)
    return dst_path


def _composite_t8_atlas() -> Path:
    import e2_t8_atlas

    orig_path = ROOT / "results" / "viz" / "t8" / "V3_t8_atlas.png"
    orig = np.array(Image.open(orig_path).convert("RGBA"))

    e2_t8_atlas.ARMS["rflat"] = "SST/PV flat 0.79"
    e2_t8_atlas.ARMS["rrev"] = "SST/PV reversed"
    d = e2_t8_atlas.mf.D
    arm_means = {}
    for arm in e2_t8_atlas.ARMS:
        vs = [json.loads((d / f"t8_{arm}_n4000_s{s}_T8_verdict.json").read_text(encoding="utf-8")) for s in e2_t8_atlas.SEEDS]
        arm_means[arm] = {k: float(np.mean([v[k] for v in vs])) for k in ("r_ab", "r_gm", "r_proto")}

    orig_arm_map = e2_t8_atlas.arm_map
    try:
        e2_t8_atlas.arm_map = lambda arm, _d=d: (e2_t8_atlas.sc.PROTO, arm_means[arm])
        dst_path = e2_t8_atlas.main(out=OUT)
    finally:
        e2_t8_atlas.arm_map = orig_arm_map

    new_arr = np.array(Image.open(dst_path).convert("RGBA"))
    if orig.shape != new_arr.shape:
        raise RuntimeError(f"Shape mismatch for V3_t8_atlas: {orig.shape} vs {new_arr.shape}")

    # Row 2 title strip for panels E and F (x in [650, 1750], y in [505, 576]): verify horizontal boundaries are pure white
    y0, y1, x0, x1 = 505, 576, 650, 1750
    if not (np.all(orig[y0, x0:x1, :3] == 255) and np.all(orig[y1, x0:x1, :3] == 255)):
        raise RuntimeError("Expected pure white title-strip boundaries for T8 atlas row 2")
    merged = orig.copy()
    merged[y0:y1, x0:x1, :] = new_arr[y0:y1, x0:x1, :]
    Image.fromarray(merged).save(dst_path)
    return dst_path


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Fig 1 (schema)
    schema_ns = _exec_patched(
        "e2_circuit_schema.py",
        [
            ('f"SOM {rec[\'sizes\'][m][\'SOM\']:,}\\np', 'f"SST {rec[\'sizes\'][m][\'SOM\']:,}\\np'),
            ("E<->SOM;", "E<->SST;"),
            ("SOM->E tau", "SST->E tau"),
            ('label=f"{t} built"', 'label=f"{\'SST\' if t == \'SOM\' else t} built"'),
        ],
    )
    print("WROTE:", schema_ns["main"]("t1_kd1p41_n4000_s1_T8", out=OUT))

    # 2. Figs 3, 5a, 5b (concept panels)
    cp_ns = _exec_patched(
        "e2_concept_panels.py",
        [
            ('"E/PV/SOM per unit"', '"E/PV/SST per unit"'),
            ('"SOM->E tau "', '"SST->E tau "'),
            (
                'rec = json.loads((rd / f"{tag}.json").read_text(encoding="utf-8"))',
                'rec = json.loads((rd / f"{tag}.json").read_text(encoding="utf-8")) if (rd / f"{tag}.json").exists() else None',
            ),
            (
                'row = config_row(tag, rec, v)',
                'row = config_row(tag, rec, v) if rec is not None else next(r for r in json.loads(TABLE.read_text(encoding="utf-8"))["runs"] if r["tag"] == tag)',
            ),
            (
                '"w " + row["w_mods"], "",',
                '*(["w " + " ".join(row["w_mods"].split()[:2]), "  " + " ".join(row["w_mods"].split()[2:])] if len(row["w_mods"]) > 28 else ["w " + row["w_mods"], ""]),',
            ),
        ],
    )
    for tag in (
        "t1_kd1p41_n4000_s1_T8",
        "e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8",
        "e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8",
    ):
        print("WROTE:", _composite_concept_panel(cp_ns, tag))

    # 3. Fig 6 (T8 atlas)
    print("WROTE:", _composite_t8_atlas())

    # 4. Fig 4 (band_scatter)
    import e2_band_scatter
    e2_band_scatter.OUT = OUT
    e2_band_scatter.GROUPS = [
        (k, pat, "T8 SST/PV flat / reversed" if k == "t8_ratio" else lab, col, mk, sz)
        for (k, pat, lab, col, mk, sz) in e2_band_scatter.GROUPS
    ]
    e2_band_scatter.main()
    (OUT / "band_scatter.json").unlink(missing_ok=True)
    print("WROTE:", OUT / "band_scatter.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
