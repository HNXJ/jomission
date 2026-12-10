"""Spectrum-blind AdEx emergence module (E0-E4): independent anatomy, BPTT, HDP, and blind eval."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jax
import jax.numpy as jnp
import numpy as np
from scipy import signal

from jaxfne import emitters_adex as ea
from jaxfne.hdp_rule import (
    HDPRuleContext,
    HDPRuleDescriptor,
    HDPRuleUpdate,
    is_registered_hdp_rule,
    register_hdp_rule,
)

ROOT = Path(__file__).resolve().parents[2]
MACAQUE_TENSOR_PATH = ROOT / "results" / "anatomy" / "macaque_population_tensor.json"
ALLEN_BLOCKS_PATH = ROOT / "docs" / "laminar_motif" / "data" / "allen_v1_blocks.json"
PROTO_PATH = ROOT / "docs" / "laminar_motif" / "data" / "lansa_lfp_Y.json"

LAYERS = ("S", "M", "D")
LAYER_DEPTH_MM = {"S": -0.40, "M": 0.00, "D": 0.30}

# Independent Neuropixels-grounded firing-rate targets (Hz), inside prospective_v2 bands.
INDEPENDENT_RATE_TARGETS_HZ: dict[tuple[str, str], float] = {
    ("S", "E"): 2.0,
    ("S", "PV"): 15.0,
    ("S", "SST"): 6.0,
    ("S", "VIP"): 8.0,
    ("M", "E"): 4.0,
    ("M", "PV"): 18.0,
    ("M", "SST"): 7.0,
    ("M", "VIP"): 6.0,
    ("D", "E"): 5.0,
    ("D", "PV"): 16.0,
    ("D", "SST"): 8.0,
    ("D", "VIP"): 5.0,
}

# Independent Allen multipatch-inspired synaptic decay constants (ms).
SYNAPTIC_TAU_MS = {"AMPA": 2.0, "GABA_PV": 5.0, "GABA_SST": 12.0, "GABA_VIP": 8.0}
SYNAPTIC_REV_MV = {"AMPA": 0.0, "GABA_PV": -80.0, "GABA_SST": -80.0, "GABA_VIP": -80.0}
DELAY_MS = 2.0

HDP_RULE_NAME = "homeostatic_ei_rate_scaling"


def _adex_label(ctype: str) -> str:
    """Map biological class to JaxFNE ADEX_CELL_TYPE_DEFAULTS key (VIP -> adapting SOM)."""
    return {"E": "E", "PV": "PV", "SST": "SOM", "VIP": "SOM"}[ctype]


def _receptor_for_ctype(ctype: str) -> int:
    return {"E": 0, "PV": 1, "SST": 2, "VIP": 3}[ctype]


def _allen_collapse_probs(include_vip: bool) -> dict[tuple[str, str, str, str], float]:
    """Collapse raw Allen V1 EM wiring (A0, no hand edits) into (pre_layer, pre_type, post_layer, post_type)."""
    data = json.loads(ALLEN_BLOCKS_PATH.read_text(encoding="utf-8"))
    pops = data["populations"]

    def _lmap(p: str) -> str:
        raw = p.split("_")[0]
        return {"L1": "S", "L2/3": "S", "L4": "M", "L5": "D", "L6": "D"}[raw]

    def _kmap(p: str) -> str:
        s = p.split("_")[1]
        return {"Exc": "E", "ET": "E", "IT": "E", "NP": "E", "PV": "PV", "SST": "SST", "VIP": "VIP", "Inh": "VIP"}[s]

    valid_types = ("E", "PV", "SST", "VIP") if include_vip else ("E", "PV", "SST")
    num: dict[tuple[str, str, str, str], float] = {}
    den: dict[tuple[str, str, str, str], float] = {}
    for pre in pops:
        kt_pre = _kmap(pre)
        if kt_pre not in valid_types:
            continue
        l_pre = _lmap(pre)
        n_pre = float(data["pops"][pre]["N"])
        for post in pops:
            kt_post = _kmap(post)
            if kt_post not in valid_types:
                continue
            l_post = _lmap(post)
            n_post = float(data["pops"][post]["N"])
            ei = data["pops"][pre]["ei"] + data["pops"][post]["ei"]
            p_raw = float(data["pmax"][pre][post]) * float(data["g"][ei])
            key = (l_pre, kt_pre, l_post, kt_post)
            w = n_pre * n_post
            num[key] = num.get(key, 0.0) + p_raw * w
            den[key] = den.get(key, 0.0) + w

    return {k: (num[k] / den[k] if den[k] > 0 else 0.0) for k in num}


def build_independent_column_spec(
    *,
    include_vip: bool = False,
    n_total: int = 1200,
    seed: int = 1,
) -> dict[str, Any]:
    """Build an independently constrained cortical column from Chen2023 V1 + Allen EM probabilities."""
    rng = np.random.default_rng(int(seed))
    tensor = json.loads(MACAQUE_TENSOR_PATH.read_text(encoding="utf-8"))
    v1 = tensor["areas"]["V1"]["layers_6"]

    ctypes = ("E", "PV", "SST", "VIP") if include_vip else ("E", "PV", "SST")
    layer_groups = {"S": ("L2", "L3"), "M": ("L4",), "D": ("L5", "L6")}

    # Compute exact Chen 2023 V1 layer x cell-type proportions
    pop_weights: dict[tuple[str, str], float] = {}
    for lay, sublays in layer_groups.items():
        for sl in sublays:
            sh = float(v1[sl]["derived_neuronal_share_of_area"])
            simp = v1[sl]["derived_neuronal_simplex"]
            for ct in ctypes:
                pop_weights[(lay, ct)] = pop_weights.get((lay, ct), 0.0) + sh * float(simp[ct])

    tot_w = sum(pop_weights.values())
    counts: dict[tuple[str, str], int] = {}
    for k, w in pop_weights.items():
        counts[k] = max(4, int(round(n_total * (w / tot_w))))
    # Adjust largest population (S, E) so sum == n_total exactly
    diff = int(n_total) - sum(counts.values())
    counts[("S", "E")] = max(4, counts[("S", "E")] + diff)

    labels_adex: list[str] = []
    pop_names: list[str] = []
    pop_slices: dict[str, slice] = {}
    neuron_layer: list[str] = []
    neuron_ctype: list[str] = []
    target_rates = np.zeros(n_total, dtype=np.float32)

    idx = 0
    for lay in LAYERS:
        for ct in ctypes:
            cnt = counts[(lay, ct)]
            pname = f"{lay}_{ct}"
            pop_names.append(pname)
            pop_slices[pname] = slice(idx, idx + cnt)
            labels_adex.extend([_adex_label(ct)] * cnt)
            neuron_layer.extend([lay] * cnt)
            neuron_ctype.extend([ct] * cnt)
            target_rates[idx : idx + cnt] = INDEPENDENT_RATE_TARGETS_HZ[(lay, ct)]
            idx += cnt

    params = ea.make_adex_params(labels_adex)
    em_probs = _allen_collapse_probs(include_vip=include_vip)

    pre_list: list[np.ndarray] = []
    post_list: list[np.ndarray] = []
    w_list: list[np.ndarray] = []
    rec_list: list[np.ndarray] = []
    blk_list: list[np.ndarray] = []
    block_names: list[str] = []
    block_is_inh: list[bool] = []
    block_w0: list[float] = []

    # Scale probabilities slightly for reduced-N column so expected in-degree stays balanced (~20-60 per pop)
    scale_boost = min(3.5, max(1.0, 2500.0 / float(n_total)))
    for b_pre in pop_names:
        l_pre, ct_pre = b_pre.split("_")
        s_pre = pop_slices[b_pre]
        idx_pre = np.arange(s_pre.start, s_pre.stop, dtype=np.int32)
        rec = _receptor_for_ctype(ct_pre)
        is_inh = ct_pre != "E"
        w0 = 0.8 if not is_inh else 2.2
        for b_post in pop_names:
            l_post, ct_post = b_post.split("_")
            s_post = pop_slices[b_post]
            idx_post = np.arange(s_post.start, s_post.stop, dtype=np.int32)
            p_raw = em_probs[(l_pre, ct_pre, l_post, ct_post)]
            # Preserve expected anatomical connectivity under reduced-N scaling without artificial floor
            p_eff = min(0.85, max(0.0, p_raw * scale_boost))
            if p_eff <= 0.0:
                continue
            mat = rng.random((idx_pre.size, idx_post.size)) < p_eff
            if b_pre == b_post:
                np.fill_diagonal(mat, False)
            ii, jj = np.nonzero(mat)
            if ii.size == 0:
                continue
            bid = len(block_names)
            block_names.append(f"{b_pre}->{b_post}")
            block_is_inh.append(is_inh)
            block_w0.append(w0)
            pre_list.append(idx_pre[ii])
            post_list.append(idx_post[jj])
            # Lognormal jitter around w0 (consistent with experimental weight spread)
            wj = w0 * np.exp(0.25 * rng.standard_normal(ii.size))
            w_list.append(wj.astype(np.float32))
            rec_list.append(np.full(ii.size, rec, dtype=np.int32))
            blk_list.append(np.full(ii.size, bid, dtype=np.int32))

    edge_pre = np.concatenate(pre_list)
    edge_post = np.concatenate(post_list)
    edge_weight = np.concatenate(w_list)
    edge_receptor = np.concatenate(rec_list)
    edge_block = np.concatenate(blk_list)

    rec_names = ("AMPA", "GABA_PV", "GABA_SST", "GABA_VIP") if include_vip else ("AMPA", "GABA_PV", "GABA_SST")
    receptor_tau = tuple(SYNAPTIC_TAU_MS[r] for r in rec_names)
    receptor_rev = tuple(SYNAPTIC_REV_MV[r] for r in rec_names)

    # External background drive onto all neurons (scalar weight per JaxFNE simulate_adex contract)
    ext_targets = np.arange(n_total, dtype=np.int32)
    ext_weight = 2.0

    return {
        "include_vip": include_vip,
        "n_total": n_total,
        "seed": seed,
        "pop_names": pop_names,
        "pop_slices": pop_slices,
        "neuron_layer": neuron_layer,
        "neuron_ctype": neuron_ctype,
        "target_rates_hz": target_rates,
        "params": params,
        "edge_pre": edge_pre,
        "edge_post": edge_post,
        "edge_weight_nS": edge_weight,
        "edge_receptor": edge_receptor,
        "edge_block": edge_block,
        "block_names": block_names,
        "block_is_inh": np.asarray(block_is_inh, dtype=bool),
        "block_w0": np.asarray(block_w0, dtype=np.float32),
        "receptor_names": rec_names,
        "receptor_tau_ms": receptor_tau,
        "receptor_reversal_mV": receptor_rev,
        "ext_targets": ext_targets,
        "ext_weight_nS": ext_weight,
        "ext_rate_hz_base": 1200.0,  # ~1200 Hz Poisson * 2.0 nS * tau_AMPA 2ms -> ~4.8 nS (~264 pA, suprathreshold for E/PV)
        "provenance": {
            "laminar_cell_fractions": "Measured macaque V1 Chen et al. (2023) Stereo-seq via macaque_population_tensor.json",
            "connectivity_probabilities": "Transferred mouse V1 EM (Allen) collapsed to E/PV/SST/VIP with scale_boost, p_floor=0.0",
            "synaptic_kinetics_ms": "Transferred mouse/human multipatch (Campagnola et al., 2022)",
            "target_rates_hz": "Transferred mouse V1 Neuropixels-grounded targets (Siegle et al., 2021)",
            "adex_vip_mapping": "Assumed VIP -> adapting SOM AdEx defaults (JaxFNE)",
            "external_drive": "Assumed 1200 Hz * 2.0 nS Poisson background onto all neurons",
        },
    }


def _make_surrogate_spike_fn(beta: float = 10.0, gamma: float = 0.3):
    """Fast-sigmoid surrogate spike function with exact forward step parity."""

    @jax.custom_vjp
    def _spike(u: jax.Array) -> jax.Array:
        return (u >= 0.0).astype(u.dtype)

    def _fwd(u: jax.Array):
        return (u >= 0.0).astype(u.dtype), u

    def _bwd(res, g: jax.Array):
        u = res
        surr = gamma / (1.0 + jnp.abs(beta * u)) ** 2
        return (g * surr,)

    _spike.defvjp(_fwd, _bwd)
    return _spike


def simulate_adex_surrogate(
    params: ea.AdExParams,
    *,
    n_steps: int,
    dt_ms: float,
    edge_pre: jax.Array,
    edge_post: jax.Array,
    edge_weight_nS: jax.Array,
    edge_receptor: jax.Array,
    edge_delay_steps: jax.Array,
    receptor_reversal_mV: tuple[float, ...],
    receptor_tau_ms: tuple[float, ...],
    ext_targets: jax.Array,
    ext_lambda: float,
    ext_weight_nS: jax.Array,
    key: jax.Array,
    decay: str = "exp",
    step_order: str = "default",
    chunk_steps: int = 250,
    surrogate_beta: float = 10.0,
    surrogate_gamma: float = 0.3,
) -> dict[str, jax.Array]:
    """Differentiable AdEx simulation matching jaxfne.emitters_adex.simulate_adex in the forward pass."""
    N = int(params.EL_mV.shape[0])
    R = len(receptor_tau_ms)
    dtype = params.EL_mV.dtype

    pre_j = jnp.asarray(edge_pre, jnp.int32)
    post_j = jnp.asarray(edge_post, jnp.int32)
    seg_j = post_j * R + jnp.asarray(edge_receptor, jnp.int32)
    wmag = jnp.abs(jnp.asarray(edge_weight_nS, dtype))

    d_off = 1 if step_order == "brian2" else 0
    lag_j = jnp.asarray(edge_delay_steps, jnp.int32) + d_off
    d_ext = int(round(DELAY_MS / dt_ms)) + d_off
    L = int(max(int(np.max(np.asarray(edge_delay_steps))) + d_off, d_ext))

    tau = np.asarray(receptor_tau_ms, dtype=np.float64)
    decay_r = np.exp(-dt_ms / tau) if decay == "exp" else 1.0 - dt_ms / tau
    decay_j = jnp.asarray(decay_r, dtype)
    rev_j = jnp.asarray(receptor_reversal_mV, dtype)

    targets_j = jnp.asarray(ext_targets, jnp.int32)
    w_ext_j = jnp.asarray(ext_weight_nS, dtype)
    lam_f = float(ext_lambda)

    v_thr = jnp.where(jnp.isnan(params.Vpeak_mV), params.VT_mV + 5.0 * params.Delta_mV, params.Vpeak_mV)
    is_lif = params.Delta_mV == 0.0
    safe_delta = jnp.where(is_lif, jnp.ones_like(params.Delta_mV), params.Delta_mV)
    n_ref = jnp.round(params.Tref_ms / dt_ms).astype(jnp.int32)
    if step_order == "brian2":
        n_ref = n_ref - jnp.int32(1)
    spike_fn = _make_surrogate_spike_fn(beta=surrogate_beta, gamma=surrogate_gamma)

    def _one_step(carry, _):
        V, w, ref, g, ring, ering, t, rkey = carry
        rkey, ks = jax.random.split(rkey)
        arrived_f = ring[(t - lag_j) % L, pre_j].astype(dtype)
        added = jax.ops.segment_sum(wmag * arrived_f, seg_j, num_segments=N * R).reshape(N, R)
        g = g * decay_j[None, :] + added
        earr = ering[(t - d_ext) % L].astype(dtype)
        g = g.at[targets_j, 0].add(w_ext_j * earr)

        I_tot = jnp.sum(g * (rev_j[None, :] - V[:, None]), axis=1)
        arg = jnp.minimum((V - params.VT_mV) / safe_delta, 20.0)
        exp_c = jnp.where(is_lif, jnp.zeros_like(arg), params.gL_nS * params.Delta_mV * jnp.exp(arg))
        dV = (params.gL_nS * (params.EL_mV - V) + exp_c - w + I_tot) / params.C_pF * dt_ms
        dw_act = (params.a_nS * (V - params.EL_mV) - w) / params.tauw_ms * dt_ms
        dw_ref = (params.a_nS * (params.Vreset_mV - params.EL_mV) - w) / params.tauw_ms * dt_ms

        active = ref <= 0
        v_cand = V + dV
        spk_f = jnp.where(active, spike_fn(v_cand - v_thr), jnp.zeros_like(v_cand))
        spk_b = spk_f > 0.5
        V_new = jnp.where(spk_b, params.Vreset_mV, jnp.where(active, v_cand, params.Vreset_mV))
        w_new = jnp.where(active, w + dw_act + jnp.where(spk_b, params.b_pA, 0.0), w + dw_ref)
        ref_new = jnp.where(spk_b, n_ref, jnp.maximum(ref - 1, 0))

        ring = ring.at[t % L].set(spk_f)
        extc = jax.random.poisson(ks, lam_f, shape=(targets_j.shape[0],)).astype(jnp.int32)
        ering = ering.at[t % L].set(extc)
        return (V_new, w_new, ref_new, g, ring, ering, t + 1, rkey), spk_f

    carry0 = (
        jnp.asarray(params.EL_mV, dtype),
        jnp.zeros((N,), dtype),
        jnp.zeros((N,), jnp.int32),
        jnp.zeros((N, R), dtype),
        jnp.zeros((L, N), dtype),
        jnp.zeros((L, targets_j.shape[0]), jnp.int32),
        jnp.int32(0),
        key,
    )

    if n_steps % chunk_steps == 0 and n_steps > chunk_steps:
        n_chunks = n_steps // chunk_steps

        @jax.checkpoint
        def _chunk_fn(c, _):
            c_out, spks = jax.lax.scan(_one_step, c, None, length=chunk_steps)
            return c_out, spks

        (Vf, wf, reff, gf, _, _, _, _), spk_chunks = jax.lax.scan(_chunk_fn, carry0, None, length=n_chunks)
        spks_all = spk_chunks.reshape(n_steps, N)
    else:
        (Vf, wf, reff, gf, _, _, _, _), spks_all = jax.lax.scan(_one_step, carry0, None, length=n_steps)

    return {"spikes": spks_all, "V": Vf, "w": wf, "ref": reff, "g": gf}


def bptt_non_oscillatory_loss(
    spikes: jax.Array,
    V_final: jax.Array,
    log_block_mult: jax.Array,
    pop_slices: dict[str, slice],
    pop_targets_hz: dict[str, float],
    dt_ms: float,
    discard_steps: int,
) -> tuple[jax.Array, dict[str, jax.Array]]:
    """Strictly non-oscillatory physiological loss: log firing-rate matching + weight + voltage reg."""
    eval_spks = spikes[discard_steps:]
    dur_s = float(eval_spks.shape[0]) * (dt_ms / 1000.0)
    rates_per_neuron = eval_spks.sum(axis=0) / dur_s

    eps = 0.2
    rate_terms = []
    spread_terms = []
    for pname, sl in pop_slices.items():
        r_pop = rates_per_neuron[sl]
        r_mean = r_pop.mean()
        r_tgt = pop_targets_hz[pname]
        rate_terms.append((jnp.log((r_mean + eps) / (r_tgt + eps))) ** 2)
        # Encourage biological CV_rate spread (avoid silent-vs-hyperactive collapse)
        r_std = jnp.sqrt(jnp.var(r_pop) + 1e-4)
        cv_r = r_std / (r_mean + 0.5)
        spread_terms.append((cv_r - 0.5) ** 2)

    l_rate = jnp.mean(jnp.stack(rate_terms))
    l_spread = jnp.mean(jnp.stack(spread_terms))
    l_weight = jnp.mean(log_block_mult ** 2)
    l_volt = jnp.mean(jnp.maximum(0.0, V_final - (-45.0)) ** 2) + jnp.mean(jnp.maximum(0.0, (-85.0) - V_final) ** 2)
    total = l_rate + 0.15 * l_spread + 0.05 * l_weight + 0.01 * l_volt
    return total, {"loss": total, "l_rate": l_rate, "l_spread": l_spread, "l_weight": l_weight}


def _homeostatic_ei_step(ctx: HDPRuleContext) -> HDPRuleUpdate:
    """Local edge-weight homeostatic scaling toward per-neuron target firing rates."""
    p = ctx.rule_params
    dtype = ctx.H.dtype
    tau_r = jnp.asarray(p["tau_r_ms"], dtype=dtype)
    eta = jnp.asarray(p["eta"], dtype=dtype)
    r_tgt = jnp.asarray(p["target_rate_hz"], dtype=dtype)
    is_inh = jnp.asarray(p["is_inh_edge"], dtype=dtype)

    r = ctx.aux
    r_inst = ctx.spikes.astype(dtype) * (1000.0 / ctx.dt)
    d_r = (r_inst - r) / tau_r

    # Normalized postsynaptic rate deviation: positive => firing too fast
    err_post = (r[ctx.post] - r_tgt[ctx.post]) / jnp.maximum(r_tgt[ctx.post], 1.0)
    err_post = jnp.clip(err_post, -2.0, 2.0)
    # Inhibitory edges potentiate when post fires above target; excitatory edges depress
    sign_edge = jnp.where(is_inh > 0.5, 1.0, -1.0)
    dw = eta * sign_edge * err_post * jnp.abs(ctx.w)
    return HDPRuleUpdate(dH=jnp.zeros_like(ctx.H), d_aux=d_r, d_theta={"edge_weight": dw})


def register_homeostatic_ei_hdp_rule() -> str:
    """Register homeostatic_ei_rate_scaling once on jaxfne.hdp_rule."""
    if not is_registered_hdp_rule(HDP_RULE_NAME):
        register_hdp_rule(
            HDPRuleDescriptor(
                name=HDP_RULE_NAME,
                h_coords=("H",),
                theta_targets=("edge_weight",),
                aux_coords=("rate_hz",),
                aux_layout="per_neuron",
                scope="node",
                w_bounds=(0.05, 50.0),
                default_params={
                    "tau_r_ms": 500.0,
                    "eta": 2.5e-4,
                    "target_rate_hz": 5.0,
                    "is_inh_edge": 0.0,
                },
            ),
            _homeostatic_ei_step,
        )
    return HDP_RULE_NAME


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    ac = a - np.mean(a)
    bc = b - np.mean(b)
    den = float(np.sqrt(np.dot(ac, ac) * np.dot(bc, bc)))
    return 0.0 if den == 0.0 else float(np.dot(ac, bc) / den)


def dipole_kernel_at(
    z_eval_mm: np.ndarray,
    z_layers_mm: np.ndarray,
    r0_mm: float = 0.10,
    apical_offset_mm: float = 0.15,
) -> np.ndarray:
    """Evaluate 3-layer somatic-sink / apical-return dipole kernel at arbitrary depths (mm)."""
    z_ev = np.asarray(z_eval_mm, dtype=np.float64)
    z_l = np.asarray(z_layers_mm, dtype=np.float64)
    out = np.zeros((z_ev.size, z_l.size), dtype=np.float64)
    for li, zl in enumerate(z_l):
        out[:, li] = (
            -1.0 / np.sqrt((z_ev - zl) ** 2 + r0_mm ** 2)
            + 1.0 / np.sqrt((z_ev - (zl - apical_offset_mm)) ** 2 + r0_mm ** 2)
        )
    return out


def _compute_l4_absolute_spectra(
    psd_l4: np.ndarray,
    freqs_w: np.ndarray,
) -> dict[str, float]:
    """Compute absolute L4 spectral estimands (band power, peak freq, dB over 1/f)."""
    f_mask = (freqs_w >= 4.0) & (freqs_w <= 150.0)
    fe = freqs_w[f_mask]
    pe = np.maximum(psd_l4[f_mask], 1e-30)
    b_ab = (fe >= 10.0) & (fe <= 30.0)
    b_g40 = (fe >= 40.0) & (fe <= 100.0)
    b_g50 = (fe >= 50.0) & (fe <= 150.0)
    ab_pow = float(np.mean(pe[b_ab]))
    g40_pow = float(np.mean(pe[b_g40]))
    g50_pow = float(np.mean(pe[b_g50]))
    # Fit 1/f background in log10-log10 space over 4-150 Hz
    lx = np.log10(fe)
    ly = np.log10(pe)
    slope, intercept = np.polyfit(lx, ly, 1)
    resid_db = 10.0 * (ly - (slope * lx + intercept))
    b_10_100 = (fe >= 10.0) & (fe <= 100.0)
    return {
        "l4_ab_power": ab_pow,
        "l4_gm40_power": g40_pow,
        "l4_gm50_power": g50_pow,
        "l4_gm40_over_ab_ratio": float(g40_pow / max(ab_pow, 1e-30)),
        "l4_peak_freq_hz": float(fe[int(np.argmax(pe))]),
        "l4_peak_db_over_1overf_10_100": float(np.max(resid_db[b_10_100])),
        "l4_peak_db_over_1overf_40_100": float(np.max(resid_db[b_g40])),
    }


def evaluate_blind_spectra_and_lfp(
    spec: dict[str, Any],
    edge_weight_nS: np.ndarray,
    *,
    dt_ms: float = 0.2,
    duration_s: float = 4.0,
    discard_s: float = 1.0,
    drive_scale: float = 1.0,
    eval_seed: int = 901,
    tau_override_ms: tuple[float, ...] | None = None,
    l4_kinetic_swap: bool = False,
    silenced_ctype: str | None = None,
    isolate_layer: str | None = None,
) -> dict[str, Any]:
    """Post-training frozen-weight evaluation: physiology, Herrera Welch SL motif, and physical LFP."""
    n_steps = int(round((duration_s * 1000.0) / dt_ms))
    discard_steps = int(round((discard_s * 1000.0) / dt_ms))
    params = spec["params"]
    if silenced_ctype is not None or isolate_layer is not None:
        vt = np.asarray(params.VT_mV, dtype=np.float64).copy()
        for i, (lay, ct) in enumerate(zip(spec["neuron_layer"], spec["neuron_ctype"])):
            if silenced_ctype is not None and ct == silenced_ctype:
                vt[i] = 500.0
            if isolate_layer is not None and lay != isolate_layer:
                vt[i] = 500.0
        params = params._replace(VT_mV=jnp.asarray(vt, dtype=params.VT_mV.dtype))

    edge_rec = np.asarray(spec["edge_receptor"], dtype=np.int32).copy()
    tau_ms = list(tau_override_ms) if tau_override_ms is not None else list(spec["receptor_tau_ms"])
    rev_mv = list(spec["receptor_reversal_mV"])
    if l4_kinetic_swap:
        # Swap tau_PV (idx 1) and tau_SST (idx 2) strictly for postsynaptic neurons in L4 ("M")
        idx_pv_m = len(tau_ms)
        idx_sst_m = len(tau_ms) + 1
        tau_ms.extend([float(tau_ms[2]), float(tau_ms[1])])
        rev_mv.extend([float(rev_mv[1]), float(rev_mv[2])])
        post_layers = spec["neuron_layer"]
        edge_post = np.asarray(spec["edge_post"], dtype=np.int32)
        is_post_m = np.asarray([post_layers[p] == "M" for p in edge_post], dtype=bool)
        edge_rec = np.where(is_post_m & (edge_rec == 1), idx_pv_m, edge_rec)
        edge_rec = np.where(is_post_m & (edge_rec == 2), idx_sst_m, edge_rec)

    ext_lam = spec["ext_rate_hz_base"] * drive_scale * (dt_ms / 1000.0)
    out = ea.simulate_adex(
        params,
        n_steps=n_steps,
        dt_ms=dt_ms,
        edge_pre=spec["edge_pre"],
        edge_post=spec["edge_post"],
        edge_weight_nS=edge_weight_nS,
        edge_receptor=edge_rec,
        edge_delay_steps=np.full(spec["edge_pre"].size, int(round(DELAY_MS / dt_ms)), dtype=np.int32),
        receptor_reversal_mV=tuple(rev_mv),
        receptor_tau_ms=tuple(tau_ms),
        decay="exp",
        ext_targets=spec["ext_targets"],
        ext_lambda=ext_lam,
        ext_weight_nS=spec["ext_weight_nS"],
        ext_receptor=0,
        ext_delay_steps=int(round(DELAY_MS / dt_ms)),
        key=jax.random.PRNGKey(int(eval_seed)),
    )
    spks = np.asarray(out["spikes"], dtype=np.float32)[discard_steps:]  # [T, N]
    eval_s = float(spks.shape[0]) * (dt_ms / 1000.0)

    # 1. Physiological metrics
    pop_rates: dict[str, float] = {}
    rate_errs: list[float] = []
    for pname, sl in spec["pop_slices"].items():
        r_hz = float(spks[:, sl].sum() / (eval_s * (sl.stop - sl.start)))
        pop_rates[pname] = r_hz
        lay, ct = pname.split("_")
        r_tgt = INDEPENDENT_RATE_TARGETS_HZ[(lay, ct)]
        rate_errs.append(abs(np.log((r_hz + 0.1) / (r_tgt + 0.1))))

    # Synchrony metric (fraction of steps where >50% of E cells spike)
    e_mask = np.asarray([ct == "E" for ct in spec["neuron_ctype"]], dtype=bool)
    sync_frac = float(np.mean(spks[:, e_mask].mean(axis=1) > 0.5))

    # 2. Neuronal population firing-rate spectra (Herrera 2026: 2 ms bins, nperseg=500, scaling="spectrum")
    bin_steps = max(1, int(round(2.0 / dt_ms)))
    n_bins = (spks.shape[0] // bin_steps) * bin_steps
    spks_2ms = spks[:n_bins].reshape(-1, bin_steps, spks.shape[1]).sum(axis=1)  # counts in 2ms

    layer_psd: list[np.ndarray] = []
    freqs_w: np.ndarray | None = None
    for lay in LAYERS:
        l_mask = np.asarray([ln == lay for ln in spec["neuron_layer"]], dtype=bool)
        # Population rate (spikes/s) in each 2ms bin
        rate_ts = spks_2ms[:, l_mask].sum(axis=1) / 0.002
        fw, psd = signal.welch(rate_ts, fs=500.0, nperseg=min(500, rate_ts.size), scaling="spectrum")
        freqs_w = fw
        layer_psd.append(psd)
    assert freqs_w is not None
    psd_3xf = np.stack(layer_psd, axis=0)  # [3, F]
    sl_norm_3xf = psd_3xf / np.maximum(psd_3xf.max(axis=0, keepdims=True), 1e-30)

    # Interpolate empirical PROTO onto the 3 layers (-0.4, 0.0, +0.3 mm) and matching freqs
    yd = json.loads(PROTO_PATH.read_text(encoding="utf-8"))
    proto_depths = np.asarray(yd["axes"]["bin_center_rel_L4"], dtype=float)
    proto_freqs = np.asarray(yd["axes"]["freq_hz"], dtype=float)
    proto_21x150 = np.asarray(yd["Y"], dtype=float).mean(axis=2)
    d_idxs = [int(np.argmin(np.abs(proto_depths - LAYER_DEPTH_MM[l]))) for l in LAYERS]
    proto_3x150 = proto_21x150[d_idxs, :]

    f_mask_150 = (freqs_w >= 4.0) & (freqs_w <= 150.0)
    f_eval = freqs_w[f_mask_150]
    proto_3xf = np.stack([np.interp(f_eval, proto_freqs, proto_3x150[li]) for li in range(3)], axis=0)
    sl_eval = sl_norm_3xf[:, f_mask_150]

    b_ab = (f_eval >= 10.0) & (f_eval <= 30.0)
    b_gm40 = (f_eval >= 40.0) & (f_eval <= 100.0)
    b_gm50 = (f_eval >= 50.0) & (f_eval <= 150.0)

    r_ab_neur = _pearson(sl_eval[:, b_ab].mean(axis=1), proto_3xf[:, b_ab].mean(axis=1))
    r_gm40_neur = _pearson(sl_eval[:, b_gm40].mean(axis=1), proto_3xf[:, b_gm40].mean(axis=1))
    r_gm50_neur = _pearson(sl_eval[:, b_gm50].mean(axis=1), proto_3xf[:, b_gm50].mean(axis=1))

    # Neuronal SL motif gap: superficial gamma (S - D in 40-100 Hz) and deep alpha/beta (D - S in 10-30 Hz)
    sup_gm_adv = float(sl_eval[0, b_gm40].mean() - sl_eval[2, b_gm40].mean())
    deep_ab_adv = float(sl_eval[2, b_ab].mean() - sl_eval[0, b_ab].mean())

    # 3. Local synaptic-proxy (RWS) readout: Gaussian spread sigma=0.15 mm without return currents or referencing
    exc_rates_3 = np.stack(
        [spks_2ms[:, np.asarray([(ln == l and ct == "E") for ln, ct in zip(spec["neuron_layer"], spec["neuron_ctype"])])].sum(axis=1) / 0.002 for l in LAYERS],
        axis=0,
    )
    z_contacts = proto_depths  # 21 contacts in mm
    z_layers = np.array([-0.40, 0.00, 0.30])
    K_rws = np.exp(-((z_contacts[:, None] - z_layers[None, :]) ** 2) / (2.0 * 0.15 ** 2))
    phi_rws = K_rws @ exc_rates_3
    f_rws, psd_rws = signal.welch(phi_rws, fs=500.0, nperseg=min(500, phi_rws.shape[1]), scaling="spectrum", axis=1)
    fm_rws = (f_rws >= 4.0) & (f_rws <= 150.0)
    fe_rws = f_rws[fm_rws]
    p_rws_norm = psd_rws[:, fm_rws] / np.maximum(psd_rws[:, fm_rws].max(axis=0, keepdims=True), 1e-30)
    pr_rws = np.stack([np.interp(fe_rws, proto_freqs, proto_21x150[ci]) for ci in range(21)], axis=0)
    rws_metrics = {
        "r_ab": _pearson(p_rws_norm[:, (fe_rws >= 10.0) & (fe_rws <= 30.0)].mean(axis=1), pr_rws[:, (fe_rws >= 10.0) & (fe_rws <= 30.0)].mean(axis=1)),
        "r_gm_40_100": _pearson(p_rws_norm[:, (fe_rws >= 40.0) & (fe_rws <= 100.0)].mean(axis=1), pr_rws[:, (fe_rws >= 40.0) & (fe_rws <= 100.0)].mean(axis=1)),
        "r_gm_50_150": _pearson(p_rws_norm[:, (fe_rws >= 50.0) & (fe_rws <= 150.0)].mean(axis=1), pr_rws[:, (fe_rws >= 50.0) & (fe_rws <= 150.0)].mean(axis=1)),
    }

    # 4. Conservation-closed physical LFP projection of excitatory population rates via 3-layer dipole
    # Guide tube 200 um sits at z = z_pia - 0.20 mm = -0.80 mm (200 um above pia, NOT inside L2/3).
    assert abs(float(z_contacts[0]) - (-0.60)) < 1e-12, f"Expected pia contact at -0.60 mm, got {z_contacts[0]}"
    K_unip = dipole_kernel_at(z_contacts, z_layers, r0_mm=0.10, apical_offset_mm=0.15)
    K_ref_gt200 = dipole_kernel_at(np.array([-0.80]), z_layers, r0_mm=0.10, apical_offset_mm=0.15)
    K_ref_pia0 = dipole_kernel_at(np.array([-0.60]), z_layers, r0_mm=0.10, apical_offset_mm=0.15)

    lfp_refs = {
        "unipolar_inf": K_unip,
        "ref_guide_tube_200um": K_unip - K_ref_gt200,
        "ref_pia_0um": K_unip - K_ref_pia0,
    }
    lfp_metrics: dict[str, dict[str, float]] = {}
    for rname, K_r in lfp_refs.items():
        phi_21xt = K_r @ exc_rates_3  # [21, T_bins]
        f_lfp, psd_21xf = signal.welch(phi_21xt, fs=500.0, nperseg=min(500, phi_21xt.shape[1]), scaling="spectrum", axis=1)
        fm = (f_lfp >= 4.0) & (f_lfp <= 150.0)
        fe = f_lfp[fm]
        p_norm = psd_21xf[:, fm] / np.maximum(psd_21xf[:, fm].max(axis=0, keepdims=True), 1e-30)
        pr_21xf = np.stack([np.interp(fe, proto_freqs, proto_21x150[ci]) for ci in range(21)], axis=0)
        ba = (fe >= 10.0) & (fe <= 30.0)
        bg40 = (fe >= 40.0) & (fe <= 100.0)
        bg50 = (fe >= 50.0) & (fe <= 150.0)
        lfp_metrics[rname] = {
            "r_ab": _pearson(p_norm[:, ba].mean(axis=1), pr_21xf[:, ba].mean(axis=1)),
            "r_gm_40_100": _pearson(p_norm[:, bg40].mean(axis=1), pr_21xf[:, bg40].mean(axis=1)),
            "r_gm_50_150": _pearson(p_norm[:, bg50].mean(axis=1), pr_21xf[:, bg50].mean(axis=1)),
        }

    return {
        "pop_rates_hz": pop_rates,
        "mean_abs_log_rate_err": float(np.mean(rate_errs)),
        "sync_frac": sync_frac,
        "neuronal_sl": {
            "r_ab": float(r_ab_neur),
            "r_gm_40_100": float(r_gm40_neur),
            "r_gm_50_150": float(r_gm50_neur),
            "sup_gamma_adv": sup_gm_adv,
            "deep_ab_adv": deep_ab_adv,
            "freqs_hz": f_eval.tolist(),
            "sl_norm_3xf": sl_eval.tolist(),
            "psd_3xf": psd_3xf[:, f_mask_150].tolist(),
        },
        "l4_absolute_spectra": _compute_l4_absolute_spectra(psd_3xf[1], freqs_w),
        "synaptic_proxy_rws": rws_metrics,
        "physical_lfp": lfp_metrics,
    }
