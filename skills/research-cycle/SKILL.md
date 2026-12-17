---
name: research-cycle
description: >-
  Core Machina Ponens v0.4.7 runbook for conceptual pure-mathematics research:
  pre-flight spatiality/conservativity pincer & forward-citation gate (Year+1 ->
  present), 6-line Blunt Pre-Launch Feasibility Verdict, 4-stage stateful
  Virtual-PI sparring loop (0s Python Charter+State bundle -> Fast Pitches ->
  Live-Search PI Critic -> Hot-Cache Turn-2 Proof -> One-Shot Cold Hostile
  Referee), subtractive proof-reading unification (/mp-unify & gated Carbon High
  routed through Cold Referee), deterministic non-circular verdict clamps, and
  3-tier editorial-triage SESSION_BRIEF.md handoffs.
disable-slash-command: true
---

# Machina Ponens — Core Research-Cycle Runbook (v0.4.7)

This runbook powers **`/machina-ponens`** (interactive menus) and the zero-question queue presets (**`/mp-day`**, **`/mp-overnight`**, **`/mp-deepen`**, **`/mp-explore`**, **`/mp-unify`**).

---

## Step 0: Guard Duplicates, Route User Feedback, Fetch Open-Access PDFs & Refresh Subtractive State

1. **Anti-duplicate safety check:** Before starting or resuming a run (especially after a server restart or VPN/network error), call `manage_task(Action="list")` to confirm no `research-cycle` workflow task is already running on this track. Never launch a duplicate run!
2. **Route between-run user messages immediately (use portable file-relative forward-slash links inside ALL repo files — never `file:///`!):**
   - **Clarifying questions / Q&A explanations** → append concise (`<= ~250` words) paper-introduction entries with **rendered LaTeX** (`$...$` / `$$...$$`) and inline `Author Year` attribution to `CONCEPT_GUIDE.md` (at repo root or `auto_notes/tracks/<track>/CONCEPT_GUIDE.md`; create from `./resources/CONCEPT_GUIDE.template.md` if missing; consolidate/archive if `> 30` KB). Routine cycle agents do **not** read `CONCEPT_GUIDE.md`.
   - **Standing conceptual framings, taste preferences, notation rules, or scope boundaries** → append **immediately** under `## 6. Standing User Steers & Framing` in **`TRACK_CHARTER.md`** (or `PROJECT_CHARTER.md` for root/global steers), AND summarize them in `start_context`!
   - **Surviving sparring leads (single-tension conjectures, candidate objects, or unifying hunches)** → selectively harvest only ideas that **survived** sparring into **`IDEA_BACKLOG.md`** (`[OPEN]` tagged `[HUMAN]`; pose **ONE** unresolved mathematical tension per item — never 3-part `Question 1 / 2 / 3` bundles; keep `<= ~1,200` words / ~15 open items, collapsing `[DONE]`/`[DROPPED]` to 1-line archive titles).
3. **Auto-fetch open-access arXiv PDFs & quick subtractive-spine refresh on existing tracks (zero extra subagent!):**
   - If `references/LITERATURE.md` lists open-access `arXiv:XXXX.XXXXX` preprints under `## 1. Requested PDFs` not yet present in `references/*.pdf`, download genuinely central ones (`< 15` MB, verifying `%PDF-` magic bytes so HTML pages are never saved as `.pdf`) into `references/Author_Year_ShortTitle.pdf` and mark them `[x]`.
   - When `RESEARCH_STATE.md` already has `>= 2` prior cycles, do a quick ~15s hygiene pass before Cycle 1:
     - Ensure `<= 1–2` active candidate definitions/axiom lists per Charter-named target object (`<= 3` `[CYCLE-AUXILIARY: C<k>]` concepts total, `<= 8` active §2 rows), adding **`## 5. Superseded & Retired Formulations (1-Line Archive)`** if missing and replacing any cycle-laundered `[CHARTER-NATIVE]` tags on cycle-introduced objects with `[CYCLE-AUXILIARY: C<k> — Charter rent: ...]`.
     - Anchor `## 3. Open Frontiers` to Charter §1's `Original frontier` first; strip coined Title-Case buzzwords and promotional labels (*"flagship"*, *"capstone"*); never call any `.tex` file "submission-ready" unless tagged `[HUMAN-VETTED]` in the Charter.
     - If `references/LITERATURE.md` exceeds `40` KB, ensure `## 1. Requested PDFs` sits at the TOP.
   - *(Local commit note: `cycle_workflow.py` automatically sanitizes links and commits dirty Step 0 track files + `PROJECT_CHARTER.md` at startup.)*

