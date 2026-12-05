---
name: research-cycle
description: >-
  Core Machina Ponens v0.4.2 runbook for project/track initialization,
  pre-run CONCEPT_GUIDE.md harvesting, interactive or zero-question preset
  launches (Tournament, Adaptive, or Standard), 1-cycle paper-introduction
  chat updates, in-Python track-scoped git commits, Meta-Strategist steering,
  automatic Gemini 4 Carbon High swarm escalations, IDEA_BACKLOG.md, and
  state-first SESSION_BRIEF.md handoff. Loaded by /machina-ponens and /mp-*
  slash commands (or triggered by "Initialise machina ponens" / "Start research-cycle").
disable-slash-command: true
---

# Machina Ponens — Core Research-Cycle Runbook (v0.4.2)

This runbook powers **`/machina-ponens`** (interactive menus) and the zero-question queue presets (**`/mp-day`**, **`/mp-overnight`**, **`/mp-deepen`**, **`/mp-explore`**).

---

## Step 0: Guard Against Duplicates & Harvest Between-Run Clarifications (`CONCEPT_GUIDE.md`)

1. **Anti-duplicate safety check:** Before starting or resuming a run (especially after any server-restart notice), call `manage_task(Action="list")` to confirm no `research-cycle` workflow task is already running for this track. Never launch a duplicate run while one is active!
2. **Pre-run `CONCEPT_GUIDE.md` harvest (when launched in an ongoing chat):**
   - Look back over any clarifying questions the user asked since the previous Machina Ponens run (e.g., asking what a concept intuitively means, why a tool was introduced, or how it differs from the classical case).
   - Treat every clarifying question as a **strong signal** that the concept lacked intuitive framing:
     1. Append crisp, conceptual, math-literate Q&A / concept entries to `CONCEPT_GUIDE.md` (at repo root for root track, or `auto_notes/tracks/<track>/CONCEPT_GUIDE.md` for a named track — create from `./resources/CONCEPT_GUIDE.template.md` if missing). Write in clean paper-introduction style (inline-bound standard notation and short formulas welcome; translate all internal codes/acronyms into standard terminology and link the relevant working notes).
     2. Commit ONLY `CONCEPT_GUIDE.md` cleanly on `main` (if git repo; explicit path staging, never push).
     3. Include a 2-3 line note inside `start_context` flagging those clarified points so upcoming cycles and briefs explain them intuitively (or recast clunky characterizations cleanly).

---

## Step 1: Check Charters, Literature Cache & Track

Inspect the workspace root for `PROJECT_CHARTER.md`, `references/LITERATURE.md`, root `RESEARCH_STATE.md`, and any existing tracks under `auto_notes/tracks/*/`.

### A. Shared Repo Files (`PROJECT_CHARTER.md` & `references/LITERATURE.md`)
- If `PROJECT_CHARTER.md` is missing (or the user asked to initialize/re-initialize the repo):
  1. Survey the workspace cheaply (folders, `.tex` files, existing notes, `references/`). **Never load massive `.tex` files wholesale** — extract section headings or small slices to build a clean relative-path **File Map**.
  2. Read `./resources/PROJECT_CHARTER.template.md` and write `PROJECT_CHARTER.md` (listing all `.tex` files as **Protected by default** and noting whether classical logic is allowed or constructivity is required).
- If `references/LITERATURE.md` is missing, scaffold it from `./resources/LITERATURE.template.md` (creating `references/` if needed).

