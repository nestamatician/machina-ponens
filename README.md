# Machina Ponens

> *Māchina pōnēns* — "the machine that affirms" (cf. *modus ponens*).

**Machina Ponens** (`v0.4.9`) is an Antigravity harness built specifically for **open-ended conceptual pure mathematics and theory-building**—running multi-hour or overnight sessions through repeated cycles to discover unifying definitions, classical converses, downward-simplified ambient structures, weakest hypotheses, and sharp obstructions without accumulating "math slop" or decorative wrapper ports. Instead of one-shot parallel monograph writers stitched together by a self-grading judge, each `v0.4.9` cycle runs a **4-stage stateful Virtual-PI sparring loop** wired around the natural order of mathematical discovery: Python pre-inlines a `≤ 44` KB Track-first & `§6`-first Charter + `RESEARCH_STATE.md` bundle (with exact word/line counts so agents never waste shell turns measuring file sizes), stateful Explorers run fast `< 5s` discovery-first Python probes (sharing a reusable Referee-vetted `checks/testbed.py`) and pitch single-question plans in memory (**Headline Question → Ambient Change Check (`0`-cycle block on unrequested `HORIZONTAL_EXTENSION`) → Toy Obstruction → Plain Mechanism → Sub-Object/Hull-Erasure Drop Check → Single Candidate Claim**), a dedicated **Virtual PI Critic** falsifies the single finalist pitch against **live `search_web` forward-citation searches (`Year+1` → present)** plus **0-token Python arXiv `/e-print/` LaTeX flattening and regex theorem outlines**, the winning Explorer writes **one** atomic-question, single-theorem proof note (`~1,200–2,000` words, natural `14–22` KB, gated by a `< 27` KB / `360`-line theorem-split turn, authorized by a **Mid-Proof Refactor License**, and audited on every hypothesis via the **Hypothesis-Sharpness Triad**), and a **Cold Hostile Referee** audits the proof—triggering at most **one hot-cache surgical `GAP` rebuttal turn** (`0` extra tokens and `0` extra seconds on `VERIFIED` passes), enforcing deterministic non-circular, extra-set-axiom, additive-unify, and multi-theorem clamps, and maintaining a **`### Canonical Paper Definition Spine`** in `RESEARCH_STATE.md` §1 while retiring superseded formulations into §5.

In **tournament mode**, Angles 1 (**Direct Classical-First Prover**) and 2 (**Hostile Skeptic & 6-Line Classical Reducer**, empowered to win the cycle by refuting a conjecture or collapsing an unnecessary wrapper) collide head-on on the cycle's immediate focal target (kept distinct from the overarching **Session Macro-Agenda**), while Angle 3 (**Unchained Proof-Reading Unifier**) reads the full proofs of the last two notes to factor repeated arguments into one common engine lemma, 1-variable closure/adjunction, or strictly weaker ambient structure. Across multi-cycle runs (every `2` additive notes on `4h` runs, `2–3` on `8h+` runs, or on demand via **`/mp-unify`**), an **Engine-Lemma Subtractive Unification pass** on **Gemini 4 Carbon High** (guarded by a 60-minute watchdog and conditional `GAP` rescue before Cold Referee promotion, with seamless 3-angle in-process unification tournament fallback) compresses multi-clause lists without survey-table bloat. Sessions with `≥ 2` verified passes feed a cumulative **Session Search Ledger** to a cold **adversarial prior-art auditor** (persisting any novelty demotions into `RESEARCH_STATE.md` §2) before synthesizing an artifact-first, **3-tier editorial-triage** `SESSION_BRIEF.md`. Every pass posts a single delta-focused (`≤ 140` words, `0–2` delta citations) timestamped (`HH:MM`) rendered-LaTeX chat update and commits track files automatically in Python with cross-OS portable relative link sanitization.

*Vibe coded with Gemini 4 Neon.*

---

## Quick Start

