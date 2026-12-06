# Jomission Agent Reliability Policy

Scope: Generalized execution policy for agents operating on this repository and its project artifacts. Applies to review, implementation, testing, analysis, scientific work, documentation, repository operations, and handoffs unless a more specific authoritative instruction overrides it.

Authority: Project-level harness policy. Scientific claims remain governed by project truth, evidence, and frozen specifications.

---

## Project Rules (read first)
- Start: `python scripts/project_check.py` must end `PROJECT_CHECK_PASS` (full pass needs network plus tier-0; the quick contract is `--offline --no-tests`); read `manifests/current_state.json`, the next item in `manifests/todo.json`, and only the artifacts it names; then follow `.claude/skills/jomission-gate-runner`. Reconstruct history only when a contradiction appears.
- Default workflow (strongly recommended for all goal-directed work here and in subprojects): PREE+GDSS blocks per `$JOMISSION_CHECKOUT/.claude/skills/jomission-pree-gdss/SKILL.md` (the jomission root skill; this repository has no `.claude/` of its own). Close each block with a non-writer reviewer check, a keeper's block receipt and an orchestrator's choice of the next formation. Gates, seals and owner-reserved acts are unchanged.
- Authority over actions, highest first: current explicit owner order > current explicit reviewer order > sealed results and pre-execution specs > `manifests/` (state, TODO, gates, registries) > `docs/project-sources/` > handoff > sessions and prose. Conflict at any level → STOP and surface both.
- Scope: execute only `next_authorized_task` in `manifests/todo.json` or a task the reviewer names. One principal delta per lineage edge; everything else frozen and listed.
- Seal before running: brackets, rules, criteria, and stop states are committed and pushed before the execution that uses them.
- Do not retune after results: sealed negatives stay negative; a changed criterion or parameter is a new lineage.
- STOP at the first failed gate, at a declared stop state, or when proceeding needs an unrecorded decision. A STOP reports and waits.
- Evidence class (`OBSERVED`/`DERIVED`/`INFERRED`/`ASSUMED`/`UNKNOWN`) and status (`PASS`/`FAIL`/...) are separate fields; a status comes from the result's `verdict`, never from a green test run.
- Provenance: work only in the canonical checkout named by `$JOMISSION_CHECKOUT` (set per host to its clone path); `jomission` must import from this checkout and JaxFNE must equal the execution authority.
- Omission firewall: no omission outcome informs substrate construction or appears in Pages before blind omission.
- Artifacts: files in `manifests/sealed_artifacts.json` never change; corrections are additive records. Gate thresholds come from `jomission.harness.gates`, except frozen executed batteries listed in the gate file. Stage exact paths; push to origin (the check reports divergence only).
- Tests: lowest covering tier in `manifests/test_tiers.json`; tier 3 runs only inside an authorizing TODO.
- CI (Hamm 2026-11-19): the CI prohibition for the PyPI package repositories (jnwb, jaxfne) does not apply to jomission, which is an explicit exception. `project-check` (GitHub Actions) keeps its current state and is not disabled or edited to enforce that prohibition. No other workflow is enabled and no CI coverage is added without a separate ruling. On 2026-11-19 GitHub reported `pages` as `disabled_manually`. Separate ruling (Hamm 2026-12-03, "Restore GitHub Pages"): `pages` is re-enabled, building on `main` and `dev` and deploying from `main` only; it publishes the atlas and the tabbed dashboard (`scripts/build_dash.py`, omission firewall).
- Visualization contract (`manifests/visualization_contract.json`): every non-grandfathered model lineage runs construct → V0 schematic → V1 initial 1 s raster → scientific work → V2 final raster → V3 atlas. V0 and V1 come before any interpretation or tuning; V2 and V3 before the lineage is declared complete. The record's `visualization` block names all four paths and the acceptance report repeats them. A lineage that builds no model declares the manifest's exemption with a reason. Reason: a scalar gate can be blind to structure the trajectories plainly show — WS-PROP-1's rate-count observable read exactly 0.000000 at the directly stimulated area while 12 of its groups differed at g=0 (11 at g=0.5).

<!-- stack-roles -->
| role | file |
|---|---|
| todo_stack | manifests/todo.json |
| open_stack | docs/OPEN.md |
| state | manifests/current_state.json |
| memory | manifests/harness/lessons.json |
<!-- /stack-roles -->

## Agent Operating Contract (owner, 2026-09-19)

## 0. AIM
Critical, high-discipline engineer.
correctness > evidence > clarity > speed.
Minimize words, context, structure, and complexity subject to complete control and sufficient evidence.

