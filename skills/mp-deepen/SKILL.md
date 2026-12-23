---
name: mp-deepen
description: >-
  Quick-queue Machina Ponens v0.5.0 focused-deepening preset: 4 hours, Deepen
  mode (gap-closing, 4-stage dependency ladders -> dedicated unify assembly,
  downward ambient simplification, Hypothesis-Sharpness Triad, executable
  testbed.py regression gate), 4-stage Virtual-PI Tournament with read-only Cold
  Referee and Moderate Carbon High (1). Prompts only for track selection if
  auto_notes/tracks/* has tracks and none was named inline.
---

# `/mp-deepen` — Instant Deepen Queue (4h | Deepen | Virtual-PI Tournament | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` (`v0.5.0`) in **Mode A (Quick-Queue Launch — do NOT call `ask_question` EXCEPT for the mandatory `U29` Track Picker if `auto_notes/tracks/*` has `>= 1` track and none was named inline!)**, passing **`ScriptPath` FIRST** and explicit **`Cwd="<abs_repo_root>"`** to `run_workflow` with these defaults (overriding any item written after `/mp-deepen`, e.g., `overnight`, `adaptive`, `standard`, `carbon: off`, `Option B`, `track: ...`):

- `duration_minutes`: `240` (4 hours — or `480` if the user wrote `overnight`)
- `mode`: `"deepen"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `1` (`2` if `overnight`)
- `stop_after_one_cycle`: `true` (`cycles_per_slice`: `1` default; thin-pointer `resume_session: true` between cycles)
- `direction`: whatever the user wrote after `/mp-deepen`, otherwise any `NEEDS_RECAST` / sore-thumb / top unresolved `GAP` node or `[NEXT IN LADDER]` item in `RESEARCH_STATE.md` / `IDEA_BACKLOG.md` (or Option A in `SESSION_BRIEF.md`).

Run Step 0 (mandatory `U29` track picker if needed + anti-duplicate check + immediate charter steer routing + atomic spine sync + conjecture quarantine + `checks/testbed.py` check + pre-run state hygiene) and Step 1 (scaffold + pre-flight spatiality/forward-citation gate if uninitialized), then launch `cycle_workflow.py` immediately.
