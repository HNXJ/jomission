# LANSA anatomy references: claim verification (2026-12-03)

Verification at integration of PR #6 (`LANSA_ANATOMY_REFS_SYNTHESIS_2026-12-03.md`, author K. Wilbur). Independent
assessments by Sonnet and Neon (gemini-4-neon-high) agreed on the corrections to B6, B11, M6 and R1.

Sources read: Mulvey et al. bioRxiv 10.1101/2024.03.27.587084 v2 (2026-10-31) full-text HTML; Glatigny et al. bioRxiv
10.1101/2024.10.31.621258 v1 full-text HTML; Brigande et al. J Neurosci 46(42) e0192262026, PMC13634205 full text
(NCBI efetch XML). Figures, figure axis labels and supplementary tables were not readable by these routes: claims
resting on them are UNVERIFIED here (the author reports reading the PDFs).
Bibliography: all 17 new or changed entries matched Crossref (title, authors, journal, volume, pages); the 8 entries
that lacked a DOI Crossref has received one at integration.

| # | Synthesis claim | Status | Source evidence |
|---|---|---|---|
| M1 | Mulvey antibodies: Swant mouse monoclonal PV AB_10000343, CB D28k AB_10000347, CR AB_10000320 | OBSERVED | Methods: "mouse monoclonal anti-PV (RRID:AB_10000343) ... produced by Swant" |
| M2 | Mulvey staining chromogenic DAB | UNVERIFIED | text cites the Ichinohe et al. 2003 protocol; "DAB" not in main text |
| M3 | NG IHC from MBRC subject B68 | PARTIAL | B68 (M. mulatta, 18 y) from MBRC used "for supplemental histology"; NG-only-from-B68 not shown in text |
| M4 | density in cells/um^3; Fig 1C axis says cells/mm^3 | PARTIAL | text and Fig 1C caption: "relative density (cells/um3)"; the axis label is in the image, unread |
| M5 | 21 bins, -0.6..0.4, interpolation to [-0.65,0] and [0,0.45), 23 bins, outer two dropped | OBSERVED | Methods, uniform space transformation, verbatim |
| M6 | rescale / z-score within each area and cell type | PARTIAL | text: "applied a z-score to the feature dimension (cell-types or frequencies)"; plots show "relative density"; per-area-per-type rescaling inferred, not stated |
| M7 | conserved across 11 areas; CB mean r = 0.70 | OBSERVED | CR 0.81, CB 0.70, PV 0.64, NG 0.53, all p < 0.001; 11 areas, 55 pairs |
| M8 | PV bimodal L3/L4 peak near -0.10 | PARTIAL | "bimodal peak in layers 3 and 4, with the L4 peak appearing more prominent"; -0.10 is from the figure (also stated in our results.tex) |
| M9 | PMD aligned to mid-L4 = 0 | DERIVED | every area, PMD included, uses depth relative to mid-L4; how mid-L4 is placed in agranular PMD is not stated |
| M10 | E/I predictor NG/(PV+CB+CR) | OBSERVED (approx.) | "z-score of the pyramidal cell distribution divided by the cumulative distributions of the inhibitory cell types" |
| M11 | treats CB as colocalizing with SST, CR with VIP | OBSERVED | intro: CB "often colocalize with SST in primates"; CR "often co-express VIP"; Discussion names SST/VIP/5HT3aR as hard to stain |
| M12 | high NG in bin -0.55 (L1/L2 border) | UNVERIFIED | figure-level claim |
| G1 | Glatigny: NeuN normalization, PV/CR/NeuN triple label on same section, 20 um coronal | OBSERVED | Methods; "triple immunolabeling against PV, CR as well as NeuN"; "20 um-thick sections" |
| G2 | primary antibodies GP72, CG1, PA5-50366, MAB377 | UNVERIFIED | in Table S3; text gives only the secondaries (Alexa 594 neuron, 488 CR, 350 CB, 647 PV) |
| G3 | 13 SST and 1 VIP antibodies failed in macaque | PARTIAL | text: VIP and SST "worked well in mice, but not in macaque monkey cortex (Table S1)"; counts are in Table S1 |
| G4 | ~11% PV / ~2% CR in V1, CR-rich vlPFC/ACC, ~5-fold shift | UNVERIFIED | figure values |
| G5 | CB drop visual -> frontal (~6% -> ~2.7%); CB in L2/3 pyramidal cells | PARTIAL | "with a drop in density between visual cortex and frontal cortex in monkeys"; "CB is expressed ... even in pyramidal cells" (refs 45, 47, 66); percentages from figure |
| G6 | ACC agranular separated; PV unimodal mid-layer peak | OBSERVED | "agranular frontal cortex which lacks a layer 4 (ACC ...)"; PV "peaking in the middle layers" |
| G7 | Fig S5 caption (PV-CR)/(PV+CR) vs plotted (CR-PV) | PARTIAL | caption says (PV-CR)/(PV+CR); Fig 3 caption says (CR-PV)/(PV+CR); what S5 plots is image-level |
| G8 | Fig S5 replots mouse VIP from Kim et al. (2017) | OBSERVED with source inconsistency | caption: "For Kim et al. 2019, VIP instead of CR"; reference list: Y. Kim et al., Cell 171, 456-469 (2017) |
| G9 | Table 1 PV/CR transpositions | UNVERIFIED | table image |
| G10 | n: 2 macaques (M. mulatta), mice | OBSERVED | "Two adult male macaque monkeys (Macaca mulatta)"; 3 mice per analysis, 6 total |
| B1 | triple IF n = 12,247 CBP-ir neurons, V1-MT/V5 | OBSERVED | six areas V1, V2, V3, V3A, V4, MT/V5; three macaques (A3, A8 M. mulatta; A4 M. nemestrina) |
| B2 | 4-FISH n = 102,934 cells; MERFISH n = 534,590 | OBSERVED | 4-FISH 7 sections, 1 animal (A24); MERFISH 3 sections, 2 animals (A24, A25) |
| B3 | 4.0% of CBP-ir co-express >= 2; 9.3% of CBP+ mRNA | OBSERVED | 485 of 12,247; 316 of 3,409 |
| B4 | PV+ 24% GAD1- V1 | OBSERVED | 24.5% at cutoff 3 copies; 5.3% at 6 copies |
| B5 | other Fig 6 fractions (PV VGAT-, CB, CR, V2) | UNVERIFIED | Fig 6 radial plots / Table S2 |
| B6 | MERFISH GAD1-/VGAT-/VGLUT1+/PV+ median VGLUT1 106 copies | OBSERVED, scope caveat | from a low-sensitivity MERFISH PV probe the paper does not use for quantification; the <10% prior estimates are reproduced by the 4-FISH cutoff shift (3 -> 6 copies) |
| B7 | Table 9 CB+ 51/42 (V1), 69/59 (V2); CR+ 68/50, 70/47; SST+ 82%; VIP+ 85-88%; SST+/CB+ 94-97% GAD1+; VIP+/CR+ 93% | OBSERVED | Table 9 rows |
| B8 | Tables 7-8 overlaps (62/36, 62/54 V1; 54/39, 51/75 V2) | OBSERVED | Tables 7, 8 (4-FISH, A24) |
| B9 | dip p = 0.99 CB and CR; AUC 0.635-0.700; TPR 0.33-0.40, FPR 0.05-0.15; cost ratios 3:1-5:1 | OBSERVED | Results, criterion 2 (IF dip) and MERFISH ROC |
| B10 | PV/CB/CR leaves 25% V1, 33% V2; PV/SST/VIP 22%, 30% | OBSERVED | criterion 3 |
| B11 | macaque VIP+ cells lack 5-HT3R | OBSERVED with caveats | Discussion: "unpublished data"; the sentence's subject is "putatively inhibitory CB+ neurons ... express VIP" (likely CR+); not a published measurement |
| B12 | SST and VIP rare in layers 4-6 | OBSERVED | Discussion statement on macaque cortex ("rarely found in layers 4-6"), not a V1/V2 laminar count |
| B13 | 46-49% of GAD1+/VGAT+ co-express VGLUT1 mRNA | OBSERVED | Table 6 (MERFISH) |
| R1 | lansa_density_X.json used only to scale module size N_E | DERIVED, incomplete | caminos_stack.lansa_bins: median over areas of X summed over types scales N_E per bin; in-degree follows through p = K/N_E (results.tex:18-19) |
| R2 | SST/PV ramp 0.25/1/2 imposed, against CB profile; built PV 868/344/159 vs PV L4 peak | OBSERVED | results.tex:18-26; caminos_stack.py RHO, RHO_LO/HI |
| R3 | (not in synthesis) lansa_density_X.json mapping_note says "CB maps to SST and CR to VIP by overlap" | OBSERVED | Brigande Tables 7-9 show partial overlap only; NG values in X are of the same order as PV, so X is unlikely to be raw cells/um^3 across types (INFERRED), and lansa_bins sums types |
