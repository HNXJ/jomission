# GitHub Pages Deployment Qualification Receipt (2026-12-08)

**Target URL (upon `main` deploy):** `https://hnxj.github.io/jomission/index.html`
**Candidate Branch:** `dev` (qualified from `77e7e97` with unified `Dashboard` + auto-derivation + headless QA fixes)
**Baseline `origin/main`:** `6aab7f4ebffc87d2214e0eea73b68a38ce8d3178`
**Deploy Policy (`OPEN-07` / Q23):** `.github/workflows/pages.yml` builds on `[main, dev]` and deploys from `refs/heads/main` only. **No `main` push is performed without Hamm's explicit per-SHA authorization.**

---

## 1. Unified Canonical Frontend (Zero Parallel Registries)
- `index.html` (`Dashboard`) integrates live firewall-screened project status (`manifests/current_state.json`, `manifests/todo.json`, `docs/OPEN.md`), six interactive scientific sections (`LANSA`, `Anatomy`, `Circuitry`, `Biophysics`, `Fixation`, `Publications`), and preserved historical Gen-2 gate/seal/evidence panels under one navigation system (`site-src/manifest.json` + `scripts/build_pages.py`).
- `manifests/public_pages_allowlist.json` stores zero manual `sha256`, `bytes`, or `source_commit` duplicates (except `expected_sha256` on frozen `paper/jomission_lansa/main.pdf` as a tamper guard); `scripts/build_pages.py` auto-derives them directly from disk and git at build time.
- `scripts/export_atlas_data.py` auto-derives `atlas_bundle.json` from canonical repo JSONs with strict RFC 8259 float sanitization (`allow_nan=False`) and omission-firewall screening (`(?<!j)omission|oxm|blind`).

---

## 2. `origin/main..dev` Delta Audit (`6aab7f4..77e7e97`)
- **Commits:** `159` commits; `394` changed files (65 `results/lansa_nulls`, 60 `docs/laminar_motif`, 57 `results/viz`, 19 `docs/receipts`, 18 `paper/jomission_lansa`, 7 `site-src/pages`, 7 `paper/jomission_lansa_v2`, 5 `paper/jomission_fixation_v1`, plus `jomission/{anatomy,fixation_boat,harness}`, `tests/`).
- **Workflows diff (`.github/`):** `NONE` (no hosted CI added or altered; `pages.yml` and `project-check.yml` untouched).
- **Secrets scan:** `0` hits.
- **Frozen baseline:** `paper/jomission_lansa/main.pdf` SHA-256 = `abb150e591655215baf69b32583e7332a62866cc5933d0305bbcc488a841d8f4` (intact).
- **Omission firewall & holds:** `ReadOnly/misc/oxm0818_units.npy`, BSDC `CC BY-NC-ND 4.0` raw files, and Fixation `seed 2026` (`held_out_seed_2026_touched: false`) excluded/locked.

---

## 3. Public-Artifact Authorization Audit (`manifests/public_pages_allowlist.json`)

| ID | Artifact | Track | Storage | Authorization Status | Unauth Drive Check |
|---|---|---|---|---|---|
| `MS-LANSA-V2` | `paper/jomission_lansa_v2/main.pdf` | LANSA | `ReadOnly/jomission-atlas` (`10aiXdx...`) | **`PENDING_OWNER_MANUSCRIPT_RELEASE`** | HTTP 200 OK |
| `Fig. V2-1` | `fig_v2_architecture_and_field_equations.png` | LANSA | `ReadOnly/jomission-atlas` (`1KgSXwK...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `Fig. V2-2` | `fig_v2_chen2023_anatomy_audit.png` | Anatomy | `ReadOnly/jomission-atlas` (`1kVWKEH...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `Fig. V2-3` | `fig_v2_cl1_t3_communication_and_residuals.png` | LANSA | `ReadOnly/jomission-atlas` (`1EA2Ehwe...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `Fig. V2-4` | `fig_v2_forward_lfp_closure.png` | LANSA | `ReadOnly/jomission-atlas` (`1EcYgUB_...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `MS-FIXATION-V1` | `paper/jomission_fixation_v1/main.pdf` | Fixation | `ReadOnly/jomission-atlas` (`1_iNMbDS...`) | **`PENDING_OWNER_MANUSCRIPT_RELEASE`** | HTTP 200 OK |
| `Fig. F1` | `fig_fixation_v1_foundations.png` | Fixation | `ReadOnly/jomission-atlas` (`1PgR_Ql6...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `Fig. F2` | `fig_fixation_v1_closed_loop_theory.png` | Fixation | `ReadOnly/jomission-atlas` (`19gPJ4dP...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `MS-LANSA-V1-FROZEN` | `paper/jomission_lansa/main.pdf` | LANSA | Metadata only (`abb150e5...`) | `HELD_FROZEN_BASELINE` (not hosted) | N/A |

Folder `ReadOnly/jomission-atlas` (`1R5X1PxUkVj6Y26NL6dF7uZZ0RWdAQU-N`): `anyoneWithLink:reader`, HTTP 200 OK in isolated incognito Playwright Chromium (`auth_redirect: false`, `access_err: false`).

---

## 4. Isolated Headless Chromium Qualification (`HEADLESS_QA_PASS`)
- **Desktop (`1280x800`):** Zero console errors, zero uncaught page errors, zero HTTP >= 400 responses across `index.html`, `lansa-profiles.html`, `chen2023-anatomy.html`, `network-equations.html`, `dipole-explorer.html`, `fixation-dynamics.html`, `manuscripts.html`, `dashboard/index.html`, `spectrolaminar.html`, and all 18 sidebar links (all HTTP 200).
- **Interactive Controls, Equations, Units & Missingness:** Verified live updates on all 6 sections, `F1` `L4=None`, `Opt` `QUARANTINED (CONFLICT_7A)`, `V4` `40.68%`, `SST/PV + 95% CI`, `+12.82 nS`, units (`pF`, `mV`, `nS`, `pA`, `mm`, `S/m`, `nV`), `Case 3 Active Probe`, `seed 2026: LOCKED`, and `Publications` track filters (`5/1/3/9`).
- **Mobile (`390x844`):** Verified `.nav-toggle` menu open/close and `scrollWidth == 390 == innerWidth` (0 px horizontal overflow) across `index.html`, `chen2023-anatomy.html`, `dipole-explorer.html`, `fixation-dynamics.html`, `manuscripts.html`.
- **Visual Inspection:** Inspected rendered desktop & mobile PNG screenshots; external `.svg-legend` strips and `hideXTicks` on `Fig. A2` eliminated all legend/axis overlaps.
