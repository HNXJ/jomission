"""EPH-1 geometry: analytic source-receiver fixture, signs, conservation, uniform-Phi invariance, spec values."""
import math

import numpy as np
import pytest

from jomission.laminar import eph1

REF_SIZES = {"S": {"E": 5785, "PV": 868, "SOM": 217}, "M": {"E": 3668, "PV": 344, "SOM": 344},
             "D": {"E": 2547, "PV": 159, "SOM": 319}}  # t8b_ref_n4000_s1_T8.json "sizes"


def _rows(sizes):
    rows = []
    for m in sizes:
        for t in ("E", "PV", "SOM"):
            rows += [{"layer": m, "cell_type": t}] * sizes[m][t]
    return rows


def test_disc_potential_matches_quadrature_of_point_sources():
    R, q = 150.0, 3.0  # um, pA
    s = q * 1e-12 / (math.pi * (R * 1e-6) ** 2)
    rho = np.linspace(0, R * 1e-6, 200001)
    for D in (0.0, 20.0, 150.0, 900.0):
        Dm = D * 1e-6
        integrand = s * 2 * math.pi * rho / (4 * math.pi * eph1.SIGMA_S_PER_M * np.sqrt(rho ** 2 + Dm ** 2 + 1e-30))
        quad = np.trapezoid(integrand, rho)
        assert eph1.disc_phi_V(D, R, q) == pytest.approx(quad, rel=1e-4)


def test_far_field_is_point_source():
    R, q, D = 100.0, 1.0, 20000.0
    h = 1.0
    Ez = -(eph1.disc_phi_V(D + h, R, q) - eph1.disc_phi_V(D - h, R, q)) / (2 * h * 1e-6)
    point = q * 1e-12 / (4 * math.pi * eph1.SIGMA_S_PER_M * (D * 1e-6) ** 2)
    assert Ez == pytest.approx(point, rel=1e-3)


def test_slab_mean_matches_numeric_average_and_sign():
    R, z_disc, a, b = 130.0, 500.0, -300.0, 300.0  # positive source disc above the slab
    z = np.linspace(a, b, 600001)
    dz = 1e-3
    Ez = -(eph1.disc_phi_V(z + dz - z_disc, R) - eph1.disc_phi_V(z - dz - z_disc, R)) / (2 * dz * 1e-6)
    assert eph1.slab_mean_E_axis(z_disc, R, a, b) == pytest.approx(-Ez.mean(), rel=1e-4)
    # source above: field points down (E_z < 0), E_axis = -E_z > 0, which depolarizes the soma (spec section 1)
    assert eph1.slab_mean_E_axis(z_disc, R, a, b) > 0
    assert eph1.slab_mean_E_axis(-z_disc, R, a, b) < 0  # source below: opposite sign


def test_uniform_potential_offset_leaves_operator_unchanged(monkeypatch):
    e0 = eph1.field_operator(REF_SIZES)
    orig = eph1.disc_phi_V
    off = 2.5 * float(orig(0.0, 150.0))  # same scale as the potentials, so float64 keeps the differences
    monkeypatch.setattr(eph1, "disc_phi_V", lambda d, r, q=1.0: orig(d, r, q) + off)
    np.testing.assert_allclose(eph1.field_operator(REF_SIZES), e0, rtol=1e-8, atol=0)


def test_operator_changes_with_geometry_known_positive(monkeypatch):
    e0 = eph1.field_operator(REF_SIZES)
    monkeypatch.setattr(eph1, "SIGMA_S_PER_M", 0.6)
    np.testing.assert_allclose(eph1.field_operator(REF_SIZES), e0 / 2, rtol=1e-12)


def test_spec_geometry_values():
    assert {m: round(eph1.radius_um(sum(REF_SIZES[m].values()), m)) for m in "SMD"} == {"S": 198, "M": 124, "D": 134}
    assert {m: eph1.z_soma_um(m) for m in "SMD"} == {"S": 700.0, "M": 0.0, "D": -525.0}
    assert eph1.slab_um("S") == pytest.approx((306.25, 1050.0))
    assert eph1.slab_um("M") == pytest.approx((-306.25, 306.25))
    assert eph1.slab_um("D") == pytest.approx((-700.0, -306.25))
    w = eph1.RECEPTOR_PLANES["ampa"]
    moment = sum(Ri * di for Ri, di in zip(w, eph1.PLANES_UM))  # R holds -w on synaptic planes: -sum w d
    assert moment == pytest.approx(-18.275)  # spec section 4: -18.3 um
    assert eph1.PLANES_UM == pytest.approx((0.0, -20.625, -20.5, 108.75))


