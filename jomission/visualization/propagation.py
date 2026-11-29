"""Simulation-grounded synaptic event animation.

Markers represent scheduled synaptic arrivals, NOT literal charge transport.
No simulation is executed here: inputs must be recorded JaxFNE trajectories.
"""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go


def event_positions(spikes, pre, post, delay_steps, positions, frame_step,
                    *, max_events=1200):
    """Return in-flight marker coordinates at a discrete simulation step.

    spikes[t, i] is the recorded presynaptic spike indicator; an event emitted
    at t arrives at t + delay_steps[e]. Delay 0 is instantaneous at its target.
    """
    spikes = np.asarray(spikes)
    pre = np.asarray(pre, dtype=int)
    post = np.asarray(post, dtype=int)
    delay = np.asarray(delay_steps, dtype=int)
    pos = np.asarray(positions, dtype=float)
    if spikes.ndim != 2 or pos.shape != (spikes.shape[1], 3):
        raise ValueError("spikes must be (time, neurons); positions (neurons, 3)")
    if pre.shape != post.shape or pre.shape != delay.shape:
        raise ValueError("edge arrays must have identical shape")
    if np.any(delay < 0) or np.any(pre < 0) or np.any(post < 0):
        raise ValueError("negative delay or neuron index")
    if np.any(pre >= spikes.shape[1]) or np.any(post >= spikes.shape[1]):
        raise ValueError("edge index outside neuron table")
    if not 0 <= frame_step < spikes.shape[0] or max_events < 1:
        raise ValueError("invalid frame step or event cap")
    points = []
    for edge in range(len(pre)):
        d = int(delay[edge])
        if d == 0:
            t = frame_step
            alpha = 1.0
        else:
            t0 = max(0, frame_step - d)
            t1 = frame_step
            for t in range(t0, t1 + 1):
                if t + d < frame_step:
                    continue
                if spikes[t, pre[edge]] > 0:
                    alpha = (frame_step - t) / d
                    points.append(pos[pre[edge]] * (1 - alpha) + pos[post[edge]] * alpha)
                    if len(points) >= max_events:
                        return np.asarray(points)
            continue
        if spikes[t, pre[edge]] > 0:
            points.append(pos[post[edge]])
            if len(points) >= max_events:
                break
    return np.asarray(points).reshape(-1, 3)


def build_propagation_figure(spikes, pre, post, delay_steps, positions,
                             *, dt_ms, stride=10, max_events=1200,
                             source_sha, trajectory_id):
    """Animate actual recorded spike-driven transmissions, no inferred voltage.

    A caller must supply provenance; output is a visualization, not a verdict.
    """
    if not source_sha or not trajectory_id or not np.isfinite(dt_ms) or dt_ms <= 0:
        raise ValueError("source_sha, trajectory_id, positive dt_ms required")
    if not isinstance(stride, int) or stride < 1:
        raise ValueError("stride must be a positive integer")
    spikes = np.asarray(spikes)
    pos = np.asarray(positions, dtype=float)
    if spikes.ndim != 2 or spikes.shape[0] == 0:
        raise ValueError("nonempty time by neuron spike matrix required")
    steps = list(range(0, spikes.shape[0], stride))
    if steps[-1] != spikes.shape[0] - 1:
        steps.append(spikes.shape[0] - 1)
    def marker(step):
        xyz = event_positions(spikes, pre, post, delay_steps, pos, step,
                              max_events=max_events)
        return go.Scatter3d(x=xyz[:, 0], y=xyz[:, 1], z=xyz[:, 2],
                            mode="markers", marker=dict(size=4, color="#06b6d4"),
                            name="Synaptic arrivals (event markers)")
    base = go.Scatter3d(x=pos[:, 0], y=pos[:, 1], z=pos[:, 2],
                        mode="markers", marker=dict(size=2, color="#64748b"),
                        name="Neuron positions")
    fig = go.Figure(data=[base, marker(steps[0])],
                    frames=[go.Frame(data=[marker(s)], traces=[1], name=str(s))
                            for s in steps])
    fig.update_layout(
        title=f"Recorded synaptic propagation | {trajectory_id} | {source_sha}",
        scene=dict(xaxis_title="x (layout units)", yaxis_title="y (layout units)",
                   zaxis_title="z (layout units)"),
        updatemenus=[dict(type="buttons", buttons=[
            dict(label="Play", method="animate", args=[None, {
                "frame": {"duration": 70, "redraw": True},
                "fromcurrent": True, "transition": {"duration": 0}}]),
            dict(label="Pause", method="animate", args=[[None], {
                "mode": "immediate", "frame": {"duration": 0, "redraw": False}}])])],
        sliders=[dict(steps=[dict(label=f"{s * dt_ms:.1f} ms", method="animate",
                                  args=[[str(s)], {"mode": "immediate",
                                  "frame": {"duration": 0, "redraw": True}}])
                             for s in steps])],
    )
    return fig
