---
name: research-cycle
description: >-
  Core Machina Ponens v0.4.5 runbook for conceptual pure-mathematics research:
  project/track initialization (with one-time git/auto-push setup), pre-run
  CONCEPT_GUIDE.md and IDEA_BACKLOG.md sparring harvest, immediate charter steer
  persistence, lightweight Step 0 conceptual/taxonomy refresh, interactive or zero-question launches
  (Tournament, Adaptive, or Standard), timestamped (HH:MM) rendered-LaTeX cycle
  updates, in-Python track-scoped commits + opt-in auto-push, Meta-Strategist
  novelty & cleanup steering, automatic Gemini 4 Carbon High escalations,
  end-of-session Adversarial Prior-Art Auditor, IDEA_BACKLOG.md, and concise
  word-budgeted state-first SESSION_BRIEF.md handoff.
disable-slash-command: true
---

# Machina Ponens — Core Research-Cycle Runbook (v0.4.5)

This runbook powers **`/machina-ponens`** (interactive menus) and the zero-question queue presets (**`/mp-day`**, **`/mp-overnight`**, **`/mp-deepen`**, **`/mp-explore`**).

---

## Step 0: Guard Duplicates, Route User Feedback & Quick Taxonomy Refresh

1. **Anti-duplicate safety check:** Before starting or resuming a run (especially after any server-restart notice), call `manage_task(Action="list")` to confirm no `research-cycle` workflow task is already running for this track. Never launch a duplicate run while one is active!
2. **Route between-run user messages immediately (NEVER park standing steers only in `CONCEPT_GUIDE.md`!):**
   - Look back over any user messages since the previous run and route each type to the right file:
     - **Clarifying questions / Q&A explanations** → append crisp paper-introduction entries with **rendered LaTeX** (`$...$` / `$$...$$`) to `CONCEPT_GUIDE.md` (at repo root or `auto_notes/tracks/<track>/CONCEPT_GUIDE.md`; create from `./resources/CONCEPT_GUIDE.template.md` if missing). Remember: routine cycle Explorers and Referees do **not** read `CONCEPT_GUIDE.md`!
     - **Standing conceptual framings, taste preferences, axiom-hygiene rules, or scope constraints** → append **immediately** under `## Standing User Steers & Framing` in **`TRACK_CHARTER.md`** (or `PROJECT_CHARTER.md` for root tracks), which *every* fresh cycle and future chat reads on Turn 1, AND summarize them in `start_context`!
     - **Surviving sparring leads (unpursued conjectures, directions, or open questions raised in chat)** → selectively harvest only ideas that **survived** the conversation (skipping hunches already ruled out during sparring) into **`IDEA_BACKLOG.md`** (`[OPEN]` tagged `[HUMAN]`; create from `./resources/IDEA_BACKLOG.template.md` if missing) so Meta-Strategist and Step 2 menus surface them automatically without cluttering every sparring turn.
3. **Quick conceptual & taxonomy refresh on existing tracks (zero extra subagent!):**
   - When starting or resuming a run on a track that **already has a populated `RESEARCH_STATE.md`** (e.g. `≥ 2` prior cycles), take one quick pass (~15s) over `RESEARCH_STATE.md` before launching Cycle 1:
     - Replace accumulated **coined Title-Case buzzwords** and **multi-superscript symbol zoos** with calm standard mathematical terminology and clean minimal LaTeX (breaking taxonomy inertia upfront!).
     - Prune clearly superseded intermediate statements and keep rows concise (`<= 250` lines total).
   - Commit any Step 0 updates (`CONCEPT_GUIDE.md`, `IDEA_BACKLOG.md`, `PROJECT_CHARTER.md` / `TRACK_CHARTER.md`, `RESEARCH_STATE.md`) cleanly on `main` using explicit path staging (if git repo; never push).

---

## Step 1: Check Charters, One-Time Git/Auto-Push Setup & Track