def test_source_matrix_conserves_current_and_skips_interneurons():
    sizes = {"S": {"E": 3, "PV": 2, "SOM": 1}, "M": {"E": 2, "PV": 1, "SOM": 1}}
    rows = _rows(sizes)
    rn = ["ampa", "gaba", "gaba_sst"]
    R = eph1.source_matrix(rows, rn, tuple(sizes))
    assert R.shape == (8, len(rows), 3)
    np.testing.assert_array_equal(R.sum(axis=0), 0.0)  # every (cell, receptor) column sums to zero
    for j, row in enumerate(rows):
        nz = np.flatnonzero(np.abs(R[:, j, :]).sum(axis=1))
        if row["cell_type"] != "E":
            assert nz.size == 0
        else:
            k = tuple(sizes).index(row["layer"])
            assert set(nz) <= set(range(4 * k, 4 * k + 4)) and nz.size > 0
    assert R[0, 0, 0] == 1.0 and R[2, 0, 0] == pytest.approx(-0.70) and R[3, 0, 0] == pytest.approx(-0.30)
    assert R[0, 0, 1] == pytest.approx(0.88) and R[1, 0, 1] == pytest.approx(-0.88)


def test_source_matrix_refuses_undeclared_receptor():
    with pytest.raises(ValueError, match="no declared planes"):
        eph1.source_matrix(_rows({"S": {"E": 1, "PV": 0, "SOM": 0}}), ["ampa", "nmda"], ("S",))


def test_coupling_matrix_units_local_only_and_interneurons():
    sizes = {"S": {"E": 1, "PV": 1, "SOM": 1}, "M": {"E": 1, "PV": 1, "SOM": 1}}
    rows = _rows(sizes)
    e = np.arange(16, dtype=float).reshape(2, 8) + 1.0
    gL = np.full(len(rows), 10.0)
    C = eph1.coupling_matrix(rows, gL, e, tuple(sizes), alpha=1.0)
    np.testing.assert_allclose(C[0], 10.0 * 0.12 * e[0], rtol=1e-6)  # nS x mm x mV/mm per pA
    np.testing.assert_allclose(C[3], 10.0 * 0.12 * e[1], rtol=1e-6)
    assert not C[[1, 2, 4, 5]].any()  # PV and SOM: K = 0
    Cl = eph1.coupling_matrix(rows, gL, e, tuple(sizes), alpha=1.0, local_only=True)
    assert not Cl[0, 4:].any() and not Cl[3, :4].any()
    np.testing.assert_array_equal(Cl[0, :4], C[0, :4])
    np.testing.assert_array_equal(Cl[3, 4:], C[3, 4:])
    C0 = eph1.coupling_matrix(rows, gL, e, tuple(sizes), alpha=0.0)
    assert not C0.any()
    Ck = eph1.coupling_matrix(rows, gL, e, tuple(sizes), alpha=1.0, k_mm={"E": 0.12, "PV": 0.14, "SOM": 0.14})
    np.testing.assert_allclose(Ck[1], 10.0 * 0.14 * e[0], rtol=1e-6)


def test_declared_constants_pinned():
    # spec rev 8 section 4 and owner rulings; each change needs a new spec revision
    assert eph1.SIGMA_S_PER_M == 0.3 and eph1.T_UM == 1750.0 and eph1.N_AREAL_PER_MM2 == 200_000.0
    assert eph1.LAYER_FRACTION == {"S": 0.28, "M": 0.45, "D": 0.27}
    assert eph1.K_EPH_MM == {"E": 0.12, "PV": 0.0, "SOM": 0.0}
    assert eph1.RECEPTOR_PLANES == {"ampa": (1.0, 0.0, -0.70, -0.30), "gaba": (0.88, -0.88, 0.0, 0.0),
                                    "gaba_sst": (1.0, 0.0, -0.5, -0.5)}
    assert eph1.PLANE_NAMES == ("soma", "pv_dend", "basal", "apical")


