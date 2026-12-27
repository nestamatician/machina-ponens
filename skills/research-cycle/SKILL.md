---
name: research-cycle
description: >-
  Core Machina Ponens v0.5.1 runbook for conceptual pure-mathematics research:
  mandatory pre-launch interactive track picker, archetype-aware Definition &
  Morphism Genesis, thin-pointer 1-cycle continuation with 7-day active-clock
  0-LLM quota-safe resume, Proof-First strictly read-only Cold Referee +
  zero-token internal-dependency gate, word-primary anti-symbol-soup gates,
  executable checks/testbed.py regression gate, Cold Senior Campaign Referee
  (/mp-critique) with Jargon-Free Textbook Decompilation & anti-clock-padding
  STOP_EARLY, living CONCEPT_GUIDE.md §1 intuition surface, export.arxiv.org
  verified .tex outliner, /mp-spar, and single-theorem /mp-draft snippet export.
disable-slash-command: true
---

# Machina Ponens — Core Research-Cycle Runbook (v0.5.1)

This runbook powers **`/machina-ponens`** (interactive menus), the quick-queue autonomous presets (**`/mp-day`**, **`/mp-overnight`**, **`/mp-deepen`**, **`/mp-explore`**, **`/mp-unify`**, **`/mp-audit`**), and the companion workflows (**`/mp-critique`**, **`/mp-spar`**, **`/mp-draft`**).

---

## Step 0: Track Picker Guard, Duplicate Check, Human Notes Harvest, Spine Sync & Pre-Run Hygiene

