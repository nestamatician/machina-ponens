---
name: mp-unify
description: >-
  Zero-question Machina Ponens v0.4.9 engine-lemma subtractive unification &
  canonical-spine preset (ready to queue): 1-2 passes (~2.5h default), Unify
  mode (reads full proofs across recent notes to factor repeated arguments into
  one common engine lemma, comparison functor, closure/adjunction, or
  downward-simplified ambient structure without survey tables, updates
  RESEARCH_STATE.md §1's Canonical Paper Definition Spine, and retires duplicate
  axiom lists into §5), with Moderate Carbon High (1) and conditional GAP rescue
  routed through the Cold Hostile Referee.
---

# `/mp-unify` — Instant Subtractive Unification & Spine-Consolidation Pass (2.5h | Unify | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` (v0.4.9) immediately in **Mode A (Zero-Question Launch — DO NOT call `ask_question`!)**, passing explicit `Cwd="<abs_repo_root>"` to `run_workflow` with these preset defaults (overriding any item written after `/mp-unify`, e.g., `1 pass`, `4h`, `standard`, `carbon: off`, `carbon: 2`, `track: ...`, or a specific unification target):

- `duration_minutes`: `150` (2.5 hours default — or `240` / custom if specified)
- `mode`: `"unify"`
- `strategy`: `"tournament"` (runs a 3-angle unification tournament — Common Engine Lemma vs. Wrapper-Peeling Collapse vs. 2-Level Ambient Drop — when running in-process after or without Carbon High)
- `max_session_cycles`: `2` (`1` if the user wrote `1 pass` or `1 cycle`)
- `carbon_budget_remaining`: `1` (Moderate — routes Pass 1 directly through Gemini 4 Carbon High Proof-Reading Unifier with conditional `GAP` rescue -> Cold Hostile Referee; set `0` if user wrote `carbon: off`)
- `stop_after_one_cycle`: `true`
- `direction`: whatever the user wrote after `/mp-unify`, otherwise `"Read the full proofs of the most recent cycle notes, peel conservative wrappers, factor repeated sub-proofs or multi-clause lists into one common engine lemma, closure/adjunction, or strictly weaker ambient structure (no survey tables), and retire superseded formulations into RESEARCH_STATE.md §5"`.

Run Step 0 (anti-duplicate check + immediate charter steer routing + `CONCEPT_GUIDE.md` Q&A harvest + `IDEA_BACKLOG.md` surviving sparring-lead harvest + pre-run subtractive-spine refresh) and Step 1 (resolve track), then launch `cycle_workflow.py` immediately.
