# Machina Ponens

**Machina Ponens** is an Antigravity plugin for running pure-mathematics research sessions for hours at a time (or overnight) without babysitting chats or waking up to fifty pages of dubious "math slop."

Instead of one long thread that drifts and talks itself into shaky proofs, it works in fresh-context cycles backed by a compact notebook (`RESEARCH_STATE.md`) while keeping your `.tex` manuscripts untouched. In **tournament mode**, three independent agents attack the same question in parallel—one proving directly, one hunting for counterexamples and edge cases, and one looking for a cleaner organizing concept (new or from the literature) and weaker hypotheses—before a fresh **adversarial referee** grades both rigor and conceptual clarity and keeps only the sharpest result. On longer runs, a **meta-strategist** steps back every ~3 hours to check the literature, prevent spinning, and steer onward (optionally calling in **Gemini 4 Carbon High** on genuinely hard cruxes), leaving you with a single one-page `SESSION_BRIEF.md`.

**Why the name?** *Māchina pōnēns* is a play on *modus ponens* ("the way that affirms"), swapping *modus* for the feminine Latin *māchina* ("machine/device," as in *deus ex māchinā*). Happily, the participle *pōnēns* takes the same form in every gender, so the pun is even grammatically sound.

*Vibe coded with Gemini 4 Neon.*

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
