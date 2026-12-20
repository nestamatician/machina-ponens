---
name: research-cycle
description: >-
  Core Machina Ponens v0.4.9 runbook for conceptual pure-mathematics research:
  0-cycle HORIZONTAL_EXTENSION drift block, mechanical single-theorem & <27 KB
  split gates, repaired unification counter & opening Foundational Spine Lock,
  discovery-first Round-1 probing (+ reusable checks/testbed.py), Hypothesis-Sharpness
  Triad, mid-campaign Meta-Strategist prior-art/peeling audits, /mp-audit
  falsification-first manuscript checks, strict model-tier pinning & <=5%
  low-quota wrap_up, and Multi-Paper Split editorial-triage handoffs.
disable-slash-command: true
---

# Machina Ponens — Core Research-Cycle Runbook (v0.4.9)

This runbook powers **`/machina-ponens`** (interactive menus) and the zero-question queue presets (**`/mp-day`**, **`/mp-overnight`**, **`/mp-deepen`**, **`/mp-explore`**, **`/mp-unify`**, **`/mp-audit`**).

---

## Step 0: Guard Duplicates, Route User Feedback, Index Open-Access Preprints & Refresh Subtractive State

1. **Anti-duplicate safety check:** Before starting or resuming a run (especially after a server restart or VPN/network error), call `manage_task(Action="list")` to confirm no `research-cycle` workflow task is already running on this track. Never launch a duplicate run!
2. **Route between-run user messages immediately (use portable file-relative forward-slash links inside ALL repo files — never `file:///`!):**
   - **Clarifying questions / Q&A explanations** → append concise (`<= ~250` words) paper-introduction entries with **rendered LaTeX** (`$...$` / `$$...$$`) and inline `Author Year` attribution to `CONCEPT_GUIDE.md` (at repo root or `auto_notes/tracks/<track>/CONCEPT_GUIDE.md`; create from `./resources/CONCEPT_GUIDE.template.md` if missing; consolidate/archive if `> 30` KB). Routine cycle agents do **not** read `CONCEPT_GUIDE.md`.
   - **Standing conceptual framings, taste preferences, notation rules, or scope boundaries** → append **immediately** under `## 6. Standing User Steers & Framing` in **`TRACK_CHARTER.md`** (or `PROJECT_CHARTER.md` for root/global steers), AND summarize them in `start_context`!
   - **Surviving sparring leads (single-tension conjectures, candidate objects, or unifying hunches)** → selectively harvest only ideas that **survived** sparring into **`IDEA_BACKLOG.md`** (`[OPEN]` tagged `[HUMAN]`; pose **ONE** unresolved mathematical tension per item — never 3-part `Question 1 / 2 / 3` bundles; keep `<= ~1,200` words / ~15 open items, collapsing `[DONE]`/`[DROPPED]` to 1-line archive titles).
3. **Open-access arXiv indexing & quick subtractive-spine refresh on existing tracks (zero extra subagent!):**
   - **Digest/`.tex`-first PDF hygiene & legacy §1 sweep:** `cycle_workflow.py` automatically upgrades legacy `LITERATURE.md` headers, sweeps any unchecked free `arXiv:` bullets out of `LITERATURE.md` §1 into §2, fetches open-access `arXiv` `/e-print/<id>` LaTeX sources into `0`-token section/theorem regex outlines in `references/notes/<Author_Year>_outline.md`, compacts `references/LITERATURE.md` above `42` KB into `references/LITERATURE_ARCHIVE.md`, and keeps `references/*.pdf` tracked in Git (skipping only individual files `>= 95` MB). Do **not** call `read_file` directly on raw binary `.pdf` files larger than `2.5` MB; read `references/notes/*.md` digests or flattened `.tex` slices instead, and reserve `## 1. Paywalled / Institutional-Access PDFs Only` strictly for non-arXiv paywalled papers.
   - When `RESEARCH_STATE.md` already has `>= 2` prior cycles, do a quick ~15s hygiene pass before Cycle 1:
     - Ensure `RESEARCH_STATE.md` §1 includes **`### Canonical Paper Definition Spine`** (`8–14` lines stating the single active foundational §2 paper definition), `<= 1–2` active candidate definitions/axiom lists per Charter-named target object (`<= 3` `[CYCLE-AUXILIARY: C<k>]` concepts total, `<= 8` active §2 rows), and **`## 5. Superseded & Retired Formulations (1-Line Archive)`** (replacing any cycle-laundered `[CHARTER-NATIVE]` tags on cycle-introduced objects with `[CYCLE-AUXILIARY: C<k> — Charter rent: ...]`).
     - Anchor `## 3. Open Frontiers` to Charter §1's `Original frontier` first (with optional 1-line `Pruned so far:` necessary-condition notes); strip coined Title-Case buzzwords and promotional labels (*"flagship"*, *"capstone"*); never call any `.tex` file "submission-ready" unless tagged `[HUMAN-VETTED]` in the Charter.
   - *(Local commit note: `cycle_workflow.py` automatically sanitizes links and commits dirty Step 0 track files + `PROJECT_CHARTER.md` at startup.)*