1. **Interactive setup (`/machina-ponens`):** Open any math project in Antigravity (fresh chat or an active topic chat) and type **`/machina-ponens`** *(or `Initialise machina ponens`)*. On the first run in a repo, it scaffolds the project files and walks you through clickable menus for **Track**, **Mode** (`Balanced` / `Explore` / `Deepen` / `Unify`), **Strategy** (`Tournament` / `Adaptive` / `Standard`), **Duration** (`Warm-up`, `4h`, `8h overnight`, `24h marathon`, or custom), **Carbon High Escalations**, and **Direction** (surfacing Options `A / B / C` from your last brief plus `IDEA_BACKLOG.md`).
2. **Instant zero-question queuing (`/mp-*`):** When you want to queue a run immediately without answering menus, type `/mp` in the prompt box and pick a preset (optionally appending a focus, `Option B`, `track: <name>`, `adaptive` / `standard`, `carbon: off`, or a duration override):
   - **`/mp-day`** — `4h | Balanced | Virtual-PI Tournament | Carbon Moderate (1, auto-unify at 2 notes)`
   - **`/mp-overnight`** — `8h | Balanced | Virtual-PI Tournament | Carbon Moderate (2, auto-unify every 2–3 notes)`
   - **`/mp-deepen`** — `4h | Deepen (gap-closing & 2-step Lemma Ladders -> unify assembly) | Virtual-PI Tournament | Carbon Moderate (1)`
   - **`/mp-explore`** — `4h | Explore | Virtual-PI Tournament | Carbon Moderate (1)`
   - **`/mp-unify`** — `2.5h (1–2 passes) | Unify (engine-lemma subtractive unification & Canonical Paper Definition Spine) | Carbon Moderate (1)`
   - **`/mp-audit`** — `2.5h (1–2 passes) | Falsification-first read-only .tex manuscript stress-test against small counterexample prototypes | Carbon Moderate (1)`
3. **Follow along & steer:** After each cycle, the chat posts a single timestamped (`HH:MM`) 3–4 bullet update (`≤ 140` words) in paper-introduction style with rendered LaTeX (`$...$` / `$$...$$`). Any standing conceptual steer or taste rule you give mid-run is saved immediately into `PROJECT_CHARTER.md` / `TRACK_CHARTER.md` (so every fresh cycle inherits it), while clarifying Q&A is harvested into `CONCEPT_GUIDE.md`.

### How Results, Ideas, and Explanations Are Tracked
Each project (or topic track under `auto_notes/tracks/<track>/`) keeps a compact, structured set of plain Markdown and TSV files using **portable file-relative forward-slash links** (`Windows ↔ Linux/macOS ↔ GitHub/Obsidian`) committed cleanly on `main` (with optional per-project/per-track `Auto-push on session end`):
- **`PROJECT_CHARTER.md`** *(+ optional per-track `TRACK_CHARTER.md`)* — overarching mathematical vision, explicit **Primary foundation**, **Known baseline** vs. **Original frontier** (populated via a pre-flight foundational & forward-citation literature check at initialization), conventions, toy test cases, file map, opt-in end-of-session `Auto-push`, and standing user steers.
- **`RESEARCH_STATE.md`** *(≤ ~1,800 words, agent-facing)* — a living conceptual map featuring **Canonical Ambient Objects**, active verified spine results (`≤ 8` rows), Charter-anchored open frontiers (with `Pruned so far:` necessary-condition notes), dead ends / saturated translation basins, and a mandatory **Superseded & Retired Formulations** 1-line archive (§5).
- **`auto_notes/`** — focused, atomic-question Markdown working notes (`~1,200–2,000` words, natural `14–22` KB with rendered LaTeX, 1 plain intuition sentence per new definition, and unpacked modular proof steps), one per investigated question, engine lemma, or counterexample, each ending with a Python-managed 4-axis Referee Verdict (omitting wrapper boilerplate automatically on purely classical notes). Unmotivated dead ends (`SLOP_DISCARD`) are deleted automatically, while cited `_tmp_*.py` checks are auto-promoted to `verify_*.py`.
- **`RESULTS.tsv`** — a Python-managed append-only ledger recording every cycle's `YYYY-MM-DD HH:MM` timestamp, target, rigor/clarity/novelty verdicts, note path, and a concise 1–2 sentence takeaway (`≤ 260` chars, including refuted or discarded attempts so later cycles never retry them).
- **`SESSION_BRIEF.md`** *(≤ ~1,100 words / ≤ 160 lines, human-facing, with past briefs archived and link-depth-adjusted automatically in `auto_notes/briefs/`)* — written in a clean paper Abstract / Introduction / Discussion register with rendered LaTeX: opens with a 3–5 sentence **Executive Summary** (`≤ 120` words, naming central external precursors in Sentence 1), displays the self-contained definition, theorem, or correspondence directly in Section 1, ranks results via **3-Tier Editorial Triage**, lists any paywalled **`Requested PDFs`**, and offers three pruned single-tension next options with a copy-paste quick-queue line.
- **`IDEA_BACKLOG.md`** *(≤ ~1,200 words)* — a persistent parking lot selectively harvested from surviving chat-sparring leads at Step 0 and automatically updated from `PI Critic` / `Referee` `deferred_leads` and session wrap-up so unchosen options (`B`, `C`) and sibling theorems never disappear.
- **`CONCEPT_GUIDE.md`** *(human-facing only)* — a living glossary and Q&A harvested automatically from clarifying questions you ask between runs (skipped by routine cycle agents so it adds zero context bloat during overnight runs).
- **`references/LITERATURE.md`** *(shared at repo root, paired with `references/notes/<Author_Year>*.md`, `references/LITERATURE_ARCHIVE.md`, and `references/*.pdf`)* — a compact `< 42` KB index (`≤ 250` chars/entry, distinguishing `[VERBATIM TEX]` / `[VERBATIM PDF]` from `[WEB / ABSTRACT ONLY — UNVERIFIED]`) with **Paywalled / Institutional-Access PDFs Only** at the top, backed by pure-stdlib Python arXiv `/e-print/` LaTeX flattening and `0`-token regex theorem outlines so agents read exact 60-line `.tex` slices instead of 100k-token raw binary PDFs.

