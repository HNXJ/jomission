# Independent Morphological and Electrophysiological Constraints on Deep-Layer Cortical Dipole Geometry (`H_CL1_T4`)

**Date:** 2026-12-08  
**Scope:** Synthesis of independent peer-reviewed morphological, biophysics, and macaque laminar electrophysiology literature constraining deep-layer open-field dipole geometry for Paper 2 (`H_CL1_T4`). Zero new simulations.

---

## 1. Why Deep-Layer Dipole Geometry Cannot Be Inferred from Cell Counts Alone

In `Stage 2B` exact LFP closure (`results/lansa_nulls/cl1_tier3_stage2b_residuals/stage2b_residuals_summary.json`), the two-compartment `AdEx2Comp` model yields a deep alpha–beta peak at $z_{\mathrm{pk}} = +0.10\text{ mm}$ rather than the empirical primate target $z_{\mathrm{pk}} = +0.30\text{ mm}$, while superficial excitation (`S`) dominates $200\ \mu\text{m}$ guide-tube LFP variance ($53.0\%$–$86.0\%$). Transcriptomic atlases such as Chen et al. (2023, `10.1016/j.cell.2023.06.009`) constrain neuronal **population composition** only; extracellular LFP expression depends on **cellular morphology, axial dipole span, dendritic return-current localization, and correlated synaptic drive**.

---

## 2. Independent Morphological Constraints (Macaque Visual vs. Prefrontal Cortex)

1. **Amatrudo et al. (2012)** — *Structural and functional differences of pyramidal neurons in monkey visual and prefrontal cortices*, *J. Neurosci.*, DOI: `10.1523/JNEUROSCI.2581-12.2012`.
   - Demonstrates systematic areal scaling in *Macaca mulatta*: prefrontal pyramidal neurons possess substantially larger basal and apical dendritic arbors, longer trunks, and higher spine densities than V1 pyramidal neurons, which exhibit compact arbors and higher input resistance.
2. **Medalla & Luebke (2015)** — *Diversity of glutamatergic synaptic strength and structure in lateral prefrontal versus primary visual cortices*, *J. Neurosci.*, DOI: `10.1523/JNEUROSCI.3426-14.2015`.
   - Establishes area-specific excitatory synaptic strength and morphological heterogeneity across macaque V1 and LPFC, confirming that identical population counts do not imply identical synaptic currents or axial dipole moments.
3. **Gilman, Medalla, & Luebke (2017)** — *Area-specific features of pyramidal neurons—a comparative study in mouse and rhesus monkey*, *Cereb. Cortex*, DOI: `10.1093/cercor/bhw062`.
   - Quantifies species- and area-specific apical dendritic extent in macaque cortex, directly constraining the physical dipole span $L = |z_{\mathrm{snk}} - z_{\mathrm{src}}|$ between perisomatic/basal compartments and distal apical tufts.

---

## 3. Biophysical Forward-Modeling & LFP Spatial-Reach Constraints

1. **Pettersen & Einevoll (2008)** — *Amplitude variability and extracellular low-pass filtering of neuronal spikes*, *Biophys. J.*, DOI: `10.1529/biophysj.107.111179`.
   - Derives how dendritic cable morphology and passive membrane capacitance produce extracellular low-pass filtering and open-field dipole scaling.
2. **Lindén et al. (2011)** — *Modeling the spatial reach of the LFP*, *Neuron* 72(5):859–872, DOI: `10.1016/j.neuron.2011.11.006`.
   - Proves that LFP spatial reach and laminar dominance depend jointly on **open-field pyramidal dipole geometry**, **synapse localization** (apical vs. perisomatic), and **population correlation** across neurons—directly explaining why uncorrelated or symmetric two-compartment return currents fail to project a deep infragranular peak.
3. **Einevoll et al. (2013)** (*Nat. Rev. Neurosci.*, `10.1038/nrn3599`) & **Rimehaug et al. (2023)** (*eLife*, `10.7554/eLife.87169`) & **Sánchez-Todo et al. (2023)** (*NeuroImage*, `10.1016/j.neuroimage.2023.119938`).
   - Establish conservation-closed volume conduction and multi-compartment dipole requirements for reproducing laminar CSD/LFP sinks and sources.

---

## 4. Macaque Laminar Electrophysiological Constraints (Alpha–Beta vs. Gamma)

1. **Bollimunta et al. (2008)** — *Neuronal mechanisms of cortical alpha oscillations in awake-behaving macaques*, *J. Neurosci.*, DOI: `10.1523/JNEUROSCI.2699-08.2008`.
   - Combines laminar LFP, CSD, and MUA in macaque V2, V4, and IT cortex to demonstrate infragranular (Layer 5) alpha pacemakers in V2/V4 versus supragranular contributions in IT, proving that deep-layer alpha generation has distinct laminar sink–source structure.
2. **Bollimunta, Mo, Schroeder, & Ding (2011)** — *Neuronal mechanisms and attentional modulation of corticothalamic $\alpha$ oscillations*, *J. Neurosci.*, DOI: `10.1523/JNEUROSCI.5580-10.2011`.
   - Resolves separable superficial, granular (`L4C`), and deep (`L5/L6`) alpha current generators in macaque V1 via CSD.
3. **Kajikawa & Schroeder (2011)** — *How local is the local field potential?*, *Neuron*, DOI: `10.1016/j.neuron.2011.09.029`.
   - Shows that monopolar LFP recordings mix distant volume-conducted potentials with local generators, whereas CSD and bipolar/local referencing isolate transmembrane sinks and sources—consistent with our `Node 0c` finding that reference placement accounts for $\eta^2 = 0.6485$ of $r_{\alpha\beta}$ variance.
4. **Mendoza-Halliday et al. (2024)** (*Nat. Neurosci.*, `10.1038/s41593-023-01554-7`) & **Herrera et al. (2026)** (*bioRxiv*, `10.64898/2026.11.04.763717`).
   - Provide the canonical primate spectrolaminar motif (`PROTO_ab` peaking at $+0.30\text{ mm}$ below mid-L4) and biophysical circuit constraints motivating Paper-2 multi-compartment `L5` pyramidal dipoles (`H_CL1_T4`).

---

## 5. Quantitative Design Implications for Paper 2 (`H_CL1_T4`, Held)

1. **Multi-compartment `L5` apical span:** Extend deep-population (`D`) return currents into `L5/L6` ($z_{\mathrm{snk}} \ge +0.20$ to $+0.35\text{ mm}$) rather than collapsing `D` into a compact two-compartment dipole centered at $+0.10\text{ mm}$.
2. **Superficial interference bound:** Within the 1D point-dipole search, recovering $r_{\alpha\beta} \ge 0.60$ and $z_{\mathrm{pk}} \ge +0.20\text{ mm}$ requires bounding superficial-to-deep power ratio $\gamma_{S \to D} \le 0.25$ (with coherent phase sensitivity explicitly modeled).
3. **Areal scaling for Fixation / Multi-area:** When extending from V1 to V4/LIPd/8Ad/46d, parameterize dendritic arbor/dipole span separately from `Chen2023` transcriptomic cell-type counts (`FactorizedCorticalArchitecture`).
