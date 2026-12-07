# Machina Ponens Roadmap & Idea Backlog

Tracks queued upgrades and post-December feature ideas for **Machina Ponens** so nothing gets lost between chat sessions.

---

## Queued for v0.4.3 *(ready to implement and push)*

### A. Exposition, Anti-Jargon & Brief Readability
1. **Word/Sentence Budgets, Anti-Compression-by-Jargon & Symbol Budget (Direct Chat, Executive Summaries & Briefs):**
   - **Defeat the single-line mega-bullet loophole:** Replace line-count-only caps with explicit word/sentence budgets:
     - `Executive Summary`: strictly **3–5 short sentences (`≤ 120` words total)**, max **2–3 clean symbols** ($X, R, L$), zero nested parenthetical chains — like a real paper abstract.
     - Whole `SESSION_BRIEF.md`: strictly **`≤ ~1,100` words** (and `≤ 160` lines), **max 3–4 short sentences (`≤ ~70` words) per bullet/paragraph** — selective headline takeaways only, leaving secondary variants and catalog rows in the linked working notes.
     - Live `chat_update`: **3–4 crisp bullets (`≤ ~180` words total)**, max 3–4 clean symbols.
   - **Short = selective, not stuffed:** Never compress 15+ cycles into 3 dense bullets of undefined buzzwords.
   - **No multi-superscript symbol zoos, coined Title-Case buzzwords, or drive-by name-dropping:** Describe structures in calm lowercase mathematical prose instead of capitalized invented proper nouns, avoid stacking 4–5 decorated variants of the same symbol in one paragraph, and omit specialized literature terms from short summaries unless explained in one plain phrase.

2. **Strict Rendered LaTeX (`$...$` / `$$...$$`) in Chat Updates, Briefs & Templates:**
   - Update `AGENTS.md`, `cycle_workflow.py` (`chat_update` & `SESSION_BRIEF.md`), `SKILL.md` Step 3A, and resource templates so all mathematical expressions, categories, subscripts/superscripts, and formulas render in proper LaTeX (`$...$` / `$$...$$`) — explicitly banning backticked code-span math / raw Unicode+underscore hybrids like `` `A_{i}^{j} ≃ B` `` (reserve backticks strictly for file paths, git SHAs, and slash commands).
   - Instruct the parent chat in Step 3A to convert any accidentally backticked math returned by `chat_update` into rendered LaTeX before posting.

3. **Completion Timestamp (`HH:MM`) on Live Cycle Updates & Briefs:**
   - Include the local wall-clock completion time (`HH:MM`, computed in Python inside `cycle_workflow.py`) in each `cycle_continue` / `pause_for_carbon` payload and print it right in the chat update headline (e.g. `**Cycle 5 complete** (14:22 · VERIFIED / CRISP · 180m left)`) as well as the `SESSION_BRIEF.md` header.

4. **`README.md` Conceptual-Work Positioning:**
   - State upfront that Machina Ponens is built specifically for **open-ended conceptual pure mathematics and theory-building** (discovering the right definitions, dualities, organizing notions, weakest hypotheses, and sharp obstructions as frameworks evolve and get recast), rather than grinding out a single fixed conjecture.

### B. Mathematical Integrity, Novelty & Conceptual Hygiene
5. **Two-Tier Novelty Steering & Anti-Disguised-Prior-Art Audit:**
   - **Per-cycle + Meta-Strategist steering (every ~3 cycles):** Add an explicit **Anti-Disguised-Prior-Art & Honest Attribution** rule to `AGENTS.md` and the Adversarial Referee (importing/reproving known results as stepping-stones is fine when explicitly cited as `[KNOWN / BACKGROUND]`, but presenting known literature results under renamed terminology or tweaked notation as "new" with no added generality gets flagged `SLOP_DISCARD` or downgraded). Every ~3 cycles, the Meta-Strategist strips local names/notation from recent headline claims, searches arXiv/web under *neighboring-field* terminology, and steers (`PIVOT_RECOMMENDED`) off any branch merely reinventing an existing paper.
   - **End-of-session Adversarial Prior-Art Auditor (runs with `≥ 4` cycles):** One lightweight fresh-context check right before the Session Synthesizer acting as a skeptical journal referee checking the top 3–5 headline theorems across standard terminology, labeling each candidly (`[KNOWN / RECOVERED]`, `[EXTENDS Author Year]` with exact delta, `[NEEDS PRIOR-ART CHECK]` + paywalled paper added to `Requested PDFs`, or `[APPARENTLY NEW]`) for the final `SESSION_BRIEF.md`.

6. **Meta-Strategist Conceptual Cleanup, Honest Axiom Counting & De-Jargoning `RESEARCH_STATE.md`:**
   - Add an explicit **honest-packaging & aesthetic-purity pass** to the Meta-Strategist (and Referee anti-overselling check): ban bundling multiple independent axioms into a single numbered bullet ("mega-axiom theatre"), flag any surviving hypothesis that feels foreign/bolted-on to the Charter's style (e.g., non-categorical or analytic phrasing) as a recast target, prune superseded results, and **actively de-jargon accumulated coined taxonomy labels & multi-superscript clutter in `RESEARCH_STATE.md`** so later cycles do not inherit old buzzword inertia.

