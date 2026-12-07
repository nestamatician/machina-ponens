# Machina Ponens Roadmap & Idea Backlog

Tracks post-December feature ideas and recently completed milestones for **Machina Ponens** so nothing gets lost between chat sessions.

---

## Post-December Ideas *(v0.5+)*

- **Obsidian Markdown Note Ingest (`/mp-ingest` or pre-run Human Notes Harvest):**
  - Read-only ingestion of the researcher's own Obsidian `.md` thinking notes (specific files or a designated subfolder / `human_notes/` drop folder; vault files never modified by agents, resolving `[[wikilinks]]` where helpful).
  - Extract hunches, candidate definitions, counter-intuitions (*"I suspect X is the wrong notion; try Y"*), and open questions into `[HUMAN]`-tagged high-priority entries in `IDEA_BACKLOG.md`, taste cues / ruled-out dead ends in `TRACK_CHARTER.md` / `RESEARCH_STATE.md`, and `start_context` for the next session.
  - Natural two-way synergy: `SESSION_BRIEF.md`, `CONCEPT_GUIDE.md`, and `auto_notes/` are already standard Markdown + LaTeX, so they can be browsed/annotated in Obsidian (with `[uses: ...]` links mapping cleanly onto Obsidian's graph view).

- **Separate Curated `.tex` Manuscript Promotion Stage (Optional):**
  - A dedicated, explicitly human-triggered pass for distilling settled, referee-verified working notes into polished `.tex` sections matching the author's paper-introduction and proof-exposition style (while keeping `.tex` files strictly protected during all autonomous exploratory runs).

---

## Recently Shipped — v0.4.3

- **Word/sentence/symbol budgets & strict rendered LaTeX (`$...$` / `$$...$$`):** `Executive Summary <= 120` words (3–5 short sentences, max 2–3 clean symbols), `SESSION_BRIEF.md <= ~1,100` words (`<= ~70` words/bullet), `chat_update <= ~180` words, `RESULTS.tsv` takeaways `<= 260` chars, banning backticked code-span math, multi-superscript symbol zoos, and coined Title-Case buzzwords.
- **Completion timestamps (`HH:MM`)** on every live cycle update headline and `SESSION_BRIEF.md` header.
- **Two-tier novelty steering & anti-disguised-prior-art audit:** per-cycle Referee attribution & honest atomic axiom counting, ~3-cycle Meta-Strategist cross-field prior-art check + conceptual cleanup & `RESEARCH_STATE.md` de-jargoning, and an end-of-session Adversarial Prior-Art Auditor on runs with `>= 4` completed cycles.
- **Lightweight pre-run Step 0.3 conceptual & taxonomy refresh** on existing tracks' `RESEARCH_STATE.md` + optional `[uses: ...]` / `[superseded by: ...]` and novelty tags.
- **Immediate persistence of mid-run user steers** into `TRACK_CHARTER.md` / `PROJECT_CHARTER.md` (`## Standing User Steers & Framing`), keeping `CONCEPT_GUIDE.md` strictly for human-facing Q&A.
- **Python hang protection & `_tmp_*.py` auto-cleanup:** mandatory `NotificationTimeoutSeconds: 60` + 45s internal loop guard, ban on unbounded `while` loops, and automatic `_tmp_*.py` cleanup + git exclusion.
- **Per-session cycle cap fix (`max_session_cycles`)**, root-vs-track `git diff --stat` isolation, existence-gated `references/LITERATURE.md`, and **opt-in per-project/per-track `Auto-push on session end`** (asked once at initialization, safe fast-forward `git push` at session end only).
- **`README.md` conceptual-work positioning** highlighting Machina Ponens as a harness specifically built for open-ended conceptual pure mathematics and theory-building.
