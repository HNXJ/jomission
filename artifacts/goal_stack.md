# Goal stack (jomission)

Ratified 2026-12-07 by Hamm (`proceed nonstop with recommendations`) from `docs/GOALS_PROPOSED.md` (`P-01..P-06`) alongside the two-manuscript bioRxiv programme (`artifacts/biorxiv_two_manuscript_goal.md`). Preserves `Auth N0`, `Auth C`, `EPH-2`, and `main` owner holds.

| Id | Goal | Source / Closing check | Status |
|---|---|---|---|
| `G-1` (`P-01`) | Omission removes the input while preserving stimulus-slot timing | `README.md:82`; `pytest` timing/slot tests pass | active |
| `G-2` (`P-02`) | Continuous trajectory without resetting `(X, H, Theta, D)` across trial boundaries; `H/HDP` survives boundaries | `README.md:14, :81`; continuity tests pass | active |
| `G-3` (`P-03`) | Frozen evaluation `T1` to `T7` | `README.md:60-69`; sealed receipts pass | active |
| `G-4` (`P-04`) | JaxFNE source and readout outputs: spikes, MUAe-like, LFP-like, CSD-like, band and TFR | `README.md:58, :83`; readout checks pass | active |
| `G-5` (`P-05`) | Each lineage acceptance report lists all four visualization paths (`V0` to `V3`) | `manifests/visualization_contract.json:78`; report check passes | active |
| `G-6` (`P-06`) | Dashboard renders each results file as a figure, not only an inventory row | Owner request `2026-11-03`; dashboard figure check passes | active |
| `G-7` | Complete two-manuscript bioRxiv / LANSA `H_CL1_T3` programme (`artifacts/biorxiv_two_manuscript_goal.md`) | `cl1-t3` Stage 1 & Stage 2A sealed (`bb8ba48`); remaining held runs (`Auth N0`/`Auth C`/`EPH-2`) await Hamm | active |