7. **Lightweight Dependency Tags in `RESEARCH_STATE.md` (10+ Cycle Tracks):**
   - Support optional `[uses: C4-Thm1, C10-Lem2]` and `[superseded by: C12]` tags (plus `[KNOWN / BACKGROUND]` vs. `[APPARENTLY NEW]`) on major theorems in `RESEARCH_STATE.md` and `RESEARCH_STATE.template.md` once a track passes ~10 cycles — capturing dependency visibility in plain human-readable Markdown with zero graph-database machinery tax.

### C. Workflow Resilience, Steer Persistence & Git Hygiene
8. **Hard Timeout Guard Against Hung Python Scripts & `_tmp_*.py` Auto-Cleanup:**
   - Require **`NotificationTimeoutSeconds: 60`** on every `run_command` executing a Python check (so Antigravity automatically wakes the agent at 60s to kill any runaway script rather than hanging for hours), plus an explicit **45s internal wall-clock deadline** (`if time.time() - t0 > 45: break`) and a ban on unbounded `while` loops in `PYTHON_RULES` and `AGENTS.md` §4.
   - Exclude `_tmp_*` / `tmp_*` scripts from `is_path_allowed_for_track` in `cycle_workflow.py` and auto-clean leftover `_tmp_*.py` throwaway scripts in `{checks_dir}/` after each cycle (keeping only clean named verifiers).

9. **Fix Cumulative Cycle Ceiling Bug (`max_session_cycles`), Root Diff Isolation & Prompt Path Hygiene:**
   - **Bug fix:** `cycle_workflow.py` currently compares raw cumulative `cycle` against `max_total_cycles` (default capped at `48`), which would prematurely stop or immediately halt mature tracks starting at Cycle 38–48+. Switch the default cap to **per-session cycles** (`cycles_done_in_session = cycle - session_start_cycle_offset < max_session_cycles`) while preserving explicit `max_total_cycles` overrides.
   - **Root-vs-track diff isolation:** Pass `:(exclude)auto_notes/tracks` to `git diff --stat` on root tracks so concurrent named tracks in the same repo never bleed into the root brief's diff stat.
   - **Cleaner `read_file` paths & template sync:** Only mention `references/LITERATURE.md` as an existing read when present on disk, instruct Target Picker to copy exact `relevant_files` paths from `RESULTS.tsv`/charters, and align all `/mp-*` presets + templates (`PROJECT_CHARTER`, `TRACK_CHARTER`, `CONCEPT_GUIDE`, `IDEA_BACKLOG`) to v0.4.3 wording.

10. **Immediate Persistence of Mid-Run User Steers (Never Defer / Route to Charters):**
    - Clarify in `SKILL.md` (Step 0 & Step 3A), `AGENTS.md`, and charter templates: `CONCEPT_GUIDE.md` is strictly human-facing Q&A (cycle agents do *not* read it), whereas standing conceptual framings, taste rules, and scope constraints must be written **immediately** (never deferred to end-of-cycle) into **`TRACK_CHARTER.md`** (or `PROJECT_CHARTER.md` for root tracks) under `## Standing User Steers & Framing` — plus flushed into `next_args["start_context"]` at Step 3A.

11. **Opt-In Per-Project / Per-Track `Auto-push on session end` (and Optional `git init` at Setup):**
    - Ask **once** during project initialization (Step 1): if not yet a git repo, offer `git init` + safe `.gitignore`; and ask whether to set `Auto-push on session end: yes/no` in `PROJECT_CHARTER.md` (default `no` for shared/public repos; `yes` for private solo repos; optional override in `TRACK_CHARTER.md`).
    - Execute a single plain fast-forward `git push` in Python inside `cycle_workflow.py` right after committing the final `SESSION_BRIEF.md` (never per cycle, never `--force`, never auto-rebase; log a clean warning if offline or diverged).

---

## Post-December Ideas *(v0.5+)*

- **Obsidian Markdown Note Ingest (`/mp-ingest` or pre-run Human Notes Harvest):**
  - Read-only ingestion of the researcher's own Obsidian `.md` thinking notes (specific files or a designated subfolder / `human_notes/` drop folder; vault files never modified by agents, resolving `[[wikilinks]]` where helpful).
  - Extract hunches, candidate definitions, counter-intuitions (*"I suspect X is the wrong notion; try Y"*), and open questions into `[HUMAN]`-tagged high-priority entries in `IDEA_BACKLOG.md`, taste cues / ruled-out dead ends in `TRACK_CHARTER.md` / `RESEARCH_STATE.md`, and `start_context` for the next session.
  - Natural two-way synergy: `SESSION_BRIEF.md`, `CONCEPT_GUIDE.md`, and `auto_notes/` are already standard Markdown + LaTeX, so they can be browsed/annotated in Obsidian (with `[uses: ...]` links mapping cleanly onto Obsidian's graph view).

- **Separate Curated `.tex` Manuscript Promotion Stage (Optional):**
  - A dedicated, explicitly human-triggered pass for distilling settled, referee-verified working notes into polished `.tex` sections matching the author's paper-introduction and proof-exposition style (while keeping `.tex` files strictly protected during all autonomous exploratory runs).
