# EPH-1 pre-seal record (2026-12-03)

Spec `docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md` revision 13 and packet
`docs/laminar_motif/EPH1_SEAL_PACKET_2026-12-02.md`, on dev at 31d546b (PROJECT_CHECK_PASS, tier 0 261 passed).
This record is additive; the spec text is unchanged.

## Owner rulings (Hamm, 2026-12-03, verbatim)

"Approve EPH-1 revision 13, including the revised positive control, phase control by design, per-module R_m and
retention of D_pipe."

"Resolve laminar_bounds against the original source before sealing. If the source remains inaccessible, report the
specific unresolved coordinate assumption for my ruling."

"Once resolved, seal and run the complete declared EPH-1 protocol with n=10 paired seeds and the frozen engine SHA."

"Preserve all stop states, negative results, uncertainty, physiological calibration and T1 FAIL. No
outcome-informed retuning."

Packet section 6 items closed by these rulings: positive control (rev 11 rule), phase control by design, R_m
per-module (S 198, M 124, D 134 um), D_pipe kept. Open: laminar_bounds (below), then the seal itself.

## laminar_bounds: what the sources settle

| source | access | what it gives | class |
|---|---|---|---|
| Lichtenfeld, Mulvey et al. bioRxiv 10.1101/2024.03.27.587084v1, Methods 4.7 | read 2026-12-03 (biorxiv.org full text) | "standardized space": depth = (cell depth - mid-L4 depth) / total cortical depth, top to bottom = 1, negative superficial; worked example -750 / 2000 = -0.375; laminar boundaries from adjacent Nissl sections, shrinkage-corrected | OBSERVED |
| same, Methods 4.11 | same | "uniform laminar space": superficial and deep halves stretched separately to 0..-0.5 and 0..+0.5 (one stretch factor per area and monkey on each side) | OBSERVED |
| LANSA manuscript (2-Laminar-Cellular_Architecture_Manuscript.pdf) p12 | via `docs/laminar_motif/item02_digest_receipt.txt` rows 25-26 (97 of 97 matched) | 21 bins -0.6:0.4, step 0.05; "60% above the middle of layer 4 and 40% below" | OBSERVED (digest) |
| `LANSA_processed_cyto.mat`, `laminar_bounds` (7 boundaries x 11 areas, `LANSA_Analysis_Pipeline.m:57`) | only copies under `/mnt/c/Quarantine/byod_2026-11-10/` (E/archive/lansa_private/... and E/repos/jomission/local/inputs/lansa/), not opened; no copy on D, E, F, H, I, K or in any repo history or archived bundle searched 2026-12-03 | per-area layer boundaries in the -0.6..0.4 axis | UNKNOWN |

The import digest of the .mat is recorded (`docs/laminar_motif/data/lansa_density_X.json` `source.sha256`
`232423401cca1c60974b0ff644ce4f966f9ca2e49c0224060d6def912f2c1f63`, 8,736 bytes), so a released copy can be
checked byte for byte against the file X came from.

## The unresolved coordinate assumption

Two readings of the LANSA -0.6..+0.4 axis fit the sources, and they differ in what is unknown:

- (A) 4.7 standardized space, no stretch (the spec's reading, section 4 z_m row): depth is a true proportion of
  total thickness, so `z = -depth_rel_L4 x T` is exact for the module centers whatever f is, f being the fraction
  of thickness above mid-L4. Only the cortex ends move: pia at -f, white matter at 1 - f, so the slab clipping at
  -0.6 and +0.4 (S outer bound +1050 um, D outer bound -700 um) holds only at f = 0.6.
- (B) a 4.11-type stretch with a 60/40 split (ASSUMED alternative: the manuscript's "60% above the middle of layer 4
  and 40% below" allows it, nothing shows it): one unit is f T / 0.6 above mid-L4 and (1 - f) T / 0.4 below, so f
  also moves the centers.

Both readings agree at f = 0.6. Assumption for ruling: **mid-L4 lies at 0.6 of cortical thickness from pia (f = 0.6)
in the column EPH-1 models.** The column's densities are cross-area (`scripts/lansa_module_density.py`, per-area
module means, median over the 11 areas), while T = 1750 um is a macaque V1 in vivo value (spec section 4, bracket
1500-2000); the axis is a proportion, so T only scales it, and the 4.7 shrinkage correction makes the Nissl depths
fresh-tissue depths comparable with T (INFERRED).

Effect of f under (B), the larger one (DERIVED at T = 1750 um; f values are illustrations, not a cited range):

| f | z_S (um) | z_D (um) | S-D separation (um) |
|---|---|---|---|
| 0.5 | +583 | -656 | 1240 |
| 0.6 | +700 | -525 | 1225 |
| 0.7 | +817 | -394 | 1210 |

The separation moves by at most 1.2%; the M-to-S and M-to-D distances move by up to 117 and 131 um. Under (A) the
centers do not move and only the outer slab bounds do.

Falsifier in `laminar_bounds` (7 boundaries per area, pia to white matter): first and last boundaries at exactly
-0.6 and +0.4 in every area means the axis was stretched (reading B), and f cannot be recovered from this file;
other values mean reading (A), with f = -(first boundary) per area.

Options (ranked):
1. Hamm releases one quarantined copy of `LANSA_processed_cyto.mat` (8,736 bytes) for reading. After the SHA-256
   check, the falsifier above is applied: under (A), f is the mean over the 10 granular areas (the pipeline zero-fills
   agranular PMD and averages over 11, `LANSA_Analysis_Pipeline.m:52-60`, which f must not copy), and z_m and the
   slabs are re-derived before the seal; under (B), the file cannot give f and option 2 or 3 applies. No simulation
   output is seen in either case.
2. Rule f = 0.6 as ASSUMED: declared, never compensated, like sigma and T (spec section 6 option (a)); seal now.
3. Rule f = 0.6 and add a declared geometry sensitivity arm (alpha = 1 at f = 0.5 and 0.7, seeds 1-10, stationary
   and pulsed, 40 more runs) to the protocol before the seal. This changes the approved protocol.
4. Name another source for f.
