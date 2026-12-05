# Machina Ponens

> *Māchina pōnēns* — "the machine that affirms" (cf. *modus ponens*).

**Machina Ponens** is an Antigravity harness for running pure-mathematics research sessions for several hours (or overnight) through repeated, fresh-context cycles. Rather than accumulating drift in a single long chat, each cycle starts from a compact research state (`RESEARCH_STATE.md` and `RESULTS.tsv`), investigates one focused mathematical question in a short working note, passes it to a fresh **adversarial referee** that audits both rigor and conceptual clarity, and records only verified progress or sharp obstructions.

In **tournament mode**, three independent agents attack the same question in parallel—one proving directly, one hunting for counterexamples and edge cases, and one looking for a cleaner organizing concept (new or from the literature) and weaker hypotheses—before the referee compares all three and keeps only the sharpest result. In **adaptive mode** (designed for 8h–24h marathons), a session starts with 2–3 Tournament cycles to lock down the conceptual map, then switches automatically to single-track **standard mode** (with inline Referee errata repair) while letting the **meta-strategist** step back every ~3 cycles (~3 hours) to check the literature, prevent spinning, dynamically toggle back to Tournament on major pivots or gaps, and optionally call in **Gemini 4 Carbon High** on genuinely hard cruxes. Every cycle posts a crisp conceptual, math-literate update in chat and commits its track files automatically in Python, finishing with a state-first `SESSION_BRIEF.md`.

*Vibe coded with Gemini 4 Neon.*

---

## Quick Start

1. **Interactive setup (`/machina-ponens`):** Open any math project in Antigravity (fresh chat or an active topic chat) and type **`/machina-ponens`** *(or `Initialise machina ponens`)*. On the first run in a repo, it scaffolds the project files and walks you through clickable menus for **Track**, **Mode** (`Balanced` / `Explore` / `Deepen`), **Strategy** (`Tournament` / `Adaptive` / `Standard`), **Duration** (`Warm-up`, `4h`, `8h overnight`, `24h marathon`, or custom), **Carbon High Escalations**, and **Direction** (surfacing Options `A / B / C` from your last brief plus `IDEA_BACKLOG.md`).
2. **Instant zero-question queuing (`/mp-*`):** When you want to queue a run immediately without answering menus, type `/mp` in the prompt box and pick a preset (optionally appending a focus, `Option B`, `track: <name>`, `adaptive` / `standard`, `carbon: off`, or a duration override):
   - **`/mp-day`** — `4h | Balanced | Tournament | Carbon Moderate (1)`
   - **`/mp-overnight`** — `8h | Balanced | Tournament | Carbon Moderate (2)`
   - **`/mp-deepen`** — `4h | Deepen | Tournament | Carbon Moderate (1)`
   - **`/mp-explore`** — `4h | Explore | Tournament | Carbon Moderate (1)`
3. **Follow along & steer:** After each cycle, the chat posts a crisp 3–4 line update in paper-introduction register (conceptual, math-literate prose using inline-bound standard notation and crisp formulas rather than unexplained codes or wordy symbol-free paragraphs). At the end of the session, read `SESSION_BRIEF.md` and ask any clarifying questions you want—the next run automatically harvests your Q&A into `CONCEPT_GUIDE.md` so intuition is never lost.

### How Results, Ideas, and Explanations Are Tracked
Each project (or topic track under `auto_notes/tracks/<track>/`) keeps a compact, structured set of plain Markdown and TSV files committed cleanly on `main`:
- **`PROJECT_CHARTER.md`** *(+ optional per-track `TRACK_CHARTER.md`)* — overarching mathematical vision, conventions, toy test cases, and a map of where existing definitions and reference papers live.
- **`RESEARCH_STATE.md`** *(kept under ~250 lines, agent-facing)* — a living conceptual map and dependency blueprint listing named lemmas, conjectures, gaps, and dead ends with explicit status tags (`[VERIFIED]`, `[GAP]`, `[NEEDS_RECAST]`, `[REFUTED]`, `[ESCALATE: CARBON]`), linking out to the individual working notes.
- **`auto_notes/`** — short, self-contained Markdown working notes (with LaTeX math, ≤ ~250 lines each), one per investigated lemma, conceptual reformulation, or counterexample, each ending with its Referee Verdict. Unmotivated dead ends (`SLOP_DISCARD`) are deleted rather than left to clutter the repo.
- **`RESULTS.tsv`** — an append-only ledger recording every cycle's target, rigor and clarity verdicts, note path, and one-line takeaway (including refuted or discarded attempts so later cycles never retry them).
- **`SESSION_BRIEF.md`** *(≤ 160 lines, human-facing, with past briefs archived in `auto_notes/briefs/`)* — written in a clean paper Abstract / Introduction / Discussion register: opens with a 3–5 line **Executive Summary** of overall progress, synthesizes by *current mathematical state* (pruning superseded earlier versions) with inline-bound standard notation, glossed conditions, trap flags, and exact literature comparisons, plus any **`Requested PDFs`**, three ranked next options with concrete candidate objects/conjectures to test, and a copy-paste quick-queue line.
- **`IDEA_BACKLOG.md`** — a persistent parking lot automatically updated at the end of each run so good unchosen options (`B`, `C`) and side-leads never disappear when `SESSION_BRIEF.md` refreshes.
- **`CONCEPT_GUIDE.md`** *(human-facing only)* — a living glossary and Q&A harvested automatically from clarifying questions you ask between runs (skipped by routine cycle agents so it adds zero context bloat during overnight runs).
- **`references/LITERATURE.md`** *(shared at repo root)* — cached summaries of papers found online (plus selective open-access PDFs saved under `references/`) checked *first* before web searches, alongside a checklist of paywalled PDFs requested for you to drop in.

