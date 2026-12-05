# Proposed D3 Literature Integration: Herrera et al. (2026)

- **Baseline preserved:** `764831e875e4dfbb59456577150fa250b21c1799` (no `.tex` or `.bib` files edited here; staged for owner approval / D3 or D8 integration).
- **Target files:** `paper/jomission_lansa/sections/introduction.tex`, `paper/jomission_lansa/sections/discussion.tex`, `paper/jomission_lansa/refs.bib`.

---

## 1. Proposed `paper/jomission_lansa/sections/introduction.tex` (Lines 32–35)

**Replace:**
```latex
A bio-realistic model of mouse V1 \citep{Billeh2020} has been reported
to reproduce the motif, according to its abstract, with alpha-beta intrinsic to every layer and gamma generated mainly in layer 4 and propagated
across layers \citep{Herrera2026}. Whether this account carries over to primate cortex, where the observed gamma is broadest just
above mid-layer 4, and whether the primate densities alone can set the map, are open.
```

**With:**
```latex
A bioRxiv preprint (not yet peer-reviewed) reports that a bio-realistic, backpropagation-trained model of mouse V1 \citep{Billeh2020} qualitatively reproduces a spectrolaminar gradient in population firing-rate spectra (not normalized by cell count, prior to cross-layer max normalization), with 15--35~Hz activity across layers and 50--80~Hz gamma generated mainly in layer~4 and propagated to neighboring layers \citep{Herrera2026}. Because that model omits dendritic dipole currents and forward-modeled LFPs, whether this layer-4 generator account carries over to primate cortex---where observed 50--150~Hz gamma is broadest just above mid-layer~4---and whether the primate densities alone can set the map, remain open.
```

---

## 2. Proposed `paper/jomission_lansa/sections/discussion.tex`

**Insertion 1 — new paragraph immediately after line 38 (following `"whereas the readout's constrained optimum puts 49\\% there with coherent sources."`):**
```latex
In a backpropagation-trained mouse V1 model (bioRxiv preprint, not yet peer-reviewed; \citealp{Herrera2026}), isolated layer~4 sustained 50--80~Hz gamma in population firing-rate spectra while isolated layers~2/3 and~6 oscillated mainly at 15--50~Hz, and in isolated-layer swaps retrained to target \textit{in vivo} firing rates, replacing layer-4 PV-to-excitatory synaptic kinetics ($\tau_\text{slow} = 4.54$~ms vs.\ $6.16$~ms in layer~6) suppressed 50--80~Hz gamma, whereas transferring layer-4 synaptic parameters into layer~6 did not induce it without layer-4 cell models, density and connectivity. These mouse-model results---obtained at 50--80~Hz rather than our scored 50--150~Hz band and peaking in layer~4 rather than supragranular cortex---provide an independently motivated candidate explanation for weak local 50--150~Hz power and low $r_{gm}$ in our middle unit M (where layer-specific PV-to-excitatory kinetics were not tested), though raising M power alone is bounded at 0.615 mid-depth gamma at $\sigma = 0.15$ versus 0.85 observed.
```

**Insertion 2 — new paragraph immediately after line 78 (at the end of `The readout.` block, before `Limits.` at line 80):**
```latex
An important distinction between \citet{Herrera2026} and the present study is the simulated observable. \citet{Herrera2026} characterized oscillations from population firing-rate spectra not normalized by neuron count (so spectral power reflects population size and firing rate) and noted that point-neuron firing rates omit dendritic dipole currents and volume conduction, whereas we examined a spatially projected synaptic-current proxy. Population spiking and extracellular field potentials need not exhibit identical laminar power distributions, so resolving the spectrolaminar motif depends on both circuit-level oscillation mechanisms and the spatial organization of transmembrane currents.
```

---

## 3. Proposed `paper/jomission_lansa/refs.bib` (Line 50)

**Replace:**
```bibtex
  note         = {bioRxiv API abstract read 2026-12-04; full text unavailable}
```

**With:**
```bibtex
  note         = {bioRxiv preprint posted 2026-11-06 (not peer-reviewed), full text read 2026-12-05}
```
*(Note: regenerate `main.bbl` on the next clean M1 rebuild when integrating into `refs.bib`.)*
