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
K_EPH_MM = {"E": 0.12, "PV": 0.0, "SOM": 0.0}  # owner rulings: E 0.12; PV/SOM 0 in the principal sweep (sensitivity arms)
C_B, C_AP = 0.25, 0.75  # declared vertical projections (bracket midpoints)
PLANE_NAMES = ("soma", "pv_dend", "basal", "apical")
PLANES_UM = (0.0, -C_B * 82.5, -C_B * 82.0, C_AP * 145.0)  # 0, -20.625, -20.5, +108.75
W_SOMA_PV = 0.12
MODULES = ("S", "M", "D")
# receptor -> weight per plane (soma, pv_dend, basal, apical); soma entry = 1 - (synaptic share placed at d == 0),
# i.e. the +1 somatic return current merged with any synaptic share on the soma plane (PV: 0.12)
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
    if set(receptor_names) != set(RECEPTOR_PLANES) or len(receptor_names) != len(RECEPTOR_PLANES):
        raise ValueError(f"receptors {receptor_names}: EPH-1 needs exactly {sorted(RECEPTOR_PLANES)} (a layout "
                         "without gaba_sst would place SST currents on the PV plane)")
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
    if gL.shape != (len(rows),) or not np.isfinite(gL).all():
        raise ValueError(f"gL shape {gL.shape} != ({len(rows)},) or non-finite")
    if e.shape != (len(modules), len(modules) * N_PLANES):
        raise ValueError(f"e shape {e.shape} != ({len(modules)}, {len(modules) * N_PLANES})")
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
    if mods != MODULES:
        raise ValueError(f"modules {mods}: EPH-1 declares {MODULES} in that order")
    if not isinstance(cfg.get("local_only", False), bool):
        raise ValueError("EPH-1 local_only must be a JSON boolean")
    if "alpha" in cfg and (isinstance(cfg["alpha"], bool) or not isinstance(cfg["alpha"], (int, float))
                           or not math.isfinite(cfg["alpha"]) or cfg["alpha"] < 0):
        raise ValueError(f"EPH-1 alpha {cfg['alpha']!r}: a finite number >= 0")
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
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
                   for v in k_mm.values()):
            raise ValueError("EPH-1 k_mm values must be finite numbers")
        local = cfg.get("local_only", False)
        sf["C"] = coupling_matrix(rows, gL_nS, e, mods, float(cfg["alpha"]), k_mm, local)
        rec.update(alpha=float(cfg["alpha"]), local_only=local, k_mm=dict(k_mm))
        if local:
            rec["e_effective_mV_per_mm_per_pA"] = local_operator(e).tolist()
    elif any(k in cfg for k in ("alpha", "local_only", "k_mm", "q_replay")):
        raise ValueError("record mode takes no alpha, local_only, k_mm or q_replay")
    if mode == "replay":
        if "q_replay" not in cfg:
            raise ValueError("replay mode needs q_replay")
        qr = np.load(cfg["q_replay"])
        if qr.ndim != 2 or qr.shape[1] != len(mods) * N_PLANES or not np.isfinite(qr).all():
            raise ValueError(f"q_replay shape {qr.shape} (need [n_steps, {len(mods) * N_PLANES}]) or non-finite")
        sf["q_replay"] = qr.astype(np.float32)
        rec["q_replay"] = str(cfg["q_replay"])
    elif "q_replay" in cfg:
        raise ValueError("q_replay only in replay mode")
    return sf, rec


def local_operator(e: np.ndarray) -> np.ndarray:
    """e with every cross-module entry zeroed: the field each module receives in the local-only arm."""
    out = np.zeros_like(e)
    for k in range(e.shape[0]):
        out[k, k * N_PLANES:(k + 1) * N_PLANES] = e[k, k * N_PLANES:(k + 1) * N_PLANES]
    return out


def e_axis(q: np.ndarray, e: np.ndarray, local_only: bool = False) -> np.ndarray:
    """E_axis per module [n_steps, K] (mV/mm) from recorded q [n_steps, M] (pA); local_only uses local_operator(e)."""
    return np.asarray(q, dtype=np.float64) @ (local_operator(e) if local_only else e).T


PULSE_KEYS = {"m", "onsets_ms", "l_ms"}


def _finite_number(v) -> bool:
    return not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v)


def pulse_schedule(cfg: dict, rows: list[dict], drive: dict, n_steps: int, dt_ms: float) -> tuple[np.ndarray, dict]:
    """2-D `rate_schedule_hz` [n_steps, n_targets] for the S E pulse (spec section 5).

    cfg {"m": multiplier > 0, "onsets_ms": [...], "l_ms": L > 0}: every drive target keeps drive["rate_hz"] except the
    S E targets, which carry m x that rate during [onset, onset + L) at each onset (schedule time; the drive delay
    follows). Target order is the drive's: rows whose cell_type is in drive["target_cell_types"], in row order.
    Returns (schedule float64, record)."""
    if set(cfg) != PULSE_KEYS:
        raise ValueError(f"pulse config keys must be exactly {sorted(PULSE_KEYS)}")
    m, l_ms, onsets = cfg["m"], cfg["l_ms"], cfg["onsets_ms"]
    if not (_finite_number(m) and m > 0 and _finite_number(l_ms) and l_ms > 0):
        raise ValueError("pulse m and l_ms must be finite numbers > 0")
    if not isinstance(onsets, list) or not onsets or not all(_finite_number(o) for o in onsets):
        raise ValueError("pulse onsets_ms must be a non-empty list of finite numbers")
    if any(b - a < l_ms for a, b in zip(onsets, onsets[1:])):
        raise ValueError("pulse onsets_ms must increase by at least l_ms (no overlapping pulses)")
    tgt = [j for j, r in enumerate(rows) if r["cell_type"] in drive["target_cell_types"]]
    s_e = np.array([rows[j]["layer"] == "S" and rows[j]["cell_type"] == "E" for j in tgt])
    if not s_e.any():
        raise ValueError("no S E drive targets")
    sched = np.full((n_steps, len(tgt)), float(drive["rate_hz"]))
    n_l = int(round(l_ms / dt_ms))
    for on in onsets:
        k = int(round(on / dt_ms))
        if k < 0 or k + n_l > n_steps:
            raise ValueError(f"pulse at {on} ms does not fit the run")
        sched[k:k + n_l, s_e] *= float(m)
    rec = {"m": float(m), "l_ms": float(l_ms), "onsets_ms": [float(o) for o in onsets], "n_targets": len(tgt),
           "n_S_E_targets": int(s_e.sum())}
    return sched, rec