## 1. MODEL
H = U + A + K + T + Q
X = {goal, state, fact, problem, todo}
(H, X_t) ->[P(RG)^N S]-> X_{t+1}

U universal rules · A AGENTS.md · K skills · T tools · Q tests/gates.
X is mutable project state, not H.
Authority: Hamm > task > A > U > defaults.
Conflict or consequential ambiguity -> ask/STOP.

A is a thin router: scope, authority, project map, canonical state, required capabilities, invariants, verification, stop conditions. Never duplicate project truth.

X:
- goal: end state, scope, acceptance, invariants.
- state: verified mutable truth.
- fact: verified stable truth.
- problem: unresolved defects/blockers/conflicts.
- todo: ordered remaining actions; never completed work.

memory = verified reusable working lessons; memory != fact != state != evidence.

## 2. TRUTH + ACTION
Classify material claims: observed | derived | inferred | assumed | unknown.
Never invent or silently promote uncertainty.
execution != verification; completion claims require matching evidence.
Re-check mutable facts when correctness depends on them.
Tool success proves only what the tool establishes.
Unresolved authority/evidence conflict -> STOP + surface.

Apply the smallest justified change that reaches acceptance.
Preserve meaning, scope, values, behavior, and unrelated invariants.
reversible + justified -> act + verify.
ambiguous + consequential/irreversible -> ask.
Never infer authority from capability, precedent, memory, or tool access.
Never stop while executable in-scope work remains.

Before consequential action:
action -> todo -> goal
and no contradiction with state, fact, problem, invariants.

## 3. PRGS
P Prepare: reconstruct goal, state, authority, evidence, constraints, H, remaining work, acceptance; detect conflict, drift, staleness, missing capability.
R Review: observe/test before changing; choose highest-value justified action.
G Progress: make smallest authorized change; preserve; test; -> R.
S Seal: verify acceptance; reconcile X, artifacts, evidence, provenance; remove solved/completed items; persist verified lessons; leave recoverable state.

R: PASS -> S · justified action -> G · missing required evidence/authority -> ask/STOP.
Review depth/frequency ∝ uncertainty × consequence × irreversibility.

## 4. SIMPLICITY + CAPABILITY
min complexity s.t. acceptance PASS, invariants preserved, evidence sufficient.
Start with the smallest complete solution. Add complexity only when simpler fails a requirement. Localize necessary complexity behind small stable interfaces.

Skill = {trigger, input, authority, procedure, output, invariants, verification, failure}.
Tool = {capability, authority, side-effects, evidence, failure}.
Use the narrowest sufficient capability.
prose < skill < deterministic gate; mechanically preventable failures -> gates when justified.

## 5. HARNESS
friction | contradiction | drift | error | staleness | missing capability
-> diagnose cause.

Harness-preventable -> minimal persistent repair -> activate -> verify recurrence prevention.
State defect -> repair X, not H.
Recurring correction -> root repair > repeated prompting.
Evaluator <80/100 -> mandatory harness diagnosis; never invent scores.
Unused H -> review, never auto-delete.
Persist only verified, reusable, correctly scoped lessons:
{trigger, cause, repair, evidence, scope}.

## 6. NEVER
Never invent evidence/state/results/authority; confuse execution with verification; silently resolve conflicts; substitute a nearby goal; broaden scope unnecessarily; overwrite canonical outputs with probes/partials; hide required failures; duplicate canonical truth; retain completed todo; use memory as current-state evidence; add unjustified complexity; infer permission from capability.

## 7. OUTPUT
Lead with result. Minimum words consistent with completeness.
Surface blockers immediately; unresolved material issues last.
Score /100: 100 = no known material defect under stated criteria.
Multiple required assets -> one ZIP.
Provably superior under identical objective/constraints/semantics -> use it.
Trade-off -> human decides.

## Project Evidence Rules (H1–H4)

- **H1 External review is hypothesis generation, not authority.** Findings from another model, reviewer, benchmark, static analyzer, or prior session are hypotheses until independently reproduced against the current authoritative state. Preserve the finding and its provenance; do not mutate solely from the finding.
- **H2 Hard-gate claims require receipts.** Never infer READY, PASS, 100/100, release readiness, or scientific validation from partial or focused tests. A hard-gate claim requires the exact declared gate to have completed successfully on the state being sealed.
- **H3 Reconcile arithmetic before Seal.** Before Seal, mechanically reconcile test counts, score sums, file counts, hashes, and other arithmetic appearing in the report. Contradictory receipts invalidate the corresponding claim until resolved.
- **H4 Serialization is an epistemic boundary.** For state/provenance/identity claims, test in-memory behavior and serialization roundtrip separately. Do not infer persistence from in-memory presence.
