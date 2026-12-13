---
name: research-cycle
description: >-
  Core Machina Ponens v0.4.6 runbook for conceptual pure-mathematics research:
  project/track initialization (with pre-flight foundational literature gate,
  HANDOVER/PDF ingest, and one-time git/auto-push setup), Step 0 sparring
  harvest & taxonomy refresh, Tournament/Adaptive/Standard launches with
  explicit Cwd and compaction-safe session state, timestamped (HH:MM)
  rendered-LaTeX cycle updates with novelty/framework-role/commit badges,
  two-layer portable relative links, Meta-Strategist repackaging-drift
  unsticking, Gemini 4 Carbon High escalations, cold Prior-Art Auditor (>= 2
  cycles), and state-first SESSION_BRIEF.md handoffs.
disable-slash-command: true
---

# Machina Ponens — Core Research-Cycle Runbook (v0.4.6)

This runbook powers **`/machina-ponens`** (interactive menus) and the zero-question queue presets (**`/mp-day`**, **`/mp-overnight`**, **`/mp-deepen`**, **`/mp-explore`**).

---

## Step 0: Guard Duplicates, Route User Feedback & Quick Taxonomy Refresh

1. **Anti-duplicate safety check:** Before starting or resuming a run (especially after a server restart or VPN/network error), call `manage_task(Action="list")` to confirm no `research-cycle` workflow task is already running on this track. Never launch a duplicate run!
2. **Route between-run user messages immediately (use portable file-relative forward-slash links inside ALL repo files — never `file:///`!):**
   - **Clarifying questions / Q&A explanations** → append concise (`<= ~250` words) paper-introduction entries with **rendered LaTeX** (`$...$` / `$$...$$`) and inline `Author Year` attribution to `CONCEPT_GUIDE.md` (at repo root or `auto_notes/tracks/<track>/CONCEPT_GUIDE.md`; create from `./resources/CONCEPT_GUIDE.template.md` if missing; consolidate/archive if `> 30` KB). Routine cycle agents do **not** read `CONCEPT_GUIDE.md`.
   - **Standing conceptual framings, taste preferences, notation rules, or scope boundaries** → append **immediately** under `## 6. Standing User Steers & Framing` in **`TRACK_CHARTER.md`** (or `PROJECT_CHARTER.md` for root/global steers), AND summarize them in `start_context`!
   - **Surviving sparring leads (unpursued conjectures, candidate objects, or open questions raised in chat)** → selectively harvest only ideas that **survived** sparring (skipping discarded hunches) into **`IDEA_BACKLOG.md`** (`[OPEN]` tagged `[HUMAN]`; keep `<= ~1,200` words / ~15 open items, collapsing `[DONE]`/`[DROPPED]` to 1-line archive titles). Python automatically injects `[OPEN]`/`[HUMAN]` items into `TargetPicker` and `StandardExplorer` from Cycle 1!
3. **Quick conceptual & taxonomy refresh on existing tracks (zero extra subagent!):**
   - When `RESEARCH_STATE.md` already has `>= 2` prior cycles, do a quick ~15s pass before Cycle 1:
     - Ensure Section 1 has a compact **Canonical Ambient Objects** table (`Symbol | Concrete 1-line definition | [CHARTER-NATIVE] / [IMPORTED: Author Year] / [MODIFIED VARIANT]`).
     - Replace coined Title-Case buzzwords, promotional labels (*"flagship"*, *"capstone"*), and symbol zoos with standard mathematical prose; prune superseded statements to keep `RESEARCH_STATE.md <= ~1,800` words (`<= 250` lines, `<= 50` words/bullet).
     - If `references/LITERATURE.md` exceeds `40` KB, ensure `## 1. Requested PDFs` sits at the TOP so requests never truncate.
   - *(Local commit note: `cycle_workflow.py` automatically sanitizes links and commits any dirty Step 0 track files + `PROJECT_CHARTER.md` right at startup! Only run an explicit path-staged `git commit` yourself if you are editing files without launching `cycle_workflow.py`.)*

---

## Step 1: Check Charters, Pre-Flight Literature Gate, One-Time Git Setup & Track

Inspect the workspace root `<repo_root>` for `.git/`, `PROJECT_CHARTER.md`, `references/LITERATURE.md`, `references/*.pdf`, root `RESEARCH_STATE.md`, and `auto_notes/tracks/*/`.