Inspect the workspace root for `.git/`, `PROJECT_CHARTER.md`, `references/LITERATURE.md`, root `RESEARCH_STATE.md`, and any existing tracks under `auto_notes/tracks/*/`.

### A. Shared Repo Files (`PROJECT_CHARTER.md`, `references/LITERATURE.md`) & One-Time Git Setup
- If `PROJECT_CHARTER.md` is missing (or the user asked to initialize/re-initialize the repo):
  1. Survey the workspace cheaply (folders, `.tex` files, existing notes, `references/`). **Never load massive `.tex` files wholesale** — extract section headings or small slices to build a clean relative-path **File Map**.
  2. **One-time git & auto-push check (ask ONLY during initial project creation — never on subsequent runs!):**
     - If not in Mode A zero-question preset, include in the init `ask_question` call (combined with Step 2 if applicable):
       - *(Only if `.git/` is missing)* **Initialize a local git repo + safe `.gitignore`?** (`(Recommended) Yes — run git init and exclude .running.lock, _draft_cycle-*, _tmp_*.py, LaTeX aux & built PDFs` / `No — keep folder untracked for now`)
       - **Auto-push committed Machina Ponens notes to git remote at end of each session?** (`(Recommended) No — keep commits local (safest for shared or public repos)` / `Yes — safe fast-forward git push once after SESSION_BRIEF.md (private solo repos)`)
     - In Mode A zero-question preset on a brand-new repo, default to `Auto-push on session end: no` (safe default).
  3. Read `./resources/PROJECT_CHARTER.template.md` and write `PROJECT_CHARTER.md` (listing all `.tex` files as **Protected by default**, noting classical vs. constructive logic, and recording `Auto-push on session end: yes/no`).
- If `references/LITERATURE.md` is missing, scaffold it from `./resources/LITERATURE.template.md` (creating `references/` if needed).

### B. Track Selection & Optional Per-Track `TRACK_CHARTER.md`
- **Single-topic repos** use root layout (`track = ""` → `RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `IDEA_BACKLOG.md`, `CONCEPT_GUIDE.md`, `auto_notes/`).
- **Multi-topic repos** use named tracks (`track = "<kebab-slug>"` → `auto_notes/tracks/<track>/TRACK_CHARTER.md`, `RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `IDEA_BACKLOG.md`, `CONCEPT_GUIDE.md`, `notes/`, `briefs/`).
- **How to resolve `track`:**
  - If specified in the prompt (e.g., `track: strassen`), or clearly established earlier in this active chat, use it immediately without asking.
  - Otherwise, if running in **zero-question preset mode** (`/mp-*` or user wrote `go` / `no questions`): use the active chat's existing track, or root if root `RESEARCH_STATE.md` exists, or the sole track under `auto_notes/tracks/` if only one exists.
  - Otherwise (interactive `/machina-ponens`): if existing tracks exist under `auto_notes/tracks/` or root `RESEARCH_STATE.md` exists alongside a new chat topic, ask via `ask_question` which track to use (or create a new named track).
- **Scaffold missing track files** from `./resources/`:
  - For a named track, create `auto_notes/tracks/<track>/TRACK_CHARTER.md` from `./resources/TRACK_CHARTER.template.md` tailored to that strand's vision, File Map, toy models, and `Auto-push on session end: inherit` (or explicit override).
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
   - Check the track's `SESSION_BRIEF.md`: if Options `A / B / C` exist, offer those exact 3 titles (concise, rendered LaTeX) + `Auto-pick highest-leverage open node` + `Pick an open item from IDEA_BACKLOG.md`!
   - Otherwise offer the top 2–3 open nodes from `RESEARCH_STATE.md` / `IDEA_BACKLOG.md` + `Auto-pick highest-leverage open node`.

---

## Step 3: Launch `cycle_workflow.py` & Drive the 1-Cycle Chat-Update Loop

