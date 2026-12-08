"""Chen et al. (2023, Cell 186:3726-3743, DOI:10.1016/j.cell.2023.06.009) quantitative extractor.

Pure-stdlib OOXML (.xlsx) + csv/json parser for macaque cortical cell-type densities (mmc1-6.xlsx, CC BY 4.0)
and aggregate comparison against monkey #1 portal laminar ratios (composition_f001.csv, n=1 provisional).

Never infers synaptic weights, compartment targeting, or dipole geometry from transcriptomic abundance.
"""

from __future__ import annotations

import csv
import hashlib
import math
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import pearsonr, spearmanr

CHEN2023_DOI = "10.1016/j.cell.2023.06.009"
DEFAULT_SOURCE_DIR = Path("/mnt/d/_sources_open38/chen2023")
DEFAULT_PORTAL_CSV = Path("/mnt/d/_sources_open38/chen2023_portal/derived/composition_f001.csv")

EXPECTED_SHA256: dict[str, str] = {
    "chen2023_cell.pdf": "5be473574c621d7a181fcac8a8524a769befb79cada0e0d3b98893160e09a261",
    "mmc1.xlsx": "0e49911de60b2d4aa6b4695c69d3d75e36ae82c9b4d746deff17fbc52b50ec9a",
    "mmc2.xlsx": "2a6a504d110d7be0a504ebf5afa9cb5fa79bc44d2d78cbcbaaf31c56da5ab416",
    "mmc3.xlsx": "9312684d3178b88b23547635b06e0075f117910dec6566259d987252b19396ce",
    "mmc5.xlsx": "7903754359423734665db961af564b747c103afb6bb75ffd6759a79cd4102fa3",
    "composition_f001.csv": "33545e31cbeb6355de2a8ce5efe83bb0ce9321c08953583991b91f10658d10d3",
}

VISUAL_TARGET_AREAS: tuple[str, ...] = (
    "V1", "V2", "V3d", "V3v", "V3A", "V4", "V4v", "V4t", "MT", "MST", "TEO", "FST",
)
FIXATION_TARGET_AREAS: tuple[str, ...] = (
    "LIPd", "LIPv", "8Ad", "8Av", "46d", "46v", "F1", "F2", "F7", "VIP", "MIP", "DP",
)
CONFLICT_7A_AREAS: tuple[str, ...] = ("PF", "PFG", "PG", "Opt")

_MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
_COL_RE = re.compile(r"^([A-Z]+)")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_source_hashes(
    source_dir: Path = DEFAULT_SOURCE_DIR,
    portal_csv: Path = DEFAULT_PORTAL_CSV,
) -> dict[str, str]:
    """Verify SHA256 hashes of all local Chen et al. (2023) inputs."""
    out: dict[str, str] = {}
    for name, expected in EXPECTED_SHA256.items():
        path = portal_csv if name == "composition_f001.csv" else source_dir / name
        if not path.exists():
            raise FileNotFoundError(f"Missing required Chen 2023 input: {path}")
        actual = sha256_file(path)
        if actual != expected:
            raise ValueError(f"SHA256 mismatch for {path}: {actual} != {expected}")
        out[name] = actual
    return out


