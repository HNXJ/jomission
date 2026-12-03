"""T8 paired seed-level effects: per-seed differences, mean, SD and 95% t-interval (owner order 2026-12-03).

Descriptive; the sealed T8 label rule (all signs equal and |mean| > 2 SD / sqrt(3)) is unchanged and is reported
beside the interval, not replaced by it. d = reference - control on matched seeds, recomputed from the per-run
values in t8_summary.json and checked against the stored differences.

Usage: python scripts/t8_paired_intervals.py SUMMARY_JSON OUT_JSON OUT_TEX
"""

import json
import math
import sys

from scipy import stats

ARMS = [("dflat", "flat density"), ("drev", r"density S$\leftrightarrow$D"),
        ("rflat", "SST/PV flat"), ("rrev", "SST/PV reversed")]
OUTCOMES = [("r_ab", r"$r_{ab}$"), ("r_gm", r"$r_{gm}$"), ("r_proto", r"$r_\text{proto}$"),
            ("mid_gamma", "mid-depth gamma")]


def runs_by_seed(runs):
    out = {}
    for r in runs:
        seed = int(r["tag"].split("_s")[-1].split("_")[0])
        out[seed] = r
    return out


def main(src, out_json, out_tex):
    with open(src) as f:
        s = json.load(f)
    ref = runs_by_seed(s["runs"]["ref"])
    seeds = sorted(ref)
    assert seeds == [1, 2, 3], seeds
    tcrit = float(stats.t.ppf(0.975, len(seeds) - 1))
    rows = []
    for arm, arm_name in ARMS:
        ctl = runs_by_seed(s["runs"][arm])
        assert sorted(ctl) == seeds, (arm, sorted(ctl))
        for key, key_name in OUTCOMES:
            d = [ref[k][key] - ctl[k][key] for k in seeds]
            stored = s["comparisons"][arm][key]
            assert all(abs(a - b) < 1e-12 for a, b in zip(d, stored["d"])), (arm, key)
            n = len(d)
            mean = sum(d) / n
            sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1))
            half = tcrit * sd / math.sqrt(n)
            rows.append({"arm": arm, "outcome": key, "d": d, "mean": mean, "sd": sd,
                         "t_lo": mean - half, "t_hi": mean + half,
                         "rule_bound": 2 * sd / math.sqrt(n), "decision": stored["decision"]})
    with open(out_json, "w") as f:
        json.dump({"source": src, "tcrit_df2": tcrit, "seeds": seeds, "rows": rows}, f, indent=1)
    names = dict(ARMS)
    knames = dict(OUTCOMES)
    lines = [r"\begin{tabular}{@{}llrrrrl@{}}", r"\toprule",
             r"Control & Outcome & $d_1, d_2, d_3$ & mean & 95\% t-interval & rule bound & label \\",
             r"\midrule"]
    prev = None
    for r in rows:
        arm = names[r["arm"]] if r["arm"] != prev else ""
        prev = r["arm"]
        ds = ", ".join(num(x) for x in r["d"])
        lines.append(f"{arm} & {knames[r['outcome']]} & {ds} & {num(r['mean'])} & "
                     f"[{num(r['t_lo'])}, {num(r['t_hi'])}] & {num(r['rule_bound'])} & {r['decision']} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", ""]
    with open(out_tex, "w") as f:
        f.write("\n".join(lines))


def num(x):
    return f"${x:.3f}$"


if __name__ == "__main__":
    main(*sys.argv[1:4])
