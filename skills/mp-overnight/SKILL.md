---
name: mp-overnight
description: >-
  Zero-question Machina Ponens overnight preset (ready to queue): 8 hours,
  Balanced mode, 3-Angle Tournament strategy, Moderate Carbon High escalations
  (2), with automatic ~3-cycle/3h Meta-Strategist steering. Optionally append a
  focus, Option A/B/C, track name, strategy override (adaptive/standard), or
  custom duration/end time (e.g. "24h adaptive", "until 8am").
---

# `/mp-overnight` — Instant Overnight Queue (8h | Balanced | Tournament | Carbon: 2)

Read and execute `../research-cycle/SKILL.md` immediately in **Mode A (Zero-Question Launch — DO NOT call `ask_question`!)** with these preset defaults (overriding any item the user explicitly wrote after `/mp-overnight`, e.g., `adaptive`, `standard`, `24h`, `carbon: off`, `Option B`, `track: ...`):

- `duration_minutes`: `480` (8 hours — or compute minutes if the user wrote a clock time like `until 8am`)
- `mode`: `"balanced"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `2` (Moderate)
- `stop_after_one_cycle`: `true`
- `direction`: whatever the user wrote after `/mp-overnight`, otherwise Option A from the active track's `SESSION_BRIEF.md` (or highest-leverage open node in `RESEARCH_STATE.md`).

Run Step 0 (`CONCEPT_GUIDE.md` harvest + anti-duplicate check + pre-run conceptual/taxonomy refresh) and Step 1 (scaffold if uninitialized), then launch `cycle_workflow.py` immediately.
