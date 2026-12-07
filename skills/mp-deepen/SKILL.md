---
name: mp-deepen
description: >-
  Zero-question Machina Ponens focused-deepening preset (ready to queue): 4
  hours, Deepen mode (gap-closing, hypothesis weakening, recasting clunky
  characterizations), 3-Angle Tournament strategy, Moderate Carbon High (1).
---

# `/mp-deepen` — Instant Deepen Queue (4h | Deepen | Tournament | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` immediately in **Mode A (Zero-Question Launch — DO NOT call `ask_question`!)** with these preset defaults (overriding any item the user explicitly wrote after `/mp-deepen`, e.g., `adaptive`, `standard`, `carbon: off`, `Option B`, `track: ...`):

- `duration_minutes`: `240` (4 hours — or `480` if the user wrote `overnight`)
- `mode`: `"deepen"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `1` (`2` if `overnight`)
- `stop_after_one_cycle`: `true`
- `direction`: whatever the user wrote after `/mp-deepen`, otherwise any `NEEDS_RECAST` / top gap node in `RESEARCH_STATE.md` (or Option A in `SESSION_BRIEF.md`).

Run Step 0 (`CONCEPT_GUIDE.md` harvest + anti-duplicate check + pre-run conceptual/taxonomy refresh) and Step 1 (scaffold if uninitialized), then launch `cycle_workflow.py` immediately.
