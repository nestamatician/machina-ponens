# Machina Ponens

> *Māchina pōnēns* — "the machine that affirms" (cf. *modus ponens*).

**Machina Ponens** is an Antigravity harness for running pure-mathematics research sessions for several hours (or overnight) through repeated, fresh-context cycles. Rather than accumulating drift in a single long chat, each cycle starts from a compact research state (`RESEARCH_STATE.md` and `RESULTS.tsv`), investigates one focused mathematical question in a short working note, passes it to a fresh **adversarial referee** that audits both rigor and conceptual clarity, and records only verified progress or sharp obstructions.

In **tournament mode**, three independent agents attack the same question in parallel—one proving directly, one hunting for counterexamples and edge cases, and one looking for a cleaner organizing concept (new or from the literature) and weaker hypotheses—before the referee compares all three and keeps only the sharpest result. On longer runs, a **meta-strategist** steps back every ~3 hours to check the literature, prevent spinning, and steer onward (optionally calling in **Gemini 4 Carbon High** on genuinely hard cruxes), leaving a single one-page `SESSION_BRIEF.md`.

*Vibe coded with Gemini 4 Neon.*

---

## Quick Start

1. **Start a session:** Open any math project in Antigravity (either a fresh chat or an ongoing chat on a specific topic) and say:
   > `Initialise machina ponens` *(or `Start research-cycle`)*
2. **One-time repo setup:** On the first run in a repository, it maps out your project and creates `PROJECT_CHARTER.md`, `RESEARCH_STATE.md`, `RESULTS.tsv`, and `auto_notes/` (or an isolated track under `auto_notes/tracks/<track>/` if the repo holds multiple topics).
3. **Pick your run from clickable menus:** No flags to remember — Antigravity will prompt you to pick:
   - **Mode:** `Balanced`, `Explore` (creative breadth / literature links), or `Deepen` (targeted proving / recasting clunky characterizations)
   - **Strategy:** `Tournament` (3 parallel angles → referee judge) or `Standard` (1 explorer → referee)
   - **Duration:** `Warm-up` (1 cycle), `4h`, `8h overnight`, `24h marathon`, or a custom duration/end time
   - **Carbon High escalations:** `Moderate`, `Generous`, or `Off`
   - **Direction:** Automatically surfaces the ranked `A / B / C` options from your latest `SESSION_BRIEF.md` (or lets you type your own steer/agenda)
4. **Review & steer:** When the run wraps up, read the 1-page `SESSION_BRIEF.md` and pick where to point the next session.

### How Results and Dead Ends Are Tracked
Instead of dumping everything into a single growing file, each project (or topic track under `auto_notes/tracks/<track>/`) tracks progress in a compact set of plain Markdown and TSV files committed cleanly on `main`:
- **`PROJECT_CHARTER.md`** — the project's overarching mathematical vision, conventions, standard toy test cases, and a map of where existing definitions and reference papers live.
- **`RESEARCH_STATE.md`** *(kept under ~250 lines)* — a living conceptual map and dependency blueprint listing named lemmas, conjectures, gaps, and dead ends with explicit status tags (`[VERIFIED]`, `[GAP]`, `[NEEDS_RECAST]`, `[REFUTED]`, `[ESCALATE: CARBON]`), linking out to the individual working notes.
- **`auto_notes/`** — short, self-contained Markdown working notes (with LaTeX math, ≤ ~250 lines each), one per investigated lemma, conceptual reformulation, or counterexample, each ending with its Referee Verdict. Unmotivated dead ends (`SLOP_DISCARD`) are deleted rather than left to clutter the repo.
- **`RESULTS.tsv`** — an append-only ledger recording every cycle's target, rigor and clarity verdicts, note path, and one-line takeaway (including refuted or discarded attempts so later cycles never retry them).
- **`SESSION_BRIEF.md`** *(≤ 100 lines, with past briefs archived in `auto_notes/briefs/`)* — a one-page end-of-session summary of conceptual progress, verified findings, open cruxes, three ranked next options, and the exact `git diff` range for the session.

Distilling settled working notes into a polished paper is deliberately left as a separate stage once the mathematics is solid.

### Adapting `rules/AGENTS.md` to Your Own Taste
`rules/AGENTS.md` is the global research manifesto that shapes how agents prove, critique, and summarize. Right now it reflects the author's own preferences and field (locale theory, category theory, and quantum foundations; classical logic allowed by default; no Lean formalization in this loop; behind-the-scenes Python finite counterexample checks; no raw `\label{}` tags in chat). If you try this harness yourself, edit `rules/AGENTS.md`—or just tell your Antigravity agent how you like to work and ask it to rewrite `rules/AGENTS.md` to match your own field and mathematical taste.

---

## Installation & Sync Instructions (For Antigravity Agents or Humans)

> **For an Antigravity agent asked to install, pull, or sync `machina-ponens` on this machine:**
> Follow these exact steps — Antigravity automatically discovers global plugins placed under `~/.gemini/config/plugins/<plugin-name>/` with no manual registration required.

### 1. Target Plugin Directory
* **macOS / Linux:** `~/.gemini/config/plugins/machina-ponens`
* **Windows (PowerShell):** `$HOME\.gemini\config\plugins\machina-ponens` (e.g. `C:\Users\<user>\.gemini\config\plugins\machina-ponens`)

### 2. First-Time Install (If Directory Does Not Exist Yet)
Use SSH (preferred if SSH keys are configured) or HTTPS:
```bash
git clone git@github.com:nestamatician/machina-ponens.git ~/.gemini/config/plugins/machina-ponens
# or HTTPS:
# git clone https://github.com/nestamatician/machina-ponens.git ~/.gemini/config/plugins/machina-ponens
```
On Windows PowerShell:
```powershell
git clone git@github.com:nestamatician/machina-ponens.git "$HOME\.gemini\config\plugins\machina-ponens"
```