1. Resolve the absolute path to `./scripts/cycle_workflow.py` inside `skills/research-cycle/` (adjacent to this `SKILL.md`).
2. Translate parameters:
   - `Warm-up — 1 full cycle` → `duration_minutes: 25`, `max_session_cycles: 1`, `carbon_budget_remaining: 0` (unless user requested Carbon)
   - `4 hours` → `duration_minutes: 240`, Moderate Carbon = `1`, Generous = `2`
   - `8 hours` → `duration_minutes: 480`, Moderate Carbon = `2`, Generous = `4`
   - `24 hours` → `duration_minutes: 1440`, Moderate Carbon = `6`, Generous = `12`
   - Custom duration `M` minutes → Moderate Carbon = `max(1, round(M / 210))`, Generous = `max(1, round(M / 110))`.
   - Always pass `"stop_after_one_cycle": true`, `"meta_interval_minutes": 180`, `"meta_interval_cycles": 3`.
   - When resuming an existing track, pass `"cycle_offset"` equal to the highest numeric cycle already logged in `RESULTS.tsv` (so new cycles continue monotonically!).
3. Call `run_workflow(ScriptPath=<abs path to cycle_workflow.py>, Description="Machina Ponens (<track or root>, <strategy>, <mode>, Cycle <next>)", Args={...})`.
4. Briefly confirm in 2 lines that the session has started (track, strategy, mode, duration, Carbon budget, direction) and end your turn to wait for the cycle to complete.
5. **Mid-run user steers (NEVER defer!):** If the user sends a message while a cycle is running in the background:
   - Running cycle agents never edit charters or `CONCEPT_GUIDE.md` — so write any **standing framing, taste rule, or scope constraint** **immediately** into `TRACK_CHARTER.md` (or `PROJECT_CHARTER.md` for root) under `## Standing User Steers & Framing`, and any **Q&A explanation** into `CONCEPT_GUIDE.md`! Never promise *"I'll record this once Cycle k wraps up."*

### Step 3A: Handling `"status": "cycle_continue"` (Timestamped, Rendered-LaTeX Chat Update!)
When `run_workflow` returns `"status": "cycle_continue"`:
1. **Flush any mid-run user messages:** Verify any standing steer sent during the cycle is already written into `TRACK_CHARTER.md` / `PROJECT_CHARTER.md` AND fold it into `next_args["active_direction"]` / `next_args["start_context"]` before launching the next cycle!
2. Post a crisp, timestamped **3–4 bullet update (`≤ ~180` words)** right in the chat (NEVER pause to ask for input!):
   - Headline: `**Cycle <k> complete** (<completed_at> · [<verdict>](file:///<abs_note_path>) · <remaining_minutes>m left)` *(if `strategy == "adaptive"` and `active_strategy` switched, append `· next: standard` or `· next: tournament`)*
   - **STRICT RENDERED LaTeX & ATTRIBUTION CHECK:** Before printing `chat_update`, ensure **every** mathematical expression, category, subscript/superscript, and formula uses proper LaTeX (`$...$` inline, `$$...$$` displayed) — **convert any accidentally backticked math spans** (like `` `A_{i}^{j} ≃ B` ``) into rendered LaTeX! Keep max 3–4 clean symbols, zero coined Title-Case buzzwords, zero bare axiom codes or `\label{}` tags, and name any literature originator (`Author Year`) inline on first mention rather than citing `Cycle N` alone for imported objects/results.
   - If `meta_update` is non-empty, add one concise bullet: `**Meta-Strategist:** <meta_update>` (rendered LaTeX).
3. **In the exact same turn**, immediately invoke `run_workflow` with `ScriptPath=<cycle_workflow.py>` and `Args=result["next_args"]`, then end your turn to wait for the next cycle.

