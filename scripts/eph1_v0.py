"""EPH-1 V0 construction schematic (visualization contract; spec section 5): results/viz/eph1/jaxfne_network_hspice.png.

Usage: python scripts/eph1_v0.py [OUT_PNG]

Left: the declared geometry, depth (pia-positive) against radius: module slabs, soma depths, the 4 source planes per
module (soma, pv_dend, basal, apical) drawn as discs of radius R_m. Right: the one-step chain as blocks, from synaptic
current to the feedback current, with the arm switches. Every number is read from jomission.laminar.eph1; no run is
read.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

from jomission.laminar import eph1  # noqa: E402

SIZES = {"S": {"E": 5785, "PV": 868, "SOM": 217}, "M": {"E": 3668, "PV": 344, "SOM": 344},
         "D": {"E": 2547, "PV": 159, "SOM": 319}}  # t8b_ref_n4000 sizes (run record)
COL = {"S": "#4C72B0", "M": "#55A868", "D": "#C44E52"}
PLANE_STYLE = {"soma": "-", "pv_dend": ":", "basal": "--", "apical": "-."}


def geometry(ax):
    for m in "SMD":
        a, b = eph1.slab_um(m)
        r = eph1.radius_um(sum(SIZES[m].values()), m)
        ax.add_patch(Rectangle((0, a), 340, b - a, color=COL[m], alpha=0.10, lw=0))
        ax.text(335, (a + b) / 2, f"{m} slab\n{a:.0f} to {b:.0f} um\nR = {r:.0f} um", ha="right", va="center",
                fontsize=8, color=COL[m])
        z = eph1.z_soma_um(m)
        for p, d in zip(eph1.PLANE_NAMES, eph1.PLANES_UM):
            ax.plot([0, r], [z + d, z + d], PLANE_STYLE[p], color=COL[m], lw=1.6)
        ax.plot([0], [z], "o", color=COL[m], ms=5)
    for p in eph1.PLANE_NAMES:
        ax.plot([], [], PLANE_STYLE[p], color="0.3", label=f"{p} plane")
    ax.axhline(eph1.T_UM * 0.6, color="0.5", lw=0.8)
    ax.text(5, eph1.T_UM * 0.6 + 15, "pia", fontsize=8, color="0.4")
    ax.set_xlim(0, 340)
    ax.set_ylim(-760, 1100)
    ax.set_xlabel("radius (um)")
    ax.set_ylabel("z (um, pia-positive; L4 centre 0)")
    ax.set_title("Geometry (planes at soma + 0, -20.6, -20.5, +108.75 um)", fontsize=9)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=4, fontsize=7, frameon=False,
              title="pv_dend (-20.6) and basal (-20.5) nearly coincide", title_fontsize=7)


def box(ax, x, y, text, w=0.36, h=0.085, fc="#F2F2F2"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.01", fc=fc, ec="0.2", lw=1))
    ax.text(x, y, text, ha="center", va="center", fontsize=7.5)


def arrow(ax, a, b, text=""):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10, color="0.2", lw=1))
    if text:
        ax.text((a[0] + b[0]) / 2 + 0.02, (a[1] + b[1]) / 2, text, fontsize=7, va="center")


def chain(ax):
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ys = [0.92, 0.78, 0.64, 0.50, 0.36, 0.22, 0.08]
    labels = [
        "AdEx network (t8b_ref layout, JaxFNE 41beee6)\nconductances g_jr after the step",
        "I_jr = g_jr (E_r - V_j)   [pA]\nr in ampa, gaba, gaba_sst",
        "R [12 x N x 3]: E cells only, columns sum to 0\nq_t = sum_j,r R I_jr   [pA, 3 modules x 4 planes]",
        "e [3 x 12]: slab-mean E_axis of a disc source\nsigma 0.3 S/m, infinite medium   [mV/mm per pA]",
        "C = alpha gL_j K_c(j) e[k(j)]   [N x 12]\nK_E 0.12 mm, K_PV = K_SOM = 0",
        "I_fb = C q(t-1) - D I(t-1),  D_jr = sum_m C_jm R_mjr\n(self term removed)",
        "added to the step current of cell j",
    ]
    for y, t in zip(ys, labels):
        box(ax, 0.40, y, t, w=0.74, h=0.10)
    for y0, y1 in zip(ys[:-1], ys[1:]):
        arrow(ax, (0.40, y0 - 0.05), (0.40, y1 + 0.05))
    ax.add_patch(FancyArrowPatch((0.78, ys[-1]), (0.78, ys[0]), connectionstyle="arc3,rad=0.25",
                                 arrowstyle="-|>", mutation_scale=10, color="0.4", lw=1, ls="--"))
    ax.text(0.995, 0.50, "lag 1 step\n(0.1 ms)", fontsize=7, ha="right", va="center", color="0.3")
    ax.text(0.03, 0.995, "Arms: record (R only, alpha 0) | closed (R, C; alpha 0.25-3) | local-only (cross-module C = 0)"
            " | interneuron K (+0.14, -0.29 mm)", fontsize=6.8, va="top")
    ax.set_title("One-step chain (spec section 1)", fontsize=9)


def main(out: str) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 6.2), gridspec_kw={"width_ratios": [1, 1.25]})
    geometry(a)
    chain(b)
    fig.suptitle("EPH-1 V0: declared construction (spec rev 8), no run read", fontsize=10)
    fig.tight_layout()
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "results" / "viz" / "eph1" / "jaxfne_network_hspice.png"))
