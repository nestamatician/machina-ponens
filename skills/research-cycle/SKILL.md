---
name: research-cycle
description: >-
  Initializes a pure-mathematics project (or named topic track inside a shared
  repo) for Machina Ponens and runs time-boxed, fresh-context daytime,
  overnight, or marathon research cycles (Standard or 3-Angle Parallel
  Tournament -> Adversarial Referee Judge -> Periodic Meta-Strategist ->
  Optional Automatic Gemini 4 Carbon High Escalation via swarm -> Session Brief)
  with clickable interactive parameter selection. Trigger when the user says
  "Initialise machina-ponens", "Initialise machina ponens",
  "Initialize machina-ponens", "Initialise research-autopilot",
  "Start research-cycle", or "Run research-cycle".
---

# Research Cycle (Machina Ponens)

This skill manages:
1. **One-time project initialization** (`PROJECT_CHARTER.md` at repo root) and optional **per-topic tracks** (`auto_notes/tracks/<track>/`) so multiple conversations on distinct or overlapping topics inside one git repository stay cleanly isolated while sharing read-only awareness of each other.
2. **Time-boxed autonomous runs** (warm-up, daytime, overnight, or 16–24h marathon) via `run_workflow` using `./scripts/cycle_workflow.py`:
   - **Tournament strategy (default):** Target Picker → **3 parallel fresh-context Explorers** attacking the same node simultaneously (*Direct Builder* | *Skeptic & Counterexample Hunter* | *Conceptual & Literature Reframer*) → **Adversarial Referee Judge** picks the single sharpest winner and deletes drafts.
   - **Standard strategy:** 1 Explorer → 1 Adversarial Referee per cycle (lighter token usage).
   - **Automatic Meta-Strategist (every 3 cycles or ~3 hours elapsed):** Zooms out to detect spinning/slop, searches literature for fresh conceptual leads, pivots across your agenda (or stops early if human judgment is needed), and writes an intermediate checkpoint `SESSION_BRIEF.md`.
   - **Opt-in Automatic Carbon High Escalation via `swarm`:** When enabled, if a Referee or Meta-Strategist flags a genuine `[ESCALATE: CARBON]` crux, `cycle_workflow.py` pauses cleanly; the parent chat spawns **one fresh `swarm` worker pinned to `gemini-4-carbon-high`** on that exact crux, cleans up the worker when done, and automatically resumes `cycle_workflow.py` on Neon XHigh for the remaining time!

---

## Step 1: Check Project Charter & Choose Track

Inspect the workspace root for `PROJECT_CHARTER.md`, root `RESEARCH_STATE.md`, and any existing tracks under `auto_notes/tracks/*/`.

### A. Shared Project Charter (`PROJECT_CHARTER.md`)
- **If `PROJECT_CHARTER.md` is missing** (or the user asked to initialize/re-initialize the repo):
  1. Survey the workspace layout cheaply (top-level folders, `.tex` files, existing notes, `references/`). **Never load huge `.tex` files wholesale** — extract section headings or small header slices to build a clean **File Map** with relative paths.
  2. Read `./resources/PROJECT_CHARTER.template.md` and write `PROJECT_CHARTER.md` at the repo root (listing all `.tex` files as **Protected by default**, noting conventions, and stating whether classical logic is allowed or constructivity is required for this repo).

### B. Track Selection (Single-Track Root vs. Named Multi-Topic Tracks)
- **Single-topic repos** can use the default root layout (`track = ""` → `RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `auto_notes/`).
- **Multi-topic repos** (when the user works in different chats on distinct or overlapping sub-topics in the same git repo, e.g., `em-fixed-points`, `strassen`, `global-hyperbolicity`, `chronological-spacetimes`) should use **named tracks** (`track = "<kebab-slug>"` → `auto_notes/tracks/<track>/RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `notes/`, `briefs/`).
- **How to pick the track:**
  - If the user already named a track in their message, use it.
  - Otherwise, check what already exists:
    - If **existing tracks exist** under `auto_notes/tracks/` OR root `RESEARCH_STATE.md` already exists alongside a new chat topic, ask via `ask_question` which track to use (listing existing tracks + `Start a new named track for this topic`).
    - If this is a brand-new repo initialization, offer `(Recommended) Default single track (repo root)` vs. `Create a named topic track (if you plan multiple parallel topics in this repo)`.
