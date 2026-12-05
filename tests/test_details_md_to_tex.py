"""scripts/details_md_to_tex.py: every markdown table row reaches LaTeX, escaped, values unchanged."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import details_md_to_tex as d  # noqa: E402

MD = """# Details: x_T8

prose that is dropped

## Modules

| module | depth | N_E |
|---|---|---|
| S | −0.4 | 5,785 |
| D | +0.3 | 2,547 |

## Parameters

| group | parameter | value | unit | source |
|---|---|---|---|---|
| synapse | Q E->E | 2 | nS | PORT_SPEC (Tahvili) 50% & `x` |
| neuron | spike registered at | V >= VT + 5 Delta | mV | a < b |

Total N = 14,251.

## Notes

- Recorded JaxFNE is 0.5.9.
"""


def test_tables_and_rows():
    t = d.tables(MD)
    assert [s for s, _ in t] == ["Modules", "Parameters"]
    assert [len(r) for _, r in t] == [3, 3]  # header + rows; separator lines dropped


def test_escape_and_values_kept():
    tex = d.to_tex("x_T8", MD)
    assert "S & $-$0.4 & 5,785 \\\\" in tex
    assert r"PORT\_SPEC weight (Q) E$\to$E & 2 & nS" in tex and r"50\% \& x" in tex and r"PORT\_SPEC" in tex
    assert r"4 nS$\cdot$ms" in tex
    assert r"V $\geq$ VT" in tex and r"a \textless{} b" in tex
    assert ">" not in tex.replace(r"\textgreater", "").replace(r">{\raggedright\arraybackslash}", "")
    assert "prose that is dropped" not in tex
    assert r"\item Total N = 14,251." in tex and r"\item Recorded JaxFNE is 0.5.9." in tex
    assert tex.count(r"\begin{longtable}") == 1 and tex.count(r"\begin{tabular}") == 1
    # wrapped parameter columns must be ragged (justified cells showed wide word gaps)
    assert tex.count(r">{\raggedright\arraybackslash}p{") == 3


def test_edges_per_rule_q_header_and_note():
    md_edges = """# Details: y_T8

## Edges per rule

| rule | pre to post | module or pair | Q (nS) | weight (nS) | mechanism | edges |
|---|---|---|---|---|---|---|
| e_e_S | E to E | S | 2 | 2 | ampa | 100 |
"""
    tex_edges = d.to_tex("y_T8", md_edges)
    assert r"\textbf{PORT\_SPEC wt (nS)}" in tex_edges
    assert r"\textbf{Q (nS)}" not in tex_edges
    assert r"4 nS$\cdot$ms" in tex_edges and r"40 nS$\cdot$ms" in tex_edges

    md_no_q = """# Details: z_T8

## Modules

| module | depth | N_E |
|---|---|---|
| S | −0.4 | 5,785 |
"""
    tex_no_q = d.to_tex("z_T8", md_no_q)
    assert "Conductance basis:" not in tex_no_q


def test_parameters_som_relabeled_to_sst():
    md_som = """# Details: s_T8

## Parameters

| Group | Parameter | Value | Units | Source |
|---|---|---|---|---|
| Neurons | SOM fraction of inhibitory | 0.30 | | PORT_SPEC |
| Connectivity | x_d_e_som | 12 | | PORT_SPEC |
"""
    tex_som = d.to_tex("s_T8", md_som)
    assert "SST fraction of inhibitory" in tex_som
    assert "SOM fraction of inhibitory" not in tex_som
    assert r"x\_d\_e\_som" in tex_som
    assert "Terminology: source PORT\\_SPEC rows labeled SOM are displayed as SST" in tex_som