def _col_index(cell_ref: str) -> int:
    m = _COL_RE.match(cell_ref)
    if not m:
        raise ValueError(f"Invalid cell reference: {cell_ref!r}")
    idx = 0
    for ch in m.group(1):
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def _parse_shared_strings(zf: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    strings: list[str] = []
    for si in root.findall(f"{{{_MAIN_NS}}}si"):
        parts = [t.text or "" for t in si.iter(f"{{{_MAIN_NS}}}t")]
        strings.append("".join(parts))
    return strings


def _sheet_target_map(zf: zipfile.ZipFile) -> dict[str, str]:
    wb = ET.fromstring(zf.read("xl/workbook.xml"))
    rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
    rid_to_target: dict[str, str] = {}
    for rel in rels.findall(f"{{{_PKG_REL_NS}}}Relationship"):
        rid = rel.attrib["Id"]
        target = rel.attrib["Target"].lstrip("/")
        if not target.startswith("xl/"):
            target = f"xl/{target}"
        rid_to_target[rid] = target

    mapping: dict[str, str] = {}
    for sheet in wb.findall(f".//{{{_MAIN_NS}}}sheet"):
        name = sheet.attrib["name"]
        rid = sheet.attrib[f"{{{_REL_NS}}}id"]
        mapping[name] = rid_to_target[rid]
    return mapping


def read_xlsx_sheet(xlsx_path: Path, sheet_name: str) -> list[list[str]]:
    """Read an OOXML .xlsx worksheet by name using stdlib zipfile + ElementTree."""
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        targets = _sheet_target_map(zf)
        if sheet_name not in targets:
            raise KeyError(f"Sheet {sheet_name!r} not in {xlsx_path.name}: {sorted(targets)}")
        shared = _parse_shared_strings(zf)
        root = ET.fromstring(zf.read(targets[sheet_name]))

    rows: list[list[str]] = []
    for row_el in root.findall(f".//{{{_MAIN_NS}}}sheetData/{{{_MAIN_NS}}}row"):
        cells: dict[int, str] = {}
        max_col = -1
        for c_el in row_el.findall(f"{{{_MAIN_NS}}}c"):
            ref = c_el.attrib.get("r", "")
            col = _col_index(ref) if ref else (max_col + 1)
            max_col = max(max_col, col)
            ctype = c_el.attrib.get("t", "")
            v_el = c_el.find(f"{{{_MAIN_NS}}}v")
            if ctype == "s" and v_el is not None and v_el.text is not None:
                val = shared[int(v_el.text)]
            elif ctype == "inlineStr":
                parts = [t.text or "" for t in c_el.iter(f"{{{_MAIN_NS}}}t")]
                val = "".join(parts)
            elif v_el is not None and v_el.text is not None:
                val = v_el.text
            else:
                val = ""
            cells[col] = val
        if max_col >= 0:
            rows.append([cells.get(i, "") for i in range(max_col + 1)])
    return rows


def load_mmc1_regions(source_dir: Path = DEFAULT_SOURCE_DIR) -> dict[str, dict[str, str]]:
    """Parse Table S1 (143 cortical regions, lobe, Level 1-3, full name)."""
    rows = read_xlsx_sheet(source_dir / "mmc1.xlsx", "S1") if False else _read_first_data_sheet(source_dir / "mmc1.xlsx")
    header_idx = next(i for i, r in enumerate(rows) if r and r[0].strip() == "Region No.")
    regions: dict[str, dict[str, str]] = {}
    for r in rows[header_idx + 1:]:
        if len(r) < 5 or not r[0].strip():
            continue
        # Columns: Region No., Cortical lobe, Level 1, Level 2, Level 3, Full name
        r_padded = r + [""] * (6 - len(r))
        l3 = r_padded[4].strip()
        l2 = r_padded[3].strip()
        l1 = r_padded[2].strip()
        key = l3 or l2 or l1
        regions[key] = {
            "region_no": r_padded[0].strip(),
            "lobe": r_padded[1].strip(),
            "level1": l1,
            "level2": l2,
            "level3": l3,
            "full_name": r_padded[5].strip(),
        }
    return regions


def _read_first_data_sheet(xlsx_path: Path) -> list[list[str]]:
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        targets = _sheet_target_map(zf)
    for name in targets:
        if name.lower() != "description":
            return read_xlsx_sheet(xlsx_path, name)
    return read_xlsx_sheet(xlsx_path, next(iter(targets)))


def load_mmc2_taxonomy(source_dir: Path = DEFAULT_SOURCE_DIR) -> dict[str, dict[str, str]]:
    """Parse Table S2 (264 cell types: class, subclass, full name, abbreviation)."""
    rows = read_xlsx_sheet(source_dir / "mmc2.xlsx", "1. Full names and abbreviations")
    header_idx = next(i for i, r in enumerate(rows) if any("Abbreviation" in c for c in r))
    header = [c.strip() for c in rows[header_idx]]
    idx_cls = header.index("Class")
    idx_sub = header.index("Subclass")
    idx_full = header.index("Full name")
    idx_abbr = header.index("Abbreviation")
    taxonomy: dict[str, dict[str, str]] = {}
    for r in rows[header_idx + 1:]:
        if len(r) <= idx_abbr or not r[idx_abbr].strip():
            continue
        abbr = r[idx_abbr].strip()
        taxonomy[abbr] = {
            "class": r[idx_cls].strip(),
            "subclass": r[idx_sub].strip(),
            "full_name": r[idx_full].strip(),
            "abbreviation": abbr,
        }
    return taxonomy


def load_mmc3_sections(source_dir: Path = DEFAULT_SOURCE_DIR) -> dict[str, Any]:
    """Parse Table S3 (161 Stereo-seq sections across 3 cynomolgus monkeys)."""
    rows = _read_first_data_sheet(source_dir / "mmc3.xlsx")
    header_idx = next(i for i, r in enumerate(rows) if any("Section ID" in c for c in r))
    header = [c.strip() for c in rows[header_idx]]
    idx_monkey = header.index("Monkey")
    idx_cells = header.index("Number of cells")
    per_monkey: dict[str, dict[str, int]] = defaultdict(lambda: {"n_sections": 0, "total_cells": 0})
    total_sections = 0
    for r in rows[header_idx + 1:]:
        if len(r) <= idx_cells or not r[idx_monkey].strip():
            continue
        monkey = r[idx_monkey].strip()
        cells = int(float(r[idx_cells]))
        per_monkey[monkey]["n_sections"] += 1
        per_monkey[monkey]["total_cells"] += cells
        total_sections += 1
    return {"total_sections": total_sections, "monkeys": dict(sorted(per_monkey.items()))}


def _glu_layer_subclass(cell_type: str) -> str:
    """Extract layer-preference subclass from mmc5 Glutamatergic cell type label (e.g. 'L4.4' -> 'L4')."""
    return cell_type.split(".", 1)[0]


def _gaba_subclass(cell_type: str) -> str:
    """Extract GABAergic subclass from mmc5 cell type label (e.g. 'VIP_RELN.4' -> 'VIP_RELN')."""
    return cell_type.split(".", 1)[0]


def _nonneuronal_subclass(cell_type: str) -> str:
    return cell_type.split(".", 1)[0]


def load_mmc5_densities(source_dir: Path = DEFAULT_SOURCE_DIR) -> dict[str, Any]:
    """Parse all 3 data sheets of mmc5.xlsx (Table S5, pooled over 3 monkeys, cells/mm^2 per 10 um section)."""
    xlsx_path = source_dir / "mmc5.xlsx"
    sheets = {
        "Glutamatergic": "1. Glutamatergic cell types",
        "GABAergic": "2. GABAergic cell types",
        "Non-neuronal": "3. Non-neuronal cell types",
    }
    raw_records: list[dict[str, Any]] = []
    observed_types: dict[str, set[str]] = defaultdict(set)
    regions_seen: set[str] = set()

    for label, sname in sheets.items():
        rows = read_xlsx_sheet(xlsx_path, sname)
        header = [c.strip() for c in rows[0]]
        if header != ["Region", "Class", "Cell type", "Cell_density"]:
            raise ValueError(f"Unexpected header in {sname!r}: {header}")
        for r in rows[1:]:
            if len(r) < 4 or not r[0].strip():
                continue
            region = r[0].strip()
            cls = r[1].strip()
            ctype = r[2].strip()
            density = float(r[3])
            regions_seen.add(region)
            observed_types[label].add(ctype)
            raw_records.append(
                {
                    "sheet": label,
                    "region": region,
                    "class": cls,
                    "cell_type": ctype,
                    "density_per_mm2": density,
                }
            )

    by_region: dict[str, dict[str, Any]] = {}
    for region in sorted(regions_seen):
        glu_sub: dict[str, float] = defaultdict(float)
        gaba_sub: dict[str, float] = defaultdict(float)
        nn_sub: dict[str, float] = defaultdict(float)
        chc_types: dict[str, float] = defaultdict(float)

        for rec in raw_records:
            if rec["region"] != region:
                continue
            d = rec["density_per_mm2"]
            ct = rec["cell_type"]
            cls = rec["class"]
            if cls == "Glutamatergic":
                glu_sub[_glu_layer_subclass(ct)] += d
            elif cls == "GABAergic":
                sub = _gaba_subclass(ct)
                gaba_sub[sub] += d
                if sub == "CHC":
                    chc_types[ct] += d
            elif cls in ("NonNeuron", "Non-neuronal", "Non neuronal"):
                nn_sub[_nonneuronal_subclass(ct)] += d
            else:
                raise ValueError(f"Unknown cell class in mmc5.xlsx: {cls!r} for {ct!r}")

        e_dens = sum(glu_sub.values())
        i_dens = sum(gaba_sub.values())
        nn_dens = sum(nn_sub.values())
        neuronal_dens = e_dens + i_dens
        total_dens = neuronal_dens + nn_dens

        pv_dens = gaba_sub.get("PV", 0.0)
        sst_dens = gaba_sub.get("SST", 0.0)
        vip_dens = gaba_sub.get("VIP", 0.0)
        vip_reln_dens = gaba_sub.get("VIP_RELN", 0.0)
        vip_total_dens = vip_dens + vip_reln_dens
        chc_dens = gaba_sub.get("CHC", 0.0)
        lamp5_dens = gaba_sub.get("LAMP5", 0.0)
        reln_dens = gaba_sub.get("RELN", 0.0)

        # Normalized neuronal composition (simplex summing to 1.0 over E, PV, SST, VIP_total, CHC, LAMP5, RELN)
        neuronal_comp = {
            "E": e_dens / neuronal_dens if neuronal_dens > 0 else 0.0,
            "PV": pv_dens / neuronal_dens if neuronal_dens > 0 else 0.0,
            "SST": sst_dens / neuronal_dens if neuronal_dens > 0 else 0.0,
            "VIP_total": vip_total_dens / neuronal_dens if neuronal_dens > 0 else 0.0,
            "CHC": chc_dens / neuronal_dens if neuronal_dens > 0 else 0.0,
            "LAMP5": lamp5_dens / neuronal_dens if neuronal_dens > 0 else 0.0,
            "RELN": reln_dens / neuronal_dens if neuronal_dens > 0 else 0.0,
        }
        inhibitory_comp = {
            "PV": pv_dens / i_dens if i_dens > 0 else 0.0,
            "SST": sst_dens / i_dens if i_dens > 0 else 0.0,
            "VIP_total": vip_total_dens / i_dens if i_dens > 0 else 0.0,
            "CHC": chc_dens / i_dens if i_dens > 0 else 0.0,
            "LAMP5": lamp5_dens / i_dens if i_dens > 0 else 0.0,
            "RELN": reln_dens / i_dens if i_dens > 0 else 0.0,
        }

        by_region[region] = {
            "density_per_mm2": {
                "E": e_dens,
                "I": i_dens,
                "neuronal": neuronal_dens,
                "non_neuronal": nn_dens,
                "total": total_dens,
                "glu_subclasses": dict(sorted(glu_sub.items())),
                "gaba_subclasses": dict(sorted(gaba_sub.items())),
                "chc_types": dict(sorted(chc_types.items())),
                "non_neuronal_subclasses": dict(sorted(nn_sub.items())),
            },
            "neuronal_composition": neuronal_comp,
            "inhibitory_composition": inhibitory_comp,
            "ratios": {
                "E_to_I": e_dens / i_dens if i_dens > 0 else float("inf"),
                "SST_to_PV": sst_dens / pv_dens if pv_dens > 0 else float("inf"),
                "PV_over_PV_plus_SST": pv_dens / (pv_dens + sst_dens) if (pv_dens + sst_dens) > 0 else 0.0,
                "PV_plus_CHC_over_PV_plus_CHC_plus_SST": (
                    (pv_dens + chc_dens) / (pv_dens + chc_dens + sst_dens)
                    if (pv_dens + chc_dens + sst_dens) > 0
                    else 0.0
                ),
            },
        }

    return {
        "n_regions": len(by_region),
        "observed_types": {k: sorted(v) for k, v in observed_types.items()},
        "n_observed_types": sum(len(v) for v in observed_types.values()),
        "by_region": by_region,
    }


def load_portal_f001_target_modules(
    portal_csv: Path = DEFAULT_PORTAL_CSV,
    areas: tuple[str, ...] = VISUAL_TARGET_AREAS + FIXATION_TARGET_AREAS + CONFLICT_7A_AREAS,
) -> dict[str, Any]:
    """Load target-area module ratios from monkey #1 portal summary (n=1 provisional, counting-noise CIs only)."""
    target_set = set(areas)
    out: dict[str, dict[str, Any]] = defaultdict(dict)
    with open(portal_csv, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            area = row["area"]
            if area not in target_set:
                continue
            mod = row["module"]
            missing = row["missing"] == "True"
            if missing:
                out[area][mod] = {
                    "missing": True,
                    "layers": "",
                    "R_sst_pvalb": None,
                    "R_lo": None,
                    "R_hi": None,
                    "PV_over_PV_plus_SST": None,
                }
                continue
            sst = int(row["SST"])
            pv = int(row["PVALB"])
            chc = int(row["PV_CHC"])
            vip_tot = int(row["VIP"]) + int(row["VIP_RELN"])
            n_all = int(row["n_all"])
            r_val = float(row["R_sst_pvalb"]) if row["R_sst_pvalb"] else None
            r_lo = float(row["R_lo"]) if row["R_lo"] else None
            r_hi = float(row["R_hi"]) if row["R_hi"] else None
            out[area][mod] = {
                "missing": False,
                "layers": row["layers"],
                "n_all": n_all,
                "frac_SST": sst / n_all if n_all > 0 else None,
                "frac_PVALB": pv / n_all if n_all > 0 else None,
                "frac_PV_CHC": chc / n_all if n_all > 0 else None,
                "frac_VIP_total": vip_tot / n_all if n_all > 0 else None,
                "R_sst_pvalb": r_val,
                "R_lo": r_lo,
                "R_hi": r_hi,
                "PV_over_PV_plus_SST": pv / (pv + sst) if (pv + sst) > 0 else None,
                "PV_plus_CHC_over_PV_plus_CHC_plus_SST": (pv + chc) / (pv + chc + sst) if (pv + chc + sst) > 0 else None,
            }

    # Add area-level log2(R_D / R_S) and area-summed SST/PVALB for cross-checking against mmc5
    area_summaries: dict[str, Any] = {}
    for area in areas:
        mods = out.get(area, {})
        if not mods:
            continue
        r_s = mods.get("S", {}).get("R_sst_pvalb")
        r_m = mods.get("M", {}).get("R_sst_pvalb")
        r_d = mods.get("D", {}).get("R_sst_pvalb")
        delta_ds = math.log2(r_d / r_s) if (r_s and r_d) else None
        area_summaries[area] = {
            "status": "CONFLICT_7A" if area in CONFLICT_7A_AREAS else "MAPPED",
            "modules": mods,
            "delta_log2_D_over_S": delta_ds,
            "u_shaped": bool(r_m is not None and r_s is not None and r_d is not None and r_m < r_s and r_m < r_d),
        }
    return {
        "n_animals": 1,
        "animal_id": "monkey_f001 (monkey #1, 119 sections)",
        "uncertainty_scope": "Clopper-Pearson 95% counting-noise CIs only; between-animal biological uncertainty UNKNOWN",
        "v4_note": "V4 layer sum / area total = 0.407 (partial coverage in portal export)",
        "areas": area_summaries,
    }


def build_chen2023_summary(
    source_dir: Path = DEFAULT_SOURCE_DIR,
    portal_csv: Path = DEFAULT_PORTAL_CSV,
) -> dict[str, Any]:
    """Build complete verified Chen et al. (2023) summary + GDSS audit comparisons."""
    hashes = verify_source_hashes(source_dir, portal_csv)
    regions_meta = load_mmc1_regions(source_dir)
    taxonomy = load_mmc2_taxonomy(source_dir)
    sections_meta = load_mmc3_sections(source_dir)
    mmc5 = load_mmc5_densities(source_dir)
    portal = load_portal_f001_target_modules(portal_csv)

    # Reconcile 264 mmc2 types vs 257 mmc5 types (Table S2 uses PV_CHC.n, Table S5 uses CHC.n)
    def _norm_type(t: str) -> str:
        return t.replace("PV_CHC.", "CHC.")

    mmc2_norm = {_norm_type(k): v for k, v in taxonomy.items()}
    mmc5_set = {_norm_type(t) for ts in mmc5["observed_types"].values() for t in ts}
    absent_from_mmc5 = sorted(set(mmc2_norm) - mmc5_set)
    absent_gaba = [t for t in absent_from_mmc5 if mmc2_norm[t]["class"] in ("GABA", "GABAergic")]

    # Cross-check monkey_f001 (S+M+D+L1 summed) vs mmc5 3-monkey pooled SST/PV across target areas
    f001_sst_pv: list[float] = []
    mmc5_sst_pv: list[float] = []
    crosscheck_areas: list[str] = []
    with open(portal_csv, encoding="utf-8", newline="") as fh:
        by_area_counts: dict[str, dict[str, int]] = defaultdict(lambda: {"SST": 0, "PVALB": 0})
        for row in csv.DictReader(fh):
            if row["missing"] == "False":
                by_area_counts[row["area"]]["SST"] += int(row["SST"])
                by_area_counts[row["area"]]["PVALB"] += int(row["PVALB"])

    for area in VISUAL_TARGET_AREAS + FIXATION_TARGET_AREAS:
        if area in mmc5["by_region"] and by_area_counts[area]["PVALB"] > 0:
            r_f001 = by_area_counts[area]["SST"] / by_area_counts[area]["PVALB"]
            r_mmc5 = mmc5["by_region"][area]["ratios"]["SST_to_PV"]
            f001_sst_pv.append(r_f001)
            mmc5_sst_pv.append(r_mmc5)
            crosscheck_areas.append(area)

    r_pearson, _ = pearsonr(f001_sst_pv, mmc5_sst_pv)
    r_spearman, _ = spearmanr(f001_sst_pv, mmc5_sst_pv)
    max_abs_diff = float(np.max(np.abs(np.array(f001_sst_pv) - np.array(mmc5_sst_pv))))

    # Target areas subset from mmc5 (CC BY 4.0)
    target_areas_mmc5 = {
        area: {
            "meta": regions_meta.get(area, {}),
            **mmc5["by_region"][area],
        }
        for area in VISUAL_TARGET_AREAS + FIXATION_TARGET_AREAS + CONFLICT_7A_AREAS
        if area in mmc5["by_region"]
    }

    # Global mmc5 summary across all 143 regions
    all_e_fracs = [v["neuronal_composition"]["E"] for v in mmc5["by_region"].values()]
    all_sst_pv = [v["ratios"]["SST_to_PV"] for v in mmc5["by_region"].values()]
    all_tot_dens = [v["density_per_mm2"]["total"] for v in mmc5["by_region"].values()]

    return {
        "schema": "jomission.chen2023_anatomy_summary.v1",
        "source": {
            "citation": "Chen et al., Cell 186(17):3726-3743 (2023)",
            "doi": CHEN2023_DOI,
            "article_and_supplement_license": "CC BY 4.0",
            "portal_bsdc_license": "CC BY-NC-ND 4.0 (DOI 10.12412/BSDC.1685411291.30001; login-gated)",
            "raw_accession": "CNGBdb CNP0002035",
            "stomics_accession": "STOmicsDB STDS0000140",
            "sha256": hashes,
            "sections_per_monkey": sections_meta,
        },
        "taxonomy_reconciliation": {
            "mmc2_total_types": len(taxonomy),
            "mmc2_class_counts": dict(sorted(Counter(v["class"] for v in taxonomy.values()).items())),
            "mmc5_observed_types": mmc5["n_observed_types"],
            "absent_from_mmc5_count": len(absent_from_mmc5),
            "absent_from_mmc5": absent_from_mmc5,
            "absent_gaba_types": absent_gaba,
            "n_regions": mmc5["n_regions"],
        },
        "global_143_region_stats": {
            "E_fraction_of_neurons_min_median_max": [
                float(np.min(all_e_fracs)),
                float(np.median(all_e_fracs)),
                float(np.max(all_e_fracs)),
            ],
            "SST_to_PV_min_median_max": [
                float(np.min(all_sst_pv)),
                float(np.median(all_sst_pv)),
                float(np.max(all_sst_pv)),
            ],
            "total_density_per_mm2_min_median_max": [
                float(np.min(all_tot_dens)),
                float(np.median(all_tot_dens)),
                float(np.max(all_tot_dens)),
            ],
        },
        "monkey_f001_vs_mmc5_crosscheck": {
            "n_target_areas": len(crosscheck_areas),
            "areas": crosscheck_areas,
            "pearson_r": float(r_pearson),
            "spearman_rho": float(r_spearman),
            "max_abs_diff_sst_pv": max_abs_diff,
            "per_area": {
                a: {"monkey_f001_SST_PV": f, "mmc5_3monkey_SST_PV": m}
                for a, f, m in zip(crosscheck_areas, f001_sst_pv, mmc5_sst_pv)
            },
        },
        "target_areas_mmc5": target_areas_mmc5,
        "target_areas_portal_f001": portal,
        "gdss_model_audit": {
            "lansa_caminos_E_fraction": 8000 / 9500,
            "lansa_caminos_RHO": {"S": 0.25, "M": 1.0, "D": 2.0},
            "jaxfne_canonical_L1_E": 0.50,
            "jaxfne_canonical_L6_PV": 0.00,
            "jaxfne_suite2_v1_L4_E": 0.25,
            "jaxfne_suite2_v1_L6_E": 0.10,
            "jaxfne_suite2_v1_L6_VIP": 0.50,
            "non_inference_boundary": (
                "Transcriptomic abundance does NOT constrain synaptic weights, compartment targeting, or dipole geometry."
            ),
        },
    }
