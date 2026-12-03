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
