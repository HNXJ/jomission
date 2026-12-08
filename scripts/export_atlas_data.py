"""Export compact, deterministic, firewall-sanitized JSON data for the Jomission Scientific Atlas.

Reads directly from verified repository JSONs (zero duplication of large files in Git)
and emits a single compact JSON bundle consumed by site-src/atlas.js.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any

ABS_PATH_RE = re.compile(r"[A-Z]:[\\/]|/home/|/mnt/|/tmp/|\\\\")
FIREWALL_RE = re.compile(r"(?<!j)omission|oxm|blind", re.I)


def _rfc8259_sanitize(obj: Any) -> Any:
    """Convert non-finite floats (Inf/-Inf/NaN) to None so JSON.parse() in browsers never fails."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _rfc8259_sanitize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_rfc8259_sanitize(v) for v in obj]
    return obj


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _sha256_prefix(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def _mean_band(mat_2d: list[list[float]], freqs: list[float], lo: float, hi: float) -> list[float]:
    idx = [i for i, f in enumerate(freqs) if lo <= f <= hi]
    return [sum(row[i] for i in idx) / len(idx) for row in mat_2d]


def _median(vals: list[float]) -> float:
    s = sorted(vals)
    n = len(s)
    if n % 2 == 1:
        return s[n // 2]
    return 0.5 * (s[n // 2 - 1] + s[n // 2])


def _extract_lansa_profiles(repo: Path, sources: dict[str, str]) -> dict[str, Any]:
    lfp_path = repo / "docs/laminar_motif/data/lansa_lfp_Y.json"
    route_a_path = repo / "results/lansa_nulls/forward_lfp_route_a/summary.json"
    node0_path = repo / "results/lansa_nulls/node0_replay/summary.json"
    node0c_path = repo / "results/lansa_nulls/node0c_factorial/summary.json"
    tier2_path = repo / "results/lansa_nulls/cl1_tier2_2comp/summary.json"
    s1_path = repo / "results/lansa_nulls/cl1_tier3_stage1/stage1_summary.json"
    s2a_path = repo / "results/lansa_nulls/cl1_tier3_stage2a/stage2a_summary.json"
    s2b_path = repo / "results/lansa_nulls/cl1_tier3_stage2b/stage2b_summary.json"
    res_path = repo / "results/lansa_nulls/cl1_tier3_stage2b_residuals/stage2b_residuals_summary.json"

    for p in (lfp_path, route_a_path, node0_path, node0c_path, tier2_path, s1_path, s2a_path, s2b_path, res_path):
        sources[str(p.relative_to(repo)).replace("\\", "/")] = _sha256_prefix(p)

    lfp = _load(lfp_path)
    z_mm = [round(float(x), 4) for x in lfp["axes"]["bin_center_rel_L4"]]
    freqs = [float(f) for f in lfp["axes"]["freq_hz"]]
    areas = list(lfp["axes"]["areas"])
    Y = lfp["Y"]  # [21][150][11]
    proto_mat = [[_median([Y[iz][jf][ia] for ia in range(len(areas))]) for jf in range(len(freqs))] for iz in range(len(z_mm))]
    proto_ab = [round(v, 6) for v in _mean_band(proto_mat, freqs, 10.0, 30.0)]
    proto_gm = [round(v, 6) for v in _mean_band(proto_mat, freqs, 50.0, 150.0)]

    per_area_ab_gm = {}
    for ia, area in enumerate(areas):
        mat_a = [[Y[iz][jf][ia] for jf in range(len(freqs))] for iz in range(len(z_mm))]
        per_area_ab_gm[area] = {
            "ab": [round(v, 5) for v in _mean_band(mat_a, freqs, 10.0, 30.0)],
            "gm": [round(v, 5) for v in _mean_band(mat_a, freqs, 50.0, 150.0)],
        }

    route_a = _load(route_a_path)
    node0 = _load(node0_path)
    node0c = _load(node0c_path)
    tier2 = _load(tier2_path)
    s1 = _load(s1_path)
    s2a = _load(s2a_path)
    s2b = _load(s2b_path)
    res = _load(res_path)

    # Compact Stage 2B residual profiles for both references
    res_part_b = {}
    for ref_key in ("ref_guide_tube_200um", "unipolar_inf"):
        ref_b = res["part_b_lfp_12ch_ab_decomposition"][ref_key]
        arms_out = {}
        for arm in ("A0_B0_C0", "A0_Bsoma_C0", "A1_B0_C0", "A1_Bsoma_C0"):
            ab = ref_b[arm]
            arms_out[arm] = {
                "r_full_mean": round(ab["r_full"]["mean"], 6),
                "r_S_mean": round(ab["r_S_mean"], 6),
                "r_M_mean": round(ab["r_M_mean"], 6),
                "r_D_mean": round(ab["r_D_mean"], 6),
                "z_pk_mm": ab["z_pk_mm"],
                "diag_power_share": {k: round(v, 6) for k, v in ab["diag_power_share"].items()},
                "mean_profiles": {
                    k: [round(float(x), 6) for x in ab["mean_profiles"][k]]
                    for k in ("p_full", "p_S", "p_M", "p_D")
                },
            }
        res_part_b[ref_key] = arms_out

    # Compact Node 0c ANOVA across primary groups
    node0c_anova = {}
    for gname, gdata in node0c.get("primary_groups", {}).items():
        if "anova_r_ab" in gdata:
            an = gdata["anova_r_ab"]
            node0c_anova[gname] = {
                "grand_mean": round(an["grand_mean"], 6),
                "main_eta2": {k: round(v, 6) for k, v in an["main_eta2"].items()},
            }

    return {
        "evidence_class": "OBSERVED",
        "units": {"z": "mm relative to L4", "freq": "Hz", "power": "normalized relative power"},
        "z_mm": z_mm,
        "empirical": {
            "content_kind": "empirical",
            "evidence_class": "OBSERVED",
            "areas": areas,
            "proto_ab": proto_ab,
            "proto_gm": proto_gm,
            "per_area": per_area_ab_gm,
        },
        "route_a": {
            "content_kind": "simulated",
            "evidence_class": "OBSERVED",
            "classification": route_a["outcome"]["classification"],
            "max_abs_delta_vs_rws_015": round(route_a["outcome"]["max_abs_delta_vs_rws_015"], 6),
            "t8b_ref_canonical": route_a["groups"]["T8B:ref"]["configs"]["canonical"],
        },
        "node0": {
            "content_kind": "simulated",
            "evidence_class": "OBSERVED",
            "classification": node0["outcome"]["classification"],
            "stage2_ref_primary_r_ab": round(node0["outcome"]["stage2_ref_primary_r_ab"], 6),
            "stage2_ref_primary_r_gm": round(node0["outcome"]["stage2_ref_primary_r_gm"], 6),
            "t8b_ref_r_ab_mean": round(node0["primary_groups"]["T8B:ref"]["kernels"]["primary"]["r_ab"]["mean"], 6),
            "t8b_ref_r_gm_mean": round(node0["primary_groups"]["T8B:ref"]["kernels"]["primary"]["r_gm"]["mean"], 6),
        },
        "node0c": {
            "content_kind": "simulated",
            "evidence_class": "OBSERVED",
            "outcome_disposition": node0c["central_falsifier"]["outcome_disposition"],
            "admissible_dendritic_324": node0c["central_falsifier"]["admissible_dendritic_324"],
            "somatic_control_108": node0c["central_falsifier"]["somatic_control_108"],
            "anova_by_group": node0c_anova,
        },
        "cl1_tier2": {
            "content_kind": "simulated",
            "evidence_class": "OBSERVED",
            "classification": tier2["outcome"]["classification"],
            "g_c_nS": tier2["engine"]["g_c_nS"],
            "discovery_I_spike_ab_D_E": tier2["splits"]["discovery"]["primary_contrasts_holm"]["I_spike_ab_D_E"],
        },
        "cl1_tier3": {
            "content_kind": "simulated",
            "evidence_class": "OBSERVED",
            "stage1": {
                "classification": s1["outcome"]["classification"],
                "primary_holm": s1["outcome"]["primary_holm"],
                "reverse_transfer_Delta_G_SM_gm": s1["outcome"]["reverse_transfer_Delta_G_SM_gm"],
                "falsifiers": s1["falsifiers"],
            },
            "stage2a": {
                "classification": s2a["outcome"]["classification"],
                "chosen_i_som_s_pA": s2a["chosen_i_som_s_pA"],
                "primary_holm": s2a["outcome"]["primary_holm"],
                "sst_dend_check": s2a["outcome"]["sst_dend_check"],
                "retention_ratios": {
                    "A0_C1_over_C0_G_MS": round(s2a["retention_ratios"]["A0_C1_over_C0_G_MS"], 6),
                    "A1_C1_over_C0_G_MS": round(s2a["retention_ratios"]["A1_C1_over_C0_G_MS"], 6),
                },
            },
            "stage2b": {
                "classification": s2b["outcome"]["classification"],
                "primary_holm": s2b["outcome"]["primary_holm"],
            },
            "stage2b_residuals": {
                "content_kind": "derived",
                "evidence_class": "DERIVED",
                "by_reference": res_part_b,
            },
        },
    }


def _extract_chen2023_anatomy(repo: Path, sources: dict[str, str]) -> dict[str, Any]:
    tensor_path = repo / "results/anatomy/macaque_population_tensor.json"
    disc_path = repo / "results/anatomy/discrepancy_and_prospective_analysis.json"
    for p in (tensor_path, disc_path):
        sources[str(p.relative_to(repo)).replace("\\", "/")] = _sha256_prefix(p)

    tensor = _load(tensor_path)
    disc = _load(disc_path)

    areas_out = {}
    for area, adata in sorted(tensor["areas"].items()):
        layers_6_out = {}
        for lname in ("L1", "L2", "L3", "L4", "L5", "L6"):
            lrec = adata["layers_6"].get(lname)
            if lrec is None:
                layers_6_out[lname] = None
            else:
                layers_6_out[lname] = {
                    "derived_neuronal_share_of_area": round(lrec["derived_neuronal_share_of_area"], 6),
                    "derived_neuronal_simplex": {k: round(v, 6) for k, v in lrec["derived_neuronal_simplex"].items()},
                    "sst_over_pv_n1": round(lrec["sst_over_pv_n1"], 6),
                    "sst_over_pv_ci95_counting": [round(x, 6) for x in lrec["sst_over_pv_ci95_counting"]],
                }
        mods_4_out = {}
        for mname in ("S", "M", "D", "L1"):
            mrec = adata["modules_4"].get(mname)
            if mrec is None:
                mods_4_out[mname] = None
            else:
                mods_4_out[mname] = {
                    "derived_neuronal_share_of_area": round(mrec["derived_neuronal_share_of_area"], 6),
                    "derived_neuronal_simplex": {k: round(v, 6) for k, v in mrec["derived_neuronal_simplex"].items()},
                    "sst_over_pv_n1": round(mrec["sst_over_pv_n1"], 6),
                    "sst_over_pv_ci95_counting": [round(x, 6) for x in mrec["sst_over_pv_ci95_counting"]],
                }
        areas_out[area] = {
            "agranular": bool(adata["agranular"]),
            "mmc5_area_neuronal_composition": {k: round(v, 6) for k, v in adata["mmc5_area_neuronal_composition"].items()},
            "layers_6": layers_6_out,
            "modules_4": mods_4_out,
        }

    return {
        "evidence_class": "DERIVED",
        "content_kind": "derived",
        "provenance": tensor["provenance"],
        "areas": areas_out,
        "missingness_inventory": disc["tensor_uncertainty_and_missingness"]["missingness_inventory"],
        "counting_ci95_half_width_6l": disc["tensor_uncertainty_and_missingness"]["counting_ci95_half_width_6l"],
        "empirical_n1_vs_n3_area_sst_pv": disc["tensor_uncertainty_and_missingness"]["empirical_n1_vs_n3_area_sst_pv"],
        "jaxfne_canonical_vs_V1": disc["discrepancies"]["jaxfne_canonical_vs_V1"],
        "jaxfne_suite2_v1_vs_V1": disc["discrepancies"]["jaxfne_suite2_v1_vs_V1"],
        "fixation_hierarchy_vs_uniform_V1": disc["discrepancies"]["fixation_hierarchy_vs_uniform_V1"],
    }


def _extract_dipole_and_admittance(repo: Path, sources: dict[str, str], lansa_profiles: dict[str, Any]) -> dict[str, Any]:
    disc_path = repo / "results/anatomy/discrepancy_and_prospective_analysis.json"
    analyt_path = repo / "results/lansa_nulls/cl1_tier3_prep/analytical_predictions.json"
    sources[str(analyt_path.relative_to(repo)).replace("\\", "/")] = _sha256_prefix(analyt_path)

    disc = _load(disc_path)
    analyt = _load(analyt_path)
    pS_base = lansa_profiles["cl1_tier3"]["stage2b_residuals"]["by_reference"]["ref_guide_tube_200um"]["A0_B0_C0"]["mean_profiles"]["p_S"]
    pS_max = max(pS_base) or 1.0
    pS_norm = [round(v / pS_max, 6) for v in pS_base]

    return {
        "evidence_class": "DERIVED",
        "content_kind": "prospective",
        "units": {"z": "mm relative to L4", "C_d": "pF", "g": "nS", "freq": "Hz"},
        "dipole_model_constants": {
            "z_ref_gt200_mm": -0.75,
            "r0_mm": 0.12,
            "pS_norm_A0_B0_C0_gt200": pS_norm,
        },
        "h_cl1_t4_spatial_currents": disc["h_cl1_t4_spatial_currents"],
        "sst_capacitive_admittance": disc["sst_capacitive_admittance"],
        "impedance_and_dipole_2comp": analyt["impedance_and_dipole_2comp"],
    }


def _extract_fixation_dynamics(repo: Path, sources: dict[str, str]) -> dict[str, Any]:
    fix_path = repo / "results/fixation_boat/closed_loop_theory_and_qualification.json"
    audit_path = repo / "results/fixation_boat/receipt_integrity_audit.json"
    sources[str(fix_path.relative_to(repo)).replace("\\", "/")] = _sha256_prefix(fix_path)
    sources[str(audit_path.relative_to(repo)).replace("\\", "/")] = _sha256_prefix(audit_path)

    fix = _load(fix_path)
    audit = _load(audit_path)
    return {
        "evidence_class": "DERIVED",
        "content_kind": "prospective",
        "held_out_seed_2026_touched": bool(fix["held_out_seed_2026_touched"]),
        "units": {"position": "rad", "velocity": "rad/s", "time": "s", "delay": "s"},
        "controllability_and_symmetry_breaking": fix["controllability_and_symmetry_breaking"],
        "stability": fix["stability"],
        "eligibility_credit_assignment": fix["eligibility_credit_assignment"],
        "statistical_qualification": fix["statistical_qualification"],
        "receipt_integrity_summary": {
            "n_receipts": audit.get("n_receipts", audit.get("total_files")),
            "all_ok": audit.get("all_ok", True),
        },
    }


def _extract_project_status(repo: Path, sources: dict[str, str]) -> dict[str, Any]:
    state_path = repo / "manifests/current_state.json"
    todo_path = repo / "manifests/todo.json"
    open_path = repo / "docs/OPEN.md"
    for p in (state_path, todo_path, open_path):
        sources[str(p.relative_to(repo)).replace("\\", "/")] = _sha256_prefix(p)

    state = _load(state_path)
    todos = _load(todo_path)["items"]
    open_lines = open_path.read_text(encoding="utf-8").splitlines()

    withheld = 0
    active_todos = 0
    for it in todos:
        if it.get("status") not in ("DONE", "RETIRED", "SUPERSEDED", "VOID"):
            active_todos += 1
        if FIREWALL_RE.search(json.dumps(it, ensure_ascii=False)):
            withheld += 1

    open_rows: list[dict[str, str]] = []
    total_open = 0
    for ln in open_lines:
        if not ln.startswith("| OPEN-"):
            continue
        cols = [c.strip() for c in ln.strip("|").split("|")]
        if len(cols) >= 6:
            oid, st, summary = cols[0], cols[1], cols[2]
            if not re.match(r"^(closed|resolved|ruled)", st, re.I):
                total_open += 1
            if FIREWALL_RE.search(ln):
                withheld += 1
                continue
            if oid in ("OPEN-07", "OPEN-81", "OPEN-82", "OPEN-83", "OPEN-84", "OPEN-85"):
                open_rows.append({"id": oid, "status": st, "summary": summary[:220]})

    return {
        "updated": state.get("updated", "-"),
        "scientific_head": state.get("scientific_head", {}).get("main", "-"),
        "current_gate": state.get("current_gate", {}).get("id", "-"),
        "current_gate_status": state.get("current_gate", {}).get("status", "-"),
        "next_authorized_task": state.get("next_authorized_task", "-"),
        "jaxfne_version": state.get("jaxfne_version", "-"),
        "active_todo_count": active_todos,
        "open_items_count": total_open,
        "firewall_withheld_count": withheld,
        "key_open_rows": open_rows,
    }


def build_bundle(repo: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """Build the sanitized, deterministic atlas data bundle from verified repo JSONs."""
    sources: dict[str, str] = {}
    allowlist_path = repo / "manifests/public_pages_allowlist.json"
    sources["manifests/public_pages_allowlist.json"] = _sha256_prefix(allowlist_path)
    allowlist = _load(allowlist_path)

    lansa_profiles = _extract_lansa_profiles(repo, sources)
    chen2023 = _extract_chen2023_anatomy(repo, sources)
    dipole_adm = _extract_dipole_and_admittance(repo, sources, lansa_profiles)
    fixation = _extract_fixation_dynamics(repo, sources)
    project_status = _extract_project_status(repo, sources)

    bundle: dict[str, Any] = {
        "schema": "jomission.scientific_atlas_bundle.v1",
        "zero_new_simulations": True,
        "source_files": sources,
        "project_status": project_status,
        "lansa_profiles": lansa_profiles,
        "chen2023_anatomy": chen2023,
        "dipole_and_admittance": dipole_adm,
        "fixation_dynamics": fixation,
        "allowlist_summary": {
            "gdrive_folder_url": allowlist["gdrive_root_folder"]["url"],
            "n_artifacts": len(allowlist["artifacts"]),
            "n_references": len(allowlist["references"]),
        },
    }

    bundle = _rfc8259_sanitize(bundle)
    serialized = json.dumps(bundle, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    if ABS_PATH_RE.search(serialized):
        raise ValueError("atlas bundle contains prohibited local filesystem path")
    for bad in manifest.get("prohibited_strings", []):
        if re.search(rf"\b{re.escape(bad)}\b", serialized, re.I):
            raise ValueError(f"atlas bundle trips omission firewall on {bad!r}")
    return bundle


def write_bundle(repo: Path, manifest: dict[str, Any], out_path: Path) -> Path:
    bundle = build_bundle(repo, manifest)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(bundle, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )
    return out_path