def test_channel_order_is_module_major():
    e = eph1.field_operator(REF_SIZES)
    for k, m in enumerate("SMD"):
        rad = eph1.radius_um(sum(REF_SIZES[m].values()), m)
        for p, d in enumerate(eph1.PLANES_UM):
            for o, obs in enumerate("SMD"):
                assert e[o, 4 * k + p] == eph1.slab_mean_E_axis(eph1.z_soma_um(m) + d, rad, *eph1.slab_um(obs))
    assert eph1.channels(("S", "M"))[:5] == [("S", "soma"), ("S", "pv_dend"), ("S", "basal"), ("S", "apical"),
                                             ("M", "soma")]


def test_source_matrix_receptor_columns_follow_model_order():
    R = eph1.source_matrix(_rows({"S": {"E": 1, "PV": 0, "SOM": 0}}), ["gaba_sst", "ampa", "gaba"], ("S",))
    np.testing.assert_allclose(R[:, 0, 0], (1.0, 0.0, -0.5, -0.5))
    np.testing.assert_allclose(R[:, 0, 1], (1.0, 0.0, -0.70, -0.30))
    np.testing.assert_allclose(R[:, 0, 2], (0.88, -0.88, 0.0, 0.0))


SF_SIZES = {"S": {"E": 2, "PV": 1, "SOM": 1}, "M": {"E": 1, "PV": 1, "SOM": 1}, "D": {"E": 1, "PV": 1, "SOM": 1}}


def _sf(cfg):
    rows = _rows(SF_SIZES)
    return eph1.source_feedback(cfg, rows, ["ampa", "gaba", "gaba_sst"], np.full(len(rows), 10.0), SF_SIZES)


def test_source_feedback_modes(tmp_path):
    sf, rec = _sf({"mode": "record"})
    assert set(sf) == {"lag_steps", "R"} and sf["lag_steps"] == 1 and rec["config"] == {"mode": "record"}
    sf, rec = _sf({"mode": "closed", "alpha": 1.0})
    assert set(sf) == {"lag_steps", "R", "C"} and rec["k_mm"] == eph1.K_EPH_MM
    np.testing.assert_allclose(sf["C"][0], 10.0 * 0.12 * np.asarray(rec["e_mV_per_mm_per_pA"])[0], rtol=1e-6)
    q = tmp_path / "q.npy"
    np.save(q, np.ones((5, 12)))
    sf, rec = _sf({"mode": "replay", "alpha": 1.0, "q_replay": str(q)})
    assert set(sf) == {"lag_steps", "C", "q_replay"} and sf["q_replay"].dtype == np.float32
    sf, rec = _sf({"mode": "closed", "alpha": 1.0, "local_only": True})
    el = np.asarray(rec["e_effective_mV_per_mm_per_pA"])
    assert not el[0, 4:].any() and not el[1, :4].any() and not el[1, 8:].any() and not el[2, :8].any()
    np.testing.assert_array_equal(el[1, 4:8], np.asarray(rec["e_mV_per_mm_per_pA"])[1, 4:8])


def test_e_axis_local_only_uses_own_module_channels():
    e = eph1.field_operator(REF_SIZES)
    q = np.zeros((1, 12))
    q[0, 0] = 1.0  # unit source on the S soma plane
    assert eph1.e_axis(q, e)[0, 1] == e[1, 0] != 0  # M sees S in the full operator
    assert eph1.e_axis(q, e, local_only=True)[0, 1] == 0  # and not in the local-only arm
    assert eph1.e_axis(q, e, local_only=True)[0, 0] == e[0, 0]


def test_source_matrix_refuses_missing_receptor():
    with pytest.raises(ValueError, match="exactly"):
        eph1.source_matrix(_rows({"S": {"E": 1, "PV": 0, "SOM": 0}}), ["ampa", "gaba"], ("S",))


