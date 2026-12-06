# Machina Ponens Roadmap & Idea Backlog

Tracks queued upgrades and post-December feature ideas for **Machina Ponens** so nothing gets lost between chat sessions.

---

## Queued for v0.4.3 *(ready to apply once active runs wrap up)*

1. **Anti-Compression-by-Jargon & Symbol-Budget Rules (Direct Chat, Executive Summaries & Briefs):**
   - **Short = selective, not stuffed:** When writing a short summary or Executive Summary, pick the **2–3 central mathematical takeaways** and explain them cleanly — never compress 15 cycles into 3 dense bullets of undefined buzzwords.
   - **Symbol budget:** Keep short summaries to at most **2–3 clean symbols** ($X, R, L$); ban multi-superscript symbol zoos (stacking 4–5 decorated variants of the same symbol in one paragraph).
   - **No coined Title-Case buzzwords or drive-by name-dropping:** Describe structures in calm lowercase mathematical prose instead of capitalized invented proper nouns, and omit specialized literature terms from short summaries unless explained in one plain phrase.

2. **Strict Rendered LaTeX (`$...$` / `$$...$$`) in Chat Updates & Briefs:**
   - Update `AGENTS.md`, `cycle_workflow.py` (`chat_update` & `SESSION_BRIEF.md`), and `SKILL.md` Step 3A so all mathematical expressions, categories, subscripts/superscripts, and formulas render in proper LaTeX (`$...$` / `$$...$$`) — explicitly banning backticked code-span math / raw Unicode+underscore hybrids like `` `A_{i}^{j} ≃ B` `` (reserve backticks strictly for file paths, git SHAs, and slash commands).
   - Instruct the parent chat in Step 3A to convert any accidentally backticked math returned by `chat_update` into rendered LaTeX before posting.

3. **Meta-Strategist Conceptual Cleanup, Honest Axiom Counting & De-Jargoning `RESEARCH_STATE.md`:**
   - Add an explicit **honest-packaging & aesthetic-purity pass** to the Meta-Strategist (and Referee anti-overselling check): ban bundling multiple independent axioms into a single numbered bullet ("mega-axiom theatre"), flag any surviving hypothesis that feels foreign/bolted-on to the Charter's style (e.g., non-categorical or analytic phrasing) as a recast target, prune superseded results, and **actively de-jargon accumulated coined taxonomy labels & multi-superscript clutter in `RESEARCH_STATE.md`** so later cycles do not inherit old buzzword inertia.

4. **Lightweight Dependency Tags in `RESEARCH_STATE.md` (10+ Cycle Tracks):**
   - Support optional `[uses: C4-Thm1, C10-Lem2]` and `[superseded by: C12]` tags on major theorems in `RESEARCH_STATE.md` once a track passes ~10 cycles — capturing the dependency-tracking value of fact-graph architectures (e.g. Danus) inside plain human-readable Markdown with zero graph-database machinery tax.

5. **Opt-In Per-Project / Per-Track `Auto-push on session end`:**
   - Ask **once** during project initialization (Step 1, when creating `PROJECT_CHARTER.md`): whether to enable `Auto-push on session end: yes/no` (default `no` for shared/public repos; `yes` for private solo repos), with an optional per-track override in `TRACK_CHARTER.md`.
   - Execute a single plain fast-forward `git push` in Python inside `cycle_workflow.py` right after committing the final `SESSION_BRIEF.md` (never per cycle, never `--force`, never auto-rebase; log a clean warning if offline or diverged).

6. **`README.md` Conceptual-Work Positioning:**
   - State upfront that Machina Ponens is built specifically for **open-ended conceptual pure mathematics and theory-building** (discovering the right definitions, dualities, organizing notions, weakest hypotheses, and sharp obstructions as frameworks evolve and get recast), rather than grinding out a single fixed conjecture.