1. **Mandatory Pre-Launch Interactive Track Picker (SOLE mandatory exception to zero-question presets!):**
   - Inspect `<repo_root>` for `auto_notes/tracks/*/` and root `RESEARCH_STATE.md`.
   - Whenever `auto_notes/tracks/` contains **`>= 1` existing track folder** AND the user did **not** explicitly name a track inline (e.g. `track: <slug>`) or clearly carry an unambiguous active track from the immediately preceding turn of *this* conversation, you **MUST** call `ask_question` with a single clickable track-selection card listing every existing track under `auto_notes/tracks/` (plus `Create new track` / `Root project` if root `RESEARCH_STATE.md` exists) **BEFORE** running Step 0 edits or launching `cycle_workflow.py`!
   - Do **NOT** ask any other setup questions in Mode A presets (`/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, `/mp-unify`, `/mp-audit`, `/mp-critique`) — only this single track picker when the track is unspecified. (`cycle_workflow.py` also returns `status: "track_required"` before creating `.running.lock` if launched with empty `track=""` on any multi-track or hybrid repo.)
2. **Anti-duplicate safety check:** Before starting or resuming a run (especially after a server restart or VPN/network error), call `manage_task(Action="list")` to confirm no `research-cycle` workflow task is already running on this track. Never launch a duplicate run!
3. **Route between-run user messages, Atomic Spine Sync, Living `CONCEPT_GUIDE.md` §1 & Conjecture Quarantine (portable file-relative forward-slash links ONLY in repo files!):**
   - **Living `CONCEPT_GUIDE.md` (`<= 28` KB, auto-rolling §2 overflow into `CONCEPT_GUIDE_ARCHIVE.md`):** Section 1 (`<= 12` KB, pure tag-free paper-introduction prose with rendered LaTeX `$...$` and inline `Author Year` citations) captures the track's core definitions, morphisms/products, prototypes, and clause intuition, updated atomically on verified spine-updating passes, session syntheses, and `/mp-spar` sessions. Append clarifying between-run Q&A (`<= ~250` words) under `## 2. Sparring & Clarifying Q&A`. Routine cycle Explorers and Referees do **not** read `CONCEPT_GUIDE.md`.
   - **100% Human / `/mp-spar`-Owned Charter §6:** Verified standing conceptual steers, notation rules, or scope boundaries go under `## 6. Standing User Steers & Framing` in **`TRACK_CHARTER.md`** (or `PROJECT_CHARTER.md`), prefixing decisive overrides with **`[YYYY-MM-DD — SUPERSEDES]`**. Autonomous cycle agents NEVER mutate Charter §6 (autonomous hypothesis refutations are logged in `RESEARCH_STATE.md` §4).
   - **Atomic Between-Run Spine Sync:** Whenever a between-run discussion or `/mp-spar` turn verifies a concrete revision to the active working spine, update `RESEARCH_STATE.md` §1 (`### Active Working Spine (Provisional — Open to Falsification)`), `CONCEPT_GUIDE.md` §1, and `TRACK_CHARTER.md` §6 **in the same turn** so Cycle 1 never starts from a stale spine (`cycle_workflow.py` also detects stale spines when Charter §6 / `CONCEPT_GUIDE.md` is newer than `RESEARCH_STATE.md`).
   - **Conjecture Quarantine:** Never write an unprobed between-run Coordinator or user hunch into `TRACK_CHARTER.md` §6 as settled dogma! Log unprobed conjectures strictly in `IDEA_BACKLOG.md` tagged **`[HYPOTHESIS TO FALSIFY IN NEXT CYCLE]`** (`[OPEN]` `[HUMAN]`, one unresolved tension per entry, `<= ~1,200` words total).
   - **Read-only human / Obsidian notes harvest:** If the repo contains a designated `human_notes/` folder or the user points to specific personal `.md` notes, read them **strictly read-only** (never modify vault/human notes!) and selectively distill surviving single-tension hunches into `IDEA_BACKLOG.md` (`[OPEN]` `[HUMAN]`) or verified scope rules into `TRACK_CHARTER.md` §6.
   - **Durable 4-Stage Foundational Ladder (`foundational_ladder` persisted in `RESEARCH_STATE.md` §3 + `active_conjecture`):** `cycle_workflow.py` auto-initializes and persists a 4-stage `foundational_ladder` tailored to the track's `Spine archetype` (`axiomatic_framework`: Stage 1 Orthogonal Definition & Morphism Genesis -> Stage 2 Degenerate-Limit Collapse & Independence -> Stage 3 Necessity & Separating Witnesses -> Stage 4 Canonical Representation & Unification; `concrete_object_program`: Stage 1 Fixed Classical Input & Control -> Stage 2 Sharp Theorem / Obstruction -> Stage 3 Necessary-Condition & Scaling Stress-Test -> Stage 4 Subtractive Synthesis) and advances it deterministically upon Referee/Meta verification.
4. **Executable `checks/testbed.py`, Persistent `.tex` Outlines & Pre-Run Anti-Gaming State Hygiene:**
   - **Canonical `checks/testbed.py` (`<= 350L`, `PYTHONPATH` auto-injected for `stdlib_discovery_primitives`):** If `{notes_dir}/checks/testbed.py` does not yet exist on a track with concrete finite prototypes in Charter §2, seed a lightweight (`<= 150` line, 100% stdlib — importing `stdlib_discovery_primitives` directly for `solve_lp_exact`, `QExt`, `FinitePoset`, `finite_closure_quotient`, `orbit_quotient_lp`) executable testbed checking both **Side A** (classical baseline + rank-$\ge 2$ symmetry-broken inhabitant + false-positive trap) and **Side B** (morphisms/$p$-morphisms, binary/monoidal products, and scaling). `cycle_workflow.py` executes `python {notes_dir}/checks/testbed.py` (`timeout=15s`, injecting `resources/` onto `PYTHONPATH`) as a hard regression gate whenever a pass updates the working spine or retires a baseline.
   - **Persistent `.tex` outlines & `LITERATURE.md` §1 hygiene:** `cycle_workflow.py` automatically upgrades legacy `LITERATURE.md` headers, sweeps BOTH `[x]` and `[ ]` free `arXiv:` bullets out of §1 into §2, resolves missing/mismatched arXiv IDs via `export.arxiv.org` XML API, flattens `\input`/`\subfile`/`\import` and multi-line `.sty` macros into persistent gitignored `references/arxiv_tex/<id>_flat.tex`, writes permanent `<= 24` KB balanced-brace/`revtex4` theorem outlines to `references/notes/<Stem>_outline.md` (and `references/notes/<Stem>_local_outline.md` + `{track_root_or_auto_notes}/AUDIT_LEDGER.tsv` for Charter §3 local `.tex` manuscripts), and keeps `references/*.pdf` (`< 95` MB) tracked in Git. Never call `read_file` on raw binary `.pdf` files `> 2.5` MB; read `references/notes/*_outline.md` or targeted `.tex` slices instead.
   - **Quick ~15s `RESEARCH_STATE.md` check (when `>= 2` prior cycles exist):** Verify `RESEARCH_STATE.md` respects the hard anti-gaming caps (`<= 14,000` B, `<= 1,800` words, `### Active Working Spine (Provisional — Open to Falsification) <= 220` words, `<= 5` individual `[CYCLE-AUXILIARY]` symbols total / `<= 2` per §1 row, `<= 8` §2 rows with `1` theorem & `<= 2` note links per row, `### 2b. Verified Reusable Helper Lemmas`, `[CLOSED BY C<k>]` on closed §3 frontiers, and `## 5. Superseded & Retired Formulations`). Never label any `.tex` draft "submission-ready" unless explicitly tagged `[HUMAN-VETTED]` in Charter §3.

---

## Step 1: Charters, Pre-Flight Spatiality Pincer, Two-Sided Forward-Citation Gate & Track Setup

Inspect `<repo_root>` for `.git/`, `PROJECT_CHARTER.md`, `references/LITERATURE.md`, `references/*.pdf`, `references/notes/*.md`, root `RESEARCH_STATE.md`, and `auto_notes/tracks/*/`.

### A. Pre-Flight Spatiality Pincer, Two-Sided Bibliographic Search & One-Time Git Setup
- **Normalize newly dropped PDFs safely:** Rename raw dropped PDFs in `references/` cleanly to `references/Author_Year_ShortTitle.pdf`. Read `references/notes/*.md` or `.tex` slices first; only call `read_file` directly on raw `references/*.pdf` when `<= 2.5` MB and unindexed (never shell out to `pypdf`), immediately caching a `15`-line verbatim theorem/hypothesis digest in `references/notes/<Author_Year>.md`.
- **Pre-Flight Foundational & Forward-Citation Gate + Spatiality Pincer (on brand-new projects or tracks):**
  1. Survey workspace folders, targeted Charter §3 `.tex` headings/slices (tag every local `.tex` file explicitly as `[HUMAN-VETTED]` or `[UNVETTED DRAFT — AUDIT FROM SCRATCH]` in Charter §3), and `references/`.
  2. Identify the **2–3 closest foundational papers** (`Author Year`) **AND run `search_web` for subsequent papers and forward citations (`Year+1` $\to$ present)** using **concise natural-language bibliographic retrieval queries** (e.g., *"Which papers and authors cite Author Year on X?"* — **hard-ban BOTH** Boolean `OR`/`AND` chains **and** `Yes/No` mathematical truth questions like *"Does every..."*; never trust proofs improvised in `search_web` prose summaries!).
  3. **Spatiality / Conservativity Pincer Check:** For any localic, topos, or categorical track targeting a classical domain, explicitly check standard conservativity/spatiality ceilings upfront (Hofmann–Lawson locally compact spatiality, quasi-Polish spatiality, Stone/Priestley/Gelfand/Riesz/Gleason dualities, presheaf peeling) and log any ceiling in Charter §4.
  4. Record core `arXiv:` IDs in `references/LITERATURE.md` §2 (Python auto-fetches persistent `references/arxiv_tex/` + `24` KB outlines) and list genuinely paywalled non-arXiv papers under `## 1. Paywalled / Institutional-Access PDFs Only`.
  5. Populate **`Primary foundation`** (`classical (ZFC)` default unless constructivity itself is a primary goal), **`Spine archetype`** (`axiomatic_framework` vs. `concrete_object_program`), **`Known baseline`**, Two-Sided Prototypes (Side A rank-$\ge 2$ + Side B morphisms/products/scaling), and a **single-tension `Original frontier`** in `PROJECT_CHARTER.md` / `TRACK_CHARTER.md` from `./resources/*.template.md`.
- **Step 1.5 — Pre-Flight Calibration (on brand-new or unsettled tracks):** Before rushing into downstream theorems, ensure Charter §2 declares `Spine archetype:` and seeds Two-Sided Prototypes in `checks/testbed.py` so Stage-1 Definition & Morphism Genesis compares candidate definitions of BOTH objects AND morphisms/products on the Same-Input Baseline first.
- **One-time git & auto-push check (ask ONLY during initial project creation in interactive Mode B):**
  - *(Only if `.git/` is missing)* Initialize local git repo + safe `.gitignore` (`.running.lock`, `.session_state.json`, `.workflow_last_cycle.log`, `_draft_*`, `_tmp_*.py`, `references/arxiv_tex/`, `__pycache__/`, LaTeX aux & built PDFs)?
  - Auto-push committed notes at end of session? (`(Recommended) No` / `Yes — plain fast-forward git push once after SESSION_BRIEF.md`). In Mode A on a brand-new repo, default to `Auto-push on session end: no`.

### B. Track Scaffolding & `HANDOVER.md` Ingest
- **Single-topic repos:** `track = ""` (root layout). **Multi-topic repos:** `track = "<kebab-slug>"` under `auto_notes/tracks/<track>/`.
- Create missing `TRACK_CHARTER.md`, `RESEARCH_STATE.md`, `RESULTS.tsv`, `IDEA_BACKLOG.md`, and `CONCEPT_GUIDE.md` from `./resources/` using portable file-relative forward-slash links. Distill any `HANDOVER.md` into `TRACK_CHARTER.md`, `RESEARCH_STATE.md`, and `IDEA_BACKLOG.md`.

---

## Step 2: Gather Parameters (Mode A Quick-Queue Presets vs. Mode B Interactive + Blunt Feasibility Verdict)

### Mode A — Quick-Queue Presets (`/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, `/mp-unify`, `/mp-audit`, OR prompt contains `go` / `no questions` / `use defaults`)
**Do NOT call `ask_question` except for the mandatory Step 0 Track Picker when `auto_notes/tracks/*` has tracks and none was named!** Log any pre-flight spatiality/peeling pincer in `TRACK_CHARTER.md` §4 and launch immediately with preset defaults plus any inline overrides (`Option B`, `1 pass`, `6h`, `24h`, `until 8am`, `unify`, `adaptive`, `standard`, `tournament`, `carbon: off`, `carbon: generous`, `cycles_per_slice: 2`, `track: ...`, or custom single-tension focus).

### Mode B — Interactive Menus (`/machina-ponens` without `go`)
1. First print a **6-line Blunt Pre-Launch Feasibility & Novelty Verdict** in pure tag-free chat prose (rendered LaTeX, inline `Author Year`):
   - *Closest prior art & `Year+1 -> present` follow-ups:* ...
   - *Spatiality / conservativity peeling ceiling:* ...
   - *Blunt payoff & machinery-necessity verdict:* candidly classify the proposed direction (`GENUINELY_LOAD_BEARING` vs. `USEFUL_ORGANIZING_LANGUAGE` vs. `OVERENGINEERED_SIMPLIFY_DOWNWARD` vs. `DECORATIVE_WRAPPER_KILL`) and suggest the sharpest non-circular pivot.
2. Combine all missing parameters into a single `ask_question` call (Mode, Strategy, Duration, Carbon High Escalation budget, and single-tension Direction from `SESSION_BRIEF.md` Options `A/B/C` + `IDEA_BACKLOG.md`).

---

## Step 3: Launch `cycle_workflow.py` (`ScriptPath` FIRST, Explicit `Cwd`, Thin-Pointer Continuation!)

1. Resolve absolute paths to `./scripts/cycle_workflow.py` and `<abs_repo_root>`.
2. Translate parameters:
   - `/mp-unify` (`mode: "unify"`) or `/mp-audit` (`mode: "deepen"`, read-only `.tex` audit) → `duration_minutes: 150` (unless overridden), `max_session_cycles: 2` (`1` if `1 pass`/`1 cycle`), Moderate Carbon = `1`
   - `/mp-critique` (`standalone_critique: true`) → `duration_minutes: 30`, `carbon_budget_remaining: 0` (runs the Cold Senior Campaign Referee and writes `result["referee_audit_path"]`)
   - `Warm-up — 1 full cycle` → `duration_minutes: 60`, `max_session_cycles: 1`, `carbon_budget_remaining: 0`
   - `4 hours` → `duration_minutes: 240`, Moderate Carbon = `1`, Generous = `2`
   - `8 hours` → `duration_minutes: 480`, Moderate Carbon = `2`, Generous = `4`
   - `24 hours` → `duration_minutes: 1440`, Moderate Carbon = `6`, Generous = `12`
   - Custom `M` minutes → Moderate = `max(1, round(M / 210))`, Generous = `max(1, round(M / 110))`
   - **Default 1-cycle thin-pointer slicing:** Always default to `"stop_after_one_cycle": true` (`"cycles_per_slice": 1`) so `run_workflow` returns to the Coordinator between cycles to catch host `<SYSTEM_MESSAGE> [quota]` (`<= 5%` `wrap_up`) alerts and mid-run user chat steers cleanly! (Pass `"cycles_per_slice": K` / `"stop_after_one_cycle": false` ONLY when the user explicitly opts in.)
   - Pass `"meta_interval_minutes": 180`, `"meta_interval_cycles": 3`, and `"cycle_offset"` equal to the highest numeric cycle in `RESULTS.tsv` (Python also auto-clamps `cycle_offset` and `carbon_seq` from disk!).
3. **CRITICAL CALL CONVENTION (`ScriptPath` FIRST + Explicit `Cwd`):**
   Always pass **`ScriptPath="<abs_cycle_workflow_py>"` as the first argument** and **`Cwd="<abs_repo_root>"`**:
   ```python
   run_workflow(
       ScriptPath="<abs_cycle_workflow_py>",
       Cwd="<abs_repo_root>",
       Description="Machina Ponens v0.5.1 (<track or root>, <strategy>, <mode>)",
       Args={...},
   )
   ```
4. Confirm in 2 crisp lines (track, foundation, archetype, strategy, mode, duration, Carbon budget, focal direction, any paywalled `Requested PDFs`) and end your turn.
5. **Thin-Pointer Disk-Authoritative Continuation, 7-Day Active-Clock Quota Freeze, Model Pinning & Mid-Run Steers:**
   - **Disk-authoritative post-compaction & 7-day pause-resume rule:** `{notes_dir}/.session_state.json` (7-day TTL, tracking `remaining_active_seconds`, `pending_regular_draft_path`, `carbon_draft_path`, `foundational_ladder`, `drift_referee_strikes`) is the single source of truth on disk! On EVERY continuation turn (including after multi-hour/multi-day quota pauses or context compaction), pass ONLY the `< 80`-byte **`result["thin_next_args"]`** (`{"track": track, "session_id": session_id, "resume_session": true}`) plus any explicit delta overrides (`"add_minutes"`, `"add_carbon_budget"`, `"synthesize_only": true`, `"fast_wrap_up": true`, `"request_carbon_next": "proof_crux" | "concept_unify"`, `"carbon_brief": "..."`, `"active_direction"`, `"start_context"`, `"carbon_draft_path"`).
   - **NEVER rewrite `active_direction` mid-run without a genuine human steer:** Doing so wipes Python's `next_cycle_focal_tension` progression! Only pass `"active_direction"` / `"start_context"` in `thin_next_args` when the user actually sent a mid-run steer (after saving it into `TRACK_CHARTER.md` §6).
   - **NEVER self-downgrade reasoning tiers via `swarm(action="model", ...)`:** Stay strictly on the user's selected highest-tier Coordinator model, and spawn every `carbon-<k>` worker **exclusively on `model="gemini-4-carbon-high"`**.
   - **Handling `<SYSTEM_MESSAGE> [quota]` (`<= 5%` remaining), `QuotaExhaustedError`, OR user *"stop right now"*:**
     - `cycle_workflow.py` automatically catches multi-hour `HTTP 429` quota walls with `0` retries (`QuotaExhaustedError`), executes a **`0`-LLM `fast_wrap_up`** that preserves ALL live unverified drafts (`_draft_carbon-*` and `_draft_cycle-*`) on disk, saves `remaining_active_seconds` in `.session_state.json`, and writes an archived snapshot strictly to `briefs/*_fast_wrapup.md` **without clobbering `SESSION_BRIEF.md`**!
     - When `low_quota_policy == "wrap_up"` (default) and a host `[quota]` alert reports **`<= 5%` remaining quota**, OR when the user asks for an immediate stop, do **NOT** switch models: kill any running task if requested (`manage_task(Action="kill", TaskId=...)`) and immediately call `run_workflow(ScriptPath=..., Cwd=..., Args={**thin_next_args, "synthesize_only": true, "fast_wrap_up": true})`.
     - Only when the Charter explicitly sets `On low model quota: switch_model` (and an active `swarm` session has an alternate high-tier model with `> 15%` quota) may you call `swarm(action="model", ...)` before the next slice.

### Step 3A: Handling `"status": "cycle_continue"` (Thin-Pointer Resume + Single-Bubble `<= 140`-Word Tag-Free Update!)
When `run_workflow` returns `"status": "cycle_continue"` (`<= 1,200` B payload; verbose telemetry is logged in `{notes_dir}/.workflow_last_cycle.log`):
1. **Clean up completed Carbon worker & prepare `resume_payload = dict(result["thin_next_args"])`:**
   - If `result.get("kill_carbon_worker")` is non-empty, call `swarm(action="kill", name=result["kill_carbon_worker"])`.
   - If the user sent a mathematical steer → save it into `TRACK_CHARTER.md` §6 (with `[YYYY-MM-DD — SUPERSEDES]` if overriding a prior steer) and set `resume_payload["active_direction"]` / `resume_payload["start_context"]` (`<= 2,000` chars). Otherwise leave `active_direction` untouched!
   - If the user asked to add time (`+2h`) or Carbon budget → pass `resume_payload["add_minutes"] = 120` or `resume_payload["add_carbon_budget"] = 1`.
   - If the user said *"wrap up after this cycle"* → set `resume_payload["synthesize_only"] = True`.
2. **Call `run_workflow(ScriptPath="<abs_cycle_workflow_py>", Cwd="<abs_repo_root>", Description=..., Args=resume_payload)` FIRST (zero chat prose on the tool-calling step), then emit ONE crisp `3–4` bullet tag-free update (`<= 140` words) as your turn-ending reply:**
   - **Headline:** `**Pass <cycle> complete** (<completed_at> · [<rigor_verdict> / <clarity_verdict> · <novelty_verdict> · <framework_role>](file:///<abs_note_path>) · commit \`<commit_sha>\` · <remaining_minutes>m left)` *(use plain badges if `note_path` is empty on `SLOP_DISCARD`; append `· next: <active_strategy>` if strategy shifted, and `· ⚠️ uncommitted: <uncommitted_mp_files>` if non-empty)*.
   - **Pure journal-prose & delta-only check:** Use 100% rendered LaTeX (`$...$` / `$$...$$`, zero backticked math, zero internal bracket tags, zero `"LOCKED"`/promotional slogans), name the exact Charter-anchored ambient object, anchor any new object concretely in 1 plain sentence, spell out acronyms on first use, and cite `0–2` external `Author Year` papers directly affected in this pass.
   - If `meta_update` or `campaign_referee_verdict` is non-empty, add 1 concise line noting the verdict/redirect.

### Step 3B: Handling `"status": "pause_for_carbon"` & `"status": "carbon_rebuttal_needed"` (Turn-1 Tool Guard, Minute-15 Checkpointing, Watchdog & Cold Referee!)
When `run_workflow` returns `"status": "pause_for_carbon"` (NOTE: `carbon_budget_remaining` and `already_escalated_nodes` are NOT decremented until Cold Referee verifies the finished draft!):
1. If `result.get("kill_carbon_worker")` is non-empty, call `swarm(action="kill", name=result["kill_carbon_worker"])` first.
2. Call `swarm(action="add", name=WorkerName, model="gemini-4-carbon-high", workspace="inherit", brief=...)` **AND in the same batch arm a 45-minute watchdog timer** (`schedule(DurationSeconds=2700, TimerCondition="any", ...)`):
   - `WorkerName = result["carbon_id"]` (also mirrored in `result["carbon_escalation"]`, e.g. `carbon-1`, lowercase `<= 24` chars); `DRAFT_PATH = result["carbon_draft_path"]` (pre-saved in `.session_state.json`).
   - **Focused `v0.5.1` Carbon High brief (`"concept_unify"` vs. `"proof_crux"`, `<= 40` tool steps, `<= 45m` wall budget, `1`-theorem `<= 160`-word crux brief):**
     - **TURN-1 TOOL-FIRST & MINUTE-15 CHECKPOINTING:** Start with concrete `read_file` or a `< 5s` stdlib Python probe inside the first 30 seconds — never monologue silently! By minute 15, write an initial working skeleton + proved sub-lemmas to `{DRAFT_PATH}` and refine incrementally so a watchdog stop never loses work.
     - **WORKSPACE TOOL-PATH BOUNDARY:** Every `read_file`, `write_file`, or `edit_file` `Path` MUST lie strictly inside `<abs_repo_root_posix>/`.
     - Execute `{result["crux_brief"]}` directly! Read the Charter(s), `{state_path}`, `references/LITERATURE.md`, relevant permanent `references/notes/*_outline.md` / `references/arxiv_tex/*_flat.tex` slices (do **not** open raw `references/*.pdf` `> 2.5` MB), `{checks_dir}/testbed.py`, and the full proofs of `{result["recent_note_paths"]}` (dynamic `n_lines` chunks — never truncate at line 320!).
     - **Engine-Lemma Unification (`escalation_kind == "concept_unify"`):** **FORBIDDEN:** horizontal ports, parallel definitions, `0/1` or $\mathbf{2}^2$ toy independence tables, fabricated post-hoc axiom wrappers on `concrete_object_program` tracks, or Master Survey Tables — prove **ONE** common engine lemma, morphism factorization, or downward-simplified ambient structure passing the **3-Line Compression & Generative Surplus Test** (`<= 5`-line deductions of retired results, zero disjunctive case-split hypotheses, genuine generative surplus) retiring `>= 2` genuinely pre-existing §1–§2 formulations into §5!
     - **Pre-Escalation Brief Peeling (`escalation_kind == "proof_crux"`):** Peel inputs before proving (reject smuggled pointless meets or extra set axioms `CH`/`MA` beyond Charter ZFC; test both Side A rank-$\ge 2$ and Side B morphisms/products/scaling). Cap stdlib Python probing at `<= 4` focused scripts in `{notes_dir}/checks/` (`< 10s`, `NotificationTimeoutSeconds: 60`, 45s loop guard), reusing `checks/testbed.py` (`<= 350L`) and `stdlib_discovery_primitives`. Every `checks/*.py` script cited in `{DRAFT_PATH}` is re-executed deterministically before Cold Referee!
     - **GEMINI-FIRST SINGLE-THEOREM DRAFT HANDOFF (`{DRAFT_PATH}`, Word-Primary Structure Gate):** Write **ONE** atomic-question note with **ONE** headline theorem (`<= 2,600` words regular / `<= 3,000` words unify, `<= 3` clean helper lemmas, `<= 3` new definitions or `<= 4` on unify/Stage-1, ZERO `>= 4`-part omnibus Lemmas, NO `> 500`-byte single-line prose walls, zero shell `Get-Item`/`wc` loops, 2-paragraph plain-math opening, `[Ambient | Foundation | Frozen-Quantifiers]` headers on every Lemma/Theorem, `[PROVED HERE]` / `[VERIFIED-INTERNAL: ...]` / `[CITES: Author Year]` markers, `1` plain intuition sentence per definition, `1` step per line, Hypothesis-Sharpness Triad, omit `## Audit & Verification Footer` — Python writes it unconditionally!). Never edit `.tex`, `{results_path}`, or `{state_path}`, never run `git`, and use portable relative links.
     - Post a 3–4 sentence rendered-LaTeX summary to `@coordinator` when finished.
3. In your turn-ending reply after `swarm(action="add", ...)` + `schedule(...)`, post any completed cycle's `<= 140`-word `chat_update`, state in 1 line that **Gemini 4 Carbon (High)** (`<WorkerName>`, kind: `<escalation_kind>`) is attacking `<node_name>`, and include `open_board` on its own line.
4. **When `<WorkerName>` replies on the board (`read_board`) — DO NOT KILL `<WorkerName>` YET (`waiting` workers cost `0` tokens!):**
   - Pass `resume_payload = {**result["thin_next_args"], "carbon_draft_path": DRAFT_PATH, "start_context": "<Carbon's 2-3 sentence summary>"}` (do **NOT** set `synthesize_only=True`!) and call `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Args=resume_payload)` so the **pre-Referee structure gate + deterministic cited prover-script & 5-tier dependency gates + 100% Read-Only Pure Mathematical Referee + Post-Verdict State Scribe + `testbed.py` gate** audit `{DRAFT_PATH}`.
5. **Conditional Carbon Rebuttal (`"status": "carbon_rebuttal_needed"`, `0` extra Carbon budget — triggers on `MINOR_ERRATA` `>= 15m` left or `GAP` `>= 25m` left):**
   - `<WorkerName>` is still warm and `waiting` on the board! Post a concise `10–15m` surgical repair brief to `@<WorkerName>` containing `gaps_or_counterexamples`, `hostile_rejection_case`, `sore_thumbs_and_hypotheses`, and `referee_verify_scripts`, instructing `@<WorkerName>` to close the exact step or restrict quantifiers/hypotheses honestly inside `{DRAFT_PATH}` and reply `@coordinator [done]`, AND arm a 20-minute watchdog `schedule(DurationSeconds=1200, TimerCondition="any", ...)`.
   - When `@<WorkerName>` replies (or watchdog fires), call `read_board`, call `swarm(action="kill", name=WorkerName)`, and call `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Args={**result["thin_next_args"], "carbon_draft_path": DRAFT_PATH, "carbon_rebuttal_done": True})` for final Cold Referee promotion!

### Step 3C: Handling `"status": "track_required"` or `"status": "already_running"`
- On `"track_required"`: issue the clickable `ask_question` Track Picker listing `result["available_tracks"]` and relaunch with the chosen `track`.
- On `"already_running"`: report `active_pid` cleanly and do **not** launch a duplicate.

---

## Step 4: Present the Final Editorial-Triage Brief & Fragile-Seams Audit (With Error-Recovery)

- **Always clean up any waiting Carbon worker:** If `result.get("kill_carbon_worker")` is non-empty on `"completed"` or `"error"`, call `swarm(action="kill", name=result["kill_carbon_worker"])`.
- **If `run_workflow` returns `"status": "error"`:**
  1. **NEVER read a stale `SESSION_BRIEF.md` as if it were fresh!** Report the exact `error`, confirm preserved cycle commits (`end_sha`, `git_commit`, `auto_push`, `uncommitted_mp_files`), and retry once via `run_workflow(ScriptPath=..., Cwd="<abs_repo_root>", Description="Machina Ponens Final Synthesis Retry", Args={**result["thin_next_args"], "synthesize_only": True})`.
  2. If synthesis fails again, summarize candidly from `RESEARCH_STATE.md` and `REFEREE_AUDIT.md`, write `SESSION_BRIEF.md` (pure tag-free prose, portable relative links!), and commit explicitly by path.
- **When `run_workflow` returns `"status": "completed"`:**
  1. Read the track's `SESSION_BRIEF.md` (and `REFEREE_AUDIT.md` if generated).
  2. Present a **concise, tag-free chat summary (`<= 240` words)** in **rendered LaTeX** (`$...$` / `$$...$$`, zero backticked math, zero internal bracket tags, zero `"LOCKED"`/promotional labels, expanded acronyms, delta-focused `Author Year` citations):
     - Open with `completed_at`, `end_sha` (`auto_push` status + any `uncommitted_mp_files`), a **2-line *already known / what survives removing the wrapper vs. our delta* check**, the **Executive Summary + 4-Bucket Machinery Necessity Verdict**, and clickable `file:///` links to `SESSION_BRIEF.md`, `CONCEPT_GUIDE.md` (§1 living intuition), `REFEREE_AUDIT.md` (if present), `RESEARCH_STATE.md`, `IDEA_BACKLOG.md`, and Tier-1 working notes.
  3. Highlight the **3-Tier Editorial Triage**, the top **`Fragile Seams & Human Verification Checklist`** items (what finite Python verified vs. what still needs human check), any 3-file Prior-Art demotions, and paywalled **`Requested PDFs`**.
  4. Show single-tension Options `A / B / C` (pruned by Section 3's necessary condition) and quick-queue lines (e.g. `/mp-day Option A`, `/mp-spar`, `/mp-critique`, `/mp-unify`, or `/mp-draft <theorem>`).