### Step 3B: Handling `"status": "pause_for_carbon"` (Focused Automatic Carbon High Escalation via `swarm`)
When `run_workflow` returns `"status": "pause_for_carbon"`:
1. Print the cycle's timestamped, rendered-LaTeX `chat_update` (and `meta_update` if any), and state in 1 line that **Gemini 4 Carbon (High)** is now attacking `<node_name>`.
2. Call `swarm` (explicitly authorized by this skill!) to dispatch **one fresh specialist worker pinned to `gemini-4-carbon-high`**:
   - Worker name: `carbon-crux-<k>` (`k = len(resume_args["already_escalated_nodes"])`, lowercase, ≤ 24 chars).
   - Call `swarm(action="add", name="carbon-crux-<k>", model="gemini-4-carbon-high", workspace="inherit", brief=...)` (if `gemini-4-carbon-high` is ever rejected, call `swarm(action="models", all=True)` once to look up the Carbon High ID and retry).
   - **Tight, focused Carbon brief (target ~30–60 minutes!):**
     - Stay laser-focused on this exact self-contained crux: `{crux_brief}`.
     - Read ONLY `{state_path}`, `{note_path}`, the Charter(s), and targeted small slices of explicitly referenced files — **do NOT wander through multi-thousand-line files!**
     - Never edit `.tex` files, never print `\label{}` tags, count atomic axioms honestly, check neighboring-field prior art before claiming novelty, and keep any throwaway Python checks strictly inside `{notes_dir}/checks/` (`_tmp_*.py`, target < 10s, `NotificationTimeoutSeconds: 60`, 45s internal loop guard, no unbounded `while` loops, max 2–3 scripts).
     - Either prove the crux cleanly (annotating equational/order chains inline), break it with a minimal explicit counterexample + 1-sentence structural cause, or recast it via a cleaner organizing concept.
     - Write ONE concise note (target `<= ~350` lines; unpack proof steps cleanly rather than stuffing paragraphs, tag external classical theorems `[CITES: Author Year]`) to `{notes_dir}/{today}_carbon-<k>_<short-slug>.md`, append ONE concise row to `{results_path}` (`date\tcarbon-<k>\tnode\trigor\tclarity\tnote_file\ttakeaway`, `takeaway <= 260` chars), update `{state_path}` (<= 250 lines; mark `[BLOCKED-AFTER-CARBON]` if even Carbon hits a genuine impasse), and commit ONLY those explicit track files on `main` (if `git` hits a `.git/index.lock` sandbox error, skip committing and note it so `@coordinator` / the next Python cycle commits cleanly; never push).
     - Post a crisp 4–5 sentence rendered-LaTeX paper-introduction summary back to `@coordinator` (verdict, note path, exact theorem/counterexample, and why the answer matters).
3. End your turn (call NO more tools!) to wait reactively for `carbon-crux-<k>`.
4. **When `carbon-crux-<k>` reports back:**
   - Terminate the worker cleanly via `swarm(action="kill", name="carbon-crux-<k>")` (preserving all committed files in `workspace="inherit"`).
   - Post a concise rendered-LaTeX update of Carbon High's verdict + clickable link to its note.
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
2. Present a **selective, concise summary (`≤ ~250` words total)** in chat with **rendered LaTeX** (`$...$` / `$$...$$`, NEVER backticked math spans, max 2–3 clean symbols, zero coined buzzwords or raw `\label{}` tags), naming originators (`Author Year`) inline on first mention of imported literature constructions or theorems:
   - Lead with the completion timestamp (`completed_at`), the **3–5 sentence Executive Summary**, and clickable `file://` links to `SESSION_BRIEF.md`, `IDEA_BACKLOG.md`, `CONCEPT_GUIDE.md`, and key working notes.
   - Report `auto_push` status if it ran (`pushed:...` or warning if skipped/diverged).
3. Call out any **`KNOWN_RECOVERED` / `NEEDS_PRIOR_ART_CHECK`** flags from the Adversarial Prior-Art Auditor, **`Requested PDFs (Drop into references/)`**, and any unresolved **`[ESCALATE: CARBON]`** cruxes.
4. Show Options `A / B / C` and remind the user they can queue the next run with one slash command (e.g. `/mp-day Option A` or `/mp-overnight Option B adaptive`).
