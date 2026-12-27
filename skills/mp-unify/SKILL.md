---
name: mp-unify
description: >-
  Quick-queue Machina Ponens v0.5.1 engine-lemma subtractive unification &
  provisional working-spine preset: 1-2 passes (~2.5h default), Unify mode
  (factors repeated proofs into one common engine lemma, comparison functor,
  closure/adjunction, or downward-simplified ambient structure without survey
  tables, verifies axiom-independence & testbed.py regression gate, updates
  RESEARCH_STATE.md §1's provisional Active Working Spine, and retires
  pre-existing superseded formulations into §5) with Moderate Carbon High (1).
  Prompts only for track selection if auto_notes/tracks/* has tracks and none
  was named inline.
---

# `/mp-unify` — Instant Subtractive Unification & Provisional Spine-Consolidation Pass (2.5h | Unify | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` (`v0.5.1`) in **Mode A (Quick-Queue Launch — do NOT call `ask_question` EXCEPT for the mandatory Track Picker if `auto_notes/tracks/*` has `>= 1` track and none was named inline!)**, passing **`ScriptPath` FIRST** and explicit **`Cwd="<abs_repo_root>"`** to `run_workflow` with these defaults (overriding any item written after `/mp-unify`, e.g., `1 pass`, `4h`, `standard`, `carbon: off`, `carbon: 2`, `track: ...`, or a specific unification target):

- `duration_minutes`: `150` (2.5 hours default — or `240` / custom if specified)
- `mode`: `"unify"`
- `strategy`: `"tournament"` (runs a 3-angle unification tournament — Common Engine Lemma vs. Wrapper-Peeling Collapse vs. 2-Level Ambient Drop — when running in-process after or without Carbon High)
- `max_session_cycles`: `2` (`1` if the user wrote `1 pass` or `1 cycle`)
- `carbon_budget_remaining`: `1` (Moderate — routes Pass 1 through Gemini 4 Carbon High Proof-Reading Unifier with `MINOR_ERRATA`/`GAP` rescue -> 100% Read-Only Pure Mathematical Referee -> Post-Verdict State Scribe + `testbed.py` gate -> Cold Senior Campaign Referee audit; set `0` if user wrote `carbon: off`)
- `stop_after_one_cycle`: `true` (`cycles_per_slice`: `1` default)
- `direction`: whatever the user wrote after `/mp-unify`, otherwise `"Read the full proofs of the most recent cycle notes, peel conservative wrappers, factor repeated sub-proofs or multi-clause lists into one common engine lemma, closure/adjunction, or strictly weaker ambient structure passing the 3-Line Compression & Generative Surplus Test (<= 3,000w, <= 4 defs for Categorical Quartet, no survey tables), verify non-degenerate axiom independence, update the provisional Active Working Spine in RESEARCH_STATE.md §1, and retire genuinely pre-existing superseded formulations into §5"`.

Run Step 0 (mandatory track picker if needed + anti-duplicate check + immediate charter steer routing + atomic spine sync + `checks/testbed.py` check + pre-run state hygiene) and Step 1, then launch `cycle_workflow.py` immediately.
