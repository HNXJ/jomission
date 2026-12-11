"""Deterministic harness test for Jomission Agent Reliability Policy (AGENTS.md)
and the Frontend-Midend-Backend synthesis artifacts.
"""

import json
import pathlib

PROJECT_RULE_KEYS = [
    "python scripts/project_check.py",
    "next_authorized_task",
    "Seal before running",
    "Do not retune after results",
    "Evidence class",
    "sealed_artifacts.json",
    "Omission firewall",
    "Visualization contract",
]

CONTRACT_HEADINGS = [
    "## Jarness Alignment",
    "## Frontend, Midend, and Backend Architecture",
    "## Project Evidence Rules (H1–H4)",
]

RETIRED_HEADINGS = [
    "## 0. AIM",
    "## 3. PRGS",
    "## 7. OUTPUT",
]

CRITICAL_RULES = [
    "canonical Jarness",
    "public documentation",
    "maintained scientific code",
    "canonical specifications",
    "control stacks",
    "reusable methods",
    "experimental execution",
    "intermediate results",
    "validation machinery",
    "H1 External review is hypothesis generation, not authority",
    "H2 Hard-gate claims require receipts",
    "H3 Reconcile arithmetic before Seal",
    "H4 Serialization is an epistemic boundary",
]


def test_agents_policy_exists():
    root = pathlib.Path(__file__).resolve().parent.parent
    agents_file = root / "AGENTS.md"
    assert agents_file.is_file(), f"AGENTS.md must exist at repository root ({agents_file})"
    assert agents_file.stat().st_size > 500, "AGENTS.md must not be empty or truncated"


def test_agents_policy_headings_and_rules():
    root = pathlib.Path(__file__).resolve().parent.parent
    agents_file = root / "AGENTS.md"
    content = agents_file.read_text(encoding="utf-8")

    # Verify header
    assert "JaxFNE-Research (formerly Jomission) — Agent Reliability Policy" in content, "Missing title in AGENTS.md"
    assert "Authority: Project-level harness policy" in content, "Missing authority statement"

    # Verify project rules
    for key in PROJECT_RULE_KEYS:
        assert key in content, f"Missing project rule: {key}"

    # Verify Jarness alignment, architecture, and evidence sections
    for heading in CONTRACT_HEADINGS:
        assert heading in content, f"Missing contract heading: {heading}"

    for retired in RETIRED_HEADINGS:
        assert retired not in content, f"Retired duplicated heading still present: {retired}"

    # Verify critical rules
    for rule in CRITICAL_RULES:
        assert rule in content, f"Missing critical rule text: {rule}"


def test_midend_synthesis_and_coherent_norm_check():
    root = pathlib.Path(__file__).resolve().parent.parent
    synth = root / "docs" / "laminar_motif" / "LANSA_SCIENTIFIC_SYNTHESIS_AND_FRONTEND_PLAN.md"
    assert synth.is_file(), f"Missing midend synthesis: {synth}"
    synth_text = synth.read_text(encoding="utf-8")
    assert "Three-Object & Four-Question Architecture" in synth_text
    assert "Seven Mandatory Scientific Qualifications" in synth_text
    assert "morphological transfer-function dispersion" in synth_text
    assert "neuronal source coherence" in synth_text
    assert "prediction from preceding samples" in synth_text
    assert "causal prediction" not in synth_text
    assert "tested `I1` recurrent-excitation interventions" in synth_text
    assert "normalized cross-covariance coefficient" in synth_text
    assert "magnitude-squared coherence" in synth_text

    norm_json = root / "results" / "lansa_divergence" / "coherent_incoherent_norm_check.json"
    assert norm_json.is_file(), f"Missing coherent/incoherent norm check: {norm_json}"
    data = json.loads(norm_json.read_text(encoding="utf-8"))
    assert data["parity_rung0_err"] < 1e-12
    assert data["max_kirchhoff_err"] < 1e-13
    assert data["max_disp_rel_closure_err"] < 1e-13
    for area in ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque"):
        assert area in data["areas"]