- **Scaffold the chosen track if its `RESEARCH_STATE.md` / `RESULTS.tsv` don't exist yet:**
  - Copy/adapt `./resources/RESEARCH_STATE.template.md` and `./resources/RESULTS.template.tsv` into the chosen track's folder (either repo root or `auto_notes/tracks/<track>/`).
  - If you are inside an **already-active conversation** working on a specific topic, distill the active thread's settled results, conceptual questions, and open gaps into the track's `RESEARCH_STATE.md` immediately so nothing is lost.
  - Summarize what was initialized briefly (no `\label{}` tags!) and proceed to Step 2.

---

## Step 2: Gather Missing Session Parameters Interactively

Never make the user memorize parameter names or modes. Inspect the user's message for **Mode**, **Strategy**, **Duration**, **Carbon Auto-Escalation**, and **Focus/Direction**, and ask for any missing ones using `ask_question` (combine missing questions into one `ask_question` call when possible):

1. **Mode** (if not specified):
   - Question: `"Which research mode should this session use?"`
   - Options:
     - `(Recommended) Balanced — mix conceptual development, proving, and natural follow-ups`
     - `Explore — creative breadth: new adjunctions, unexpected links, literature, streamlining`
     - `Deepen — focused hammering: gap-closing, hypothesis weakening, recasting clunky characterizations`
2. **Cycle Strategy** (if not specified):
   - Question: `"How should each cycle explore its target node?"`
   - Options:
     - `(Recommended) Tournament — 3 parallel angles (Direct Builder + Skeptic/Counterexample + Conceptual/Literature) -> Referee picks sharpest winner`
     - `Standard — 1 Explorer -> 1 Adversarial Referee per cycle (lighter token usage)`
3. **Duration** (if not specified):
   - Question: `"How long should this session run? (Meta-Strategist checks in every ~3 cycles / ~3h on longer runs)"`
   - Options:
     - `(Recommended) 4 hours (daytime)`
     - `Warm-up — 1 full cycle (~35-50 min)`
     - `8 hours (overnight — includes ~3h Meta-Strategist checkpoints)`
     - `24 hours (marathon — Meta-Strategist every ~3 cycles / ~3h; best with a 2-3 item agenda)`
   *(The UI automatically provides an "Other" write-in option for custom hours like 2h, 6h, 16h, or a target end time.)*
4. **Automatic Carbon High Escalations** (if not specified):
   - Question: `"Allow automatic Gemini 4 Carbon (High) escalations via swarm on Referee/Meta-Strategist cruxes?"`
   - Options:
     - `(Recommended) Moderate — up to ~1 per 2 hours (2 on 4h, 4 on 8h, 12 on 24h)`
     - `Generous — up to ~1 per hour (4 on 4h, 8 on 8h, 24 on 24h)`
     - `Off (0) — Neon XHigh only; flag [ESCALATE: CARBON] in SESSION_BRIEF.md for manual review`
5. **Focus / Direction** (if not specified):
   - Check the chosen track's `SESSION_BRIEF.md` (`SESSION_BRIEF.md` for root, or `auto_notes/tracks/<track>/SESSION_BRIEF.md`).
     - **If it exists and lists Options A / B / C:** include a question in `ask_question`:
       - Question: `"Which direction should this session focus on? (For 16-24h marathons, you can also enter a 2-3 item agenda under Other)"`
       - Options:
         - `(Recommended) Option A: <short title from SESSION_BRIEF.md>`
         - `Option B: <short title from SESSION_BRIEF.md>`
         - `Option C: <short title from SESSION_BRIEF.md>`
         - `Auto-pick the highest-leverage open node in RESEARCH_STATE.md`
     - **Otherwise:** if clear open nodes exist in the track's `RESEARCH_STATE.md`, offer the top 2–3 open nodes plus `Auto-pick highest-leverage open node` in `ask_question` (or ask in plain text if brand new and open-ended).

