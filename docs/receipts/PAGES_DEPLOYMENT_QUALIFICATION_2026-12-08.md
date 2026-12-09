# GitHub Pages Deployment Qualification Receipt (2026-12-08)

**Target URL (upon `main` deploy):** `https://hnxj.github.io/jomission/index.html`
**Candidate Branch:** `dev` (qualified for `main` fast-forward promotion; per-SHA owner approval required)
**Baseline `origin/main`:** `6aab7f4ebffc87d2214e0eea73b68a38ce8d3178`
**Deploy Policy (`OPEN-07` / Q23):** `.github/workflows/pages.yml` builds on `[main, dev]` and deploys from `refs/heads/main` only. **No `main` push is performed without Hamm's explicit per-SHA authorization.**

---

## 1. Unified Canonical Frontend (Zero Parallel Registries)
- `index.html` (`Dashboard`) integrates live firewall-screened project status (`manifests/current_state.json`, `manifests/todo.json`, `docs/OPEN.md`), six interactive scientific sections (`LANSA`, `Anatomy`, `Circuitry`, `Biophysics`, `Fixation`, `Publications`), and preserved historical Gen-2 gate/seal/evidence panels under one navigation system (`site-src/manifest.json` + `scripts/build_pages.py`).
- `manifests/public_pages_allowlist.json` stores zero manual `sha256`, `bytes`, or `source_commit` duplicates (except `expected_sha256` on frozen `paper/jomission_lansa/main.pdf` as a tamper guard); `scripts/build_pages.py` auto-derives them directly from disk and git at build time.
- `scripts/export_atlas_data.py` auto-derives `atlas_bundle.json` from canonical repo JSONs with strict RFC 8259 float sanitization (`allow_nan=False`) and omission-firewall screening (`(?<!j)omission|oxm|blind`).

---

## 2. Complete `origin/main..dev` Delta Verification
- **Delta scope (`audit_main_dev_delta.py`):** `161+` commits, `395+` changed files across `LANSA` (`results/lansa_nulls`, `paper/jomission_lansa_v2`), `Anatomy` (`jomission/anatomy`, `results/anatomy`), `Fixation` (`jomission/fixation_boat`, `paper/jomission_fixation_v1`), `Harness` (`jomission/harness`), and `Pages` (`site-src/`, `scripts/`, `manifests/`).
- **Workflows diff (`.github/`):** `NONE` (no hosted CI added or altered; `pages.yml` and `project-check.yml` untouched).
- **Secrets scan:** `0` hits.
- **Frozen baseline:** `paper/jomission_lansa/main.pdf` SHA-256 = `abb150e591655215baf69b32583e7332a62866cc5933d0305bbcc488a841d8f4` (intact).
- **Omission firewall & holds:** `ReadOnly/misc/oxm0818_units.npy`, BSDC `CC BY-NC-ND 4.0` raw files, and Fixation `seed 2026` (`held_out_seed_2026_touched: false`) excluded/locked.
- **Tier-0 & `main..dev` test suites (zero simulation writes; `git status --porcelain results/` unchanged):**
  - All 37 tier-0 tests (`manifests/test_tiers.json`): `400 passed, 0 failed` (including 3 pre-existing `main..dev` tier-0 drift fixes: 5 sealed `results/*.json` registered in `manifests/sealed_artifacts.json`, 3 host `/mnt/` paths sanitized, and `docs/dashboard/index.html` + `dashboards/jomission/index.html` rebuilt).
  - All 31 new/modified `origin/main..dev` non-tier-0 test suites: `129 passed, 0 failed` (37 core LANSA/Fixation/Anatomy/Atlas + 55 CL1/PVE-KIN + 7 Herrera/Route-A-packet + 13 Node 0b/0c + 7 Node 0 replay + 6 Node 0 qual + 4 Route-A).
  - Scientific verifiers: `scripts/verify_lansa_v2_m3.py` (`VERIFY_LANSA_V2_M3_PASS`), `scripts/verify_fixation_v1.py` (`VERIFY_FIXATION_V1_PASS`).

---

## 3. Public-Artifact Authorization & Drive Restriction Proof (`manifests/public_pages_allowlist.json`)

Both unpublished manuscript candidate PDFs (`MS-LANSA-V2` and `MS-FIXATION-V1`) were moved out of public `ReadOnly/jomission-atlas` (`1R5X1PxUkVj6Y26NL6dF7uZZ0RWdAQU-N`) into owner-only folder `jomission-private-drafts` (`1K9aXq3Ov0SHEdAcWYXKUR6cxZhlTbjXA`), verified owner-only via `gdrive readonly permissions`, and verified **blocked** (`accounts.google.com` auth redirect) in isolated incognito Playwright Chromium. Their allowlist entries are metadata-only (`hosted: false`, `public_safe: false`, `public_url: null`, `gdrive_file_id: null`, `storage: "metadata_only"`).

