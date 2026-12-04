# Mazzoni 2015 RWS: constants confirmed, GABA sign conflicts with the model's proxy (2026-12-03)

Status: OPEN, owner decision. Nothing in code, results or manuscript claims changed by this receipt.

## Source reads

Two independent web reads (Claude web-fetch subagents, separate contexts) of Mazzoni et al. 2015, PLoS Comput Biol
11(12): e1004584, DOI 10.1371/journal.pcbi.1004584, Europe PMC full-text XML PMC4682791 (MathML), and the PLOS page.

| item | read 1 | read 2 | class |
|---|---|---|---|
| RWS (Table 1G; Eq 4, MathML) | [Σ_pyr AMPA(t − 6 ms) − 1.65 · Σ_pyr GABA(t)] | same, equation id e006 | observed |
| WS (Eq 3) | [Σ_pyr AMPA(t − τ_AMPA) − α Σ_pyr GABA(t − τ_GABA)]; α multiplies GABA | not read | observed |
| absolute-value bars in RWS | none | none | observed |
| 1.65 | average across depths of the optimal WS α (Fig 5A) | from summary only | observed (read 1) |
| current signs | PSC = J_syn · A · (...) (Table 4E), J_syn interneuron→pyramidal −0.145 nA (Table 4C); J_GABA −1.7 mV (Table 2); Table 1G "AMPA and GABA have opposite signs" | J_GABA −1.7 mV, J_AMPA-cort 0.42 mV (Table 2); Table 1G same note | observed |
| Σ\|I\| and ΣI | WS with equal delays and α = 1 and −1; Eq 2 Σ\|I\| = Norm[Σ AMPA − Σ GABA] | not read | observed (read 1) |
| conditions | reference 3D LIF network, current-based synapses; RWS stated to perform well across tested conditions, not re-optimized per condition | not read | observed (read 1) |

Derived (both reads): with AMPA > 0 and GABA < 0, RWS = |AMPA(t − 6 ms)| + 1.65 |GABA(t)| in magnitudes; the GABA
term adds. Read 1's Eq 2 gives the same result for Σ|I| (= |AMPA| + |GABA| only if GABA < 0).

## Model proxy (observed in code and text)

`scripts/e2_motif_figure.py:7`, `:49` and `paper/jomission_lansa/sections/methods.tex:173-179` (line numbers at fdf0541):
|I_AMPA(t − 6 ms)| − 1.65 |I_GABA(t)| with I = g (V − E_rev) at V = −65 mV, i.e.
L_u = 65 g_AMPA(t − 6 ms) − 24.75 g_GABA(t). The GABA term subtracts. `methods.tex:178` says the absolute values
"only fix the sign convention".

## Conflict

The delay (6 ms) and the coefficient (1.65) match the paper. The sign of the GABA contribution does not: in the
paper's convention RWS adds the scaled GABA magnitude; the model subtracts it. `methods.tex:171` attributes the form
"a delayed AMPA term minus a scaled GABA term" to the RWS construction; that wording matches the paper's signed
equation but not the model's magnitude form. The same proxy is used by every LANSA LFP result, EPH-1
(`docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md:225-227`), the Allen V1 replica spec
(`docs/laminar_motif/ALLEN_V1_REPLICA_SPEC.md:107`) and the planned H03/H05a lineages.

Not established here: whether the model's GABA input sign convention could make the two agree (the model's
conductance-based currents at −65 mV are inward for AMPA and outward for GABA, so their signs are also opposite,
and taking magnitudes before subtracting is what reverses the paper's sum); how much the motif readouts change
under the paper's form. Both are checkable without new simulation: the saved g_AMPA and g_GABA give L_u under
either form.

## Options (ranked)

1. Keep the sealed proxy as the model's declared readout; correct the attribution: state the paper's RWS form, that
   the model's proxy differs in the GABA sign, and report a descriptive re-score of the main readouts under the
   paper's form from saved conductances (no new simulation; exploratory, not a pass/fail change). Sealed verdicts
   stand under their declared proxy.
2. Correct the attribution only; no re-score.
3. Adopt the paper's form for new lineages (H03/H05a) as a declared readout change before sealing; keep sealed
   results under the old proxy.
