---
name: mp-draft
description: >-
  Safe Machina Ponens v0.5.1 single-theorem LaTeX proof-snippet exporter:
  extracts ONE verified theorem, lemma, or definition from [VERIFIED] working
  notes into a clean, tag-free <= 150-line LaTeX snippet under
  auto_notes/**/manuscript_staging/<slug>_snippet.tex, runs deterministic
  lint_author_style.py checks, keeps all protected Charter .tex manuscripts
  and human manuscript/ directories 100% read-only, and converts unverified
  citations into \todo{Verify ...} markers.
---

# `/mp-draft` - Single-Theorem Proof-Snippet Exporter (`v0.5.1`)

Export **one** verified theorem, lemma, or definition (with its proof and brief prototype motivation) from Machina Ponens working notes into a clean, drop-in LaTeX snippet **without ever modifying protected `.tex` files or generating monolithic full-paper drafts**.

> **Scope Discipline (`v0.5.1`):** Do **NOT** generate full multi-section papers, introductions, or monolithic manuscripts here. Human intuition lives in `CONCEPT_GUIDE.md` §1 and `SESSION_BRIEF.md`; `/mp-draft` produces strictly scoped **`<= 150`-line drop-in `.tex` proof snippets** (`1` theorem/lemma/definition per call) that the human author can paste into their own manuscript.

## Hard Safety Boundary

- **100% Read-Only on Protected `.tex` Files & All `**/manuscript/` Directories:** NEVER edit, overwrite, or touch any `.tex` manuscript listed in `PROJECT_CHARTER.md` §3 or `TRACK_CHARTER.md` §3, or any human-authored `manuscript/` directory (respect Paper I vs. sequel Paper II framing and collaborator holds in Charter §6).
- **Strict Staging Output Path:** Write strictly inside **`auto_notes/manuscript_staging/<slug>_snippet.tex`** (or `auto_notes/tracks/<track>/manuscript_staging/<slug>_snippet.tex` on named tracks; create the folder automatically if missing).

## Procedure

1. **Mandatory Track Picker:**
   - If `auto_notes/tracks/*` contains `>= 1` track and the user did not name a track inline (and no unambiguous track is active in this chat), issue one clickable `ask_question` track-selection card first.
2. **Select ONE Verified Theorem / Lemma Target:**
   - Read `TRACK_CHARTER.md` / `PROJECT_CHARTER.md` §1-§3 & §6, `RESEARCH_STATE.md` (`### Active Working Spine`, §2 `[VERIFIED]` rows, and `### 2b. Verified Reusable Helper Lemmas`), `REFEREE_AUDIT.md` (if present), and `references/LITERATURE.md`.
   - Identify the single theorem, lemma, or definition requested by the user (if unspecified, pick the #1 `[VERIFIED]` Tier-1 theorem in `RESEARCH_STATE.md` §2 and state it upfront).
   - **Never promote `GAP`, `REFUTED`, `NEEDS_RECAST`, `SLOP_DISCARD`, or `[REOPENED BY REFEREE_AUDIT]` notes as proved theorems**; if a subtle scope caveat exists, state it honestly in a short `\begin{remark}` with `\todo{...}`.
3. **Read Source Note(s) & Export Tag-Free `<= 150`-Line Proof Snippet:**
   - Read the target working note(s) in full (two `StartLine`/`EndLine` chunks if `> 34` KB).
   - Translate strictly that single result into calm, publication-style LaTeX (`<= 150` lines total):
     - Strip ALL internal harness tags (`[PROVED HERE]`, `[VERIFIED-INTERNAL: ...]`, `[CYCLE-AUXILIARY]`, `[Ambient | Foundation | ...]`, `## Audit & Verification Footer`, cycle numbers like `Cycle 7`); convert internal links to `\ref{...}` and verified external citations to `\cite{AuthorYear}`.
     - **Verbatim Citation Honesty Guard:** Convert every `[CONDITIONAL ON VERBATIM CHECK: ...]` or `[WEB / ABSTRACT ONLY — UNVERIFIED]` dependency into an inline **`\todo{Verify exact statement/hypotheses in Author (Year)}`**.
     - Check any workspace style guide (`style-references/*.md` or `../GLOBAL_MATH_CHARTER.md`), write **one sentence per `.tex` prose line**, honor British `-ise`/`-our` spellings when specified, bind every symbol inline on first use, keep Definitions separate from Representation Theorems, and eliminate em-dashes (`---` / `—`), filler intensifiers, and promotional hype.
4. **Write Snippet & Run Deterministic `lint_author_style.py`:**
   - Write the snippet to `auto_notes/[tracks/<track>/]manuscript_staging/<slug>_snippet.tex`.
   - Run the deterministic style linter (`WaitMsBeforeAsync: 10000`, `NotificationTimeoutSeconds: 60`):
     `python <abs_plugin_dir>/skills/research-cycle/scripts/lint_author_style.py <abs_staged_tex>` (pass `--no-british` if the repo's style guide uses US English). Fix every reported lint violation cleanly before finishing.
   - *(Optional)* Only if the snippet is standalone (`\documentclass`) and `pdflatex`/`latexmk` is on `PATH`, run a quick compile check in the staging folder.
5. **Summarize Clearly in Chat (`<= 140` words):**
   - Provide a clickable `file:///` link to the staged `*_snippet.tex`, state the source `[VERIFIED]` note(s), list any `\todo{Verify ...}` markers inserted, confirm `lint_author_style.py` passed (`0` issues), and confirm **zero protected Charter `.tex` files were modified**.