### 3. Updating / Syncing on an Existing Machine
```bash
git -C ~/.gemini/config/plugins/machina-ponens pull --ff-only
```
On Windows PowerShell:
```powershell
git -C "$HOME\.gemini\config\plugins\machina-ponens" pull --ff-only
```
Antigravity live-reloads global plugins automatically — once cloned or pulled, the `machina-ponens` plugin (`research-cycle` skill + `rules/AGENTS.md`) is active immediately across every project on this machine.

### 4. Machine-Local Prerequisites (One-Time Check on a New Machine)
1. **Antigravity Permissions:** In **Settings → General → Permissions → This computer**, ensure it is set to **`Auto`** or **`Default`** (not `Request Review`, which auto-denies commands during unattended workflow cycles).
2. **Keep Awake (for multi-hour daytime runs):** Enable **Keep computer awake** and **Run in background** in Antigravity App Settings.
3. **Python 3.8+ (recommended Python 3.13):** Needed on `PATH` for behind-the-scenes finite counterexample checks (Antigravity's `run_workflow` runtime also expects Python 3.8+):
   - Windows: `winget install -e --id Python.Python.3.13`
   - macOS: `brew install python@3.13`
   - Linux: install `python3` via your system package manager.
4. **Verify Plugin Discovery:** Confirm `machina-ponens` appears enabled in Antigravity Customizations (skill: `research-cycle`, rule: `rules/AGENTS.md`).

### 5. Pushing Changes From One Machine to Another
Whenever you refine `rules/AGENTS.md`, `skills/research-cycle/SKILL.md`, or `scripts/cycle_workflow.py` on one computer:
```bash
git -C ~/.gemini/config/plugins/machina-ponens status
git -C ~/.gemini/config/plugins/machina-ponens add -A
git -C ~/.gemini/config/plugins/machina-ponens commit -m "Tune machina-ponens: <short description>"
git -C ~/.gemini/config/plugins/machina-ponens push
```
Then pull on the other machine with step 3 above.

*(Per-project state files — `PROJECT_CHARTER.md`, `RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, and `auto_notes/` — live inside each individual math project's git repository and sync automatically when you push/pull that project.)*

---

## What Machina Ponens Provides

1. **Global Pure-Math Manifesto (`rules/AGENTS.md`)** — Always active across all projects:
   - Hunts for central **organizing notions** — either intuitive/spatial new concepts or established, mathematically important concepts from the literature (like $T_0$-ordered spaces for spatial ordered locales) — to eliminate technical "math slop."
   - Enforces "machinery earns its keep," genuine localic value-add, and mandatory **weakest-hypotheses checks**.
   - Classical logic allowed by default (transparently flagging Choice, LEM, spatiality, completeness, or coherence); no Lean 4 formalization in this workflow; behind-the-scenes Python finite counterexample checks permitted.
   - Protects `.tex` manuscripts by default while working in compact Markdown working notes (`auto_notes/`).
   - Bans raw `\label{...}` tags in chat/briefs and enforces clean track-scoped git commits on `main`.
2. **`research-cycle` Skill (`skills/research-cycle/`)** — Guided, time-boxed daytime, overnight, or marathon runs:
   - Say **`Initialise machina-ponens`** or **`Start research-cycle`** in any project (fresh chat or active topic chat) to scaffold project files and pick **Track**, **Mode** (`Balanced` / `Explore` / `Deepen`), **Strategy** (`Tournament` vs. `Standard`), **Duration** (`Warm-up`, `4h`, `8h overnight`, `24h marathon`, or custom), **Carbon High Escalation Budget** (`Moderate ~1/2h`, `Generous ~1/h`, or `Off`), and **Direction** from clickable menus.
   - **3-Angle Parallel Tournament (default):** Each cycle runs a fast Target Picker, then launches **3 independent fresh-context Explorers in parallel** (*Direct Builder* | *Skeptic & Counterexample Hunter* | *Conceptual & Literature Reframer*) on the exact same node. An **Adversarial Referee Judge** compares all three, keeps ONLY the single sharpest winner, deletes temporary drafts, and commits cleanly on `main`.
   - **Automatic Meta-Strategist (every ~3 cycles or ~3 hours elapsed):** Zooms out to detect spinning or diminishing returns, searches literature for fresh conceptual leads, pivots cleanly across a multi-item agenda (or stops early if human judgment is needed), and saves an intermediate checkpoint `SESSION_BRIEF.md`.
   - **Opt-In Automatic Carbon High Escalation (`swarm`):** When enabled, if a Referee or Meta-Strategist hits a genuine `[ESCALATE: CARBON]` crux, `cycle_workflow.py` pauses cleanly; the parent chat spawns one fresh `swarm` worker pinned to **`gemini-4-carbon-high`** on that exact crux, cleans up the worker when done, and automatically resumes Neon XHigh Tournament cycles for the remaining time (with anti-ping-pong tracking so the same impasse isn't re-escalated twice).
   - **Multi-topic tracks inside one git repo:** Single-topic repos keep state at the repo root (`RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `auto_notes/`). Multi-topic repos isolate each conversation's topic under `auto_notes/tracks/<track>/` while sharing one root `PROJECT_CHARTER.md` and read-only cross-track visibility.
   - Ends every session with a 1-page `SESSION_BRIEF.md` containing ranked next options (`A / B / C`) and any remaining **`[ESCALATE: CARBON]`** cruxes.