### B. Track Selection & Optional Per-Track `TRACK_CHARTER.md`
- **Single-topic repos** use root layout (`track = ""` → `RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `IDEA_BACKLOG.md`, `CONCEPT_GUIDE.md`, `auto_notes/`).
- **Multi-topic repos** use named tracks (`track = "<kebab-slug>"` → `auto_notes/tracks/<track>/TRACK_CHARTER.md`, `RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `IDEA_BACKLOG.md`, `CONCEPT_GUIDE.md`, `notes/`, `briefs/`).
- **How to resolve `track`:**
  - If specified in the prompt (e.g., `track: strassen`), or clearly established earlier in this active chat, use it immediately without asking.
  - Otherwise, if running in **zero-question preset mode** (`/mp-*` or user wrote `go` / `no questions`): use the active chat's existing track, or root if root `RESEARCH_STATE.md` exists, or the sole track under `auto_notes/tracks/` if only one exists.
  - Otherwise (interactive `/machina-ponens`): if existing tracks exist under `auto_notes/tracks/` or root `RESEARCH_STATE.md` exists alongside a new chat topic, ask via `ask_question` which track to use (or create a new named track).
- **Scaffold missing track files** from `./resources/`:
  - For a named track, also create `auto_notes/tracks/<track>/TRACK_CHARTER.md` from `./resources/TRACK_CHARTER.template.md` tailored to that strand's specific vision, File Map, and toy models!
  - Create missing `RESEARCH_STATE.md`, `RESULTS.tsv`, `IDEA_BACKLOG.md`, and `CONCEPT_GUIDE.md` in the track folder.
  - If inside an active topic chat, distill the thread's settled results, open gaps, and questions into `RESEARCH_STATE.md`.
  - **Commit newly initialized charter & scaffold files cleanly on `main`** using explicit path staging (`git add -- <created_files>` and `git commit -m "chore: initialize Machina Ponens (<track or root>)" -- <created_files>` — never push, never stage `.tex` or locally compiled PDFs!).

---

## Step 2: Gather Parameters (Interactive `/machina-ponens` vs. Zero-Question Presets)

### Mode A — Zero-Question Launch (`/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, OR prompt contains `go` / `no questions` / `use defaults`)
**Do NOT call `ask_question`!** Start immediately with the preset defaults (applying any inline overrides written after the slash command, such as `Option B`, `6h`, `24h`, `until 8am`, `adaptive`, `standard`, `tournament`, `carbon: off`, `carbon: generous`, `track: strassen`, or a custom focus):
- Default direction if omitted: **Option A** from the track's latest `SESSION_BRIEF.md` if present, otherwise `"Auto-pick the highest-leverage open node in RESEARCH_STATE.md"`.

### Mode B — Interactive Menus (`/machina-ponens` without `go`)
Combine all missing parameters into a single `ask_question` call so the user never has to memorize flags:
1. **Mode** (if unspecified):
   - `(Recommended) Balanced — mix conceptual development, proving, and natural follow-ups`
   - `Explore — creative breadth: new adjunctions, unexpected links, literature, streamlining`
   - `Deepen — focused hammering: gap-closing, hypothesis weakening, recasting clunky characterizations`
2. **Cycle Strategy** (if unspecified):
   - `(Recommended) Tournament — 3 parallel angles (Direct Builder + Skeptic/Counterexample + Conceptual/Literature) -> Referee picks sharpest winner`
   - `Adaptive — 3-Angle Tournament for opening 2-3 cycles to lock in the conceptual base, then automatic Standard + Meta-Strategist switching (ideal for 8h-24h marathons)`
   - `Standard — 1 Explorer -> 1 Adversarial Referee per cycle (lighter token usage; Referee repairs minor errata inline)`
3. **Duration** (if unspecified):
   - `(Recommended) 4 hours (daytime)`
   - `Warm-up — 1 full cycle (~35-50 min)`
   - `8 hours (overnight — includes ~3-cycle/3h Meta-Strategist checkpoints)`
   - `24 hours (marathon — Meta-Strategist every ~3 cycles/3h; best with a 2-3 item agenda)`
4. **Automatic Carbon High Escalations** (if unspecified):
   - `(Recommended) Moderate — up to ~1 per 3-4 hours (1 on 4h, 2 on 8h, 6 on 24h)`
   - `Generous — up to ~1 per 1.5-2 hours (2 on 4h, 4 on 8h, 12 on 24h)`
   - `Off (0) — Neon XHigh only; flag [ESCALATE: CARBON] in SESSION_BRIEF.md for manual review`
