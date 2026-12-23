---
name: mp-day
description: >-
  Quick-queue Machina Ponens v0.5.0 daytime preset: 4 hours, Balanced mode,
  4-stage Virtual-PI Tournament with strictly read-only Cold Referee,
  MINOR_ERRATA/GAP hot-cache rebuttals, rolling dynamic margin, thin-pointer
  1-cycle handoffs, executable testbed.py regression gate, and Moderate Carbon
  High (1). Prompts only for track selection if auto_notes/tracks/* has tracks
  and none was named inline.
---

# `/mp-day` — Instant Daytime Queue (4h | Balanced | Virtual-PI Tournament | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` (`v0.5.0`) in **Mode A (Quick-Queue Launch — do NOT call `ask_question` EXCEPT for the mandatory `U29` Track Picker if `auto_notes/tracks/*` has `>= 1` track and none was named inline!)**, passing **`ScriptPath` FIRST** and explicit **`Cwd="<abs_repo_root>"`** to `run_workflow` with these defaults (overriding any item written after `/mp-day`, e.g., `adaptive`, `standard`, `unify`, `carbon: off`, `cycles_per_slice: 2`, `Option B`, `track: ...`):

- `duration_minutes`: `240` (4 hours)
- `mode`: `"balanced"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `1` (Moderate — triggers engine-lemma unification after 2 kept notes or attacks a confirmed proof crux, with `MINOR_ERRATA`/`GAP` hot-cache rescue)
- `stop_after_one_cycle`: `true` (`cycles_per_slice`: `1` default; thin-pointer `resume_session: true` between cycles)
- `direction`: whatever the user wrote after `/mp-day`, otherwise Option A from the active track's `SESSION_BRIEF.md` (or highest-leverage open frontier in `RESEARCH_STATE.md` / `IDEA_BACKLOG.md`).

Run Step 0 (mandatory `U29` track picker if needed + anti-duplicate check + immediate charter steer routing + atomic spine sync + conjecture quarantine + `checks/testbed.py` check + pre-run state hygiene) and Step 1 (scaffold + pre-flight spatiality/forward-citation gate if uninitialized), then launch `cycle_workflow.py` immediately.
