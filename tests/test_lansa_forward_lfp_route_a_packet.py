"""Unit tests for additive Route A evidence packet replay and diagnostic kernels."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e2_scorer as sc  # noqa: E402
import lansa_forward_lfp_route_a as ra  # noqa: E402
import lansa_forward_lfp_route_a_packet as rap  # noqa: E402


def test_image_kernel_limits_and_polarity() -> None:
    freqs = np.array([20.0, 80.0], dtype=np.float64)
    K_canon = ra.build_transfer_kernel(freqs)
    K_zero = rap.build_image_transfer_kernel(freqs, gamma_pia=0.0, gamma_wm=0.0)
    assert np.max(np.abs(K_canon - K_zero)) < 1e-12

    K_img = rap.build_image_transfer_kernel(freqs)
    assert np.max(np.abs(K_img - K_canon)) > 1e-8
    # At top contact 0 (+1050 um, 50 um from pia), negative pia-CSF image shifts S_PV potential relative to homogeneous
    K_pia_only = rap.build_image_transfer_kernel(freqs, gamma_wm=0.0)
    assert abs(K_pia_only[0, 0, 1]) != abs(K_canon[0, 0, 1])
    # Positive WM image amplifies deep D_PV at contact 18 (depth +0.30, -525 um)
    K_wm_only = rap.build_image_transfer_kernel(freqs, gamma_pia=0.0)
    assert abs(K_wm_only[18, 0, 7]) > abs(K_canon[18, 0, 7])


def test_aniso_kernel_limits_and_widening() -> None:
    freqs = np.array([20.0, 80.0], dtype=np.float64)
    K_canon = ra.build_transfer_kernel(freqs)
    K_iso = rap.build_aniso_transfer_kernel(freqs, sigma_ratio_zr=1.0)
    assert np.max(np.abs(K_canon - K_iso)) < 1e-12

    K_aniso = rap.build_aniso_transfer_kernel(freqs, sigma_ratio_zr=2.0)
    # Larger effective r_lat reduces peak at soma (contact 12 for M_PV) relative to canonical
    assert abs(K_aniso[12, 0, 4]) < abs(K_canon[12, 0, 4])


def test_custom_placement_kernel() -> None:
    freqs = np.array([20.0, 80.0], dtype=np.float64)
    K_canon = ra.build_transfer_kernel(freqs)
    K_same = rap.build_custom_placement_kernel(freqs, ra.PLACEMENTS["distal_apical_tuft"])
    assert np.max(np.abs(K_canon - K_same)) < 1e-12
    K_b80 = rap.build_custom_placement_kernel(freqs, rap.EXTRA_PLACEMENTS["ampa_basal80"])
    assert np.max(np.abs(K_b80[:, :, 6] - K_canon[:, :, 6])) > 1e-6


def test_seq_decomp_identity() -> None:
    K = ra.build_transfer_kernel(sc.F)
    rng = np.random.default_rng(123)
    A = rng.standard_normal((4, 150, 9, 9)) + 1j * rng.standard_normal((4, 150, 9, 9))
    S = np.einsum("wfui,wfvi->wfuv", A, A.conj())
    fd = ra.forward_power_decomp(S, K)
    assert np.max(np.abs(fd["P_full"] - (fd["P_diag"] + fd["P_cross_within"] + fd["P_cross_inter"]))) < 1e-12
    seq = rap._seq_decomp_metrics(fd)
    assert seq["diag"]["r_ab"] != seq["full"]["r_ab"]
    assert seq["diag_within"]["r_ab"] != seq["full"]["r_ab"]
    p = seq["profiles_norm_by_full_peak"]
    ab_sum = np.asarray(p["ab_diag"]) + np.asarray(p["ab_cross_within"]) + np.asarray(p["ab_cross_inter"])
    assert np.max(np.abs(ab_sum - np.asarray(p["ab_full"]))) < 1e-12
    assert abs(float(np.max(p["ab_full"])) - 1.0) < 1e-12


def test_packet_data_parity_with_sealed_summary() -> None:
    assert rap.OUT_DATA.is_file(), f"Missing {rap.OUT_DATA}"
    data = json.loads(rap.OUT_DATA.read_text(encoding="utf-8"))
    sealed = json.loads(rap.SEALED_SUMMARY.read_text(encoding="utf-8"))
    assert data["parity_checks"]["max_abs_diff_vs_sealed_summary"] < 1e-12
    assert data["parity_checks"]["max_abs_diff_Lminus_s015_vs_canonical_mf_rws"] < 1e-12
    assert data["parity_checks"]["n_runs_verified"] == 65
    for gk, sg in sealed["groups"].items():
        ag = data["condition_agreement"][gk]
        ca = ag["RouteA_canonical"]
        for m in ("r_ab", "r_gm", "r_proto", "mid_gamma", "r_ab_diag", "r_gm_diag"):
            assert abs(ca[m]["mean"] - sg["configs"]["canonical"][f"mean_{m}"]) < 1e-12
        assert ag["RouteA_counts"]["crossing_count"] == sg["configs"]["canonical"]["crossing_count"]
        assert ag["RouteA_counts"]["halves_count"] == sg["configs"]["canonical"]["halves_count"]
        for rk in ("Lminus_s015", "Lplus_s015"):
            for m in ("r_ab", "r_gm", "r_proto", "mid_gamma"):
                assert abs(ag[rk][m]["mean"] - sg["rws"][rk][f"mean_{m}"]) < 1e-12
        sa = data["sensitivity"][gk]["sealed_axes"]
        for cname in ("M_stellate", "eph1_planes", "rlat_100", "tau_eff_3p4"):
            for m in ("r_ab", "r_gm", "mid_gamma"):
                assert abs(sa[cname][m]["mean"] - sg["configs"][cname][f"mean_{m}"]) < 1e-12
        for vk in ("vref_-70", "vref_-55"):
            for m in ("r_ab", "r_gm", "mid_gamma"):
                assert abs(sa[vk][m]["mean"] - sg["vref_sensitivity"][vk][f"mean_{m}"]) < 1e-12