---

## Step 1: Charters, Pre-Flight Spatiality Pincer, Forward-Citation Gate & Track Setup

Inspect the workspace root `<repo_root>` for `.git/`, `PROJECT_CHARTER.md`, `references/LITERATURE.md`, `references/*.pdf`, `references/notes/*.md`, root `RESEARCH_STATE.md`, and `auto_notes/tracks/*/`.

### A. Pre-Flight Spatiality/Conservativity Pincer, Forward-Citation Sweep & One-Time Git Setup
- **Normalize newly dropped PDFs safely:** Rename raw dropped PDFs in `references/` cleanly to `references/Author_Year_ShortTitle.pdf`. Read `references/notes/*.md` or `.tex` sources first; only call `read_file` directly on raw `references/*.pdf` when `<= 2.5` MB and unindexed (never shell out to `pypdf`), immediately caching a `15`-line theorem/hypothesis digest in `references/notes/<Author_Year>.md`.
- **Pre-Flight Foundational & Forward-Citation Gate + Spatiality Pincer (on brand-new projects or tracks):**
  1. Survey workspace folders, targeted `.tex` headings/slices (never read massive `.tex` files wholesale), and `references/`.
  2. Identify the **2–3 closest foundational papers** (`Author Year`) **AND run `search_web` for subsequent papers by the same author(s) and forward citations (`Year+1` $\to$ present)** across arXiv / OpenAlex / web so the track never spends cycles re-solving an older remark already settled in `2020–2026`.
  3. **Spatiality / Conservativity Pincer Check:** For any localic, topos, or categorical track targeting a classical geometric, probabilistic, or quantum domain, explicitly test standard conservativity/spatiality ceilings upfront (Hofmann–Lawson locally compact spatiality, Fourman–Grayson / Heckmann quasi-Polish spatiality, Boolean-locale connected-flow collapse $L^{\mathbb{R}} \cong L$, Stone/Priestley/Nachbin-patch/Gleason/Riesz dualities, dense-maximal-context presheaf peeling). Log any ceiling in Charter §4 so Cycle 1 never burns tokens on single-object spatial tautologies!
  4. Record core `arXiv:` IDs in `references/LITERATURE.md` (Python automatically fetches `/e-print/` `.tex` sources + permanent `references/notes/*_outline.md` indexes; only save raw `.pdf` when no `.tex` source exists or `<= 2.5` MB) and list paywalled non-arXiv papers under `## 1. Paywalled / Institutional-Access PDFs Only` at the TOP of `references/LITERATURE.md`.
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

### Mode A — Zero-Question Launch (`/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, `/mp-unify`, `/mp-audit`, OR prompt contains `go` / `no questions` / `use defaults`)
**Do NOT call `ask_question`!** Log any pre-flight spatiality/peeling pincer in `TRACK_CHARTER.md` §4 and launch immediately with preset defaults plus any inline overrides (`Option B`, `1 pass`, `6h`, `24h`, `until 8am`, `unify`, `adaptive`, `standard`, `tournament`, `carbon: off`, `carbon: generous`, `track: ...`, or custom single-tension focus).

### Mode B — Interactive Menus (`/machina-ponens` without `go`)
1. First print a **6-line Blunt Pre-Launch Feasibility & Novelty Verdict** in chat (rendered LaTeX, inline `Author Year`):
   - *Closest prior art & `Year+1 -> present` follow-ups:* ...
   - *Spatiality / conservativity peeling ceiling:* ...
   - *Blunt payoff verdict:* candidly classify the proposed direction as **High-Payoff Non-Circular Frontier**, **Subtractive Unification Needed (`/mp-unify`)**, or **Thin / Spatial-Collapse Warning** (suggesting the sharpest non-circular pivot).