5. **Focus / Direction** (if unspecified):
   - Check the track's `SESSION_BRIEF.md`: if Options `A / B / C` exist, offer those exact 3 titles (in plain English) + `Auto-pick highest-leverage open node` + `Pick an open item from IDEA_BACKLOG.md`!
   - Otherwise offer the top 2–3 open nodes from `RESEARCH_STATE.md` / `IDEA_BACKLOG.md` + `Auto-pick highest-leverage open node`.

---

## Step 3: Launch `cycle_workflow.py` & Drive the 1-Cycle Chat-Update Loop

1. Resolve the absolute path to `./scripts/cycle_workflow.py` inside `skills/research-cycle/` (adjacent to this `SKILL.md`).
2. Translate parameters:
   - `Warm-up — 1 full cycle` → `duration_minutes: 25`, `max_total_cycles: 1`, `carbon_budget_remaining: 0` (unless user requested Carbon)
   - `4 hours` → `duration_minutes: 240`, Moderate Carbon = `1`, Generous = `2`
   - `8 hours` → `duration_minutes: 480`, Moderate Carbon = `2`, Generous = `4`
   - `24 hours` → `duration_minutes: 1440`, Moderate Carbon = `6`, Generous = `12`
   - Custom duration `M` minutes → Moderate Carbon = `max(1, round(M / 210))`, Generous = `max(1, round(M / 110))`.
   - Always pass `"stop_after_one_cycle": true`, `"meta_interval_minutes": 180`, `"meta_interval_cycles": 3`.
3. Call `run_workflow(ScriptPath=<abs path to cycle_workflow.py>, Description="Machina Ponens (<track or root>, <strategy>, <mode>, Cycle 1)", Args={...})`.
4. Briefly confirm in 2 lines that the session has started (track, strategy, mode, duration, Carbon budget, direction) and end your turn to wait for Cycle 1 to complete.

### Step 3A: Handling `"status": "cycle_continue"` (Live 3–4 Line Paper-Introduction Chat Update!)
When `run_workflow` returns `"status": "cycle_continue"`:
1. Post a crisp **3–4 line conceptual, math-literate progress update** right in the chat (NEVER pause to ask for input!):
   - Headline: `**Cycle <k> complete** ([<verdict>](file:///<abs_note_path>) · <remaining_minutes>m left)` *(if `strategy == "adaptive"` and `active_strategy` switched, add a 3-word tag like `· next: standard`)*
   - The `chat_update` in clean paper-introduction register (*Question & idea → Verified result/counterexample + structural takeaway → Status & next* — clean inline-bound math notation and short displayed chains/formulas welcome; zero bare internal axiom codes, private acronyms, or `\label{}` tags!).
   - If `meta_update` is non-empty, add one bullet: `**Meta-Strategist:** <meta_update>`.
2. **In the exact same turn**, immediately invoke `run_workflow` with `ScriptPath=<cycle_workflow.py>` and `Args=result["next_args"]` (incorporating any new user steer into `next_args["active_direction"]` / `next_args["start_context"]` if the user sent a queued message in the meantime!), then end your turn to wait for the next cycle.