---

## Step 1: Charters, Pre-Flight Spatiality Pincer, Forward-Citation Gate & Track Setup

Inspect the workspace root `<repo_root>` for `.git/`, `PROJECT_CHARTER.md`, `references/LITERATURE.md`, `references/*.pdf`, root `RESEARCH_STATE.md`, and `auto_notes/tracks/*/`.

### A. Pre-Flight Spatiality/Conservativity Pincer, Forward-Citation Sweep & One-Time Git Setup
- **Normalize newly dropped PDFs:** Rename raw dropped PDFs in `references/` cleanly to `references/Author_Year_ShortTitle.pdf` and read central ones natively via `read_file` (never `pypdf`).
- **Pre-Flight Foundational & Forward-Citation Gate + Spatiality Pincer (on brand-new projects or tracks):**
  1. Survey workspace folders, targeted `.tex` headings/slices (never read massive `.tex` files wholesale), and `references/`.
  2. Identify the **2–3 closest foundational papers** (`Author Year`) **AND run `search_web` for subsequent papers by the same author(s) and forward citations (`Year+1` $\to$ present)** across arXiv / OpenAlex / web so the track never spends cycles re-solving an older remark already settled in `2020–2026`.
  3. **Spatiality / Conservativity Pincer Check:** For any localic, topos, or categorical track targeting a classical geometric, probabilistic, or quantum domain, explicitly test standard conservativity/spatiality ceilings upfront (Hofmann–Lawson locally compact spatiality, Fourman–Grayson / Heckmann quasi-Polish spatiality, Boolean-locale connected-flow collapse $L^{\mathbb{R}} \cong L$, Stone/Priestley/Nachbin-patch/Gleason/Riesz dualities, dense-maximal-context presheaf peeling). Log any ceiling in Charter §4 so Cycle 1 never burns tokens on single-object spatial tautologies!
  4. Download core open-access arXiv PDFs (`< 15` MB) into `references/Author_Year_ShortTitle.pdf` and list paywalled foundational papers under `## 1. Requested PDFs` at the TOP of `references/LITERATURE.md`.
  5. Populate **`Primary foundation`** (`classical (ZFC)` default unless constructivity itself is a primary goal), **`Known baseline`**, and a **single-tension `Original frontier`** (explicitly banning `"Lift Paper X"` and multi-question bundles) in `PROJECT_CHARTER.md` / `TRACK_CHARTER.md` from `./resources/*.template.md` (marking all `.tex` files **Protected by default**).
- **One-time git & auto-push check (ask ONLY during initial project creation in interactive Mode B):**
  - *(Only if `.git/` is missing)* **Initialize a local git repo + safe `.gitignore`?** (`(Recommended) Yes — git init + .gitattributes (LF) + ignore .running.lock, .session_state.json, _draft_*, _tmp_*.py, tmp_*.py, LaTeX aux & built PDFs` / `No — keep untracked`)
  - **Auto-push committed Machina Ponens notes to git remote at end of each session?** (`(Recommended) No — keep commits local (safest for shared/public repos)` / `Yes — plain fast-forward git push once after SESSION_BRIEF.md (private solo repos; prefer SSH remote)`)
  - In Mode A zero-question preset on a brand-new repo, default to `Auto-push on session end: no`.

### B. Track Selection, `HANDOVER.md` Ingest & Track Scaffolding
- **Single-topic repos:** `track = ""` (root layout). **Multi-topic repos:** `track = "<kebab-slug>"` under `auto_notes/tracks/<track>/`.
- **Resolve `track`:** Use explicit `track: <name>` or active chat track immediately; in Mode A zero-question presets, fall back to root if root `RESEARCH_STATE.md` exists or the sole track under `auto_notes/tracks/`; in Mode B interactive, ask via `ask_question` only when ambiguous.
- **Scaffold & `HANDOVER.md` ingest:** Create missing `TRACK_CHARTER.md` (with `Primary foundation: inherit`, `Known baseline`, single-tension `Original frontier`, and §4 spatiality pincer), `RESEARCH_STATE.md` (with §5 `Superseded & Retired Formulations`), `RESULTS.tsv`, `IDEA_BACKLOG.md`, and `CONCEPT_GUIDE.md` from `./resources/` using portable file-relative links. Distill any `HANDOVER.md` into `TRACK_CHARTER.md`, `RESEARCH_STATE.md`, and `IDEA_BACKLOG.md`.

