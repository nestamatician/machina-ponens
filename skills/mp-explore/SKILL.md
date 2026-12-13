---
name: mp-explore
description: >-
  Zero-question Machina Ponens open-exploration preset (ready to queue): 4
  hours, Explore mode (proof-generated concept invention, separating witnesses,
  nontrivial bridges, streamlining), 3-Angle Tournament strategy, Moderate
  Carbon High (1).
---

# `/mp-explore` — Instant Explore Queue (4h | Explore | Tournament | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` (v0.4.6) immediately in **Mode A (Zero-Question Launch — DO NOT call `ask_question`!)**, passing explicit `Cwd="<abs_repo_root>"` to `run_workflow` with these preset defaults (overriding any item written after `/mp-explore`, e.g., `adaptive`, `standard`, `carbon: off`, `Option B`, `track: ...`):

- `duration_minutes`: `240` (4 hours — or `480` if the user wrote `overnight`)
- `mode`: `"explore"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `1` (`2` if `overnight`)
- `stop_after_one_cycle`: `true`
- `direction`: whatever the user wrote after `/mp-explore`, otherwise proof-generated concept invention and creative exploration targeting the `Original frontier` in `PROJECT_CHARTER.md` / `TRACK_CHARTER.md` and `[OPEN]`/`[HUMAN]` leads in `IDEA_BACKLOG.md`.

Run Step 0 (anti-duplicate check + immediate charter steer routing + `CONCEPT_GUIDE.md` Q&A harvest + `IDEA_BACKLOG.md` surviving sparring-lead harvest + pre-run taxonomy/ambient-object refresh) and Step 1 (scaffold + pre-flight literature gate / `HANDOVER.md` & PDF ingest if uninitialized), then launch `cycle_workflow.py` immediately.
