# EPH-1 calibration sources (2026-12-02)

Gathered by a subagent from full texts (PMC via NCBI E-utilities, Anastassiou 2011 publisher PDF mirror) or
abstracts where marked. The lead re-checked the quoted strings for Bikson 0.12, Deans 0.18, Radman ranges,
Anastassiou resistivity and 0.74 mV/mm, and Fröhlich 2.36 in the saved texts (`~/.cache/claude-tmp/ephaptic/src/`,
vlix, not durable). Units: 1 mV/mm = 1 V/m, so a polarization length lambda_p in mm equals mV per V/m.

| quantity | value | context | source |
|---|---|---|---|
| somatic polarization K, pyramidal | 0.12 +/- 0.05 mV per V/m, linear below 40 V/m | rat CA1, slice, field along the somato-dendritic axis | Bikson et al. 2004 J Physiol 557:175, doi 10.1113/jphysiol.2003.055772 |
| same | 0.18 mV per V/m at DC; about 0.4 of that at 50-60 Hz | rat CA3 somata, slice | Deans et al. 2007 J Physiol 583:555, doi 10.1113/jphysiol.2007.137711 |
| same, by class | lambda_p: L5/6 pyramidal -0.03 to 0.49 mm (n 14); L2/3 pyramidal -0.05 to 0.13 mm (n 8); interneurons -0.29 to 0.14 mm (n 15); examples L5 pyramidal 0.27, L5 fast-spiking -0.02 | rat M1 slice, P21-25, 36 C, anode pial | Radman et al. 2009 Brain Stimul 2:215, doi 10.1016/j.brs.2009.03.007 (ranges only; no class means in the text) |
| endogenous field in vivo | median peak 2.36 +/- 0.28 mV/mm, max 3.89 | ferret V1, anesthetized, slow oscillation | Fröhlich & McCormick 2010 Neuron 67:129, doi 10.1016/j.neuron.2010.06.005 |
| endogenous field, typical | under 5 mV/mm | introduction statement | Anastassiou et al. 2011 Nat Neurosci 14:217, doi 10.1038/nn.2727 |
| smallest effective field | 0.74 mV/mm entrains at 1 Hz; 5.58 mV/mm at 30 Hz | rat L5 pyramidal, synapses blocked, 35 C | Anastassiou et al. 2011 |
| somatic polarization, constant field | 0.49 +/- 0.12 mV at 2 mV/mm, 1.29 +/- 0.20 mV at 4 mV/mm (K about 0.25-0.32 mV per V/m, DERIVED) | ferret slice, infragranular neurons, n 11 | Fröhlich & McCormick 2010 (Results, Fig. 2G,H) |
| network threshold | 0.25-0.5 mV/mm | ferret slice, slow oscillation | Fröhlich & McCormick 2010 |
| extracellular resistivity | 2.5-3.8 Ohm m (sigma 0.26-0.40 S/m, DERIVED) | rat slice, point-source fit | Anastassiou et al. 2011, Fig. 1 legend |
| anisotropy | qualitative: tangential ratios 1.7 (L2/3), 1.4 (L4) | cat S1 (abstract) | Hoeltzell & Dykes 1979 Brain Res 177:61 |
| frequency dependence of sigma | none in gray matter | monkey V1 in vivo (abstract) | Logothetis et al. 2007 Neuron 55:809 |
| field as point-neuron input | added current I_E(t) from a ball-and-stick transfer; applied field, no feedback | LIF/EIF theory | Aspart et al. 2016 PLoS Comput Biol, doi 10.1371/journal.pcbi.1005206 |

Second pass (geometry; quotes for O'Kusky density and layer fractions, Beaulieu GABA fraction, Markram distances,
Kubota distances and Zhang thickness re-checked by the lead in `~/.cache/claude-tmp/ephaptic2/`):

| quantity | value | context | source |
|---|---|---|---|
| cortical thickness | about 1.5-2.0 mm in vivo; L1 about 120-150 um | macaque V1 | Zhang, Li, Callaway 2024 bioRxiv, doi 10.1101/2024.01.23.576944 |
| neuron density | about 120,000 per mm^3; about 200,000 under 1 mm^2; layers I-III 28%, IV 45%, V-VI 27% | macaque area 17 (abstract) | O'Kusky & Colonnier 1982 J Comp Neurol, doi 10.1002/cne.902100307 |
| GABA fraction | 20% (Beaulieu 1992, doi 10.1093/cercor/2.4.295) vs 11% (Kelly 2019, doi 10.1093/cercor/bhy072) | macaque V1 | conflict, unresolved; not used by EPH-1 (model sizes are fixed) |
| E->E contact distance | basal 63% at 82 +/- 35 um, apical oblique 27% at 145 +/- 59 um | rat S1 L5 (abstract) | Markram et al. 1997 J Physiol |
| PV basket -> pyramid | dendritic contacts 5.8-208.4 um, mean 82.5 +/- 50.0 um, plus somatic | rat frontal L5 | Kubota et al. 2015 eLife, doi 10.7554/eLife.07919 |
| axo-somatic share | basket terminals 10-37% axo-somatic (rat frontal), 10-70% (cat striate); 7% and 12% of inhibitory contacts axo-somatic in cat and monkey V1 | review text, citing Kawaguchi & Kubota 1998, Somogyi et al., Beaulieu & Colonnier 1985, Beaulieu et al. | Kubota, Karube, Nomura, Kawaguchi 2016 Front Neural Circuits 10:27, doi 10.3389/fncir.2016.00027 (review; saved text pmc4842771, `ephaptic2/`) |
| SST Martinotti targets | 71% on shafts; tuft, apical and basal dendrites | rat S1 (abstract) | Wang et al. 2004 J Physiol |
| basal field radius | equivalent radius about 113-118 um (DERIVED from areas) | macaque V1 L3, L5 | Elston & Manger 2014; Oga, Elston, Fujita 2017 |

NOT FOUND: per-layer anatomical thickness and per-layer density in macaque V1; apical dendrite extent; an SST
synapse distance distribution; absolute laminar conductivities (Goto 2010, Logothetis 2007 full texts were not accessible); PV vs SST
polarization separately; any network model with closed-loop field feedback and its coupling form; module geometry
(column radius, laminar depths in um, soma-synapse separation).