---

## Step 2: Gather Parameters (Mode A Zero-Question Presets vs. Mode B Interactive + Blunt Feasibility Verdict)

### Mode A — Zero-Question Launch (`/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, `/mp-unify`, OR prompt contains `go` / `no questions` / `use defaults`)
**Do NOT call `ask_question`!** Log any pre-flight spatiality/peeling pincer in `TRACK_CHARTER.md` §4 and launch immediately with preset defaults plus any inline overrides (`Option B`, `1 pass`, `6h`, `24h`, `until 8am`, `unify`, `adaptive`, `standard`, `tournament`, `carbon: off`, `carbon: generous`, `track: ...`, or custom single-tension focus).

### Mode B — Interactive Menus (`/machina-ponens` without `go`)
1. First print a **6-line Blunt Pre-Launch Feasibility & Novelty Verdict** in chat (rendered LaTeX, inline `Author Year`):
   - *Closest prior art & `Year+1 -> present` follow-ups:* ...
   - *Spatiality / conservativity peeling ceiling:* ...
   - *Blunt payoff verdict:* candidly classify the proposed direction as **High-Payoff Non-Circular Frontier**, **Subtractive Unification Needed (`/mp-unify`)**, or **Thin / Spatial-Collapse Warning** (suggesting the sharpest non-circular pivot).
2. Combine all missing parameters into a single `ask_question` call:
   - **Mode:** `(Recommended) Balanced` / `Explore` / `Deepen` / `Unify (subtractive proof-factoring & spine consolidation)`
   - **Cycle Strategy:** `(Recommended) Tournament (3-angle Virtual-PI sparring loop)` / `Adaptive (opening Tournament -> Standard + 1-cycle Tournament bursts)` / `Standard (1 Explorer -> Virtual PI Critic -> Cold Referee)`
   - **Duration:** `(Recommended) 4 hours (daytime)` / `Unify / Warm-up — 1-2 passes (~1-2.5h)` / `8 hours (overnight)` / `24 hours (marathon)`
   - **Automatic Carbon High Escalations:** `(Recommended) Moderate (1 on <=4h, 2 on 8h, 6 on 24h)` / `Generous (2 on 4h, 4 on 8h, 12 on 24h)` / `Off (0)`
   - **Focus / Direction:** Offer single-tension Options `A / B / C` from `SESSION_BRIEF.md` (rendered LaTeX) + top `[OPEN]`/`[HUMAN]` items from `IDEA_BACKLOG.md` + `Auto-pick highest-leverage open frontier`.

---

## Step 3: Launch `cycle_workflow.py` (Always With Explicit `Cwd`!) & Drive the Loop

1. Resolve absolute paths to `./scripts/cycle_workflow.py` and `<abs_repo_root>`.
2. Translate parameters:
   - `/mp-unify` (`mode: "unify"`) → `duration_minutes: 150` (unless overridden), `max_session_cycles: 2` (`1` if `1 pass`/`1 cycle`), Moderate Carbon = `1`
   - `Warm-up — 1 full cycle` → `duration_minutes: 60`, `max_session_cycles: 1`, `carbon_budget_remaining: 0` (unless requested)
   - `4 hours` → `duration_minutes: 240`, Moderate Carbon = `1`, Generous = `2`
   - `8 hours` → `duration_minutes: 480`, Moderate Carbon = `2`, Generous = `4`
   - `24 hours` → `duration_minutes: 1440`, Moderate Carbon = `6`, Generous = `12`
   - Custom `M` minutes → Moderate = `max(1, round(M / 210))`, Generous = `max(1, round(M / 110))`
   - Always pass `"stop_after_one_cycle": true`, `"meta_interval_minutes": 180`, `"meta_interval_cycles": 3`, and `"cycle_offset"` equal to the highest numeric cycle in `RESULTS.tsv` (Python also auto-clamps `cycle_offset` and `carbon_seq` from disk!).
3. **ALWAYS pass `Cwd="<abs_repo_root>"`:**
   Call `run_workflow(ScriptPath="<abs_cycle_workflow_py>", Cwd="<abs_repo_root>", Description="Machina Ponens v0.4.7 (<track or root>, <strategy>, <mode>)", Args={...})`.