| ID | Artifact | Track | Storage | Authorization Status | Unauth Incognito Drive Check |
|---|---|---|---|---|---|
| `MS-LANSA-V2` | `paper/jomission_lansa_v2/main.pdf` | LANSA | Metadata only (`jomission-private-drafts`, `10aiXdx...`) | **`PENDING_OWNER_MANUSCRIPT_RELEASE`** | **BLOCKED** (`auth_redirect: true`) |
| `Fig. V2-1` | `fig_v2_architecture_and_field_equations.png` | LANSA | `ReadOnly/jomission-atlas` (`1KgSXwK...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `Fig. V2-2` | `fig_v2_chen2023_anatomy_audit.png` | Anatomy | `ReadOnly/jomission-atlas` (`1kVWKEH...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `Fig. V2-3` | `fig_v2_cl1_t3_communication_and_residuals.png` | LANSA | `ReadOnly/jomission-atlas` (`1EA2Ehwe...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `Fig. V2-4` | `fig_v2_forward_lfp_closure.png` | LANSA | `ReadOnly/jomission-atlas` (`1EcYgUB_...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `MS-FIXATION-V1` | `paper/jomission_fixation_v1/main.pdf` | Fixation | Metadata only (`jomission-private-drafts`, `1_iNMbDS...`) | **`PENDING_OWNER_MANUSCRIPT_RELEASE`** | **BLOCKED** (`auth_redirect: true`) |
| `Fig. F1` | `fig_fixation_v1_foundations.png` | Fixation | `ReadOnly/jomission-atlas` (`1PgR_Ql6...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `Fig. F2` | `fig_fixation_v1_closed_loop_theory.png` | Fixation | `ReadOnly/jomission-atlas` (`19gPJ4dP...`) | `AUTHORIZED_COMPANION_FIGURE` | HTTP 200 OK |
| `MS-LANSA-V1-FROZEN` | `paper/jomission_lansa/main.pdf` | LANSA | Metadata only (`abb150e5...`) | `HELD_FROZEN_BASELINE` (not hosted) | N/A |

Folder `ReadOnly/jomission-atlas` (`1R5X1PxUkVj6Y26NL6dF7uZZ0RWdAQU-N`): `anyoneWithLink:reader`, holds ONLY the 6 authorized companion PNGs, HTTP 200 OK in isolated incognito Playwright Chromium (`7/7` public targets `ok: true`, `auth_redirect: false`).

---

## 4. Isolated Headless Chromium Qualification (`HEADLESS_QA_PASS`)
- **Desktop (`1280x800`):** Zero console errors, zero uncaught page errors, zero HTTP >= 400 responses across `index.html`, `lansa-profiles.html`, `chen2023-anatomy.html`, `network-equations.html`, `dipole-explorer.html`, `fixation-dynamics.html`, `manuscripts.html`, `dashboard/index.html`, `spectrolaminar.html`, and all 18 sidebar links (all HTTP 200).
- **Interactive Controls, Equations, Units & Missingness:** Verified live updates on all 6 sections, `F1` `L4=None`, `Opt` `QUARANTINED (CONFLICT_7A)`, `V4` `40.68%`, `SST/PV + 95% CI`, dynamic `+12.82 nS` (both readout & SVG), units (`pF`, `mV`, `nS`, `pA`, `mm`, `S/m`, `nV`), `Case 3 Active Probe`, `seed 2026: LOCKED`, and `Publications` (`3` `Metadata only (held)` entries, `6` Drive links, zero leaked restricted IDs, track filters `5/1/3/9`).
- **Mobile (`390x844`):** Verified `.nav-toggle` menu open/close and `scrollWidth == 390 == innerWidth` (0 px horizontal overflow) across `index.html`, `chen2023-anatomy.html`, `dipole-explorer.html`, `fixation-dynamics.html`, `manuscripts.html`.

---

## 5. Live Production Deployment & Verification Receipt
- **Deployed URL:** `https://hnxj.github.io/jomission/index.html`
- **Deployed `main` SHA:** `ba541d027a6ec878dea5d64e50de694bb35517fc` (promoted via Hamm's explicit per-SHA approval)
- **GitHub Actions `pages.yml` (`main`):** Run `48203538207` — `build` (`17s`, ID `147961613606`) + `deploy` (`10s`, ID `147961770659`) both `success`.
- **Live Headless Chromium Verification (`LIVE_PAGES_QA_PASS`):**
  - Provenance footer on live `https://hnxj.github.io/jomission/index.html` confirms `ba541d0`; `data/atlas/atlas_bundle.json` HTTP 200 (`zero_new_simulations: true`, `held_out_seed_2026_touched: false`).
  - All 6 interactive sections (`LANSA`, `Anatomy`, `Circuitry`, `Biophysics`, `Fixation`, `Publications`), `dashboard/index.html`, `spectrolaminar.html`, and all 18 sidebar links returned HTTP 200 with zero console, page, or HTTP >= 400 errors and `0 px` mobile (`390x844`) overflow.
  - Live `manuscripts.html` confirms `3` `Metadata only (held)` entries, `6` `Open on Drive` links (companion PNGs only), and zero restricted manuscript Drive IDs; unauthenticated incognito checks confirmed `7/7` public Drive targets HTTP 200 OK and `2/2` restricted manuscript PDFs blocked (`auth_redirect: true`).