7. **Two-Tier Novelty Steering & Anti-Disguised-Prior-Art Audit:**
   - **Per-cycle + Meta-Strategist steering (every ~3 cycles):** Add an explicit **Anti-Disguised-Prior-Art & Honest Attribution** rule to `AGENTS.md` and the Adversarial Referee (importing/reproving known results as stepping-stones is fine when explicitly cited as `[KNOWN / BACKGROUND]`, but presenting known literature results under renamed terminology or tweaked notation as "new" with no added generality gets flagged `SLOP_DISCARD` or downgraded). Every ~3 cycles, the Meta-Strategist strips local names/notation from recent headline claims, searches arXiv/web under *neighboring-field* terminology, and steers (`PIVOT_RECOMMENDED`) off any branch that is merely reinventing an existing paper so autonomous runs stay pointed toward genuine novelty.
   - **End-of-session Adversarial Prior-Art Auditor (runs with `≥ 4` cycles):** One lightweight fresh-context check right before the Session Synthesizer acting as a skeptical journal referee checking the top 3–5 headline theorems across standard terminology, labeling each candidly (`[KNOWN / RECOVERED]`, `[EXTENDS Author Year]` with exact delta, `[NEEDS PRIOR-ART CHECK]` + paywalled paper added to `Requested PDFs`, or `[APPARENTLY NEW]`) for the final `SESSION_BRIEF.md`.

8. **Completion Timestamp (`HH:MM`) on Live Cycle Updates & Briefs:**
   - Include the local wall-clock completion time (`HH:MM`, computed in Python inside `cycle_workflow.py`) in each `cycle_continue` / `pause_for_carbon` payload and print it right in the chat update headline (e.g. `**Cycle 5 complete** (14:22 · VERIFIED / CRISP · 180m left)`) as well as the `SESSION_BRIEF.md` header so it is immediately clear at a glance how recently each cycle finished.

9. **Immediate Persistence of Mid-Run User Steers (Never Defer / Never Park Steers Only in `CONCEPT_GUIDE.md`):**
   - Fix the two failure modes in `SKILL.md` (Step 0 & Step 3A) and `AGENTS.md`:
     - **Route to the right file:** `CONCEPT_GUIDE.md` is strictly human-facing Q&A (cycle Explorers/Referees do *not* read it). Any standing conceptual framing, taste rule, or scope constraint given mid-run must be written into **`TRACK_CHARTER.md`** (or `PROJECT_CHARTER.md` for root tracks) under `## Standing User Steers & Framing` — which *every* future cycle and fresh chat reads on Turn 1 — AND passed into `next_args["start_context"]`.
     - **Write immediately, never defer:** Because running cycle agents never edit charters or `CONCEPT_GUIDE.md`, the parent chat should persist mid-run steers immediately when received (instead of promising *"I'll record this once Cycle 3 wraps up"* and forgetting at the next `cycle_continue` turn), and Step 3A must explicitly check for any unflushed user messages before launching the next cycle.

---

## Post-December Ideas *(v0.5+)*

- **Obsidian Markdown Note Ingest (`/mp-ingest` or pre-run Human Notes Harvest):**
  - Read-only ingestion of the researcher's own Obsidian `.md` thinking notes (specific files or a designated subfolder / `human_notes/` drop folder; vault files never modified by agents, resolving `[[wikilinks]]` where helpful).
  - Extract hunches, candidate definitions, counter-intuitions (*"I suspect X is the wrong notion; try Y"*), and open questions into `[HUMAN]`-tagged high-priority entries in `IDEA_BACKLOG.md`, taste cues / ruled-out dead ends in `TRACK_CHARTER.md` / `RESEARCH_STATE.md`, and `start_context` for the next session.
  - Natural two-way synergy: `SESSION_BRIEF.md`, `CONCEPT_GUIDE.md`, and `auto_notes/` are already standard Markdown + LaTeX, so they can be browsed/annotated in Obsidian (with `[uses: ...]` links mapping cleanly onto Obsidian's graph view).

- **Separate Curated `.tex` Manuscript Promotion Stage (Optional):**
  - A dedicated, explicitly human-triggered pass for distilling settled, referee-verified working notes into polished `.tex` sections matching the author's paper-introduction and proof-exposition style (while keeping `.tex` files strictly protected during all autonomous exploratory runs).
