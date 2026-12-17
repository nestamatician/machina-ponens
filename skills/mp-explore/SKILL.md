---
name: mp-explore
description: >-
  Zero-question Machina Ponens v0.4.8 open-exploration preset (ready to queue):
  4 hours, Explore mode (classical-first converses, classical-input separating
  witnesses, proof-generated concept invention, downward ambient simplification),
  4-stage Virtual-PI Tournament strategy with conditional hot-cache GAP
  rebuttal, Moderate Carbon High (1).
---

# `/mp-explore` — Instant Explore Queue (4h | Explore | Virtual-PI Tournament | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` (v0.4.8) immediately in **Mode A (Zero-Question Launch — DO NOT call `ask_question`!)**, passing explicit `Cwd="<abs_repo_root>"` to `run_workflow` with these preset defaults (overriding any item written after `/mp-explore`, e.g., `overnight`, `adaptive`, `standard`, `carbon: off`, `Option B`, `track: ...`):

- `duration_minutes`: `240` (4 hours — or `480` if the user wrote `overnight`)
- `mode`: `"explore"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `1` (`2` if `overnight`)
- `stop_after_one_cycle`: `true`
- `direction`: whatever the user wrote after `/mp-explore`, otherwise classical-first converses, non-circular separating witnesses, and proof-generated concept invention targeting the `Original frontier` in `PROJECT_CHARTER.md` / `TRACK_CHARTER.md` and `[OPEN]`/`[HUMAN]` leads in `IDEA_BACKLOG.md`.

Run Step 0 (anti-duplicate check + immediate charter steer routing + `CONCEPT_GUIDE.md` Q&A harvest + `IDEA_BACKLOG.md` single-tension sparring-lead harvest + digest/`.tex`-first literature hygiene + pre-run subtractive-spine refresh) and Step 1 (scaffold + pre-flight spatiality/forward-citation gate if uninitialized), then launch `cycle_workflow.py` immediately.