Distilling settled working notes into a polished paper is deliberately left as a separate stage once the mathematics is solid.

### Adapting `rules/AGENTS.md` to Your Own Taste
`rules/AGENTS.md` is the global research manifesto that shapes how agents prove, critique, and summarize. Right now it reflects the author's own preferences and field (locale theory, category theory, and quantum foundations; paper-introduction mathematical exposition style with inline-bound notation and glossed conditions; classical logic allowed by default; no Lean formalization in this loop; workspace-only Python finite counterexample checks targeting < 10s with a 60s hard cap; no raw `\label{}` tags in chat). If you try this harness yourself, edit `rules/AGENTS.md`—or just tell your Antigravity agent how you like to work and ask it to rewrite `rules/AGENTS.md` to match your own field and mathematical taste.

---

## Installation & Sync Instructions (For Antigravity Agents or Humans)

> **For an Antigravity agent asked to install, pull, or sync `machina-ponens` on this machine:**
> Follow these exact steps — Antigravity automatically discovers global plugins placed under `~/.gemini/config/plugins/<plugin-name>/` with no manual registration required.

### 1. Target Plugin Directory
* **macOS / Linux:** `~/.gemini/config/plugins/machina-ponens`
* **Windows (PowerShell):** `$HOME\.gemini\config\plugins\machina-ponens` (e.g. `C:\Users\<user>\.gemini\config\plugins\machina-ponens`)

### 2. First-Time Install (If Directory Does Not Exist Yet)
Use HTTPS (works for public read-only installs) or SSH (if you have push access):
```bash
git clone https://github.com/nestamatician/machina-ponens.git ~/.gemini/config/plugins/machina-ponens
# or SSH:
# git clone git@github.com:nestamatician/machina-ponens.git ~/.gemini/config/plugins/machina-ponens
```
On Windows PowerShell:
```powershell
git clone https://github.com/nestamatician/machina-ponens.git "$HOME\.gemini\config\plugins\machina-ponens"
```

### 3. Updating / Syncing on an Existing Machine
```bash
git -C ~/.gemini/config/plugins/machina-ponens pull --ff-only
```
On Windows PowerShell:
```powershell
git -C "$HOME\.gemini\config\plugins\machina-ponens" pull --ff-only
```
Antigravity live-reloads global plugins automatically — once cloned or pulled, `machina-ponens` (`/machina-ponens`, `/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, and `rules/AGENTS.md`) is active immediately across every project on this machine.

### 4. Machine-Local Prerequisites (One-Time Check on a New Machine)
1. **Antigravity Permissions:** In **Settings → General → Permissions → This computer**, ensure it is set to **`Auto`** or **`Default`** (not `Request Review`, which auto-denies commands during unattended workflow cycles).
2. **Keep Awake (for multi-hour or overnight runs):** Enable **Keep computer awake** and **Run in background** in Antigravity App Settings (and configure OS sleep/update settings for overnight runs).
3. **Python 3.8+ (recommended Python 3.13):** Needed on `PATH` for behind-the-scenes finite counterexample checks (Antigravity's `run_workflow` runtime also expects Python 3.8+):
   - Windows: `winget install -e --id Python.Python.3.13`
   - macOS: `brew install python@3.13`
   - Linux: install `python3` via your system package manager.
4. **Verify Plugin Discovery:** Confirm `machina-ponens` appears enabled in Antigravity Customizations (slash commands: `/machina-ponens`, `/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`; rule: `rules/AGENTS.md`).

### 5. Pushing Changes From One Machine to Another
Whenever you refine `rules/AGENTS.md`, `skills/`, or `scripts/cycle_workflow.py` on one computer:
```bash
git -C ~/.gemini/config/plugins/machina-ponens status
git -C ~/.gemini/config/plugins/machina-ponens add -A
git -C ~/.gemini/config/plugins/machina-ponens commit -m "Tune machina-ponens: <short description>"
git -C ~/.gemini/config/plugins/machina-ponens push
```
Then pull on the other machine with step 3 above.

*(Per-project state files — `PROJECT_CHARTER.md`, `TRACK_CHARTER.md`, `RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `IDEA_BACKLOG.md`, `CONCEPT_GUIDE.md`, `references/LITERATURE.md`, and `auto_notes/` — live inside each individual math project's git repository and sync automatically when you push/pull that project.)*
