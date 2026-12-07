---
name: mp-explore
description: >-
  Zero-question Machina Ponens open-exploration preset (ready to queue): 4
  hours, Explore mode (creative breadth, new adjunctions/dualities, literature
  bridges, streamlining), 3-Angle Tournament strategy, Moderate Carbon High (1).
---

# `/mp-explore` — Instant Explore Queue (4h | Explore | Tournament | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` immediately in **Mode A (Zero-Question Launch — DO NOT call `ask_question`!)** with these preset defaults (overriding any item the user explicitly wrote after `/mp-explore`, e.g., `adaptive`, `standard`, `carbon: off`, `Option B`, `track: ...`):

- `duration_minutes`: `240` (4 hours — or `480` if the user wrote `overnight`)
- `mode`: `"explore"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `1` (`2` if `overnight`)
- `stop_after_one_cycle`: `true`
- `direction`: whatever the user wrote after `/mp-explore`, otherwise open creative exploration around the highest-leverage themes in `PROJECT_CHARTER.md` / `TRACK_CHARTER.md` and `IDEA_BACKLOG.md`.

Run Step 0 (`CONCEPT_GUIDE.md` harvest + anti-duplicate check + pre-run conceptual/taxonomy refresh) and Step 1 (scaffold if uninitialized), then launch `cycle_workflow.py` immediately.
