# LANSA results.tex claim proposals, 2026-11-28

PROPOSALS, NOT APPLIED; owner chooses.

Base: clone `lansa-lane-A2` at 8bdcbfd, file `paper/jomission_lansa/sections/results.tex`. Line numbers are the
same before and after the three edits of this run (no line added or removed). Source numbers were read with `jq`
from tracked files under `paper/jomission_lansa/data/`. Status of each number: observed in the source file.

## P1. results.tex:131-132, "does not depend on sigma"

Current text (line 131 end, line 132):
> but the mid-depth deficit does not: relative gamma at $-0.2$ to 0 stayed between 0.10 and 0.62 against 0.85 observed.

Claim: the mid-depth deficit does not depend on the kernel width $\sigma$.

Numbers and source:
- 0.10 and 0.62: range over the 12 runs of mid-depth relative gamma, per width. File `paper/jomission_lansa/data/readout_sensitivity.json`, key `runs.<run>.sigma."<s>".mid_gamma`:
  - $\sigma = 0.10$: 0.105 to 0.191
  - $\sigma = 0.15$: 0.186 to 0.308
  - $\sigma = 0.20$: 0.309 to 0.465
  - $\sigma = 0.25$: 0.445 to 0.620
- 0.85: key `observed_mid_gamma` = 0.848 in the same file.
- Table at lines 142-145 gives the same four ranges (checked 4 of 4 rows).

Reading: both limits rise with $\sigma$ at every step. The source contradicts "does not depend on sigma". The deficit below 0.85 holds at every width.

Alternative A (weaker): but the mid-depth deficit persists at every width tested: relative gamma at $-0.2$ to 0 stayed between 0.10 and 0.62 against 0.85 observed, and both limits rise with $\sigma$.

Alternative B (matches the source as stated): but the mid-depth deficit depends on $\sigma$ in size: relative gamma at $-0.2$ to 0 ran from 0.10 to 0.19 at $\sigma = 0.10$ and from 0.44 to 0.62 at $\sigma = 0.25$, against 0.85 observed; no width reached 0.85.

## P2. results.tex:333-334, "deep dominance at all low frequencies" and the unhedged mechanism

Current text (lines 333-334):
> The unchanged $r_{ab}$ with flat density comes from deep dominance at all low frequencies, not from a preserved alpha-beta generator, so $r_{ab}$ is not band-specific.

Claim: the unchanged $r_{ab}$ under flat density is caused by deep dominance at all low frequencies. The mechanism is stated without a hedge.

Numbers and source:
- $r_{ab}$ 0.84 for reference and flat density: file `paper/jomission_lansa/data/t8_summary.json`, key `runs.ref[].r_ab` = 0.839, 0.857, 0.827; key `runs.dflat[].r_ab` = 0.824, 0.822, 0.866. Key `comparisons.dflat.r_ab`: mean 0.0035, decision "no consistent difference" (checked 3 of 3 seeds).
- 87 to 100 percent of frequencies: stated at results.tex:328 for the density-flattened and density-permuted arms, over 1 to 150 Hz. Source not found. Checked: `t8_summary.json` keys (no dominance field); `scripts/e2_t8_summary.py` (computes no unit share); `results/viz/t8/*_details.json` (no dominance key); grep of `scripts/` and `results/viz/t8/` for "dominan" and "half" (no hit). The number has no tracked source.
- Scope: "all low frequencies" is not the range the text gives (1 to 150 Hz, 87 to 100 percent). 100 percent holds only in some arms or seeds; the text gives no breakdown.

Alternative A (weaker): The unchanged $r_{ab}$ with flat density is consistent with deep dominance at most frequencies, which this control does not separate from a preserved alpha-beta generator, so $r_{ab}$ is not shown to be band-specific.

Alternative B (matches the source as stated, once the 87 to 100 percent is sourced): The unchanged $r_{ab}$ with flat density comes from deep dominance at 87 to 100 percent of frequencies, not from a preserved alpha-beta generator, so $r_{ab}$ is not band-specific.

## P3. results.tex:398, "any inter-unit coherence"

Current text (line 398):
> so under this observation model we infer that the circuit's $r_{gm}$ of 0.14--0.51 across the twelve ladder and confirmation runs reflects its source spectra rather than any inter-unit coherence.

Claim: the circuit's $r_{gm}$ reflects its source spectra, not inter-unit coherence of any size.

Numbers and source:
- $r_{gm}$ 0.14 to 0.51: `paper/jomission_lansa/data/readout_sensitivity.json`, key `runs.<run>.sigma."0.15".r_gm`, 12 runs: min 0.137, max 0.506.
- Cross terms 0 to 12 percent (cited at results.tex:116): same file, key `runs.<run>.decomposition.cross_fraction_mid_gamma`, 12 runs: min 0.0003, max 0.124.
- Readout with and without cross terms at $\sigma = 0.15$: `paper/jomission_lansa/data/readout_capacity.json`, key `sigma."0.15".maxr_full.r` = 0.853 (cross terms), key `sigma."0.15".maxr_auto.r` = 0.657 (no cross terms). The same figures are at results.tex:395-396.

Reading: in the circuit, cross terms carry little power, which supports "little". In the readout, cross terms change the reachable mid-depth correlation from 0.657 to 0.853. "Any" is wider than the source, which tests only the circuit's cross terms.

Alternative A (weaker): so under this observation model we infer that the circuit's $r_{gm}$ of 0.14--0.51 across the twelve ladder and confirmation runs reflects mainly its source spectra, with cross terms carrying 0 to 12 percent of the mid-depth 50--150 Hz power, so inter-unit coherence contributes little.

Alternative B (matches the source as stated): so under this observation model we infer that the circuit's $r_{gm}$ of 0.14--0.51 across the twelve ladder and confirmation runs reflects its source spectra rather than inter-unit coherence, which carries 0 to 12 percent of the mid-depth 50--150 Hz power in these runs; in the readout, cross terms raise the best mid-depth correlation from 0.657 to 0.853 at $\sigma = 0.15$.

## Not proposed here (owner held)

- results.tex:478, "selection run": the owner names the run tag. No alternative written.
- results.tex:480, source comment: owner held; the comment says the depth-placement figures come from `depth_placement.json`, which is untracked and exploratory. No alternative written.
