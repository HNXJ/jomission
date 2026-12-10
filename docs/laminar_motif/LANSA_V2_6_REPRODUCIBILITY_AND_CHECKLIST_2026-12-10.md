# LANSA v2.6 Reproducibility & Final Closure Checklist

- **Candidate directory:** `paper/jomission_lansa_v2_6/` (`main.pdf`, `supplement.pdf`, `7` main figures, `26` supplementary atlas figures `S1–S26`)
- **Frozen baselines:** `paper/jomission_lansa/`, `v2/`, `v2_1/`, `v2_2/`, `v2_3/`, `v2_4/`, and `v2_5/` remain byte-identical (`13` frozen PDFs verified by `scripts/verify_lansa_v2_6.py`).
- **New spiking-network simulations:** `0`.

## Closure Additions (`v2.5` -> `v2.6`)
1. **Matched Gamma-Band Sensitivity (`40–100 Hz` vs `50–150 Hz`):**
   - Computed from retained `21 × 150` (`1..150 Hz`) maps with zero extrapolation via `scripts/compute_lansa_v2_6_gamma_sensitivity.py` -> `results/anatomy/lansa_v2_6_gamma_band_sensitivity.json`.
   - Documented in `Supplementary Note S3` & `Table S4` and cross-referenced in `main.tex` (Results §2 and Methods).
2. **Complete AdEx / AdEx2Comp / Cable Specification:**
   - Added complete adaptation ODE, spike-threshold, reset, and refractory clamp rules to `main.tex` Methods, fixed Discussion scope boundary (1) delay phrasing (`uniform 2.0 ms synaptic delay approximation in both point-neuron and two-compartment spiking networks`), and added `Supplementary Note S4` + `Tables S5–S7` verified against `jaxfne/emitters_adex.py`, `jaxfne/emitters_adex2comp.py`, `jomission/laminar/caminos_e0.py`, and `scripts/lansa_cl1_t3_stage1_qual.py`.
3. **Visual Polish (`S04`, `S17`):**
   - `scripts/generate_lansa_v2_6_closure_figures.py` updated `figS04` (`Pairwise r` colorbar label) and `figS17` (clean Q5 decimal x-ticks `0.025, 0.05, 0.1, 0.2` with minor labels suppressed).
4. **Repository Hygiene:**
   - `.claude/` untracked from remote (`git rm -r --cached .claude` + `.gitignore` `.claude/`), preserving local `.claude/` skills and agents on disk.
