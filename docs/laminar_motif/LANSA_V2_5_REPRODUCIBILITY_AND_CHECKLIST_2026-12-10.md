# LANSA v2.5 Reproducibility & Supplementary Atlas Provenance

- **Candidate directory:** `paper/jomission_lansa_v2_5/` (`main.pdf`, `supplement.pdf`, `7` main figures, `26` supplementary atlas figures `S1–S26`)
- **Frozen baselines:** `paper/jomission_lansa/`, `v2/`, `v2_1/`, `v2_2/`, `v2_3/`, and `v2_4/` remain byte-identical (`11` frozen PDFs verified by `scripts/verify_lansa_v2_5.py`).
- **New spiking-network simulations:** `0` (all figures generated strictly from retained empirical, simulation, and analytical artifacts, plus deterministic single-neuron `AdEx2Comp` integration for `Fig. S6A–B` and exact linear cable / FFT replay from retained `.npz` archives).

## Figure-to-Source Mapping

### Main Figures (`scripts/generate_lansa_v2_5_main_figures.py`)
- `fig1_phenomenon_and_anatomy.png`: `results/lansa_nulls/forward_lfp_route_a/evidence_packet_data.json` (empirical `PROTO` + conceptual cellular microcircuit schematic, explicitly labeled not reconstructed morphology).
- `fig2_spiking_and_laminar_spectra.png`: `results/laminar_e2/t8_ref_n4000_s{1,2,3}_T8.npz`.
- `fig3_measurement_models_and_lfp_divergence.png`: `evidence_packet_data.json`, `results/lansa_nulls/node0c_factorial/summary.json`, `results/anatomy/lansa_v2_referee_adjudication.json`.
- `fig4_compartment_perturbations.png`: `results/lansa_nulls/cl1_tier3_stage1/stage1_summary.json` (14 driven frequencies, `n=8` seeds), `stage2a/stage2a_summary.json`, `stage2b_residuals/stage2b_residuals_summary.json`.
- `fig5_apical_geometry_and_macaque_areas.png`: `evidence_packet_data.json`, `results/anatomy/lansa_hierarchy_and_t4_bounds.json`, `lansa_heterogeneity_and_coherence.json` (no bars beyond `|ξ| = 1.0`).
- `fig6_source_identifiability_and_csd.png`: `results/anatomy/lansa_noise_and_identifiability.json`, `lansa_heterogeneity_and_coherence.json` (Panel D: actual current-source & sub-grid silent mode profiles).
- `fig7_integrative_model.png`: Integrative synthesis distinguishing demonstrated spiking results (solid), analytical/reduced explanations (dashed), and prospective biological hypotheses (dotted).

### Supplementary Atlas (`scripts/generate_lansa_v2_5_supplement_atlas.py`)
- **Part I (`S1–S4`):** `docs/laminar_motif/data/lansa_lfp_Y.json` (`11` macaque areas + `PROTO`).
- **Part II (`S5–S10`):** `results/laminar_e2/t8_ref_n4000_s{1,2,3}_T8.{json,npz}`, `t1_sst*_verdict.json`, `t1_sstd*_verdict.json`, `outputs/pve_kin_1b_stage2/*.npz`, `outputs/lansa_cl1_t3_stage1/prod/cl1_t3_s1_A0_B0_C0_s1_T8.npz`, and `scripts/lansa_cl1_tier2_qual.py` (`AdEx2Comp` single-neuron integration for `S6A–B`).
- **Part III (`S11–S16`):** `results/laminar_e2/t8_ref_n4000_s{1,2,3}_T8.npz` + `scripts/lansa_node0c_factorial.py` (`build_node0c_kernels()`), `results/lansa_nulls/node0b_source_decomp/summary.json`, `node0c_factorial/summary.json`, `cl1_tier2_2comp/summary.json`, `cl1_tier2_decomp/decomp_summary.json`.
- **Part IV (`S17–S21`):** `results/lansa_nulls/cl1_tier2_qual/qual_summary.json`, `cl1_tier3_stage1/stage1_summary.json`, `stage2a/stage2a_summary.json`, `stage2b/stage2b_summary.json`, `stage2b_residuals/stage2b_residuals_summary.json`, plus retained `outputs/lansa_cl1_t3_stage{1,2a,2b}/prod/*.npz` for exact FFT transfer functions.
- **Part V (`S22–S26`):** `results/anatomy/lansa_t4_coherence_and_asymmetry.json`, `lansa_hierarchy_and_t4_bounds.json`, `lansa_heterogeneity_and_coherence.json`, `macaque_population_tensor.json`, `lansa_identifiability_and_constraints.json`, `lansa_noise_and_identifiability.json`, `docs/laminar_motif/data/lansa_lfp_Y.json`.
