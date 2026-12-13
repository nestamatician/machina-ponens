---
name: machina-ponens
description: >-
  Interactive Machina Ponens pure-mathematics research launcher: initializes a
  project or topic track (with pre-flight foundational literature gate and
  HANDOVER/PDF ingest), harvests between-run Q&A and sparring leads into
  CONCEPT_GUIDE.md, TRACK_CHARTER.md, and IDEA_BACKLOG.md, and presents
  clickable menus for Mode, Strategy, Duration, Carbon High Escalations, and
  Direction (or launches immediately with defaults if you include "go"). Also
  triggered by "Initialise machina ponens" or "Start research-cycle".
---

# `/machina-ponens` — Interactive Pure-Math Research Launcher

Read and follow the complete v0.4.6 runbook in `../research-cycle/SKILL.md` (adjacent to this skill under `skills/research-cycle/SKILL.md`), always passing explicit `Cwd="<abs_repo_root>"` to `run_workflow` and using portable file-relative forward-slash links inside all committed repository files.

- If the user included **`go`**, **`no questions`**, or **`use defaults`** in their message, run **Mode A (Zero-Question Launch)** with defaults (`balanced`, `tournament`, `4h` or `8h` if `overnight`, `carbon: moderate`) applying any inline overrides (`adaptive`, `standard`, `24h`, `Option B`, `track: ...`, etc.).
- Otherwise, run **Mode B (Interactive Menus)** so the user can pick Track, Mode, Strategy (`Tournament`, `Adaptive`, or `Standard`), Duration, Carbon High Escalation budget, and Direction from clickable UI cards.