2. Combine all missing parameters into a single `ask_question` call:
   - **Mode:** `(Recommended) Balanced` / `Explore` / `Deepen` / `Unify (engine-lemma subtractive proof-factoring & spine consolidation)`
   - **Cycle Strategy:** `(Recommended) Tournament (3-angle Virtual-PI sparring loop)` / `Adaptive (opening Tournament -> Standard + 1-cycle Tournament bursts)` / `Standard (1 Explorer -> Virtual PI Critic -> Cold Referee)`
   - **Duration:** `(Recommended) 4 hours (daytime)` / `Unify / Warm-up — 1-2 passes (~1-2.5h)` / `8 hours (overnight)` / `24 hours (marathon)`
   - **Automatic Carbon High Escalations:** `(Recommended) Moderate (1 on <=4h, 2 on 8h, 6 on 24h)` / `Generous (2 on 4h, 4 on 8h, 12 on 24h)` / `Off (0)`
   - **Focus / Direction:** Offer single-tension Options `A / B / C` from `SESSION_BRIEF.md` (rendered LaTeX) + top `[OPEN]`/`[HUMAN]` items from `IDEA_BACKLOG.md` + `Auto-pick highest-leverage open frontier`.

---

## Step 3: Launch `cycle_workflow.py` (Always With Explicit `Cwd`!) & Drive the Loop

1. Resolve absolute paths to `./scripts/cycle_workflow.py` and `<abs_repo_root>`.
2. Translate parameters:
   - `/mp-unify` (`mode: "unify"`) or `/mp-audit` (`mode: "deepen"`, falsification-first read-only `.tex` audit) → `duration_minutes: 150` (unless overridden), `max_session_cycles: 2` (`1` if `1 pass`/`1 cycle`), Moderate Carbon = `1`
   - `Warm-up — 1 full cycle` → `duration_minutes: 60`, `max_session_cycles: 1`, `carbon_budget_remaining: 0` (unless requested)
   - `4 hours` → `duration_minutes: 240`, Moderate Carbon = `1`, Generous = `2`
   - `8 hours` → `duration_minutes: 480`, Moderate Carbon = `2`, Generous = `4`
   - `24 hours` → `duration_minutes: 1440`, Moderate Carbon = `6`, Generous = `12`
   - Custom `M` minutes → Moderate = `max(1, round(M / 210))`, Generous = `max(1, round(M / 110))`
   - Always pass `"stop_after_one_cycle": true`, `"meta_interval_minutes": 180`, `"meta_interval_cycles": 3`, and `"cycle_offset"` equal to the highest numeric cycle in `RESULTS.tsv` (Python also auto-clamps `cycle_offset` and `carbon_seq` from disk!).
3. **ALWAYS pass `Cwd="<abs_repo_root>"` (`cycle_workflow.py` rejects non-repo working directories cleanly!):**
   Call `run_workflow(ScriptPath="<abs_cycle_workflow_py>", Cwd="<abs_repo_root>", Description="Machina Ponens v0.4.9 (<track or root>, <strategy>, <mode>)", Args={...})`.
