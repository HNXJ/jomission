import numpy as np

import scripts.lansa_herrera_spike_compare as hc


def test_k1_synthetic_check():
    res = hc.k1_synthetic_check()
    assert res["ok"] is True
    assert res["err65"] < 1e-6
    assert abs(res["agg_ratio"] - 4.0) < 1e-12
    assert res["norm_diff"] < 1e-12


def test_bin_counts_2ms_hz():
    counts = np.ones((200, 3), dtype=np.int32)  # 20 ms at 0.1 ms
    rates = hc.bin_counts_2ms_hz(counts, dt_ms=0.1, discard_s=0.0)
    assert rates.shape == (10, 3)
    # 20 steps of count 1 = 20 spikes in 2 ms = 10,000 spikes/s
    assert np.allclose(rates, 10000.0)
