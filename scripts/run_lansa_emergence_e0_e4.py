#!/usr/bin/env python3
"""Run Spectrum-Blind AdEx Emergence Experiment (E0-E4) on GPU with blind post-training evaluation."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import jax
import jax.numpy as jnp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import jomission  # noqa: E402
from jaxfne import emitters_adex as ea  # noqa: E402
from jomission.laminar import emergence_adex as em  # noqa: E402

OUT_DIR = ROOT / "results" / "lansa_emergence"
OUT_JSON = OUT_DIR / "emergence_e0_e4_v2_summary.json"
OUT_FIG = OUT_DIR / "fig_emergence_e0_e4_v2_overview.png"


def safe_grad_clip(grad: np.ndarray, max_norm: float = 0.5) -> tuple[np.ndarray, float, bool]:
    """Compute overflow-safe L2 norm in float64 and clip without float32 squaring overflow."""
    g64 = np.asarray(grad, dtype=np.float64)
    all_finite = bool(np.all(np.isfinite(g64)))
    if not all_finite:
        return np.zeros_like(g64), float("inf"), False
    g_max = float(np.max(np.abs(g64)))
    if g_max == 0.0:
        return g64, 0.0, True
    g_unit = g64 / g_max
    g_norm = g_max * float(np.linalg.norm(g_unit))
    if g_norm > max_norm:
        g_clipped = g_unit * (max_norm / max(float(np.linalg.norm(g_unit)), 1e-12))
        return g_clipped, g_norm, True
    return g64, g_norm, True


def _assert_runtime_provenance() -> None:
    if not str(jomission.__file__).startswith(str(ROOT)):
        raise RuntimeError(f"Provenance error: jomission imported from {jomission.__file__}, expected {ROOT}")
    if jax.default_backend() != "gpu":
        raise RuntimeError(f"Expected GPU backend, got {jax.default_backend()}")


def _train_bptt(
    spec: dict,
    *,
    n_epochs: int = 35,
    dt_ms: float = 0.2,
    train_s: float = 1.0,
    discard_s: float = 0.2,
    lr_start: float = 0.008,
    lr_end: float = 0.001,
    train_seed: int = 1,
) -> tuple[np.ndarray, dict]:
    """Optimize block weight multipliers via BPTT on strictly non-oscillatory physiological loss."""
    n_steps = int(round((train_s * 1000.0) / dt_ms))
    discard_steps = int(round((discard_s * 1000.0) / dt_ms))
    delays = jnp.asarray(np.full(spec["edge_pre"].size, int(round(em.DELAY_MS / dt_ms)), dtype=np.int32))
    lam = spec["ext_rate_hz_base"] * (dt_ms / 1000.0)
    w0 = jnp.asarray(spec["edge_weight_nS"], jnp.float32)
    eblk = jnp.asarray(spec["edge_block"], jnp.int32)
    pre = jnp.asarray(spec["edge_pre"], jnp.int32)
    post = jnp.asarray(spec["edge_post"], jnp.int32)
    rec = jnp.asarray(spec["edge_receptor"], jnp.int32)
    ext_t = jnp.asarray(spec["ext_targets"], jnp.int32)
    ext_w = float(spec["ext_weight_nS"])
    pop_targets = {p: em.INDEPENDENT_RATE_TARGETS_HZ[tuple(p.split("_"))] for p in spec["pop_names"]}

    def _loss_fn(log_m: jax.Array, k: jax.Array):
        w_eff = jnp.clip(w0 * jnp.exp(log_m[eblk]), 0.05, 50.0)
        out = em.simulate_adex_surrogate(
            spec["params"],
            n_steps=n_steps,
            dt_ms=dt_ms,
            edge_pre=pre,
            edge_post=post,
            edge_weight_nS=w_eff,
            edge_receptor=rec,
            edge_delay_steps=delays,
            receptor_reversal_mV=spec["receptor_reversal_mV"],
            receptor_tau_ms=spec["receptor_tau_ms"],
            ext_targets=ext_t,
            ext_lambda=lam,
            ext_weight_nS=ext_w,
            key=k,
            chunk_steps=250,
        )
        return em.bptt_non_oscillatory_loss(
            out["spikes"], out["V"], log_m, spec["pop_slices"], pop_targets, dt_ms, discard_steps
        )

    def _loss_two_keys(log_m: jax.Array, ep_seed: int):
        l1, a1 = _loss_fn(log_m, jax.random.PRNGKey(train_seed * 10000 + ep_seed * 2))
        l2, a2 = _loss_fn(log_m, jax.random.PRNGKey(train_seed * 10000 + ep_seed * 2 + 1))
        return 0.5 * (l1 + l2), {"loss": 0.5 * (l1 + l2), "l_rate": 0.5 * (a1["l_rate"] + a2["l_rate"])}

    vg = jax.jit(jax.value_and_grad(_loss_two_keys, has_aux=True))
    log_m = jnp.zeros((len(spec["block_names"]),), dtype=jnp.float32)
    m = jnp.zeros_like(log_m)
    v = jnp.zeros_like(log_m)

    val_seed = 999
    (init_val_lv, _), _ = vg(log_m, val_seed)
    init_val_loss = float(init_val_lv)
    best_loss = init_val_loss
    best_log_m = np.asarray(log_m).copy()
    history: list[dict] = []
    all_grads_finite = True

    for ep in range(1, n_epochs + 1):
        (loss_val, aux), grad = vg(log_m, ep)
        lv = float(loss_val)

        g_clipped, g_norm_safe, g_finite = safe_grad_clip(np.asarray(grad), max_norm=0.5)
        all_grads_finite = all_grads_finite and g_finite
        grad_j = jnp.asarray(g_clipped, dtype=jnp.float32)

        m = 0.9 * m + 0.1 * grad_j
        v = 0.999 * v + 0.001 * (grad_j ** 2)
        m_hat = m / (1.0 - 0.9 ** ep)
        v_hat = v / (1.0 - 0.999 ** ep)
        frac = float(ep - 1) / float(max(1, n_epochs - 1))
        lr_ep = lr_end + 0.5 * (lr_start - lr_end) * (1.0 + np.cos(np.pi * frac))
        log_m_next = jnp.clip(log_m - lr_ep * m_hat / (jnp.sqrt(v_hat) + 1e-8), -2.2, 2.2)
        delta_lm = float(np.linalg.norm(np.asarray(log_m_next) - np.asarray(log_m)))
        log_m = log_m_next

        # Common-random-numbers validation check every 5 epochs and at final epoch
        if ep % 5 == 0 or ep == n_epochs:
            (vlv, _), _ = vg(log_m, val_seed)
            vlv_f = float(vlv)
            if np.isfinite(vlv_f) and vlv_f < best_loss:
                best_loss = vlv_f
                best_log_m = np.asarray(log_m).copy()

        history.append({
            "epoch": ep,
            "loss": lv,
            "l_rate": float(aux["l_rate"]),
            "g_norm_safe": g_norm_safe,
            "all_finite": g_finite,
            "delta_log_m_norm": delta_lm,
        })

    (final_lv, _), _ = vg(log_m, val_seed)
    final_loss = float(final_lv)
    total_delta = float(np.linalg.norm(best_log_m))
    if not all_grads_finite:
        raise RuntimeError(f"BPTT produced nonfinite gradients (history={history[:3]})")
    if total_delta <= 0.0:
        raise RuntimeError(f"BPTT produced zero weight update (total_delta={total_delta})")
    if not (best_loss < init_val_loss):
        raise RuntimeError(f"BPTT failed to reduce loss: best={best_loss:.4f} vs init={init_val_loss:.4f}")

    w_best = np.clip(spec["edge_weight_nS"] * np.exp(best_log_m[spec["edge_block"]]), 0.05, 50.0)
    return w_best.astype(np.float32), {
        "best_loss": best_loss,
        "init_loss": init_val_loss,
        "final_loss": final_loss,
        "all_grads_finite": all_grads_finite,
        "total_delta_log_m_norm": total_delta,
        "epoch_history": history,
    }


def _train_hdp(
    spec: dict,
    *,
    n_blocks: int = 5,
    block_s: float = 3.0,
    dt_ms: float = 0.2,
    train_seed: int = 1,
) -> tuple[np.ndarray, dict]:
    """Run local homeostatic E/I edge-weight HDP across sequential blocks without spectral objectives."""
    rule_name = em.register_homeostatic_ei_hdp_rule()
    n_steps = int(round((block_s * 1000.0) / dt_ms))
    delays = np.full(spec["edge_pre"].size, int(round(em.DELAY_MS / dt_ms)), dtype=np.int32)
    is_inh_edge = spec["block_is_inh"][spec["edge_block"]].astype(np.float32)
    plastic_mask = np.ones(spec["edge_pre"].size, dtype=np.float32)

    w_curr = spec["edge_weight_nS"].copy()
    for bi in range(n_blocks):
        out = ea.simulate_adex_hdp_registered(
            spec["params"],
            n_steps=n_steps,
            dt_ms=dt_ms,
            edge_pre=spec["edge_pre"],
            edge_post=spec["edge_post"],
            edge_weight_nS=w_curr,
            edge_receptor=spec["edge_receptor"],
            edge_delay_steps=delays,
            receptor_reversal_mV=spec["receptor_reversal_mV"],
            receptor_tau_ms=spec["receptor_tau_ms"],
            decay="exp",
            ext_targets=spec["ext_targets"],
            ext_lambda=spec["ext_rate_hz_base"] * (dt_ms / 1000.0),
            ext_weight_nS=float(spec["ext_weight_nS"]),
            ext_receptor=0,
            ext_delay_steps=int(round(em.DELAY_MS / dt_ms)),
            key=jax.random.PRNGKey(train_seed * 2000 + bi),
            hdp_rule=rule_name,
            hdp_rule_params={
                "tau_r_ms": 300.0,
                "eta": 5.0e-4,
                "target_rate_hz": spec["target_rates_hz"],
                "is_inh_edge": is_inh_edge,
            },
            plasticity_mask=plastic_mask,
        )
        w_curr = np.asarray(out["w_final_nS"], dtype=np.float32)
    return w_curr, {"n_blocks": n_blocks, "total_adapt_s": n_blocks * block_s, "mean_w_nS": float(np.mean(w_curr))}


def _aggregate_seed_evals(evals: list[dict]) -> dict:
    keys_sl = ("r_ab", "r_gm_40_100", "r_gm_50_150", "sup_gamma_adv", "deep_ab_adv")
    pop_names = list(evals[0]["pop_rates_hz"].keys())
    l4_abs_keys = list(evals[0]["l4_absolute_spectra"].keys())
    out = {
        "n_seeds": len(evals),
        "mean_abs_log_rate_err": float(np.mean([e["mean_abs_log_rate_err"] for e in evals])),
        "sync_frac": float(np.mean([e["sync_frac"] for e in evals])),
        "pop_rates_hz_mean": {p: float(np.mean([e["pop_rates_hz"][p] for e in evals])) for p in pop_names},
        "neuronal_sl_mean": {k: float(np.mean([e["neuronal_sl"][k] for e in evals])) for k in keys_sl},
        "neuronal_sl_sd": {k: float(np.std([e["neuronal_sl"][k] for e in evals], ddof=1) if len(evals) > 1 else 0.0) for k in keys_sl},
        "l4_absolute_spectra_mean": {k: float(np.mean([e["l4_absolute_spectra"][k] for e in evals])) for k in l4_abs_keys},
        "l4_absolute_spectra_sd": {k: float(np.std([e["l4_absolute_spectra"][k] for e in evals], ddof=1) if len(evals) > 1 else 0.0) for k in l4_abs_keys},
        "sl_norm_3xf_mean": np.mean(np.stack([np.asarray(e["neuronal_sl"]["sl_norm_3xf"]) for e in evals], axis=0), axis=0).tolist(),
        "freqs_hz": evals[0]["neuronal_sl"]["freqs_hz"],
        "synaptic_proxy_rws_mean": {
            k: float(np.mean([e["synaptic_proxy_rws"][k] for e in evals]))
            for k in ("r_ab", "r_gm_40_100", "r_gm_50_150")
        },
        "physical_lfp_mean": {},
        "per_seed": {
            "mean_abs_log_rate_err": [float(e["mean_abs_log_rate_err"]) for e in evals],
            "sync_frac": [float(e["sync_frac"]) for e in evals],
            "neuronal_sl": [{k: float(e["neuronal_sl"][k]) for k in keys_sl} for e in evals],
            "l4_absolute_spectra": [e["l4_absolute_spectra"] for e in evals],
            "synaptic_proxy_rws": [e["synaptic_proxy_rws"] for e in evals],
            "physical_lfp": [e["physical_lfp"] for e in evals],
        },
    }
    for rname in ("unipolar_inf", "ref_guide_tube_200um", "ref_pia_0um"):
        out["physical_lfp_mean"][rname] = {
            k: float(np.mean([e["physical_lfp"][rname][k] for e in evals]))
            for k in ("r_ab", "r_gm_40_100", "r_gm_50_150")
        }
    return out


def _make_overview_figure(summary: dict) -> None:
    arms = summary["arms"]
    arm_order = [a for a in ("E0", "E1", "E2", "E3", "E4") if a in arms]
    fig, axes = plt.subplots(2, 2, figsize=(11.0, 8.2))
    fig.subplots_adjust(hspace=0.38, wspace=0.30, top=0.90)

    # A: Physiological rate-matching error across E0-E4
    axA = axes[0, 0]
    errs = [arms[a]["baseline"]["mean_abs_log_rate_err"] for a in arm_order]
    cols = ["#78909c", "#1565c0", "#2e7d32", "#0277bd", "#558b2f"][: len(arm_order)]
    axA.bar(arm_order, errs, color=cols, width=0.55)
    axA.axhline(0.5, color="#c62828", ls="--", lw=0.9, label="Convergence threshold (0.5)")
    axA.set_ylabel("Mean |log(r / r*)|")
    axA.set_title("A. Non-oscillatory physiological rate matching", fontweight="bold", fontsize=9.5)
    axA.legend(frameon=False, fontsize=7.5)

    # B: Neuronal SL correlations (alpha/beta and gamma 40-100) across E0-E4
    axB = axes[0, 1]
    x = np.arange(len(arm_order))
    w = 0.28
    rab_n = [arms[a]["baseline"]["neuronal_sl_mean"]["r_ab"] for a in arm_order]
    rgm_n = [arms[a]["baseline"]["neuronal_sl_mean"]["r_gm_40_100"] for a in arm_order]
    rgm_h = [arms[a]["held_out_1p5x"]["neuronal_sl_mean"]["r_gm_40_100"] for a in arm_order]
    axB.bar(x - w, rab_n, width=w, color="#1565c0", label="Neuronal r_αβ (10–30 Hz)")
    axB.bar(x, rgm_n, width=w, color="#ef6c00", label="Neuronal r_γ (40–100 Hz)")
    axB.bar(x + w, rgm_h, width=w, color="#fbc02d", label="Held-out 1.5× r_γ")
    axB.axhline(0.60, color="#111111", ls="--", lw=0.8)
    axB.set_xticks(x)
    axB.set_xticklabels(arm_order)
    axB.set_ylim(-1.0, 1.05)
    axB.set_ylabel("Laminar correlation vs. PROTO")
    axB.set_title("B. Emergent neuronal SL organization (spectrum-blind)", fontweight="bold", fontsize=9.5)
    axB.legend(frameon=False, fontsize=7.0, loc="lower right")

    # C: Neuronal vs Physical LFP SL correlations (unipolar, 200um, pia)
    axC = axes[1, 0]
    rab_u = [arms[a]["baseline"]["physical_lfp_mean"]["unipolar_inf"]["r_ab"] for a in arm_order]
    rab_g = [arms[a]["baseline"]["physical_lfp_mean"]["ref_guide_tube_200um"]["r_ab"] for a in arm_order]
    rab_p = [arms[a]["baseline"]["physical_lfp_mean"]["ref_pia_0um"]["r_ab"] for a in arm_order]
    axC.bar(x - w, rab_u, width=w, color="#78909c", label="LFP Unipolar ∞ r_αβ")
    axC.bar(x, rab_g, width=w, color="#0277bd", label="LFP 200 μm guide r_αβ")
    axC.bar(x + w, rab_p, width=w, color="#c62828", label="LFP 0 μm pia r_αβ")
    axC.axhline(0.60, color="#111111", ls="--", lw=0.8)
    axC.set_xticks(x)
    axC.set_xticklabels(arm_order)
    axC.set_ylim(-1.0, 1.05)
    axC.set_ylabel("Physical LFP r_αβ vs. PROTO")
    axC.set_title("C. Survival under conservation-closed physical LFP", fontweight="bold", fontsize=9.5)
    axC.legend(frameon=False, fontsize=7.0, loc="lower right")

    # D: Herrera-style perturbations on trained arms (E1-E4)
    axD = axes[1, 1]
    trained = [a for a in ("E1", "E2", "E3", "E4") if a in arms]
    p_names = ["pv_silence", "sst_silence", "l4_isolate", "l4_kinetic_swap"]
    p_labels = ["PV silence", "SST silence", "L4 isolate", "L4 τ swap"]
    xp = np.arange(len(p_names))
    bw = 0.18
    for idx_a, a in enumerate(trained):
        base_g = arms[a]["baseline"]["neuronal_sl_mean"]["r_gm_40_100"]
        deltas = [arms[a]["perturbations"][pn]["neuronal_sl_mean"]["r_gm_40_100"] - base_g for pn in p_names]
        axD.bar(xp + (idx_a - 1.5) * bw, deltas, width=bw, label=a)
    axD.axhline(0.0, color="#111111", lw=0.7)
    axD.set_xticks(xp)
    axD.set_xticklabels(p_labels, fontsize=8.0)
    axD.set_ylabel("Δ neuronal r_γ (40–100 Hz)")
    axD.set_title("D. Causal perturbation sensitivity", fontweight="bold", fontsize=9.5)
    axD.legend(frameon=False, fontsize=7.2, ncol=4, loc="upper right")

    fig.suptitle("Spectrum-Blind Emergence Experiment (E0–E4): Physiology, Neuronal SL, and Physical LFP", fontsize=11.0, fontweight="bold")
    fig.savefig(OUT_FIG, dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="Quick 1-seed smoke check")
    parser.add_argument("--arms", nargs="+", default=None, help="Optional subset of arms to run (e.g. E0 E1)")
    args = parser.parse_args()

    _assert_runtime_provenance()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    if args.smoke:
        n_seeds = 1
        bptt_epochs = 18
        hdp_blocks = 4
        n_no_vip, n_vip = 600, 700
        eval_dur_s = 2.5
    else:
        n_seeds = 3
        bptt_epochs = 35
        hdp_blocks = 6
        n_no_vip, n_vip = 1200, 1350
        eval_dur_s = 4.0

    configs = [
        ("E0", False, "none", n_no_vip),
        ("E1", False, "bptt", n_no_vip),
        ("E2", False, "hdp", n_no_vip),
        ("E3", True, "bptt", n_vip),
        ("E4", True, "hdp", n_vip),
    ]
    if args.arms:
        wanted = set(args.arms)
        configs = [c for c in configs if c[0] in wanted]

    arms_out: dict[str, dict] = {}
    dt_0p1_evals: dict[str, list[dict]] = {}
    for arm_name, inc_vip, method, n_tot in configs:
        base_list, held_list = [], []
        pert_lists: dict[str, list[dict]] = {}
        train_diags: list[dict] = []
        for s in range(1, n_seeds + 1):
            spec = em.build_independent_column_spec(include_vip=inc_vip, n_total=n_tot, seed=100 * s + (10 if inc_vip else 0))
            if method == "none":
                w_trained = spec["edge_weight_nS"].copy()
                diag = {"method": "untrained"}
            elif method == "bptt":
                w_trained, diag = _train_bptt(spec, n_epochs=bptt_epochs, train_seed=s)
            else:
                w_trained, diag = _train_hdp(spec, n_blocks=hdp_blocks, train_seed=s)
            train_diags.append(diag)

            # Blind evaluation on unseen RNG seed
            base_eval = em.evaluate_blind_spectra_and_lfp(spec, w_trained, duration_s=eval_dur_s, eval_seed=900 + s)
            held_eval = em.evaluate_blind_spectra_and_lfp(spec, w_trained, duration_s=eval_dur_s, drive_scale=1.5, eval_seed=950 + s)
            base_list.append(base_eval)
            held_list.append(held_eval)

            if arm_name in ("E2", "E4"):
                dt_0p1_evals.setdefault(arm_name, []).append(
                    em.evaluate_blind_spectra_and_lfp(spec, w_trained, dt_ms=0.1, duration_s=eval_dur_s, eval_seed=900 + s)
                )

            if method != "none":
                perts = {
                    "pv_silence": em.evaluate_blind_spectra_and_lfp(spec, w_trained, duration_s=eval_dur_s, eval_seed=900 + s, silenced_ctype="PV"),
                    "sst_silence": em.evaluate_blind_spectra_and_lfp(spec, w_trained, duration_s=eval_dur_s, eval_seed=900 + s, silenced_ctype="SST"),
                    "l4_isolate": em.evaluate_blind_spectra_and_lfp(spec, w_trained, duration_s=eval_dur_s, eval_seed=900 + s, isolate_layer="M"),
                    "l4_kinetic_swap": em.evaluate_blind_spectra_and_lfp(spec, w_trained, duration_s=eval_dur_s, eval_seed=900 + s, l4_kinetic_swap=True),
                }
                if inc_vip:
                    perts["vip_silence"] = em.evaluate_blind_spectra_and_lfp(spec, w_trained, duration_s=eval_dur_s, eval_seed=900 + s, silenced_ctype="VIP")
                for pk, pv in perts.items():
                    pert_lists.setdefault(pk, []).append(pv)

        arms_out[arm_name] = {
            "include_vip": inc_vip,
            "method": method,
            "n_total": n_tot,
            "train_diagnostics": train_diags,
            "baseline": _aggregate_seed_evals(base_list),
            "held_out_1p5x": _aggregate_seed_evals(held_list),
            "perturbations": {pk: _aggregate_seed_evals(pv) for pk, pv in pert_lists.items()},
        }
        print(
            f"[{arm_name}] rate_err={arms_out[arm_name]['baseline']['mean_abs_log_rate_err']:.3f} "
            f"neur_rab={arms_out[arm_name]['baseline']['neuronal_sl_mean']['r_ab']:.3f} "
            f"neur_rgm40={arms_out[arm_name]['baseline']['neuronal_sl_mean']['r_gm_40_100']:.3f} "
            f"lfp200_rab={arms_out[arm_name]['baseline']['physical_lfp_mean']['ref_guide_tube_200um']['r_ab']:.3f}",
            flush=True,
        )

    summary = {
        "schema": "jomission.lansa_emergence.e0_e4.v2",
        "smoke": args.smoke,
        "protocol": "docs/laminar_motif/PROTOCOL_EMERGENCE_SPECTRUM_BLIND_2026-12-10.md",
        "backend": jax.default_backend(),
        "wall_s": float(time.perf_counter() - t0),
        "arms": arms_out,
        "dt_0p1_check": {k: _aggregate_seed_evals(v) for k, v in dt_0p1_evals.items()},
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _make_overview_figure(summary)
    print(f"EMERGENCE_E0_E4_OK wall_s={summary['wall_s']:.2f} json={OUT_JSON}")


if __name__ == "__main__":
    main()
