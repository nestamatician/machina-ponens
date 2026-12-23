---
name: mp-overnight
description: >-
  Quick-queue Machina Ponens v0.5.0 overnight preset: 8 hours, Balanced mode,
  4-stage Virtual-PI Tournament with strictly read-only Cold Referee,
  export.arxiv.org verified .tex outliner, rolling dynamic margin, thin-pointer
  1-cycle continuation, Moderate Carbon High (2, auto-unifying + late-campaign
  harvest), and Cold Senior Campaign Referee checkpoints. Prompts only for
  track selection if auto_notes/tracks/* has tracks and none was named inline.
---

# `/mp-overnight` — Instant Overnight Queue (8h | Balanced | Virtual-PI Tournament | Carbon: 2)

Read and execute `../research-cycle/SKILL.md` (`v0.5.0`) in **Mode A (Quick-Queue Launch — do NOT call `ask_question` EXCEPT for the mandatory `U29` Track Picker if `auto_notes/tracks/*` has `>= 1` track and none was named inline!)**, passing **`ScriptPath` FIRST** and explicit **`Cwd="<abs_repo_root>"`** to `run_workflow` with these defaults (overriding any item written after `/mp-overnight`, e.g., `adaptive`, `standard`, `unify`, `24h`, `carbon: off`, `cycles_per_slice: 2`, `Option B`, `track: ...`):

- `duration_minutes`: `480` (8 hours — or compute minutes if the user wrote a clock time like `until 8am`)
- `mode`: `"balanced"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `2` (Moderate — dedicated engine-lemma unification every 2–3 kept notes plus Late-Campaign Carbon Unification Harvest)
- `stop_after_one_cycle`: `true` (`cycles_per_slice`: `1` default; thin-pointer `resume_session: true` between cycles)
- `direction`: whatever the user wrote after `/mp-overnight`, otherwise Option A from the active track's `SESSION_BRIEF.md` (or highest-leverage open frontier in `RESEARCH_STATE.md` / `IDEA_BACKLOG.md`).

Run Step 0 (mandatory `U29` track picker if needed + anti-duplicate check + immediate charter steer routing + atomic spine sync + conjecture quarantine + `checks/testbed.py` check + pre-run state hygiene) and Step 1 (scaffold + pre-flight spatiality/forward-citation gate if uninitialized), then launch `cycle_workflow.py` immediately.
