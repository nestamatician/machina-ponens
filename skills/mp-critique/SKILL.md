---
name: mp-critique
description: >-
  Standalone Machina Ponens v0.5.1 Cold Senior Campaign Referee audit (~15m,
  read-only on .tex and notes): runs Jargon-Free Textbook Decompilation first,
  inspects Charter §§1-4/§6, RESEARCH_STATE.md, recent verified notes, local
  .tex outlines, and checks/testbed.py from a cold context, runs hostile Python
  probes, verifies archetype-appropriate Axiom Independence & Pairwise
  Composition, issues a 4-Bucket Machinery Necessity Verdict + Fragile Seams
  checklist, stamps invalidated notes into RESEARCH_STATE.md §2, and writes
  REFEREE_AUDIT.md (with spine-reopen, drift-freeze, or anti-clock-padding
  STOP_EARLY vetoes).
---

# `/mp-critique` — Standalone Cold Senior Campaign Referee (`v0.5.1`)

Launch an adversarial, read-only **Cold Senior Campaign Referee** pass on any project or track without running an exploratory proof cycle (~15 minutes, 100% read-only on `.tex` files and existing working notes).

## Procedure

1. **Mandatory Track Picker:**
   - Inspect `<repo_root>` for `auto_notes/tracks/*/` and root `RESEARCH_STATE.md`.
   - If `auto_notes/tracks/` contains `>= 1` track and the user did not name a track inline (`track: <slug>`) or clearly carry an active track from the preceding turn, call `ask_question` with a single clickable track-selection card **first**.
2. **Anti-Duplicate Check:** Call `manage_task(Action="list")` to ensure no Machina Ponens workflow is already running on this track.
3. **Launch `cycle_workflow.py` in Standalone Critique Mode (`ScriptPath` FIRST + Explicit `Cwd`):**
   Resolve `<abs_cycle_workflow_py>` (`../research-cycle/scripts/cycle_workflow.py`) and `<abs_repo_root>`, then call:
   ```python
   run_workflow(
       ScriptPath="<abs_cycle_workflow_py>",
       Cwd="<abs_repo_root>",
       Description="Machina Ponens v0.5.1 Cold Senior Campaign Referee (<track or root>)",
       Args={
           "track": "<resolved_track_or_empty>",
           "standalone_critique": True,
           "duration_minutes": 30,
           "carbon_budget_remaining": 0,
           "direction": "<optional specific focus or axiom/draft the user asked to critique>",
       },
   )
   ```
   Confirm launch in 1–2 crisp lines and end your turn.
4. **Present the Candid Referee Verdict (`<= 280` words, pure tag-free journal prose):**
   When `run_workflow` returns `"status": "completed"`:
   - Read `result["referee_audit_path"]` (`{track_root}/REFEREE_AUDIT.md` on named tracks, `auto_notes/REFEREE_AUDIT.md` on root layout).
   - Report the **Jargon-Free Textbook Decompilation**, the **4-Bucket Machinery Necessity Verdict** (`GENUINELY_LOAD_BEARING` | `USEFUL_ORGANIZING_LANGUAGE` | `OVERENGINEERED_SIMPLIFY_DOWNWARD` | `DECORATIVE_WRAPPER_KILL`), any **Spine Regression / Combinatorial Drift / Stop-Early Veto** (note that `SPINE_REGRESSION_DETECTED` automatically marks the working spine `[REOPENED BY CAMPAIGN REFEREE]` in `RESEARCH_STATE.md` §1 and `invalidated_notes` are stamped `[REOPENED BY REFEREE_AUDIT]` in §2), the **Axiom-Independence & Pairwise Composition** findings, the top **`Fragile Seams & Human Verification Checklist`** items, and the single sharpest recommended next move.
   - Include clickable `file:///` links to `REFEREE_AUDIT.md`, `RESEARCH_STATE.md`, and any referee Python probe script created under `{notes_dir}/checks/`.