### A. Shared Repo Files, Pre-Flight Foundational Literature Gate & One-Time Git Setup
- **Normalize newly dropped PDFs:** If the user dropped raw PDFs into `references/`, rename unformatted filenames cleanly to `references/Author_Year_ShortTitle.pdf` (git-staging any rename if already tracked) and read central ones natively with `read_file` (never `pypdf`).
- If `PROJECT_CHARTER.md` is missing (or the user asked to initialize/re-initialize):
  1. Survey workspace folders, `.tex` headings/slices (**never** read massive `.tex` files wholesale), and `references/`.
  2. **Pre-Flight Foundational Literature Gate (on brand-new projects/tracks):**
     - Identify the **2–3 closest foundational prior papers** (`Author Year`) for the project's topic (via local `references/` + targeted web/arXiv search).
     - Download core open-access arXiv PDFs (`< 15` MB, never HTML paywalls) into `references/Author_Year_ShortTitle.pdf`; list paywalled foundational papers under `## 1. Requested PDFs` at the **TOP** of `references/LITERATURE.md` right at launch.
     - Populate **`Known baseline`** (what those papers already prove once conservative wrappers are peeled off) and **`Original frontier`** (what new concept, nontrivial bridge, or theorem we aim to discover) in Section 1 of the Charter!
  3. **One-time git & auto-push check (ask ONLY during initial project creation in interactive Mode B):**
     - *(Only if `.git/` is missing)* **Initialize a local git repo + safe `.gitignore`?** (`(Recommended) Yes — git init + .gitattributes (LF) + ignore .running.lock, .session_state.json, _draft_cycle-*, _tmp_*.py, tmp_*.py, LaTeX aux & built PDFs` / `No — keep untracked`)
     - **Auto-push committed Machina Ponens notes to git remote at end of each session?** (`(Recommended) No — keep commits local (safest for shared/public repos)` / `Yes — plain fast-forward git push once after SESSION_BRIEF.md (private solo repos; prefer SSH remote)`)
     - In Mode A zero-question preset on a brand-new repo, default to `Auto-push on session end: no`.
  4. Write `PROJECT_CHARTER.md` from `./resources/PROJECT_CHARTER.template.md` (marking all `.tex` files **Protected by default**).
- If `references/LITERATURE.md` is missing, scaffold it from `./resources/LITERATURE.template.md`.

### B. Track Selection, `HANDOVER.md` Ingest & Track Scaffolding
- **Single-topic repos:** `track = ""` (root layout). **Multi-topic repos:** `track = "<kebab-slug>"` under `auto_notes/tracks/<track>/`.
- **Resolve `track`:** Use explicit `track: <name>` or active chat track immediately; in Mode A zero-question presets, fall back to root if root `RESEARCH_STATE.md` exists or the sole track under `auto_notes/tracks/`; in Mode B interactive, ask via `ask_question` only when ambiguous.
- **Scaffold & `HANDOVER.md` ingest:** Create missing `TRACK_CHARTER.md` (with `Known baseline` + `Original frontier`), `RESEARCH_STATE.md`, `RESULTS.tsv`, `IDEA_BACKLOG.md`, and `CONCEPT_GUIDE.md` from `./resources/` using portable file-relative links. If a `HANDOVER.md` exists in the track/repo (or prior chat messages set up the problem), distill its goals, baseline, canonical ambient objects, and open leads into `TRACK_CHARTER.md`, `RESEARCH_STATE.md`, and `IDEA_BACKLOG.md`.

---

## Step 2: Gather Parameters (Interactive `/machina-ponens` vs. Zero-Question Presets)

### Mode A — Zero-Question Launch (`/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, OR prompt contains `go` / `no questions` / `use defaults`)
**Do NOT call `ask_question`!** Launch immediately with preset defaults plus any inline overrides (`Option B`, `6h`, `24h`, `until 8am`, `adaptive`, `standard`, `tournament`, `carbon: off`, `carbon: generous`, `track: ...`, or custom focus). Default direction if omitted: **Option A** from `SESSION_BRIEF.md`, otherwise `"Auto-pick the highest-leverage open frontier in RESEARCH_STATE.md / IDEA_BACKLOG.md"`.

### Mode B — Interactive Menus (`/machina-ponens` without `go`)
Combine all missing parameters into a single `ask_question` call:
1. **Mode:** `(Recommended) Balanced` / `Explore` / `Deepen`
2. **Cycle Strategy:** `(Recommended) Tournament (3 parallel angles)` / `Adaptive (2-3 opening Tournament cycles -> Standard + bounded 1-cycle Tournament bursts on gaps/recasts)` / `Standard (1 Explorer -> 1 Referee)`
3. **Duration:** `(Recommended) 4 hours (daytime)` / `Warm-up — 1 full cycle (~40-60 min)` / `8 hours (overnight)` / `24 hours (marathon)`
4. **Automatic Carbon High Escalations:** `(Recommended) Moderate (1 on 4h, 2 on 8h, 6 on 24h)` / `Generous (2 on 4h, 4 on 8h, 12 on 24h)` / `Off (0)`
5. **Focus / Direction:** Offer Options `A / B / C` from `SESSION_BRIEF.md` (rendered LaTeX) + top `[OPEN]`/`[HUMAN]` items from `IDEA_BACKLOG.md` + `Auto-pick highest-leverage open frontier`.