Distilling settled working notes into a polished paper is deliberately left as a separate stage once the mathematics is solid.

### Adapting `rules/AGENTS.md` to Your Own Taste
`rules/AGENTS.md` is the global research manifesto that shapes how agents prove, critique, and summarize. Right now it reflects the author's own preferences and field (locale theory, category theory, and quantum foundations; paper-introduction mathematical exposition style with inline-bound notation and glossed conditions; classical logic allowed by default with a core-first preference; no Lean formalization in this loop; workspace-only stdlib Python finite counterexample checks targeting < 10s with a 60s hard cap; portable relative links in notes and clickable `file:///` links in chat). If you try this harness yourself, edit `rules/AGENTS.md`—or just tell your Antigravity agent how you like to work and ask it to rewrite `rules/AGENTS.md` to match your own field and mathematical taste.

### Design Inspirations & Credits
Several mechanisms in Machina Ponens adapt ideas from classical automated mathematical discovery, philosophy of mathematics, and recent multi-agent research architectures to open-ended conceptual pure mathematics:
- **Simon Colton's `HR` system** (*Automated Theory Formation in Pure Mathematics*, Springer, 2002) — empirical non-equivalence / separating-witness filtering (requiring new candidate definitions to separate concrete test prototypes rather than re-labeling an existing partition) and deductive-fertility criteria.
- **Imre Lakatos** (*Proofs and Refutations*, 1976), **Alison Pease & Simon Colton** (computational Lakatosian dialogue), and **Alan Bundy et al.** (*ABC / Conceptual Reformation*) — proof- and obstruction-generated concept invention (extracting organizing concepts from exact failed proof bottlenecks rather than ad-hoc "monster-barring" hypothesis tacking) alongside representational desugaring.
- **`DreamCoder`** (Ellis et al., *PLDI* 2021) and **Freedman et al.** (*"Compression Is All You Need: Modeling Mathematics"*, 2026) — evaluating new abstractions by genuine proof and statement compression, motivating our functorial-peeling distinction between load-bearing bridges (`NONTRIVIAL_BRIDGE`) and decorative conservative wrappers (`TRIVIAL_REPACKAGING`).
- **Google `AI Co-Scientist`** (Gottweis et al., 2025) and **`ScientistTwo`** (`arXiv:2609.19644`) — tournament and meta-review loops, freezing saturated local basins so unattended runs pivot onto new frontiers instead of stalling, and literature-limitation / statement–proof integrity checks.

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
Antigravity live-reloads global plugins automatically — once cloned or pulled, `machina-ponens` (`/machina-ponens`, `/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, `/mp-unify`, `/mp-audit`, and `rules/AGENTS.md`) is active immediately across every project on this machine.

### 4. Machine-Local Prerequisites (One-Time Check on a New Machine)
1. **Antigravity Permissions:** In **Settings → General → Permissions → This computer**, ensure it is set to **`Auto`** or **`Default`** (not `Request Review`, which auto-denies commands during unattended workflow cycles).
2. **Keep Awake (for multi-hour or overnight runs):** Enable **Keep computer awake** and **Run in background** in Antigravity App Settings (and configure OS sleep/update settings for overnight runs).
3. **Python 3.8+ (recommended Python 3.13):** Needed on `PATH` for behind-the-scenes finite counterexample checks (Antigravity's `run_workflow` runtime also expects Python 3.8+):
   - Windows: `winget install -e --id Python.Python.3.13`
   - macOS: `brew install python@3.13`
   - Linux: install `python3` via your system package manager.
4. **Verify Plugin Discovery:** Confirm `machina-ponens` appears enabled in Antigravity Customizations (slash commands: `/machina-ponens`, `/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, `/mp-unify`, `/mp-audit`; rule: `rules/AGENTS.md`).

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
