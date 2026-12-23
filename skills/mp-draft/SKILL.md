---
name: mp-draft
description: >-
  Safe Machina Ponens v0.5.0 last-mile manuscript staging workflow: expands
  selected [VERIFIED] working notes along RESEARCH_STATE.md §1 into clean,
  tag-free journal-prose LaTeX strictly inside auto_notes/manuscript_staging/,
  keeping all protected Charter .tex manuscripts 100% read-only, converting
  unverified citation placeholders into \todo{Verify ...} markers, and running
  an optional latexmk/pdflatex build check.
---

# `/mp-draft` — Safe Last-Mile Manuscript Staging (`v0.5.0`)

Distill verified Machina Ponens working notes into clean, publication-style LaTeX sections **without ever modifying protected Charter `.tex` files**.

## Hard Safety Boundary

- **100% Read-Only on Protected `.tex` Files:** NEVER edit, overwrite, or stage any `.tex` manuscript listed in `PROJECT_CHARTER.md` §3 or `TRACK_CHARTER.md` §3 (or anywhere outside `auto_notes/manuscript_staging/`).
- **Strict Staging Output Directory:** Write all generated `.tex` files strictly inside **`auto_notes/manuscript_staging/<slug>.tex`** (or `auto_notes/tracks/<track>/manuscript_staging/<slug>.tex` if inside a multi-track repo — create the folder automatically if needed).

## Procedure

1. **Mandatory Track Picker (`U29`):**
   - If `auto_notes/tracks/*` contains `>= 1` track and the user did not name a track inline (and no unambiguous track is active in this chat), issue one clickable `ask_question` track-selection card first.
2. **Inventory Verified Spine & Candidate Notes:**
   - Read `TRACK_CHARTER.md` / `PROJECT_CHARTER.md` §1–§3 & §6, `RESEARCH_STATE.md` (especially `### Active Working Spine`, §2 `[VERIFIED]` rows, and `### 2b. Verified Reusable Helper Lemmas`), `REFEREE_AUDIT.md` (if present), and `references/LITERATURE.md`.
   - Identify the target section scope specified by the user (e.g., *"draft §2 definitions + main theorem from Cycles 4, 7, 9"*; if the user didn't specify notes, select only `[VERIFIED]` Tier-1 Core Paper Spine notes from `RESEARCH_STATE.md` §2 and state the chosen list upfront).
   - **Never promote `GAP`, `REFUTED`, `NEEDS_RECAST`, or `SLOP_DISCARD` notes as proved theorems** (if a key theorem still has an open gap or scope caveat, state it transparently as a `\begin{remark}` or `\begin{conjecture}` with an explicit `\todo{...}`).
3. **Read Selected Notes & Strip All Machine-Only Tags (`Override U35.1`):**
   - Read each selected working note in full (in two `StartLine`/`EndLine` chunks if `> 34` KB).
   - Translate the Gemini-first structured working notes into **pure, tag-free mathematical journal prose**:
     - Strip all internal harness tags (`[PROVED HERE]`, `[VERIFIED-INTERNAL: ...]`, `[CYCLE-AUXILIARY]`, `[Ambient | Foundation | ...]`, `## Audit & Verification Footer`, cycle numbers like `Cycle 7`) — convert internal cross-references into proper LaTeX `\ref{thm:...}` / `\ref{lem:...}` labels and real external citations into `\cite{AuthorYear}`!
     - **Verbatim Citation Honesty Guard:** Convert every `[CONDITIONAL ON VERBATIM CHECK: ...]` or `[WEB / ABSTRACT ONLY — UNVERIFIED]` dependency into an explicit inline **`\todo{Verify exact statement/hypotheses in Author (Year)}`** (defining a lightweight `\newcommand{\todo}[1]{\textbf{[TODO: #1]}}` in the standalone preamble if no `todonotes` package is loaded) — NEVER silently upgrade an unverified abstract citation into a settled `\cite{...}`!
     - Ground-up paper-introduction style (`U17`): present the Same-Input Classical Baseline, self-contained `\begin{definition}` (zero dangling symbols; keep `\begin{theorem}` Representation Theorems separate!), clean `\begin{lemma}` building blocks, complete step-by-step `\begin{proof}`, and a short Remark noting any remaining scope caveats or fragile seams from `REFEREE_AUDIT.md` / `## Audit & Verification Footer`.
4. **Write Staged `.tex` & Optional Compile Check:**
   - Write the complete self-contained (or section-modular, matching the user's request) file to `auto_notes/manuscript_staging/<slug>.tex` (or `auto_notes/tracks/<track>/manuscript_staging/<slug>.tex`).
   - Check if `latexmk` or `pdflatex` is available on `PATH`; if present and the staged file is standalone (`\documentclass`), run a quick compile check (`WaitMsBeforeAsync: 10000`, `NotificationTimeoutSeconds: 60`) inside the staging directory (cleaning auxiliary `.aux`/`.log`/`.out` files afterward if requested) and fix any LaTeX syntax errors before finishing.
5. **Summarize Clearly in Chat (`<= 200` words):**
   - Provide clickable `file:///` link to the staged `.tex` file, list which `[VERIFIED]` notes were incorporated, report any `\todo{Verify ...}` citation or fragile-seam markers inserted, report compile status (if compiled), and confirm that **zero protected Charter `.tex` files were modified**.
