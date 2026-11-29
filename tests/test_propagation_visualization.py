import numpy as np
import pytest

from jomission.visualization.propagation import event_positions, build_propagation_figure


def test_delay_arrival_and_disconnected_negative():
    spikes = np.zeros((6, 3))
    spikes[1, 0] = 1
    xyz = np.array([[0., 0, 0], [4., 0, 0], [8., 0, 0]])
    kw = dict(spikes=spikes, pre=[0], post=[1], delay_steps=[4], positions=xyz)
    assert event_positions(**kw, frame_step=0).shape == (0, 3)
    np.testing.assert_allclose(event_positions(**kw, frame_step=1), [[0, 0, 0]])
    np.testing.assert_allclose(event_positions(**kw, frame_step=3), [[2, 0, 0]])
    np.testing.assert_allclose(event_positions(**kw, frame_step=5), [[4, 0, 0]])
    assert event_positions(spikes, [], [], [], xyz, 3).size == 0


def test_invalid_inputs_fail():
    with pytest.raises(ValueError):
        event_positions(np.zeros((2, 2)), [0], [1], [-1],
                        np.zeros((2, 3)), 0)
    with pytest.raises(ValueError):
        build_propagation_figure(np.zeros((2, 2)), [0], [1], [1],
                                 np.zeros((2, 3)), dt_ms=0,
                                 source_sha="sha", trajectory_id="run")


def test_animation_is_grounded_in_supplied_spikes():
    spikes = np.zeros((5, 2))
    spikes[1, 0] = 1
    fig = build_propagation_figure(spikes, [0], [1], [2],
                                   [[0, 0, 0], [2, 0, 0]],
                                   dt_ms=0.1, stride=1,
                                   source_sha="abc", trajectory_id="fixture")
    assert len(fig.frames) == 5
    assert len(fig.frames[3].data[0].x) == 1
    assert len(fig.frames[4].data[0].x) == 0
