"""Crash smoke of eph1_analysis.descriptive on real 8 s smoke runs (structure only; values meaningless):
off = eph1smoke_off (t8b_ref s1 twin), rec/a100/open/donor = eph1smoke_rec, seeds 1 and 2 both the same files."""
import json
import sys
from pathlib import Path

root = Path("/mnt/d/repos/_jomission_clone_2")
sys.path.insert(0, str(root / "scripts"))
import eph1_analysis as an  # noqa: E402

src = root / "results/laminar_e2"
rd = Path(sys.argv[1])
rd.mkdir(parents=True, exist_ok=True)
off, rec = "eph1smoke_off_n4000_s1_T8", "eph1smoke_rec_n4000_s1_T8"
suffix = (".json", ".npz", "_q.npy", "_verdict.json", "_motif.json")
for s in (1, 2):
    links = {an.tag("off", s): off, an.tag("rec", s): rec, an.tag("a100", s): rec, an.tag("open", s): rec,
             an.tag("donor", s + 10): rec}
    for new, old in links.items():
        for x in suffix:
            p = src / f"{old}{x}"
            if not p.is_file() and x in ("_verdict.json", "_motif.json"):
                p = src / f"{off}{x}"
            if p.is_file() and not (rd / f"{new}{x}").exists():
                (rd / f"{new}{x}").symlink_to(p)
arms = ("off", "a100", "open")
scored = {a: {s: an.verdict(an.tag(a, s), rd) for s in (1, 2)} for a in arms}
print("verdict present", {a: [v is not None for v in scored[a].values()] for a in arms})
rp = {a: {s: (None if scored[a].get(s) is None else scored[a][s]["r_proto"]) for s in an.SEEDS} for a in arms}
stop = {a: {s: False for s in (1, 2)} for a in arms}
out = an.descriptive(rd, arms, scored, rp, stop, {1: False, 2: False})
print(json.dumps({k: (list(v) if isinstance(v, dict) else v) for k, v in out.items()}, default=str)[:1500])
print("plv a100 S", out["plv"]["a100"]["S"])
print("t8b keys", list(out["t8b_decomposition"]["a100"][1])[:8])
print("donor_vs_host s1 S", out["donor_vs_host_E_axis"][1]["S"])
