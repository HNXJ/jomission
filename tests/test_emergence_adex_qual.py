"""Qualification tests for spectrum-blind AdEx emergence (forward parity, BPTT, HDP, anti-leakage)."""
from __future__ import annotations

import inspect

import jax
import jax.numpy as jnp
import numpy as np

from jaxfne import emitters_adex as ea
from jomission.laminar import emergence_adex as em


def test_surrogate_forward_parity_with_jaxfne_simulate_adex():
    spec = em.build_independent_column_spec(include_vip=False, n_total=120, seed=7)
    n_steps = 200
    dt_ms = 0.2
    delays = np.full(spec["edge_pre"].size, int(round(em.DELAY_MS / dt_ms)), dtype=np.int32)
    lam = spec["ext_rate_hz_base"] * (dt_ms / 1000.0)
    key = jax.random.PRNGKey(11)

    ref = ea.simulate_adex(
        spec["params"],
        n_steps=n_steps,
        dt_ms=dt_ms,
        edge_pre=spec["edge_pre"],
        edge_post=spec["edge_post"],
        edge_weight_nS=spec["edge_weight_nS"],
        edge_receptor=spec["edge_receptor"],
        edge_delay_steps=delays,
        receptor_reversal_mV=spec["receptor_reversal_mV"],
        receptor_tau_ms=spec["receptor_tau_ms"],
        decay="exp",
        ext_targets=spec["ext_targets"],
        ext_lambda=lam,
        ext_weight_nS=spec["ext_weight_nS"],
        ext_receptor=0,
        ext_delay_steps=int(round(em.DELAY_MS / dt_ms)),
        key=key,
    )
    surr = em.simulate_adex_surrogate(
        spec["params"],
        n_steps=n_steps,
        dt_ms=dt_ms,
        edge_pre=jnp.asarray(spec["edge_pre"]),
        edge_post=jnp.asarray(spec["edge_post"]),
        edge_weight_nS=jnp.asarray(spec["edge_weight_nS"]),
        edge_receptor=jnp.asarray(spec["edge_receptor"]),
        edge_delay_steps=jnp.asarray(delays),
        receptor_reversal_mV=spec["receptor_reversal_mV"],
        receptor_tau_ms=spec["receptor_tau_ms"],
        ext_targets=jnp.asarray(spec["ext_targets"]),
        ext_lambda=lam,
        ext_weight_nS=float(spec["ext_weight_nS"]),
        key=key,
        chunk_steps=100,
    )
    assert np.array_equal(np.asarray(ref["spikes"], dtype=bool), np.asarray(surr["spikes"]) > 0.5)
    assert float(np.max(np.abs(np.asarray(ref["V"]) - np.asarray(surr["V"])))) < 1e-5


def test_bptt_gradients_finite_and_decrease_rate_loss():
    spec = em.build_independent_column_spec(include_vip=False, n_total=120, seed=13)
    dt_ms = 0.2
    n_steps = 400
    discard_steps = 100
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

    def _loss_fn(log_m, k):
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
            chunk_steps=200,
        )
        loss, _ = em.bptt_non_oscillatory_loss(
            out["spikes"], out["V"], log_m, spec["pop_slices"], pop_targets, dt_ms, discard_steps
        )
        return loss

    vg = jax.jit(jax.value_and_grad(_loss_fn))
    log_m = jnp.zeros((len(spec["block_names"]),), dtype=jnp.float32)
    losses = []
    for step in range(4):
        val, grad = vg(log_m, jax.random.PRNGKey(100 + step))
        assert jnp.isfinite(val)
        assert jnp.all(jnp.isfinite(grad))
        assert float(jnp.linalg.norm(grad)) > 0.0
        losses.append(float(val))
        log_m = jnp.clip(log_m - 0.1 * grad, -2.0, 2.0)
    assert losses[-1] < losses[0], f"Expected loss decrease, got {losses}"


def test_hdp_homeostatic_ei_rule_runs_and_preserves_dale():
    rule_name = em.register_homeostatic_ei_hdp_rule()
    assert rule_name == em.HDP_RULE_NAME
    spec = em.build_independent_column_spec(include_vip=True, n_total=140, seed=19)
    dt_ms = 0.2
    n_steps = 500
    delays = np.full(spec["edge_pre"].size, int(round(em.DELAY_MS / dt_ms)), dtype=np.int32)
    is_inh_edge = spec["block_is_inh"][spec["edge_block"]].astype(np.float32)
    plastic_mask = np.ones(spec["edge_pre"].size, dtype=np.float32)
    plastic_mask[:10] = 0.0  # pin first 10 edges to verify plasticity_mask freeze

    out = ea.simulate_adex_hdp_registered(
        spec["params"],
        n_steps=n_steps,
        dt_ms=dt_ms,
        edge_pre=spec["edge_pre"],
        edge_post=spec["edge_post"],
        edge_weight_nS=spec["edge_weight_nS"],
        edge_receptor=spec["edge_receptor"],
        edge_delay_steps=delays,
        receptor_reversal_mV=spec["receptor_reversal_mV"],
        receptor_tau_ms=spec["receptor_tau_ms"],
        decay="exp",
        ext_targets=spec["ext_targets"],
        ext_lambda=spec["ext_rate_hz_base"] * (dt_ms / 1000.0),
        ext_weight_nS=spec["ext_weight_nS"],
        ext_receptor=0,
        ext_delay_steps=int(round(em.DELAY_MS / dt_ms)),
        key=jax.random.PRNGKey(23),
        hdp_rule=rule_name,
        hdp_rule_params={
            "tau_r_ms": 500.0,
            "eta": 5e-4,
            "target_rate_hz": spec["target_rates_hz"],
            "is_inh_edge": is_inh_edge,
        },
        plasticity_mask=plastic_mask,
    )
    wf = np.asarray(out["w_final_nS"])
    assert np.all(np.isfinite(wf))
    assert np.all(wf >= 0.05 - 1e-6) and np.all(wf <= 50.0 + 1e-6)
    assert np.allclose(wf[:10], spec["edge_weight_nS"][:10], atol=1e-6)
    assert not np.allclose(wf[10:], spec["edge_weight_nS"][10:], atol=1e-6)


def test_anti_leakage_training_functions_have_no_spectral_references():
    forbidden = ("welch", "fft", "psd", "proto", "lfp", "spectr")
    for fn in (em.bptt_non_oscillatory_loss, em._homeostatic_ei_step, em.simulate_adex_surrogate):
        src = inspect.getsource(fn).lower()
        for tok in forbidden:
            assert tok not in src, f"Forbidden spectral token {tok!r} found in {fn.__name__}"
