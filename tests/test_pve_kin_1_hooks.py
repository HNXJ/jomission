"""Unit tests for PVE-KIN-1 pre-execution hooks (m_iso, gaba_pve, per-rule delay_ms, g_nS delay alignment)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

from jomission.laminar import caminos_e0 as c0
from jomission.laminar import caminos_stack as cs

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import run_e2_stack as rs  # noqa: E402

SMALL_SIZES = {"M": {"E": 40, "PV": 5, "SOM": 5}}
SMALL_P = {"M": 0.5}


def _construct_small(lay: str, seed: int = 0):
    mods = cs.variant(lay)[1]
    return cs.construct(
        seed,
        SMALL_SIZES,
        None,
        SMALL_P,
        tau_sst_e_ms=cs.sst_taus(lay, SMALL_SIZES),
        k_scale=mods.get("k", 1.0),
        gaba_scale=mods.get("gi", 1.0),
        triple_drive=cs.drive_entries(lay, SMALL_SIZES),
        w_scales=mods.get("w"),
        tau_pv_e_ms=cs.pv_e_taus(lay, SMALL_SIZES),
        delay_pv_e_ms=cs.pv_e_delays(lay, SMALL_SIZES),
    )


def test_m_iso_layout_matches_reference_m_exactly():
    sizes, rho, p_inter, depth = cs.layout("m_iso_kd1_sst15")
    ref_sizes, ref_rho, _, _ = cs.layout("e2_3unit_n4000_dens_k1_kd1_sst15")
    assert sizes == {"M": ref_sizes["M"]}
    assert sizes["M"] == {"E": 3668, "PV": 344, "SOM": 344}
    assert rho == {"M": ref_rho["M"]} == {"M": 1.0}
    assert p_inter is None
    assert depth == {"M": 0.0}

    p_iso = cs.local_p("m_iso_kd1_sst15", sizes)
    p_ref = cs.local_p("e2_3unit_n4000_dens_k1_kd1_sst15", ref_sizes)
    assert abs(p_iso["M"] - 0.140) < 1e-4
    np.testing.assert_allclose(p_iso["M"], p_ref["M"], rtol=1e-12)

    drv = cs.drive_entries("m_iso_kd1_sst15_ipvM25", sizes)
    assert drv == [{"area": "C", "layer": "M", "cell_type": "PV", "drive": 25.0}]


@pytest.mark.parametrize("tau_tok,tau_ms", [("pveM4p5", 4.5), ("pveM3p0", 3.0)])
def test_pve_receptor_charge_preserved_and_isolated_to_pv_e(tau_tok, tau_ms):
    pytest.importorskip("jaxfne")
    lay = f"m_iso_sst15_{tau_tok}"
    model, rows = _construct_small(lay)
    st = model.static["adex"]
    pre, post = np.asarray(st["pre"]), np.asarray(st["post"])
    rec = np.asarray(st["receptor"])
    rnames = list(st["receptor_names"])
    rtau = np.asarray(st["receptor_tau_ms"], dtype=float)
    rrev = np.asarray(st["receptor_reversal_mV"], dtype=float)
    w = np.asarray(st["weight_nS"], dtype=float)
    typ = np.array([r["cell_type"] for r in rows])

    assert "gaba_pve" in rnames
    pve_idx = rnames.index("gaba_pve")
    np.testing.assert_allclose(rtau[pve_idx], tau_ms, rtol=1e-12)
    np.testing.assert_allclose(rrev[pve_idx], c0.REV_I_MV, rtol=1e-12)

    pv_e = (typ[pre] == "PV") & (typ[post] == "E")
    sst_e = (typ[pre] == "SOM") & (typ[post] == "E")
    other_gaba = (typ[pre] != "E") & (~pv_e) & (~sst_e)
    assert pv_e.sum() > 0 and sst_e.sum() > 0 and other_gaba.sum() > 0

    assert set(rec[pv_e].tolist()) == {pve_idx}
    np.testing.assert_allclose(w[pv_e] * tau_ms, 40.0, rtol=1e-6)
    assert set(rnames[i] for i in rec[sst_e].tolist()) == {"gaba_sst"}
    assert set(rnames[i] for i in rec[other_gaba].tolist()) == {"gaba"}

    W, gcols, gtau, grev = cs.lfp_weights(model, rows, ["M"])
    assert ("M", "gaba_pve") in gcols
    idx = gcols.index(("M", "gaba_pve"))
    np.testing.assert_allclose(gtau[idx], tau_ms, rtol=1e-12)
    np.testing.assert_allclose(grev[idx], c0.REV_I_MV, rtol=1e-12)
    assert W[:, idx].sum() > 0


def test_w1_strength_control_and_c1_delay_under_event_delivery():
    jtfne = pytest.importorskip("jaxfne")
    m_w1, _ = _construct_small("m_iso_sst15_wpeM0p5625")
    st_w1 = m_w1.static["adex"]
    rnames_w1 = list(st_w1["receptor_names"])
    assert "gaba_pve" not in rnames_w1
    pre_w1 = np.asarray(st_w1["pre"])
    post_w1 = np.asarray(st_w1["post"])
    rows_w1 = cs.neuron_rows(SMALL_SIZES)
    typ_w1 = np.array([r["cell_type"] for r in rows_w1])
    pv_e_w1 = (typ_w1[pre_w1] == "PV") & (typ_w1[post_w1] == "E")
    assert pv_e_w1.sum() > 0
    np.testing.assert_allclose(np.asarray(st_w1["weight_nS"])[pv_e_w1], 2.8125, rtol=1e-12)
    np.testing.assert_allclose(np.asarray(st_w1["weight_nS"])[pv_e_w1] * c0.TAU_I_MS, 22.5, rtol=1e-12)

    m_ref, rows = _construct_small("m_iso_sst15")
    m_c1, _ = _construct_small("m_iso_sst15_dpveM1p0")
    st_c1 = m_c1.static["adex"]
    pre, post = np.asarray(st_c1["pre"]), np.asarray(st_c1["post"])
    typ = np.array([r["cell_type"] for r in rows])
    pv_e = (typ[pre] == "PV") & (typ[post] == "E")
    d_c1 = np.asarray(st_c1["delay_ms"], dtype=float)
    assert pv_e.sum() > 0 and (~pv_e).sum() > 0
    np.testing.assert_allclose(d_c1[pv_e], 1.0, rtol=1e-12)
    np.testing.assert_allclose(d_c1[~pv_e], 2.0, rtol=1e-12)

    if "edge_delivery" not in getattr(jtfne.RuntimeConfig, "__dataclass_fields__", {}):
        pytest.skip("requires jaxfne 0.5.9 edge_delivery")

    sim = jtfne.Simulation(
        duration_ms=50.0,
        dt_ms=c0.DT_MS,
        poisson_drive=c0.drive_spec(0.07, 0),
        runtime=jtfne.RuntimeConfig(recurrent_backend="edge_list", edge_delivery="event"),
    )
    sp_ref = np.asarray(m_ref.simulate(sim).spikes, dtype=bool)
    sp_c1 = np.asarray(m_c1.simulate(sim).spikes, dtype=bool)
    assert sp_ref.sum() > 0 and sp_c1.sum() > 0
    assert not np.array_equal(sp_ref, sp_c1)

    g_c1, gcols, _, _ = rs._compute_g_nS(sp_c1, m_c1, rows, ["M"], sp_c1.shape[0])
    assert g_c1.shape == (sp_c1.shape[0], len(gcols))
    assert np.isfinite(g_c1).all()

    # Verify exact 1.0 ms (10-step) arrival on pv_e vs 2.0 ms (20-step) on sst_e
    syn_sp = np.zeros((30, len(rows)), dtype=bool)
    pv_idx = next(i for i, r in enumerate(rows) if r["cell_type"] == "PV")
    syn_sp[0, pv_idx] = True
    g_syn, gcols_syn, _, _ = rs._compute_g_nS(syn_sp, m_c1, rows, ["M"], 30)
    gaba_col = gcols_syn.index(("M", "gaba"))
    assert g_syn[9, gaba_col] == 0.0
    assert g_syn[10, gaba_col] > 0.0


@pytest.mark.parametrize(
    "bad",
    [
        "m_iso_pveM0",
        "m_iso_pveMm1",
        "m_iso_pveMnan",
        "m_iso_pveX4p5",
        "m_iso_pveM4p5_pveM3p0",
        "m_iso_dpveM0",
        "m_iso_dpveMm1",
        "m_iso_dpveX1p0",
        "m_iso_dpveM1p0_dpveM2p0",
    ],
)
def test_pve_and_dpve_refusals(bad):
    with pytest.raises(ValueError):
        cs.variant(bad)
