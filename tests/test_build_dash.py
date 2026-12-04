"""Checks for scripts/build_dash.py (interactive dashboard, dashboards/jomission/index.html)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_dash  # noqa: E402


def test_firewall_pattern_matches_omission_paths():
    for hit in ("results/omission_x.json", "results/OXM_a.json", "results/blind_run.json"):
        assert build_dash.FIREWALL.search(hit)
    assert not build_dash.FIREWALL.search("results/laminar_e2_motif.json")


def test_firewall_withholds_results(monkeypatch):
    fake = [{"path": "results/omission_probe.json", "verdict": "-", "sealed": False, "bytes": 1},
            {"path": "results/lansa_a.json", "verdict": "PASS", "sealed": True, "bytes": 2}]
    monkeypatch.setattr(build_dash, "results_inventory", lambda: fake)
    d = build_dash.data()
    assert [r["path"] for r in d["results"]] == ["results/lansa_a.json"]
    assert d["firewall"]["results_hidden"] == 1


def test_missing_review_anchor_fails(monkeypatch):
    monkeypatch.setattr(build_dash, "REVIEWS", [("r9", "Neon", 99, "anchor text absent from the design doc")])
    with pytest.raises(ValueError, match="review anchor missing"):
        build_dash.reviews()


def test_cost_total_equals_stage_sum():
    c = build_dash.cost()
    total = c[-1]
    assert total["stage"] == "total"
    assert total["text"].startswith(f"{sum(r['runs'] for r in c[:-1])} runs")


def test_m3_counts_balance():
    for lane in build_dash.m3():
        assert lane["n"] > 0 and sum(lane["classes"].values()) == lane["n"]


def test_page_embeds_parseable_data_without_firewalled_paths():
    html = (ROOT / "dashboards/jomission/index.html").read_text(encoding="utf-8")
    m = re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S)
    d = json.loads(m.group(1))
    assert {"state", "results", "lansa", "open", "todo", "checklist"} <= d.keys()
    assert not any(build_dash.FIREWALL.search(r["path"]) for r in d["results"])
    assert 'src: "../jaxfne_fixation_boat/index.html"' in html
    assert not re.search(r'<(script|link)[^>]+(src|href)="https?:', html)