4. Confirm in 2 crisp lines (track, foundation, strategy, mode, duration, Carbon budget, focal direction, any `Requested PDFs`) and end your turn.
5. **Mid-run user steers & operational overrides:**
   - Write any mathematical steer/notation rule **immediately** into `TRACK_CHARTER.md` / `PROJECT_CHARTER.md` under `## 6. Standing User Steers & Framing` (portable relative links only!), and any Q&A into `CONCEPT_GUIDE.md`.
   - If the user says *"stop right now"*, kill the running task via `manage_task(Action="kill", TaskId=...)` and run `cycle_workflow.py` with `synthesize_only: true` (`Cwd="<abs_repo_root>"`).
   - If a VPN toggle or network drop interrupted the parent turn: call `manage_task(Action="list")` first; if no workflow is running, re-invoke `run_workflow` with `Cwd="<abs_repo_root>"` and the latest `next_args` / `resume_args` (`.session_state.json` automatically restores continuation state including `carbon_draft_path`!).

### Step 3A: Handling `"status": "cycle_continue"` (Timestamped, Badge-Rich Rendered-LaTeX Chat Update!)
When `run_workflow` returns `"status": "cycle_continue"`:
1. **Apply any mid-run user steers or schedule overrides to `next_args`:**
   - Mathematical steer → verify it is saved in `TRACK_CHARTER.md`/`PROJECT_CHARTER.md` and update `next_args["active_direction"]` / `next_args["start_context"]` (`<= 2,000` chars).
   - *"Wrap up after this cycle"* → set `next_args["synthesize_only"] = True`.
2. Post a crisp **3–4 bullet update (`<= ~180` words)** in chat (NEVER pause to ask for input):
   - **Headline:** `**Pass <cycle> complete** (<completed_at> · [<rigor_verdict> / <clarity_verdict> · <novelty_verdict> · <framework_role>](file:///<abs_note_path>) · commit \`<commit_sha>\` · <remaining_minutes>m left)` *(use plain text badges if `note_path` is empty on `SLOP_DISCARD`; append `· next: <active_strategy>` if strategy shifted, and `· ⚠️ uncommitted: <uncommitted_mp_files>` if non-empty)*.
   - **Exposition & attribution check:** Ensure **100% rendered LaTeX** (`$...$` / `$$...$$`, zero backticked math!), name the **exact Charter-anchored ambient object** (`[OBJECT SWITCH]` if modified), anchor any new object concretely in 1 plain sentence, spell out multi-letter acronyms on first use, avoid promotional labels, credit `Author Year` originators inline on first mention, and state what survives removing any wrapper.
   - If `meta_update` is non-empty, add: `**Meta-Strategist:** <meta_update>`.
3. **In the exact same turn**, call `run_workflow(ScriptPath="<abs_cycle_workflow_py>", Cwd="<abs_repo_root>", Description=..., Args=next_args)` and end your turn.

