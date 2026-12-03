"""EPH-1 geometry: source matrix R, field operator e and coupling matrix C (docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md).

Axis z in um, positive toward the pia. Each module m of the T8 reference layout carries four source planes at
z_m + d (d in PLANES_UM): soma, PV dendritic, basal, apical oblique. Channel index = module * 4 + plane.

- R[m, j, r] (dimensionless): extracellular source current on channel m per unit synaptic current I_jr
  = g_jr (E_r - V_j) (pA, positive inward) of E cell j; +1 at the soma plane, -w at each synaptic plane of r
  (a soma share of r merges into the soma plane); 0 for PV and SOM cells and other modules. Each (j, r) column
  sums to 0 over channels (current conservation: what enters at the synapse leaves at the soma).
- e[k, m] (mV/mm per pA): slab-averaged E_axis = -E_z in module k per unit current on channel m, a thin uniform
  disc of radius R_m in an infinite homogeneous conductor of conductivity SIGMA_S_PER_M, potential on axis
  Phi(D) = s / (2 sigma) (sqrt(R^2 + D^2) - |D|), s = Q / (pi R^2); slab mean of E_z = [Phi(a - z) - Phi(b - z)] / h.
- C[j, m] = alpha gL_j[nS] K_eph,c(j)[mm] e[k(j), m] (pA per pA): the feedback current on cell j per unit q_m.

Every value below is the declared point value of the spec (section 4), chosen before any field value; none is tuned.
"""

from __future__ import annotations

import math

import numpy as np

SIGMA_S_PER_M = 0.3
T_UM = 1750.0
N_AREAL_PER_MM2 = 200_000.0  # O'Kusky & Colonnier 1982
LAYER_FRACTION = {"S": 0.28, "M": 0.45, "D": 0.27}
DEPTH_REL_L4 = {"S": -0.4, "M": 0.0, "D": 0.3}  # module somata, caminos_stack layout
SLAB_DEPTH_REL = {"S": (-0.6, -0.175), "M": (-0.175, 0.175), "D": (0.175, 0.4)}  # bins tiled at the half-bin
K_EPH_MM = {"E": 0.12, "PV": 0.0, "SOM": 0.0}  # owner ruling for E; PV/SOM ASSUMED 0 (sensitivity arms)
C_B, C_AP = 0.25, 0.75  # declared vertical projections (bracket midpoints)
PLANE_NAMES = ("soma", "pv_dend", "basal", "apical")
PLANES_UM = (0.0, -C_B * 82.5, -C_B * 82.0, C_AP * 145.0)  # 0, -20.625, -20.5, +108.75
W_SOMA_PV = 0.12
# receptor -> weight per plane (soma, pv_dend, basal, apical); soma entry = 1 - (synaptic share placed at d != 0)
RECEPTOR_PLANES = {
    "ampa": (1.0, 0.0, -0.70, -0.30),
    "gaba": (1.0 - W_SOMA_PV, -(1.0 - W_SOMA_PV), 0.0, 0.0),
    "gaba_sst": (1.0, 0.0, -0.5, -0.5),
}
N_PLANES = len(PLANES_UM)


def z_soma_um(module: str) -> float:
    return -DEPTH_REL_L4[module] * T_UM


def slab_um(module: str) -> tuple[float, float]:
    """(a, b) with a < b in um, pia-positive."""
    lo, hi = SLAB_DEPTH_REL[module]
    return -hi * T_UM, -lo * T_UM


def radius_um(n_cells: int, module: str) -> float:
    """R_m = sqrt(N_m / (pi n_A f_m)), N_m all cells of the module."""
    area_mm2 = n_cells / (N_AREAL_PER_MM2 * LAYER_FRACTION[module])
    return math.sqrt(area_mm2 / math.pi) * 1e3


def disc_phi_V(delta_um: np.ndarray | float, radius: float, q_pA: float = 1.0) -> np.ndarray:
    """On-axis potential (V) of a uniform disc source of q_pA at axial distance delta_um."""
    R = radius * 1e-6
    D = np.asarray(delta_um, dtype=np.float64) * 1e-6
    s = q_pA * 1e-12 / (math.pi * R * R)
    return s / (2.0 * SIGMA_S_PER_M) * (np.sqrt(R * R + D * D) - np.abs(D))


def slab_mean_E_axis(z_disc_um: float, radius: float, a_um: float, b_um: float, q_pA: float = 1.0) -> float:
    """Slab average of E_axis = -E_z (V/m = mV/mm) over a < z < b for a disc at z_disc_um carrying q_pA."""
    mean_Ez = (disc_phi_V(a_um - z_disc_um, radius, q_pA) - disc_phi_V(b_um - z_disc_um, radius, q_pA)) / (
        (b_um - a_um) * 1e-6)
    return float(-mean_Ez)


def channels(modules: tuple[str, ...]) -> list[tuple[str, str]]:
    return [(m, p) for m in modules for p in PLANE_NAMES]


def field_operator(sizes: dict[str, dict[str, int]]) -> np.ndarray:
    """e[k, ch] in mV/mm per pA for observer module k and channel ch = module * 4 + plane."""
    mods = tuple(sizes)
    e = np.zeros((len(mods), len(mods) * N_PLANES))
    for c, (m, p) in enumerate(channels(mods)):
        z = z_soma_um(m) + PLANES_UM[PLANE_NAMES.index(p)]
        rad = radius_um(sum(sizes[m].values()), m)
        for k, obs in enumerate(mods):
            e[k, c] = slab_mean_E_axis(z, rad, *slab_um(obs))
    return e