@pytest.mark.parametrize("cfg, msg", [
    ({"mode": "open"}, "mode"),
    ({"mode": "record", "extra": 1}, "keys"),
    ({"mode": "record", "alpha": 0.0}, "record mode"),
    ({"mode": "closed"}, "needs alpha"),
    ({"mode": "replay", "alpha": 1.0}, "needs q_replay"),
    ({"mode": "closed", "alpha": 1.0, "q_replay": "x.npy"}, "only in replay"),
    ({"mode": "closed", "alpha": 1.0, "k_mm": {}}, "k_mm"),
    ({"mode": "closed", "alpha": 1.0, "k_mm": {"E": 0.12}}, "k_mm"),
    ({"mode": "closed", "alpha": 1.0, "k_mm": {"E": "0.12", "PV": 0, "SOM": 0}}, "k_mm"),
    ({"mode": "closed", "alpha": 1.0, "local_only": "false"}, "boolean"),
    ({"mode": "closed", "alpha": float("nan")}, "alpha"),
    ({"mode": "closed", "alpha": -1.0}, "alpha"),
    ({"mode": "closed", "alpha": True}, "alpha"),
])
def test_source_feedback_refusals(cfg, msg):
    with pytest.raises(ValueError, match=msg):
        _sf(cfg)


_DRIVE = {"rate_hz": 4.0, "target_cell_types": ["E", "PV"]}


def test_pulse_schedule_targets_and_windows():
    sizes = {"S": {"E": 3, "PV": 2, "SOM": 1}, "M": {"E": 2, "PV": 1, "SOM": 1}}
    rows = _rows(sizes)
    cfg = {"m": 1.5, "onsets_ms": [1.0, 3.0], "l_ms": 0.5}
    sched, rec = eph1.pulse_schedule(cfg, rows, _DRIVE, 50, 0.1)
    assert sched.shape == (50, 8) and rec["n_targets"] == 8 and rec["n_S_E_targets"] == 3  # SOM not a target
    pulsed = np.zeros((50, 8), dtype=bool)
    for k in (10, 30):
        pulsed[k:k + 5, :3] = True  # S E are the first 3 targets in row order
    assert np.all(sched[pulsed] == 6.0) and np.all(sched[~pulsed] == 4.0)
    flat, _ = eph1.pulse_schedule({**cfg, "m": 1.0}, rows, _DRIVE, 50, 0.1)
    assert np.all(flat == 4.0)


def test_pulse_schedule_target_index_differs_from_row_index():
    # rows M E 0-1, M PV 2, M SOM 3, S E 4-6, S PV 7-8; targets M E 0-1, M PV 2, S E 3-5, S PV 6-7
    rows = _rows({"M": {"E": 2, "PV": 1, "SOM": 1}, "S": {"E": 3, "PV": 2, "SOM": 1}})
    sched, rec = eph1.pulse_schedule({"m": 2.0, "onsets_ms": [1.0], "l_ms": 0.5}, rows, _DRIVE, 50, 0.1)
    assert sched.shape == (50, 8) and rec["n_S_E_targets"] == 3
    assert np.all(sched[10:15, 3:6] == 8.0)
    assert np.all(sched[10:15, [0, 1, 2, 6, 7]] == 4.0) and np.all(sched[:10] == 4.0) and np.all(sched[15:] == 4.0)


@pytest.mark.parametrize("cfg", [
    {"m": 1.5, "onsets_ms": [1.0]},
    {"m": 0.0, "onsets_ms": [1.0], "l_ms": 0.5},
    {"m": float("nan"), "onsets_ms": [1.0], "l_ms": 0.5},
    {"m": True, "onsets_ms": [1.0], "l_ms": 0.5},
    {"m": 1.5, "onsets_ms": [], "l_ms": 0.5},
    {"m": 1.5, "onsets_ms": [4.8], "l_ms": 0.5},
    {"m": 1.5, "onsets_ms": [-1.0], "l_ms": 0.5},
    {"m": 1.5, "onsets_ms": [1.0, 1.3], "l_ms": 0.5},  # overlapping pulses would compound m
    {"m": 1.5, "onsets_ms": [2.0, 1.0], "l_ms": 0.5},  # unsorted
])
def test_pulse_schedule_refusals(cfg):
    with pytest.raises(ValueError):
        eph1.pulse_schedule(cfg, _rows({"S": {"E": 2, "PV": 1, "SOM": 1}}), _DRIVE, 50, 0.1)
