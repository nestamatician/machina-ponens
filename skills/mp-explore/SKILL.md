---
name: mp-explore
description: >-
  Quick-queue Machina Ponens v0.5.0 open-exploration preset: 4 hours, Explore
  mode (classical-first converses, classical-input separating witnesses,
  Galois-wrapper cooldown with rotating method priors, proof-generated concept
  invention, downward ambient simplification), 4-stage Virtual-PI Tournament
  with read-only Cold Referee and Moderate Carbon High (1). Prompts only for
  track selection if auto_notes/tracks/* has tracks and none was named inline.
---

# `/mp-explore` — Instant Explore Queue (4h | Explore | Virtual-PI Tournament | Carbon: 1)

Read and execute `../research-cycle/SKILL.md` (`v0.5.0`) in **Mode A (Quick-Queue Launch — do NOT call `ask_question` EXCEPT for the mandatory `U29` Track Picker if `auto_notes/tracks/*` has `>= 1` track and none was named inline!)**, passing **`ScriptPath` FIRST** and explicit **`Cwd="<abs_repo_root>"`** to `run_workflow` with these defaults (overriding any item written after `/mp-explore`, e.g., `overnight`, `adaptive`, `standard`, `carbon: off`, `Option B`, `track: ...`):

- `duration_minutes`: `240` (4 hours — or `480` if the user wrote `overnight`)
- `mode`: `"explore"`
- `strategy`: `"tournament"`
- `carbon_budget_remaining`: `1` (`2` if `overnight`)
- `stop_after_one_cycle`: `true` (`cycles_per_slice`: `1` default; thin-pointer `resume_session: true` between cycles)
- `direction`: whatever the user wrote after `/mp-explore`, otherwise classical-first converses, non-circular separating witnesses, and proof-generated concept invention targeting the `Original frontier` in `PROJECT_CHARTER.md` / `TRACK_CHARTER.md` and `[OPEN]`/`[HUMAN]` leads in `IDEA_BACKLOG.md`.

Run Step 0 (mandatory `U29` track picker if needed + anti-duplicate check + immediate charter steer routing + atomic spine sync + conjecture quarantine + `checks/testbed.py` check + pre-run state hygiene) and Step 1 (scaffold + pre-flight spatiality/forward-citation gate if uninitialized), then launch `cycle_workflow.py` immediately.