---

## Step 3: Launch `cycle_workflow.py` (Always With Explicit `Cwd`!) & Drive the Loop

1. Resolve absolute paths to `./scripts/cycle_workflow.py` and the target repository root `<abs_repo_root>`.
2. Translate parameters:
   - `Warm-up — 1 full cycle` → `duration_minutes: 60`, `max_session_cycles: 1`, `carbon_budget_remaining: 0` (unless requested)
   - `4 hours` → `duration_minutes: 240`, Moderate Carbon = `1`, Generous = `2`
   - `8 hours` → `duration_minutes: 480`, Moderate Carbon = `2`, Generous = `4`
   - `24 hours` → `duration_minutes: 1440`, Moderate Carbon = `6`, Generous = `12`
   - Custom `M` minutes → Moderate = `max(1, round(M / 210))`, Generous = `max(1, round(M / 110))`
   - Always pass `"stop_after_one_cycle": true`, `"meta_interval_minutes": 180`, `"meta_interval_cycles": 3`, and `"cycle_offset"` equal to the highest numeric cycle in `RESULTS.tsv` (Python also auto-clamps `cycle_offset` from disk!).
3. **ALWAYS pass `Cwd="<abs_repo_root>"`:**
   Call `run_workflow(ScriptPath="<abs_cycle_workflow_py>", Cwd="<abs_repo_root>", Description="Machina Ponens (<track or root>, <strategy>, <mode>, Cycle <next>)", Args={...})`.
4. Confirm in 2 crisp lines (track, strategy, mode, duration, Carbon budget, direction, any pre-flight `Requested PDFs`) and end your turn.
5. **Mid-run user steers & operational overrides:**
   - Write any mathematical steer/notation rule **immediately** into `TRACK_CHARTER.md` / `PROJECT_CHARTER.md` under `## 6. Standing User Steers & Framing` (using portable relative links), and any Q&A into `CONCEPT_GUIDE.md` — never defer!
   - If the user says *"stop right now"*, kill the running task via `manage_task(Action="kill", TaskId=...)` and run `cycle_workflow.py` with `synthesize_only: true` (`Cwd="<abs_repo_root>"`) so completed cycles still get a clean brief, local commit, and optional push.
   - If a VPN toggle or network drop interrupted the parent turn (*"hit an error, please keep going"*): call `manage_task(Action="list")` first; if no workflow is running, re-invoke `run_workflow` with `Cwd="<abs_repo_root>"` and the latest `next_args` (`.session_state.json` automatically restores any continuation keys lost to compaction!).

### Step 3A: Handling `"status": "cycle_continue"` (Timestamped, Badge-Rich Rendered-LaTeX Chat Update!)
When `run_workflow` returns `"status": "cycle_continue"`:
1. **Apply any mid-run user steers or schedule overrides to `next_args`:**
   - Mathematical steer → verify it is saved in `TRACK_CHARTER.md`/`PROJECT_CHARTER.md` and update `next_args["active_direction"]` / `next_args["start_context"]` (`<= 2,000` chars).
   - *"Wrap up after this cycle"* → set `next_args["synthesize_only"] = True`.
   - Deadline / strategy / cycle-count change → update `next_args["session_deadline_epoch"]` (+ `duration_minutes`), `next_args["strategy"]` (+ `active_strategy`), or `next_args["max_session_cycles"]`.
2. Post a crisp **3–4 bullet update (`<= ~180` words)** in chat (NEVER pause to ask for input):
   - **Headline:** `**Cycle <k> complete** (<completed_at> · [<rigor> / <clarity> · <novelty_verdict> · <framework_role>](file:///<abs_note_path>) · commit \`<commit_sha>\` · <remaining_minutes>m left)` *(append `· next: <active_strategy>` if strategy shifted, and `· ⚠️ uncommitted: <uncommitted_mp_files>` if non-empty)*.
   - **Exposition & attribution check:** Ensure **100% rendered LaTeX** (`$...$` / `$$...$$`, converting any accidental backticked math spans!), name the **exact ambient object** (with `[OBJECT SWITCH]` if modified), anchor any newly introduced object concretely in 1 plain sentence, spell out multi-letter acronyms on first use, avoid promotional labels, and credit literature originators (`Author Year`) inline on first mention!
   - If `meta_update` is non-empty, add: `**Meta-Strategist:** <meta_update>`.
3. **In the exact same turn**, call `run_workflow(ScriptPath="<abs_cycle_workflow_py>", Cwd="<abs_repo_root>", Description=..., Args=next_args)` and end your turn.