Wait for the user's selections before launching the workflow.

---

## Step 3: Launch the Time-Boxed Fresh-Context Workflow (With Optional Carbon Swarm Escalation)

1. Resolve the absolute path to `./scripts/cycle_workflow.py` inside this skill's directory (adjacent to this `SKILL.md`).
2. Translate duration into `duration_minutes`:
   - `Warm-up — 1 full cycle` → `duration_minutes: 25`, `max_cycles: 1`
   - `4 hours` → `240`
   - `8 hours` → `480`
   - `24 hours` → `1440`
   - Or parse custom hours / target clock time (e.g., `"until 18:00"`).
3. Translate Carbon budget into `carbon_budget_remaining`:
   - `Off (0)` → `0`
   - `Moderate` → `max(1, round(duration_minutes / 120))` (0 for Warm-up unless explicitly requested)
   - `Generous` → `max(1, round(duration_minutes / 60))`
4. Normalize `mode` (`"balanced"` | `"explore"` | `"deepen"`), `strategy` (`"tournament"` | `"standard"`), and `track` (`""` or lowercase kebab-case slug).
5. If launched inside an **already-active topic conversation**, compose a tight 5–10 line `start_context` summary of the ongoing mathematical discussion (zero `\label{}` tags) so Cycle 1 inherits the active context cleanly.
6. Record the current wall-clock time mentally (from `<ADDITIONAL_METADATA>`) and call `run_workflow`:
   - `ScriptPath`: `<absolute path to scripts/cycle_workflow.py>`
   - `Description`: `"Research cycle (<track or root>, <strategy>, <mode>, <duration_minutes>m): <short direction>"`
   - `Args`:
     ```json
     {
       "duration_minutes": 240,
       "mode": "balanced",
       "strategy": "tournament",
       "track": "",
       "direction": "<chosen direction>",
       "start_context": "<optional concise active-chat summary>",
       "meta_interval_minutes": 180,
       "meta_interval_cycles": 3,
       "carbon_budget_remaining": 2
     }
     ```
     *(Include `"max_cycles": 1` for the Warm-up option.)*
7. Tell the user concisely that the run has started (noting track, strategy, mode, duration, Carbon escalation budget, and direction) and remind them to keep **Keep computer awake** / **Run in background** enabled if stepping away. Then stop calling tools and wait for the workflow completion notification.

### Step 3B: Handling `"status": "pause_for_carbon"` Automatically via `swarm`

When `run_workflow` returns JSON with `"status": "pause_for_carbon"`:

1. Extract `carbon_escalation` (`node_name`, `crux_brief`, `note_path`, `state_path`, `results_path`, `notes_dir`, `track`), `remaining_minutes`, `next_cycle_offset`, `session_start_sha`, `active_mode`, `active_direction`, `carbon_budget_remaining`, and `already_escalated_nodes`.
2. Explicitly call `swarm` (this skill explicitly authorizes using `swarm` here!) to dispatch **one fresh specialist worker pinned to `gemini-4-carbon-high`**:
   - Worker name: `carbon-crux-<k>` (where `<k>` is `len(already_escalated_nodes)`, e.g. `carbon-crux-1`; must match `[a-z0-9][a-z0-9_-]*`, ≤ 24 chars).
   - Call `swarm(action="add", name="carbon-crux-<k>", model="gemini-4-carbon-high", workspace="inherit", brief=...)`:
     - If `model="gemini-4-carbon-high"` is ever rejected on another version of Antigravity, call `swarm(action="models", all=True)` once to discover the exact Carbon High model name and retry.
     - Brief instructions for the Carbon High specialist:
       - Read `PROJECT_CHARTER.md`, `{state_path}`, and `{note_path}` (never read massive `.tex` files wholesale, never edit `.tex` files, never print raw `\label{}` tags).
       - Attack this exact Referee-verified crux deeply and rigorously: `{crux_brief}`.
       - Either prove it cleanly, break it with a sharp counterexample/obstruction (quick throwaway Python scripts for finite toy checks are allowed), or recast it via a cleaner organizing concept (intuitive/spatial or from the literature) and weaker hypotheses.
       - Write one concise note (<= 250 lines) to `{notes_dir}/{today}_carbon-<k>_<short-slug>.md`, append ONE tab-separated row to `{results_path}` (`date\tcarbon-<k>\tnode\trigor\tclarity\tnote_file\ttakeaway`), update `{state_path}` (keeping it <= 250 lines; if even Carbon hits a genuine impasse, mark the node `[BLOCKED-AFTER-CARBON]`), and commit ONLY those explicit track files on `main` (retry `.git/index.lock` up to 3x, never push).
       - Post a concise 5–8 line summary back to `@coordinator` with verdict (`VERIFIED` / `GAP` / `REFUTED`), clarity (`CRISP` / `NEEDS_RECAST`), note path, and the key mathematical takeaway.
