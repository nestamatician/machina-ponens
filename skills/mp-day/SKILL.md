---
name: mp-day
description: >-
  Zero-question Machina Ponens v0.4.9 daytime preset (ready to queue): 4 hours,
  Balanced mode, 4-stage Virtual-PI Tournament strategy with conditional
  hot-cache GAP rebuttal, Moderate Carbon High escalation (1, auto-unifying
  after 2 kept notes). Optionally append a focus, Option A/B/C, track name, or
  duration/mode override right after /mp-day.
---

# `/mp-day` — Instant Daytime Queue (4h | Balanced | Virtual-PI Tournament | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` (v0.4.9) immediately in **Mode A (Zero-Question Launch — DO NOT call `ask_question`!)**, passing explicit `Cwd="<abs_repo_root>"` to `run_workflow` with these preset defaults (overriding any item written after `/mp-day`, e.g., `adaptive`, `standard`, `unify`, `carbon: off`, `Option B`, `track: ...`):

- `duration_minutes`: `240` (4 hours)
- `mode`: `"balanced"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `1` (Moderate — triggers automatic engine-lemma unification after 2 kept notes or attacks a confirmed proof crux, with conditional `GAP` rebuttal)
- `stop_after_one_cycle`: `true`
- `direction`: whatever the user wrote after `/mp-day`, otherwise Option A from the active track's `SESSION_BRIEF.md` (or highest-leverage open frontier in `RESEARCH_STATE.md` / `IDEA_BACKLOG.md`).

Run Step 0 (anti-duplicate check + immediate charter steer routing + `CONCEPT_GUIDE.md` Q&A harvest + `IDEA_BACKLOG.md` single-tension sparring-lead harvest + digest/`.tex`-first literature hygiene + pre-run subtractive-spine refresh) and Step 1 (scaffold + pre-flight spatiality/forward-citation gate if uninitialized), then launch `cycle_workflow.py` immediately.