### Step 3B: Handling `"status": "pause_for_carbon"` (Automatic Carbon High Escalation via `swarm`)
When `run_workflow` returns `"status": "pause_for_carbon"`:
1. Post the cycle's timestamped `chat_update` (with commit SHA & badges) and state in 1 line that **Gemini 4 Carbon (High)** is attacking `<node_name>`.
2. Call `swarm` (explicitly authorized by this skill!) to spawn **one specialist worker pinned to `gemini-4-carbon-high`**:
   - Name: `carbon-crux-<k>` (`k = len(resume_args["already_escalated_nodes"])`, lowercase, `<= 24` chars).
   - Call `swarm(action="add", name="carbon-crux-<k>", model="gemini-4-carbon-high", workspace="inherit", brief=...)` (if model ID is rejected, check `swarm(action="models", all=True)` once).
   - **Focused Carbon brief (~30–60 min):**
     - Attack `{crux_brief}` directly; read ONLY `{state_path}`, `{note_path}`, the Charter(s), and targeted slices (read any `references/*.pdf` natively via `read_file`, never `pypdf`).
     - Never edit `.tex` files; use **portable file-relative forward-slash links** inside all repo files; check pointed/structured equivalences and transitive `[CITES: ...]` pillars; check neighboring-field prior art + functorial peeling before claiming novelty; keep any Python checks **stdlib-only** (no `numpy`) written via `write_file` inside `{notes_dir}/checks/_tmp_*.py` (`< 10s`, `NotificationTimeoutSeconds: 60`, 45s loop guard).
     - Write ONE focused note (`~1,500–3,500` words, short `<= 120`-word paragraphs, unpacked 1-step-per-line proofs, zero single-line walls) to `{notes_dir}/<YYYY-MM-DD>_carbon-<k>_<short-slug>.md`, append 1 tab-separated row (`<YYYY-MM-DD HH:MM>\tcarbon-<k>\t<node>\t<rigor>\t<clarity|novelty>\t<note_path>\t<takeaway <= 260 chars>`) to `{results_path}`, and update `{state_path}` (`<= ~1,800` words; mark `[BLOCKED-AFTER-CARBON]` if genuinely blocked). Skip `git commit` if sandbox-locked (Python's pre-cycle startup commit will sanitize links and commit automatically!).
     - Post a 4–5 sentence rendered-LaTeX summary back to `@coordinator`.
3. End your turn to wait reactively. When `carbon-crux-<k>` replies:
   - Call `swarm(action="kill", name="carbon-crux-<k>")`, post a concise rendered-LaTeX verdict + clickable `file:///` link in chat, place Carbon's 2–3 sentence result + relative note path into `resume_args["start_context"]`, set `resume_args["synthesize_only"] = True` if `< 25` minutes remain until `resume_args["session_deadline_epoch"]`, and call `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Args=resume_args)` in the same turn!

### Step 3C: Handling `"status": "already_running"`
Report cleanly that another Machina Ponens process (`active_pid`) is already running on this track and do **not** launch a duplicate.

---

## Step 4: Present the Final State-First Session Brief (With Error-Recovery Branch)

- **If `run_workflow` returns `"status": "error"`:**
  1. **NEVER read a stale `SESSION_BRIEF.md` as if it were fresh!** Report the exact `error`, confirm that completed cycle commits (`end_sha`, `git_commit`, `auto_push`, and `uncommitted_mp_files`) were preserved, and check if `retry_synthesize_args` is present:
     - If the failure was a transient model/synthesis hiccup, retry once via `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Description="Machina Ponens Final Synthesis Retry", Args=result["retry_synthesize_args"])`.
     - If it fails again, summarize candidly directly from `RESEARCH_STATE.md` and `result["prior_art_audit"]`, write `SESSION_BRIEF.md` (with portable relative links!), and commit/push explicitly by path.
- **When `run_workflow` returns `"status": "completed"`:**
  1. Read the track's `SESSION_BRIEF.md`.
  2. Present a **selective, concise chat summary (`<= ~250` words)** in **rendered LaTeX** (`$...$` / `$$...$$`, zero backticked math spans, max 2–3 clean symbols, zero promotional labels, expanded acronyms):
     - Open with `completed_at`, `end_sha` (`auto_push` status + any `uncommitted_mp_files` notice), a **2-line *already known/reframed vs. our delta* check**, the **3–5 sentence Executive Summary** (including the candid **Substance Verdict**), and clickable `file:///` links to `SESSION_BRIEF.md`, `IDEA_BACKLOG.md`, `CONCEPT_GUIDE.md`, and key working notes.
  3. Highlight any **`KNOWN_RECOVERED` / `TRIVIAL_REPACKAGING` / `NEEDS_PRIOR_ART_CHECK`** flags from the Cold Prior-Art Auditor, **`Requested PDFs (Drop into references/)`**, and **`[ESCALATE: CARBON]`** cruxes.
  4. Show Options `A / B / C` and a 1-line quick-queue command (e.g. `/mp-day Option A` or `/mp-overnight Option B adaptive`).