3. End your turn (call NO more tools!) and wait reactively for `carbon-crux-<k>` to finish and post back on the swarm board.
4. **When `carbon-crux-<k>` reports back:**
   - First terminate the finished worker cleanly via `swarm(action="kill", name="carbon-crux-<k>")` (since `workspace="inherit"` was used, all committed repo files remain completely intact, and the next Carbon escalation later will start fresh with zero context rot).
   - Estimate elapsed minutes spent on Carbon from `<ADDITIONAL_METADATA>` timestamps and compute `new_remaining_minutes = max(0, remaining_minutes - carbon_elapsed_minutes)`.
   - **If `new_remaining_minutes >= 25`:** automatically resume `run_workflow` with `cycle_workflow.py`, passing:
     - `"duration_minutes": new_remaining_minutes`
     - `"mode": active_mode`
     - `"strategy": strategy`
     - `"track": track`
     - `"direction": active_direction`
     - `"carbon_budget_remaining": carbon_budget_remaining - 1`
     - `"already_escalated_nodes": already_escalated_nodes`
     - `"cycle_offset": next_cycle_offset`
     - `"session_start_sha": session_start_sha`
     - `"start_context": "<concise 5-8 line handoff of Carbon's result and note path>"`
   - **If `new_remaining_minutes < 25`:** run one final wrap-up call of `run_workflow` with `"synthesize_only": true`, `"session_start_sha": session_start_sha`, `"cycle_offset": next_cycle_offset`, `"already_escalated_nodes": already_escalated_nodes`, `"track": track`, `"strategy": strategy`, `"mode": active_mode`, `"direction": direction`, and `"start_context": "<Carbon's final result>"` so the fresh Synthesizer writes the final archived `SESSION_BRIEF.md`.

> [!IMPORTANT]
> **If `run_workflow` fails because `python3` is missing on `PATH`:**
> Stop and report clearly to the user that `run_workflow` requires Python 3.8+ on `PATH`. On Windows, recommend running `winget install -e --id Python.Python.3.13` (and disabling the Microsoft Store `python.exe`/`python3.exe` App Execution Aliases if needed), then restarting Antigravity before re-running. Do **not** silently fall back to a multi-hour single-context loop without asking.

---

## Step 4: Present the Evening / Session Brief

When `run_workflow` finishes with `"status": "completed"` (or `"error"`):
1. Read the track's `SESSION_BRIEF.md`.
2. Present a crisp, high-level summary in chat (**lead with conceptual takeaways**, **never print `\label{}` tags**, and use clickable `file://` links to key notes and `SESSION_BRIEF.md`).
3. Summarize any automatic Carbon High escalations that ran, and call out any remaining **`[ESCALATE: CARBON]`** cruxes clearly.
4. Highlight the 3 ranked next options (`A`, `B`, `C`) so the next run is one click away.