4. Confirm in 2 crisp lines (track, foundation, strategy, mode, duration, Carbon budget, focal direction, any paywalled `Requested PDFs`) and end your turn.
5. **Strict Model-Tier Pinning, Low-Quota (`<= 5%`) Protocol & Mid-Run Steers:**
   - **NEVER self-downgrade reasoning tiers via `swarm(action="model", ...)`:** Stay strictly on the user's selected highest-tier Coordinator model (e.g. never downgrade `gemini-4-neon-xhigh` to `gemini-4-neon-high`), and spawn every `carbon-<k>` worker **exclusively on `model="gemini-4-carbon-high"`** (the highest Carbon tier — never substitute a non-Carbon model for a Carbon worker!).
   - **Handling `<SYSTEM_MESSAGE> [quota]` alerts (`<= 5%` remaining) between `run_workflow` slices:**
     - Check `result.get("low_quota_policy", "wrap_up")` (`On low model quota: wrap_up | switch_model` in the Charter; **default is `wrap_up`**).
     - When `low_quota_policy == "wrap_up"` (default) and a host `[quota]` alert reports **`<= 5%` remaining quota**, do **NOT** call `swarm(action="model", ...)` — keep your pinned model tier and immediately invoke `run_workflow(..., Args={**next_args, "synthesize_only": True})` so `Prior-Art Auditor` and `SESSION_BRIEF.md` wrap up cleanly before `0%` `HTTP 429` exhaustion!
     - Only when the Charter explicitly sets `On low model quota: switch_model` (and an active `swarm` session has an alternate high-tier model with `> 15%` quota) may you call `swarm(action="model", ...)` *before* invoking the next `run_workflow` slice (note: `run_workflow` subagents inherit the Coordinator's model only after the Coordinator turn switches).
   - Write any mathematical steer/notation rule **immediately** into `TRACK_CHARTER.md` / `PROJECT_CHARTER.md` under `## 6. Standing User Steers & Framing` (portable relative links only!), and any Q&A into `CONCEPT_GUIDE.md`.
   - If the user says *"stop right now"*, kill the running task via `manage_task(Action="kill", TaskId=...)` and run `cycle_workflow.py` with `synthesize_only: true` (`Cwd="<abs_repo_root>"`).
   - If a VPN toggle or network drop interrupted the parent turn: call `manage_task(Action="list")` first; if no workflow is running, re-invoke `run_workflow` with `Cwd="<abs_repo_root>"` and the latest `next_args` / `resume_args` (`.session_state.json` automatically restores continuation state including `cycle_offset`, `carbon_draft_path`, and `session_search_ledger`!).

### Step 3A: Handling `"status": "cycle_continue"` (Single-Bubble, Delta-Only `<= 140`-Word Rendered-LaTeX Update!)
When `run_workflow` returns `"status": "cycle_continue"`:
1. **Kill any completed Carbon worker & apply mid-run user steers to `next_args`:**
   - If `result.get("kill_carbon_worker")` is non-empty, call `swarm(action="kill", name=result["kill_carbon_worker"])`.
   - Mathematical steer → verify it is saved in `TRACK_CHARTER.md`/`PROJECT_CHARTER.md` and update `next_args["active_direction"]` / `next_args["start_context"]` (`<= 2,000` chars).
   - *"Wrap up after this cycle"* → set `next_args["synthesize_only"] = True`.
2. **Call `run_workflow(ScriptPath="<abs_cycle_workflow_py>", Cwd="<abs_repo_root>", Description=..., Args=next_args)` FIRST (with zero chat prose on the tool-calling step), then emit ONE crisp `3–4` bullet update (`<= 140` words) as your turn-ending reply** (NEVER emit a second `"Cycle N is underway"` bubble and NEVER pause to ask for input):
   - **Headline:** `**Pass <cycle> complete** (<completed_at> · [<rigor_verdict> / <clarity_verdict> · <novelty_verdict> · <framework_role>](file:///<abs_note_path>) · commit \`<commit_sha>\` · <remaining_minutes>m left)` *(use plain text badges if `note_path` is empty on `SLOP_DISCARD`; append `· next: <active_strategy>` if strategy shifted, and `· ⚠️ uncommitted: <uncommitted_mp_files>` if non-empty)*.
   - **Delta-only citations & exposition check:** Ensure **100% rendered LaTeX** (`$...$` / `$$...$$`, zero backticked math!), name the **exact Charter-anchored ambient object** (`[OBJECT SWITCH]` if modified), anchor any new object concretely in 1 plain sentence, spell out multi-letter acronyms on first use, avoid promotional labels, and cite **`0–2` external `Author Year` papers** — *only* papers directly sharpened, refuted, or load-bearingly invoked in this pass (never re-reciting textbook Charter precursors every hour).
   - If `meta_update` is non-empty, add: `**Meta-Strategist:** <meta_update>`.

### Step 3B: Handling `"status": "pause_for_carbon"` & `"status": "carbon_rebuttal_needed"` (`"proof_crux"` OR `"concept_unify"` -> Watchdog -> Conditional `GAP` Rescue -> Cold Referee!)
When `run_workflow` returns `"status": "pause_for_carbon"`:
1. If `result.get("kill_carbon_worker")` is non-empty, call `swarm(action="kill", name=result["kill_carbon_worker"])` first.
2. Call `swarm` (explicitly authorized by this skill!) to spawn **one specialist worker pinned to `gemini-4-carbon-high`**, **AND in the same tool-call batch arm a 60-minute watchdog timer**:
   - Worker name: `WorkerName = carbon_escalation["carbon_id"]` (e.g. `carbon-1`, lowercase `<= 24` chars).
   - Target draft file (pre-saved in `.session_state.json`!): `DRAFT_PATH = carbon_escalation["carbon_draft_path"]` (e.g. `{notes_dir}/_draft_carbon-1.md`).
   - Call `swarm(action="add", name=WorkerName, model="gemini-4-carbon-high", workspace="inherit", brief=...)` (**strictly `model="gemini-4-carbon-high"`** — never substitute another model; if `gemini-4-carbon-high` fails on `HTTP 429` `0%` quota exhaustion, kill `WorkerName` and proceed to `synthesize_only: true` wrap-up).
   - **Watchdog timer (prevents multi-hour unattended swarm hangs):** Call `schedule(DurationSeconds=3600, TimerCondition="any", Prompt="Check Carbon High swarm worker status via swarm(action='status'); if stalled >60m, inspect _draft_carbon-<k>.md, kill stalled worker via swarm(action='kill', name=WorkerName), and resume cycle_workflow.py with Cwd='<abs_repo_root>'.")` (automatically cancelled early as soon as `<WorkerName>` posts back on the board!).
   - **Focused `v0.4.9` Carbon High brief (`"concept_unify"` vs. `"proof_crux"`, ~25–45 min):**
     - **WORKSPACE TOOL-PATH BOUNDARY:** Every `read_file`, `write_file`, or `edit_file` `Path` MUST lie strictly inside `<abs_repo_root_posix>/` (never substitute the track slug for the repo folder name, never touch sibling directories, and never emit dummy/placeholder `edit_file` calls).
     - Execute `{carbon_escalation["crux_brief"]}` directly! Read the Charter(s), `{state_path}`, `references/LITERATURE.md`, relevant `references/notes/*.md` digests / flattened `.tex` slices (do **not** call `read_file` directly on raw `references/*.pdf` larger than `2.5` MB; never shell out to `pypdf`), and the full proofs of `{carbon_escalation["recent_note_paths"]}` (using two `StartLine`/`EndLine` chunks if any legacy note exceeds `34` KB).
     - **Engine-Lemma Unification & Canonical Spine Lock (`escalation_kind == "concept_unify"`):** **FORBIDDEN:** horizontal literature ports, 4th parallel definitions, or multi-row **Master Survey Tables** — prove **ONE** common engine lemma, comparison/forgetful functor retiring dominated `[CYCLE-AUXILIARY]` formalisms, 1-variable closure/adjunction, or downward-simplified ambient structure (`14–20` KB) plus `2–3` short corollaries naming `>= 2` retired formulations.
     - **Pre-Escalation Brief Peeling & Certificate Honesty (`escalation_kind == "proof_crux"`):** Peel the brief's inputs *before* proving (reject smuggled pointless meets like $\mathsf{L}R_1 \wedge \mathsf{L}R_2$ when spatial $R$ was asked, and reject extra set axioms `CH`/`MA`/cardinal hypotheses beyond Charter ZFC — prove the sharp **ZFC hull-erasure / impossibility / necessary-condition obstruction** instead!). Cap stdlib Python probing at **`<= 4` focused scripts** in `{notes_dir}/checks/` (reusing `testbed.py <= 250L` if present; `< 10s`, `NotificationTimeoutSeconds: 60`, 45s loop guard), and symmetry-average any rational LP dual vector into a human-checkable structural proof.
     - **CRITICAL `v0.4.9` SINGLE-THEOREM `< 27` KB DRAFT HANDOFF (`{DRAFT_PATH}`):** Write **ONE** atomic-question note with **ONE** headline theorem (`~1,200–2,000` words, natural `14–22` KB, **hard `< 27` KB / `360` lines** — **zero `"X, Y, and Z"` 3-theorem bundles** and **zero shell `Get-Item`/`Measure-Object`/`wc` loops**; 2-paragraph plain-math opening; 1 plain intuition sentence per definition; `1` step per line; Hypothesis-Sharpness Triad on every Main Theorem hypothesis; omit wrapper boilerplate when purely classical; omit `## Referee Verdict`) **strictly to `{DRAFT_PATH}`**. Never edit `.tex`, `{results_path}`, or `{state_path}`, never run `git`, and use portable file-relative forward-slash links.
     - Post a 3–4 sentence rendered-LaTeX summary to `@coordinator` when finished.
3. In your turn-ending reply after `swarm(action="add", ...)` + `schedule(...)`, post any completed cycle's `<= 140`-word `chat_update`, state in 1 line that **Gemini 4 Carbon (High)** (`<WorkerName>`, kind: `<escalation_kind>`) is attacking `<carbon_escalation["node_name"]>`, and include `open_board` on its own line.
4. **When `<WorkerName>` replies on the board (`read_board`) — DO NOT KILL `<WorkerName>` YET (`waiting` workers cost `0` tokens!):**
   - Place Carbon's 2–3 sentence summary into `resume_args["start_context"]` (keep `resume_args["carbon_draft_path"]` intact and do **NOT** set `synthesize_only=True`!) and immediately call `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Args=resume_args)` so Cold Hostile Referee audits `{DRAFT_PATH}`.
5. **Conditional Carbon `GAP` Rescue (`"status": "carbon_rebuttal_needed"`, `0` extra Carbon budget):**
   - If `run_workflow` returns `"status": "carbon_rebuttal_needed"`, `<WorkerName>` (`result["carbon_rebuttal"]["carbon_id"]`) is still warm and `waiting` on the board!
   - Call `post_message` mentioning `@<WorkerName>` with a concise `12–15`m surgical repair brief containing `result["carbon_rebuttal"]["gaps_or_counterexamples"]`, `hostile_rejection_case`, `sore_thumbs_and_hypotheses`, and `referee_verify_scripts`, instructing `@<WorkerName>` to *either close the exact missing step or restrict the theorem's quantifiers/hypotheses honestly to the verified domain* directly inside `{DRAFT_PATH}` and reply `@coordinator [done]`, **AND** arm a 25-minute watchdog `schedule(DurationSeconds=1500, TimerCondition="any", Prompt="Check Carbon rebuttal worker status; if stalled >25m, kill worker and resume cycle_workflow.py.")`.
   - When `@<WorkerName>` replies (or if the 25m watchdog fires), call `read_board`, call `swarm(action="kill", name=WorkerName)`, and call `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Args=result["resume_args"])` (`resume_args` already sets `carbon_rebuttal_done: true`) for final Cold Referee promotion!

### Step 3C: Handling `"status": "already_running"`
Report cleanly that another Machina Ponens process (`active_pid`) is already running on this track and do **not** launch a duplicate.

---

## Step 4: Present the Final Editorial-Triage Session Brief (With Error-Recovery Branch)

- ** Always clean up any waiting Carbon worker:** If `result.get("kill_carbon_worker")` is non-empty on `"completed"` or `"error"`, call `swarm(action="kill", name=result["kill_carbon_worker"])`.
- **If `run_workflow` returns `"status": "error"`:**
  1. **NEVER read a stale `SESSION_BRIEF.md` as if it were fresh!** Report the exact `error`, confirm that completed cycle commits (`end_sha`, `git_commit`, `auto_push`, and `uncommitted_mp_files`) were preserved, and if `retry_synthesize_args` is present, retry once via `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Description="Machina Ponens Final Synthesis Retry", Args=result["retry_synthesize_args"])`.
  2. If synthesis fails again, summarize candidly from `RESEARCH_STATE.md` and `result["prior_art_audit"]`, write `SESSION_BRIEF.md` (with portable relative links!), and commit/push explicitly by path.
- **When `run_workflow` returns `"status": "completed"`:**
  1. Read the track's `SESSION_BRIEF.md`.
  2. Present a **selective, concise chat summary (`<= 220` words)** in **rendered LaTeX** (`$...$` / `$$...$$`, zero backticked math spans, max 2–3 clean symbols, zero promotional labels, expanded acronyms, delta-focused `Author Year` citations):
     - Open with `completed_at`, `end_sha` (`auto_push` status + any `uncommitted_mp_files` notice), a **2-line *already known / what survives removing the wrapper vs. our delta* check**, the **Executive Summary** (including the candid **Substance Verdict**), and clickable `file:///` links to `SESSION_BRIEF.md`, `RESEARCH_STATE.md`, `IDEA_BACKLOG.md`, and Tier-1 working notes.
  3. Highlight the **3-Tier Editorial Triage** (what to build the paper around vs. cut/demote), any **`KNOWN_RECOVERED` / `TRIVIAL_REPACKAGING` / `NEEDS_PRIOR_ART_CHECK`** flags from the Cold Prior-Art Auditor, and paywalled **`Requested PDFs`**.
  4. Show single-tension Options `A / B / C` (pruned by Section 3's necessary condition) and a 1-line quick-queue command (e.g. `/mp-day Option A`, `/mp-overnight Option B`, or `/mp-unify`).
