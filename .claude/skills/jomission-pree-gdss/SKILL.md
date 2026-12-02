---
name: jomission-pree-gdss
description: Default workflow for goal-directed work in jomission and its subprojects (for example jomission-lansa-pree): PREE+GDSS blocks, each closed by a non-writer reviewer check, a keeper's block receipt and an orchestrator's choice of the next formation. Use at the start of any goal-directed task here, at every block boundary, and when a manuscript, analysis or review cycle is named.
---

# PREE+GDSS block (jomission default)

Default for goal-directed work in this repository and its subprojects, unless the owner excludes it. OCMA owns the canonical PREE and GDSS definitions. Jarness governs their integration: `rules/commands.md`, section `formation` (jarness dev; installed as `~/.claude/reference/commands.md`). This skill says how jomission applies them. It changes no gate, seal, owner-reserved act or stop rule in `AGENTS.md`.

## Definitions

- **PREE**: Plan -> Review -> Execute -> Evaluate.
- **GDSS**: Ground -> Diagnose -> Simplify -> Strengthen. Stop GDSS when no material defensible correction remains.
- No fixed alternation. Choose the next formation at each boundary. Scale block overhead to the task: a trivial change needs no block.

## Roles for now

Until the owner changes this, the agy `gemini-4-neon-high` orchestrator (delegate-cli: `--backend agy --model gemini-4-neon-high --mode read`) takes:

- (a) the Reviewer and evaluator role in every PREE and GDSS block: it reviews the result SHA and evaluates the block's findings, read-only;
- (b) Diagnose and Strengthen in every GDSS block, read-only: it proposes the corrections, and writers apply them.

The agy read mode cannot run commands, so a worker reruns the closing checks of item 3a, and the agy reviewer reads the worker's output. The agy role does not take item 3c (Orchestrator); item 3c is unchanged. Writers, the keeper's receipt, gates, seals and stop rules are unchanged. A mechanical check that needs no judgment may still go to a worker.

## Each block

1. **Open.** Record the block id, formation, reasoning effort (the lowest sufficient), focus, baseline SHA, and the closing check of each todo item the block serves.
2. **Work.** Writers work in a clone or branch, one writer per path set. Bounded, mechanically checkable lanes go to a worker with a packet that names its acceptance command. Science, statistics, seals and releases stay with the main session.
3. **Close at the boundary.**
   a. **Reviewer (non-writer; the agy `gemini-4-neon-high` orchestrator, per Roles for now).** Checks verified progress, failures and leftovers at the result SHA. A worker reruns the closing checks (Roles for now). Does not edit the work under review.
   b. **Keeper.** Reconciles the stacks: deletes finished todo rows, merges duplicates, closes verified open rows, keeps history. Writes the block receipt.
   c. **Orchestrator.** Selects the next formation (PREE or GDSS), its effort and focus, or a terminal state, with the rationale in the receipt. If no orchestrator runs, the keeper records that choice and marks it as the keeper's.

## Stacks by repository

- Jomission root: `manifests/todo.json`, `manifests/current_state.json`, the gate registries. Start and end as `AGENTS.md` states.
- Subprojects: their `artifacts/` (goal, todo, open) and an `evidence/` folder for receipts. Create only the missing roles, from the match-workspace-hygiene templates. Never rename existing files.

## Block receipt

Write one receipt per block, named by block id and date. Fields, with unknown kept as unknown:

- block id, formation, effort, focus
- baseline SHA and result SHA
- verified delta (what changed and the check that passed)
- cost if measured: tokens by agent, wall time, review rounds
- evidence paths
- failures and blockers, with the check that showed each
- stack changes made by the keeper
- next transition (PREE or GDSS, effort, focus) or the terminal state

## Measures

Count verified findings only: a finding counts once it is checked against its primary file. Record verified findings per token and per review round for each GDSS block, so the next block can compare cost with yield.

## Manuscripts

Track the current stage with `jarness` `rules/reference/manuscript-stages.md` (15 stages) and record it in the state. A scientific or methodological change is out of scope from stage 11 on. Stage 10 passes only when the draft meets the standards and the owner authorizes the methodological lock.

## Stop and ask

Owner-reserved acts stay with the owner: goal or acceptance changes, publication, pushing `main`, releases and tags, unrecoverable deletion, tokens, ranks, and out-of-scope decisions. A failed mandatory gate is a STOP. It is never routed around by a formation change.
