---
name: research-cycle
description: >-
  Initializes a pure-mathematics project (or named topic track inside a shared
  repo) for Machina Ponens and runs time-boxed, fresh-context daytime,
  overnight, or marathon research cycles (Standard or 3-Angle Parallel
  Tournament -> Adversarial Referee Judge -> Periodic Meta-Strategist ->
  Session Brief) with clickable interactive parameter selection. Trigger when
  the user says "Initialise machina-ponens", "Initialise machina ponens",
  "Initialize machina-ponens", "Initialise research-autopilot",
  "Start research-cycle", or "Run research-cycle".
---

# Research Cycle (Machina Ponens)

This skill manages:
1. **One-time project initialization** (`PROJECT_CHARTER.md` at repo root) and optional **per-topic tracks** (`auto_notes/tracks/<track>/`) so multiple conversations on distinct or overlapping topics inside one git repository stay cleanly isolated while sharing read-only awareness of each other.
2. **Time-boxed autonomous runs** (warm-up, daytime, overnight, or 16–24h marathon) via `run_workflow` using `./scripts/cycle_workflow.py`:
   - **Tournament strategy (default):** Target Picker → **3 parallel fresh-context Explorers** attacking the same node simultaneously (*Direct Builder* | *Skeptic & Counterexample Hunter* | *Conceptual & Literature Reframer*) → **Adversarial Referee Judge** picks the single sharpest winner and deletes drafts.
   - **Standard strategy:** 1 Explorer → 1 Adversarial Referee per cycle (lighter token usage).
   - **Automatic Meta-Strategist (every ~4 hours elapsed):** On longer runs (≥ ~5–6h), automatically zooms out every ~4 hours to detect spinning/slop, pivot across your agenda (or stop early if human judgment is needed), and save an intermediate checkpoint `SESSION_BRIEF.md`.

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

Never make the user memorize parameter names or modes. Inspect the user's message for **Mode**, **Strategy**, **Duration**, and **Focus/Direction**, and ask for any missing ones using `ask_question` (combine missing questions into one `ask_question` call when possible):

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
   - Question: `"How long should this session run? (Meta-Strategist checks in automatically every ~4 hours on longer runs)"`
   - Options:
     - `(Recommended) 4 hours (daytime)`
     - `Warm-up — 1 full cycle (~35-50 min)`
     - `8 hours (overnight — includes ~4h Meta-Strategist checkpoint)`
     - `24 hours (marathon — Meta-Strategist every ~4h; best with a 2-3 item agenda)`
   *(The UI automatically provides an "Other" write-in option for custom hours like 2h, 6h, 16h, or a target end time.)*
4. **Focus / Direction** (if not specified):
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

## Step 3: Launch the Time-Boxed Fresh-Context Workflow

1. Resolve the absolute path to `./scripts/cycle_workflow.py` inside this skill's directory (adjacent to this `SKILL.md`).
2. Translate duration into `duration_minutes`:
   - `Warm-up — 1 full cycle` → `duration_minutes: 25`, `max_cycles: 1`
   - `4 hours` → `240`
   - `8 hours` → `480`
   - `24 hours` → `1440`
   - Or parse custom hours / target clock time (e.g., `"until 18:00"`).
3. Normalize `mode` to `"balanced"`, `"explore"`, or `"deepen"`.
4. Normalize `strategy` to `"tournament"` or `"standard"`.
5. Normalize `track` to `""` (root layout) or a lowercase kebab-case slug (e.g., `"strassen"`).
6. If launched inside an **already-active topic conversation**, compose a tight 5–10 line `start_context` summary of the ongoing mathematical discussion (zero `\label{}` tags) so Cycle 1 inherits the active context cleanly.
7. Call `run_workflow`:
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
       "meta_interval_minutes": 240
     }
     ```
     *(Include `"max_cycles": 1` for the Warm-up option.)*
8. Tell the user concisely that the run has started (noting track, strategy, mode, duration, and direction) and remind them to keep **Keep computer awake** / **Run in background** enabled if stepping away (and Windows sleep/hibernate off for overnight or marathon runs). Then stop calling tools and wait for the workflow completion notification.

> [!IMPORTANT]
> **If `run_workflow` fails because `python3` is missing on `PATH`:**
> Stop and report clearly to the user that `run_workflow` requires Python 3.8+ on `PATH`. On Windows, recommend running `winget install -e --id Python.Python.3.13` (and disabling the Microsoft Store `python.exe`/`python3.exe` App Execution Aliases if needed), then restarting Antigravity before re-running. Do **not** silently fall back to a multi-hour single-context loop without asking.

---

## Step 4: Present the Evening / Session Brief

When `run_workflow` finishes:
1. Read the track's `SESSION_BRIEF.md`.
2. Present a crisp, high-level summary in chat (**lead with conceptual takeaways**, **never print `\label{}` tags**, and use clickable `file://` links to key notes and `SESSION_BRIEF.md`).
3. If `SESSION_BRIEF.md` contains any **`[ESCALATE: CARBON]`** cruxes, call them out explicitly and let the user know they can flip the model selector to **Gemini 4 Carbon (High)** to attack any of them directly.
4. Highlight the 3 ranked next options (`A`, `B`, `C`) so the next run is one click away.