### Step 3B: Handling `"status": "pause_for_carbon"` (`"proof_crux"` OR `"concept_unify"` -> Cold Referee!)
When `run_workflow` returns `"status": "pause_for_carbon"`:
1. If `chat_update` is non-empty (paused right after a completed cycle), post that cycle's timestamped `chat_update` with badges & `commit_sha`. State in 1 line that **Gemini 4 Carbon (High)** (`<carbon_escalation["carbon_id"]>`, kind: `<escalation_kind>`) is attacking `<carbon_escalation["node_name"]>`.
2. Call `swarm` (explicitly authorized by this skill!) to spawn **one specialist worker pinned to `gemini-4-carbon-high`**:
   - Worker name: `<carbon_escalation["carbon_id"]>` (e.g. `carbon-1`, lowercase `<= 24` chars).
   - Target draft file (pre-saved in `.session_state.json`!): `DRAFT_PATH = carbon_escalation["carbon_draft_path"]` (e.g. `{notes_dir}/_draft_carbon-1.md`).
   - Call `swarm(action="add", name=WorkerName, model="gemini-4-carbon-high", workspace="inherit", brief=...)` (if model ID is rejected, check `swarm(action="models", all=True)` once).
   - **Focused Carbon High brief (`"concept_unify"` vs. `"proof_crux"`, ~25–45 min):**
     - Execute `{carbon_escalation["crux_brief"]}` directly! Read the Charter(s), `{state_path}`, and the full proofs of `{carbon_escalation["recent_note_paths"]}` (if any legacy note exceeds `35` KB, read it in two `StartLine`/`EndLine` chunks so bottom theorems are never truncated; read `references/*.pdf` natively via `read_file`, never `pypdf`).
     - If `escalation_kind == "concept_unify"`: you are **FORBIDDEN** from adding horizontal literature ports or 4th parallel definitions — succeed *only* by factoring repeated sub-proofs across the recent notes into ONE common lemma/closure/adjunction, simplifying the ambient structure downward (e.g. complete join-semilattice / poset / plain category), compressing `>= 6`-clause lists into one modular spine (explicitly naming which older formulations are retired), or proving a sharp Collapse Theorem.
     - Keep any Python checks **stdlib-only** (no `numpy`) written via `write_file` inside `{notes_dir}/checks/_tmp_*.py` (`< 10s`, `NotificationTimeoutSeconds: 60`, 45s loop guard). Never edit `.tex` files and use **portable file-relative forward-slash links** inside Markdown files.
     - **CRITICAL `v0.4.7` DRAFT-ONLY HANDOFF:** Write **ONE** clean single-theorem note (`< 26` KB, `~1,200–2,300` words, 2-paragraph plain-mathematics opening with inline `Author Year` and zero `Conceptual & Novelty Gate` blockquote, upfront classical specialization, unpacked 1-step-per-line proof, post-proof Used-Hypotheses downward-simplification check, ending with `## What Survives Removing the Wrapper?`) **strictly to `{DRAFT_PATH}`**. **DO NOT edit `{results_path}` or `{state_path}` and DO NOT run `git`** — `cycle_workflow.py`'s Cold Hostile Referee will verify `{DRAFT_PATH}`, promote it, update `{state_path}` and `{results_path}`, and commit!
     - Post a 3–4 sentence rendered-LaTeX summary back to `@coordinator`.
3. End your turn to wait reactively. When `<WorkerName>` replies:
   - Call `swarm(action="kill", name=WorkerName)`.
   - Place Carbon's 2–3 sentence summary into `resume_args["start_context"]` (keep `resume_args["carbon_draft_path"]` intact and do **NOT** set `synthesize_only=True` before Referee runs — `cycle_workflow.py` automatically referees `{DRAFT_PATH}` first and wraps up if time/passes are exhausted!), and call `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Args=resume_args)` in the **exact same turn**!

### Step 3C: Handling `"status": "already_running"`
Report cleanly that another Machina Ponens process (`active_pid`) is already running on this track and do **not** launch a duplicate.

---

## Step 4: Present the Final Editorial-Triage Session Brief (With Error-Recovery Branch)

- **If `run_workflow` returns `"status": "error"`:**
  1. **NEVER read a stale `SESSION_BRIEF.md` as if it were fresh!** Report the exact `error`, confirm that completed cycle commits (`end_sha`, `git_commit`, `auto_push`, and `uncommitted_mp_files`) were preserved, and if `retry_synthesize_args` is present, retry once via `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Description="Machina Ponens Final Synthesis Retry", Args=result["retry_synthesize_args"])`.
  2. If synthesis fails again, summarize candidly from `RESEARCH_STATE.md` and `result["prior_art_audit"]`, write `SESSION_BRIEF.md` (with portable relative links!), and commit/push explicitly by path.
- **When `run_workflow` returns `"status": "completed"`:**
  1. Read the track's `SESSION_BRIEF.md`.
  2. Present a **selective, concise chat summary (`<= ~250` words)** in **rendered LaTeX** (`$...$` / `$$...$$`, zero backticked math spans, max 2–3 clean symbols, zero promotional labels, expanded acronyms):
     - Open with `completed_at`, `end_sha` (`auto_push` status + any `uncommitted_mp_files` notice), a **2-line *already known / what survives removing the wrapper vs. our delta* check**, the **Executive Summary** (including the candid **Substance Verdict**), and clickable `file:///` links to `SESSION_BRIEF.md`, `RESEARCH_STATE.md`, `IDEA_BACKLOG.md`, and Tier-1 working notes.
  3. Highlight the **3-Tier Editorial Triage** (what to build the paper around vs. cut/demote), any **`KNOWN_RECOVERED` / `TRIVIAL_REPACKAGING` / `NEEDS_PRIOR_ART_CHECK`** flags from the Cold Prior-Art Auditor, and **`Requested PDFs`**.
  4. Show single-tension Options `A / B / C` (pruned by Section 3's necessary condition) and a 1-line quick-queue command (e.g. `/mp-day Option A`, `/mp-overnight Option B`, or `/mp-unify`).