def source_matrix(rows: list[dict], receptor_names: list[str], modules: tuple[str, ...]) -> np.ndarray:
    """R [M, N, n_r] float32 from the neuron rows (layer = module, cell_type) and the model's receptor order."""
    unknown = [r for r in receptor_names if r not in RECEPTOR_PLANES]
    if unknown:
        raise ValueError(f"receptors {unknown} have no declared planes; EPH-1 needs {sorted(RECEPTOR_PLANES)}")
    N = len(rows)
    R = np.zeros((len(modules) * N_PLANES, N, len(receptor_names)), dtype=np.float32)
    mod_idx = {m: i for i, m in enumerate(modules)}
    for j, row in enumerate(rows):
        if row["cell_type"] != "E":
            continue
        base = mod_idx[row["layer"]] * N_PLANES
        for r, name in enumerate(receptor_names):
            R[base:base + N_PLANES, j, r] = RECEPTOR_PLANES[name]
    return R


def coupling_matrix(rows: list[dict], gL_nS: np.ndarray, e: np.ndarray, modules: tuple[str, ...], alpha: float,
                    k_mm: dict[str, float] | None = None, local_only: bool = False) -> np.ndarray:
    """C [N, M] float32: alpha gL_j K_eph,c(j) e[k(j), :]; local_only zeroes every cross-module entry."""
    k_mm = dict(K_EPH_MM if k_mm is None else k_mm)
    gL = np.asarray(gL_nS, dtype=np.float64)
    C = np.zeros((len(rows), len(modules) * N_PLANES))
    mod_idx = {m: i for i, m in enumerate(modules)}
    for j, row in enumerate(rows):
        kk = k_mm[row["cell_type"]]
        if kk == 0.0:
            continue
        k = mod_idx[row["layer"]]
        C[j] = alpha * gL[j] * kk * e[k]
        if local_only:
            C[j, :k * N_PLANES] = 0.0
            C[j, (k + 1) * N_PLANES:] = 0.0
    return C.astype(np.float32)


MODES = ("record", "closed", "replay")


def source_feedback(cfg: dict, rows: list[dict], receptor_names: list[str], gL_nS: np.ndarray,
                    sizes: dict[str, dict[str, int]]) -> tuple[dict, dict]:
    """(Simulation.source_feedback mapping, JSON record) from an arm config.

    cfg: {"mode": record | closed | replay, "alpha": float (closed, replay), "local_only": bool,
    "k_mm": {"E", "PV", "SOM"} (default K_EPH_MM), "q_replay": path to a [n_steps, M] .npy (replay)}.
    record: R only (alpha = 0 arm, no feedback term). closed: R and C. replay: C and q_replay, R absent.
    """
    mode = cfg.get("mode")
    if mode not in MODES:
        raise ValueError(f"EPH-1 mode {mode!r}: one of {MODES}")
    allowed = {"mode", "alpha", "local_only", "k_mm", "q_replay"}
    extra = set(cfg) - allowed
    if extra:
        raise ValueError(f"EPH-1 config keys {sorted(extra)} not in {sorted(allowed)}")
    mods = tuple(sizes)
    e = field_operator(sizes)
    rec = {"mode": mode, "config": dict(cfg), "channels": [list(c) for c in channels(mods)], "e_mV_per_mm_per_pA": e.tolist(),
           "planes_um": list(PLANES_UM), "sigma_S_per_m": SIGMA_S_PER_M, "T_um": T_UM,
           "radius_um": {m: radius_um(sum(sizes[m].values()), m) for m in mods}}
    sf: dict = {"lag_steps": 1}
    if mode in ("record", "closed"):
        sf["R"] = source_matrix(rows, receptor_names, mods)
    if mode in ("closed", "replay"):
        if "alpha" not in cfg:
            raise ValueError(f"EPH-1 mode {mode!r} needs alpha")
        k_mm = cfg["k_mm"] if "k_mm" in cfg else K_EPH_MM
        if not isinstance(k_mm, dict) or set(k_mm) != set(K_EPH_MM):
            raise ValueError(f"EPH-1 k_mm must give exactly {sorted(K_EPH_MM)}")
        sf["C"] = coupling_matrix(rows, gL_nS, e, mods, float(cfg["alpha"]), k_mm, bool(cfg.get("local_only", False)))
        rec.update(alpha=float(cfg["alpha"]), local_only=bool(cfg.get("local_only", False)), k_mm=dict(k_mm))
    elif any(k in cfg for k in ("alpha", "local_only", "k_mm", "q_replay")):
        raise ValueError("record mode takes no alpha, local_only, k_mm or q_replay")
    if mode == "replay":
        if "q_replay" not in cfg:
            raise ValueError("replay mode needs q_replay")
        sf["q_replay"] = np.load(cfg["q_replay"]).astype(np.float32)
        rec["q_replay"] = str(cfg["q_replay"])
    elif "q_replay" in cfg:
        raise ValueError("q_replay only in replay mode")
    return sf, rec


def e_axis(q: np.ndarray, e: np.ndarray) -> np.ndarray:
    """E_axis per module [n_steps, K] (mV/mm) from recorded q [n_steps, M] (pA)."""
    return np.asarray(q, dtype=np.float64) @ e.T
