# T8B raw outputs: durable storage (2026-12-02)

Owner closure ruling: "Preserve all raw outputs in durable storage with checksums and retrieval instructions. Git
storage is not mandatory."

- Location: vlix `/mnt/f/warehouse/jomission_raw/SCI-LANSA-T8B/` (F: warehouse drive, long-term role; ntfs3, also
  readable from Windows vwin-pc as `F:\warehouse\jomission_raw\SCI-LANSA-T8B`). 67 files, 63 MB.
- Contents: the 15 run npz `t8b_{ref,dflat,drev,rflat,rrev}_n4000_s{1,2,3}_T8.npz` (gitignored); their 45
  `_motif.json`, `_motif.png`, `_similarity.json` (not committed); the check-1 reference run
  `t8a_port_ref_n4000_s1_T8` (npz, json, log, verdict, motif, similarity; 7 files, not committed).
- Checksums: `docs/receipts/t8b_raw_storage.SHA256SUMS` (a copy of the warehouse `SHA256SUMS`). The copy was verified
  with `sha256sum -c` (all 67 OK); the port npz hash matches the prefix fcad6c7e5a77c499 in `t8b_result.md`.
- Committed run json, log and verdict files stay in git (`results/laminar_e2/`), not duplicated here except the port run.

Retrieval into a checkout (the analysis scripts read `results/laminar_e2/`; set `JOMISSION_CHECKOUT` to the clone
path first, as AGENTS.md requires):

```bash
cp -p /mnt/f/warehouse/jomission_raw/SCI-LANSA-T8B/*.npz "$JOMISSION_CHECKOUT/results/laminar_e2/"
```

```bash
cd "$JOMISSION_CHECKOUT" && grep '\.npz$' docs/receipts/t8b_raw_storage.SHA256SUMS | (cd results/laminar_e2 && sha256sum -c)
```

Single copy on one physical disk; a second host copy is not made (OPEN: off-host backup).