### Step 3B: Handling `"status": "pause_for_carbon"` (Focused Automatic Carbon High Escalation via `swarm`)
When `run_workflow` returns `"status": "pause_for_carbon"`:
1. Print the cycle's crisp `chat_update` (and `meta_update` if any), and state in 1 line that **Gemini 4 Carbon (High)** is now attacking `<node_name>`.
2. Call `swarm` (explicitly authorized by this skill!) to dispatch **one fresh specialist worker pinned to `gemini-4-carbon-high`**:
   - Worker name: `carbon-crux-<k>` (`k = len(resume_args["already_escalated_nodes"])`, lowercase, ≤ 24 chars).
   - Call `swarm(action="add", name="carbon-crux-<k>", model="gemini-4-carbon-high", workspace="inherit", brief=...)` (if `gemini-4-carbon-high` is ever rejected, call `swarm(action="models", all=True)` once to look up the Carbon High ID and retry).
   - **Tight, focused Carbon brief (target ~30–60 minutes!):**
     - Stay laser-focused on this exact self-contained crux: `{crux_brief}`.
     - Read ONLY `{state_path}`, `{note_path}`, and targeted small slices of explicitly referenced files — **do NOT wander through multi-thousand-line files!**
     - Never edit `.tex` files, never print `\label{}` tags, and keep any throwaway Python checks strictly inside `{notes_dir}/checks/` (< 10s target, ≤ 60s hard cap, max 2–3 scripts).
     - Either prove the crux cleanly (annotating equational/order chains inline), break it with a minimal explicit counterexample + structural cause, or recast it via a cleaner organizing concept.
     - Write ONE concise note (<= 250 lines) to `{notes_dir}/{today}_carbon-<k>_<short-slug>.md`, append ONE row to `{results_path}` (`date\tcarbon-<k>\tnode\trigor\tclarity\tnote_file\ttakeaway`), update `{state_path}` (<= 250 lines; mark `[BLOCKED-AFTER-CARBON]` if even Carbon hits a genuine impasse), and commit ONLY those explicit track files on `main` (if `git` hits a `.git/index.lock` sandbox error, skip committing and note it so `@coordinator` / the next Python cycle commits cleanly; never push).
     - Post a crisp 4–6 line paper-introduction summary back to `@coordinator` (verdict, note path, exact theorem/counterexample, and why the answer matters).
3. End your turn (call NO more tools!) to wait reactively for `carbon-crux-<k>`.
4. **When `carbon-crux-<k>` reports back:**
   - Terminate the worker cleanly via `swarm(action="kill", name="carbon-crux-<k>")` (preserving all committed files in `workspace="inherit"`).
   - Post a 3-line conceptual, math-literate update of Carbon High's verdict + clickable link to its note.
   - Check remaining wall-clock time against `resume_args["session_deadline_epoch"]`:
     - Put Carbon's concise result & note path into `resume_args["start_context"]`.
     - If ≥ 25 minutes remain until `session_deadline_epoch`, immediately call `run_workflow` with `Args=resume_args` in the same turn!
     - If < 25 minutes remain, set `resume_args["synthesize_only"] = True` and call `run_workflow` so the Synthesizer writes the final `SESSION_BRIEF.md` and updates `IDEA_BACKLOG.md`!

### Step 3C: Handling `"status": "already_running"`
Inform the user cleanly that another Machina Ponens workflow is already running on this track (citing the PID) and do **not** launch a duplicate.

> [!IMPORTANT]
> **If `run_workflow` fails because `python3` is missing on `PATH`:**
> Report clearly that `run_workflow` requires Python 3.8+ on `PATH` (Windows: `winget install -e --id Python.Python.3.13`, macOS: `brew install python@3.13`) and do not fake a multi-hour loop in one thread without asking.

---

## Step 4: Present the Final State-First Session Brief

When `run_workflow` returns `"status": "completed"` (or `"error"`):
1. Read the track's `SESSION_BRIEF.md`.
2. Present the **Executive Summary** and key current results cleanly in chat in **paper-introduction style** (clean inline-bound math notation & crisp formulas welcome; **zero bare internal codes/acronyms, zero raw `\label{}` tags**, clickable `file://` links to `SESSION_BRIEF.md`, `IDEA_BACKLOG.md`, `CONCEPT_GUIDE.md`, and key working notes).
3. Call out any **`Requested PDFs (Drop into references/)`** and any unresolved **`[ESCALATE: CARBON]`** cruxes.
4. Show Options `A / B / C` and remind the user they can queue the next run with one slash command (e.g. `/mp-day Option A` or `/mp-overnight Option B adaptive`).
