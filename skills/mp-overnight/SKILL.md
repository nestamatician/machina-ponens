---
name: mp-overnight
description: >-
  Zero-question Machina Ponens v0.4.9 overnight preset (ready to queue): 8
  hours, Balanced mode, 4-stage Virtual-PI Tournament strategy with conditional
  hot-cache GAP rebuttal and 0-token arXiv .tex outline indexing, Moderate
  Carbon High escalations (2, engine-lemma subtractive unification every 2-3
  kept notes with conditional GAP rescue), plus Meta-Strategist charter-anchored
  drift unsticking. Optionally append a focus, Option A/B/C, track name,
  strategy override (adaptive/standard), or custom duration/end time.
---

# `/mp-overnight` — Instant Overnight Queue (8h | Balanced | Virtual-PI Tournament | Carbon: 2)

Read and execute `../research-cycle/SKILL.md` (v0.4.9) immediately in **Mode A (Zero-Question Launch — DO NOT call `ask_question`!)**, passing explicit `Cwd="<abs_repo_root>"` to `run_workflow` with these preset defaults (overriding any item written after `/mp-overnight`, e.g., `adaptive`, `standard`, `unify`, `24h`, `carbon: off`, `Option B`, `track: ...`):

- `duration_minutes`: `480` (8 hours — or compute minutes if the user wrote a clock time like `until 8am`)
- `mode`: `"balanced"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `2` (Moderate)
- `stop_after_one_cycle`: `true`
- `direction`: whatever the user wrote after `/mp-overnight`, otherwise Option A from the active track's `SESSION_BRIEF.md` (or highest-leverage open frontier in `RESEARCH_STATE.md` / `IDEA_BACKLOG.md`).

Run Step 0 (anti-duplicate check + immediate charter steer routing + `CONCEPT_GUIDE.md` Q&A harvest + `IDEA_BACKLOG.md` single-tension sparring-lead harvest + digest/`.tex`-first literature hygiene + pre-run subtractive-spine refresh) and Step 1 (scaffold + pre-flight spatiality/forward-citation gate if uninitialized), then launch `cycle_workflow.py` immediately.
