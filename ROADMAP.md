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

- **ScientistTwo-Inspired Pure-Math Mechanisms (adapted from [scientist-two.github.io](https://scientist-two.github.io/), `arXiv:2609.19644`):**
  - *Anti-goal (what not to copy):* Do **not** adopt fixed-baseline scalar hill-climbing; in conceptual pure math, the real breakthrough is often discarding the starting framing altogether.
  - **Literature Limitation Extractor & Verifier *(high leverage, §3.1)*:** Given a central reference paper in `references/`, explicitly extract the exact hypothesis bottleneck where a known theorem stops (e.g., spatiality, finiteness, choice), *verify* the limitation is real rather than a misread, and seed conceptual directions aimed at finding the organizing notion that breaks past it.
  - **Automated Hypothesis Ablation Pass *(high leverage, §3.4)*:** For a proved headline theorem or characterization, systematically drop each atomic hypothesis one at a time (testing finite/toy models in Python or seeking a minimal counterexample) to produce a crisp sharpness & independence table — catching redundant axioms and exposing when clumsy conditions collapse into a cleaner organizing concept.
  - **Statement–Proof & Citation Integrity Audit *(high leverage)*:** Cold check (especially before `SESSION_BRIEF.md` or `.tex` promotion) verifying that (i) headline theorem statements have zero "hypothesis drift" relative to every qualifier actually used in the linked `auto_notes/` proofs, and (ii) cited theorems in `references/LITERATURE.md` exist and actually hold under the exact hypotheses invoked.
  - **1-Round Closed-Loop Referee → Rebuttal *(§3.5–3.6)*:** On high-value near-misses (`GAP_OPEN` on a core theorem) or during `.tex` promotion, allow a single targeted rebuttal pass responding directly to specific Referee objections (either removing an extraneous assumption or supplying the exact counterexample proving necessity) while proof context is hot.
  - **Cheap Toy-to-General Screening Gate *(§3.2)*:** Before committing three parallel Tournament Explorers to a newly proposed definition or conjecture, run a fast ~1–2 minute toy-model sanity gate (degenerate/spatial prototypes + tiny finite Python checks) to prune broken definitions cheaply.
  - **Structured Failure-Trace Dead Ends *(§3.3)*:** Tighten `Dead Ends` in `RESEARCH_STATE.md` into compact *"tried X → broke at witness Y because Z"* traces so 10+ cycle tracks do not retry the same conceptual dead end under renamed notation.

---

## Recently Shipped — v0.4.5

- **Selective Step 0 sparring-lead harvest into `IDEA_BACKLOG.md` (`AGENTS.md` §6, `SKILL.md`, `IDEA_BACKLOG.template.md`):** Keep live chat sparring lightweight (no automatic file edits per message mid-sparring), and harvest only **surviving** unpursued hypotheses/directions (skipping hunches already ruled out during conversation) into `IDEA_BACKLOG.md` (`[OPEN]` / `[HUMAN]`) automatically at Step 0 before Cycle 1 starts.

## Recently Shipped — v0.4.4

- **Direct-chat Q&A inline attribution rule (`AGENTS.md` §1 & §7, `cycle_workflow.py`, `SKILL.md`):** Require inline originator attribution (`Author Year`) on first mention in *all* direct chat Q&A, intuitive walkthroughs, and figures (never waiting to be asked, never citing `Cycle N` alone for imported objects/results, and explicitly separating `[IMPORTED / LITERATURE]` vs. `[NATIVELY DERIVED]` vs. `[OUR EXTENSION]`).
- **Prior-Art Auditor `synthesize_only` fix (`cycle_workflow.py`):** Run the cold Adversarial Prior-Art Auditor whenever `cycles_done_this_session >= 4`, even when the session wraps up via `synthesize_only=True` (`< 25m` remaining or manual wrap-up).
- **Transient transport retry + 2-of-3 Tournament fallback (`cycle_workflow.py`):** Retry failed agent calls once after 12 s on transient transport errors (`403`/`429`/`503`/timeout), and let the Referee judge 2 surviving Tournament angles rather than discarding the whole cycle when 1 angle fails.
- **Unpacked modular proofs (`<= ~350` lines) & top-level `references/*.pdf` filter:** Stop compressing working-note proofs into dense single-line walls (tag external theorems `[CITES: Author Year]`), and restrict auto-committed PDFs strictly to top-level `references/*.pdf` (`len(parts) == 2`).

## Recently Shipped — v0.4.3

- **Word/sentence/symbol budgets & strict rendered LaTeX (`$...$` / `$$...$$`):** `Executive Summary <= 120` words (3–5 short sentences, max 2–3 clean symbols), `SESSION_BRIEF.md <= ~1,100` words (`<= ~70` words/bullet), `chat_update <= ~180` words, `RESULTS.tsv` takeaways `<= 260` chars, banning backticked code-span math, multi-superscript symbol zoos, and coined Title-Case buzzwords.
- **Completion timestamps (`HH:MM`)** on every live cycle update headline and `SESSION_BRIEF.md` header.
- **Two-tier novelty steering & anti-disguised-prior-art audit:** per-cycle Referee attribution & honest atomic axiom counting, ~3-cycle Meta-Strategist cross-field prior-art check + conceptual cleanup & `RESEARCH_STATE.md` de-jargoning, and an end-of-session Adversarial Prior-Art Auditor on runs with `>= 4` completed cycles.
- **Lightweight pre-run Step 0.3 conceptual & taxonomy refresh** on existing tracks' `RESEARCH_STATE.md` + optional `[uses: ...]` / `[superseded by: ...]` and novelty tags.
- **Immediate persistence of mid-run user steers** into `TRACK_CHARTER.md` / `PROJECT_CHARTER.md` (`## Standing User Steers & Framing`), keeping `CONCEPT_GUIDE.md` strictly for human-facing Q&A.
- **Python hang protection & `_tmp_*.py` auto-cleanup:** mandatory `NotificationTimeoutSeconds: 60` + 45s internal loop guard, ban on unbounded `while` loops, and automatic `_tmp_*.py` cleanup + git exclusion.
- **Per-session cycle cap fix (`max_session_cycles`)**, root-vs-track `git diff --stat` isolation, existence-gated `references/LITERATURE.md`, and **opt-in per-project/per-track `Auto-push on session end`** (asked once at initialization, safe fast-forward `git push` at session end only).
- **`README.md` conceptual-work positioning** highlighting Machina Ponens as a harness specifically built for open-ended conceptual pure mathematics and theory-building.
