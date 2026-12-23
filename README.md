# Machina Ponens

> *Māchina pōnēns* — "the machine that affirms" (cf. *modus ponens*).

**Machina Ponens** (`v0.5.0`) is an Antigravity harness built specifically for **open-ended conceptual pure mathematics and theory-building**—running multi-hour or overnight sessions through repeated cycles to discover unifying definitions, classical converses, downward-simplified ambient structures, weakest hypotheses, and sharp obstructions without accumulating "math slop", premature `"LOCKED"` dogma, or decorative wrapper ports. Each `v0.5.0` cycle runs a **4-stage stateful Virtual-PI sparring loop** paired with thin-pointer 1-cycle handoffs (`<= 1,200` B return payload + `< 80` B `resume_session` continuation keeping `.session_state.json` authoritative on disk so host quota alerts and user steers are caught cleanly between cycles, plus rolling dynamic `median(last_4_passes) + est_wrapup_min` margins): Python pre-inlines a `<= 44` KB Track-first & `§6`-first Charter + `RESEARCH_STATE.md` bundle (guaranteeing a `>= 16` KB floor for `RESEARCH_STATE.md` and compact Charter §3 File Map), stateful Explorers run fast `< 5s` discovery-first Python probes (sharing a Referee-vetted executable `checks/testbed.py` regression gate + stdlib discovery primitives for exact `Fraction` simplex/Farkas, $\mathbb{Q}(\sqrt{d})$, poset closure quotients, orbit-quotient LPs, and RK4 slopes) and pitch single-question plans in memory, a dedicated **Virtual PI Critic** falsifies the single finalist using **two-sided bibliographic `search_web` queries** (banning both Boolean `OR` chains and `Yes/No` truth questions) plus **`export.arxiv.org`-verified persistent `.tex` flattening and balanced-brace/`revtex4` theorem outlines (`<= 24` KB)** and issues a mechanically capped **`<= 120`-word 1-theorem contract** (`<= 2` falsification pushbacks), the winning Explorer writes **one** Gemini-first structured working note (`~1,200–2,000` words, `< 25.5` KB pre-footer / `28` KB post-footer, gated by a word/paragraph/footer-aware structure analyzer with zero `360`-line cliffs, `[Ambient | Foundation | Frozen-Quantifiers]` headers, `[PROVED HERE]` / `[CITES: Author Year]` markers, and 1-step-per-line derivations), and a **Strictly Read-Only Cold Hostile Referee** (`sha256` draft-locked!) audits the proof—triggering surgical hot-cache **`MINOR_ERRATA`** (`>= 10m` left) or **`GAP`** (`>= 20m` left) rebuttals, executing `python {notes_dir}/checks/testbed.py` on spine updates, and unconditionally writing one authoritative **`## Audit & Verification Footer`** with post-clamp verdicts while keeping **`### Active Working Spine (Provisional — Open to Falsification)`** strictly within anti-gaming caps in `RESEARCH_STATE.md`.

In **tournament mode**, Angles 1 (**Direct Classical-First Prover**) and 2 (**Hostile Skeptic & 6-Line Classical Reducer**, balanced against skeptic ruts and empowered to win via counterexamples or classical reductions) collide head-on on the cycle's focal target, while Angle 3 (**Unchained Proof-Reading Unifier**, backed by Galois-Wrapper Cooldown and rotating method priors) factors repeated arguments across recent proofs into one common engine lemma or strictly weaker ambient structure. Dedicated **Engine-Lemma Subtractive Unification passes** (resetting `notes_since_last_unify` strictly on verified `CRISP` unification passes, capped at a hard 5-pass ceiling, plus Late-Campaign Carbon Unification Harvest on **Gemini 4 Carbon High** with Turn-1 tool-first guards and minute-15 checkpointing) compress multi-clause lists and retire genuinely pre-existing §1–§2 formulations into §5. Periodic and on-demand **Cold Senior Campaign Referee** audits (`/mp-critique`) cross-check Charter `.tex` files, run hostile Python probes, test Axiom Independence, issue a **4-Bucket Anti-Sycophancy Machinery Necessity Verdict**, and write `REFEREE_AUDIT.md` with spine-reopen or drift-freeze authority. Sessions wrap up with a delta-only **Cold Prior-Art Auditor** (deterministically syncing novelty demotions across `RESEARCH_STATE.md` §2, `RESULTS.tsv`, and the kept note footer) and synthesize a pure tag-free journal-prose **`SESSION_BRIEF.md`** featuring Ground-Up Same-Input Baseline exposition, 3-Tier Editorial Triage, and a mandatory **`Fragile Seams, Hidden Assumptions & Human Verification Checklist`**.

*Vibe coded with Gemini 4 Neon.*

---

## Quick Start

1. **Interactive setup (`/machina-ponens`):** Open any math project in Antigravity and type **`/machina-ponens`** *(or `Initialise machina ponens`)*. It presents a mandatory track picker when multiple tracks exist, prints a **6-line Blunt Pre-Launch Feasibility & Machinery Necessity Verdict**, and walks you through clickable menus for **Track**, **Mode** (`Balanced` / `Explore` / `Deepen` / `Unify`), **Strategy** (`Tournament` / `Adaptive` / `Standard`), **Duration**, **Carbon High Escalations**, and **Direction**.
2. **Quick-queue autonomous presets (`/mp-*`):** Type `/mp` in the prompt box and pick a preset (prompts *only* for a clickable track picker if `auto_notes/tracks/*` has tracks and none was named inline; optionally append a focus, `Option B`, `track: <name>`, `adaptive` / `standard`, `carbon: off`, `cycles_per_slice: 2`, or a duration override):
   - **`/mp-day`** — `4h | Balanced | Virtual-PI Tournament | Carbon Moderate (1)`
   - **`/mp-overnight`** — `8h | Balanced | Virtual-PI Tournament | Carbon Moderate (2 + Late-Campaign Harvest)`
   - **`/mp-deepen`** — `4h | Deepen (gap-closing, 4-stage dependency ladders -> unify assembly) | Virtual-PI Tournament | Carbon Moderate (1)`
   - **`/mp-explore`** — `4h | Explore (converses, separating witnesses, rotating method priors) | Virtual-PI Tournament | Carbon Moderate (1)`
   - **`/mp-unify`** — `2.5h (1–2 passes) | Unify (engine-lemma subtractive unification & provisional Active Working Spine) | Carbon Moderate (1)`
   - **`/mp-audit`** — `2.5h (1–2 passes) | Falsification-first read-only .tex manuscript stress-test (local .tex outlines, Verbatim .tex Quote Gate, AUDIT_LEDGER.tsv)`
3. **Between-run critique, Socratic sparring & safe manuscript staging (New in `v0.5.0`):**
   - **`/mp-critique`** — `~15m` Standalone Cold Senior Campaign Referee (read-only on `.tex` & notes, hostile Python probes, Axiom-Independence check, 4-Bucket Machinery Necessity Verdict, `REFEREE_AUDIT.md`)
   - **`/mp-spar`** — Interactive Socratic sparring & devil's-advocate referee (ground-up Same-Input Baseline, live `< 5s` `testbed.py` check before axiom edits, textbook duality & circularity audit, conjecture quarantine, and atomic `RESEARCH_STATE.md` §1 + `CONCEPT_GUIDE.md` + `TRACK_CHARTER.md` §6 spine sync)
   - **`/mp-draft`** — Safe last-mile manuscript staging writing pure tag-free journal `.tex` strictly to `auto_notes/manuscript_staging/<slug>.tex` (keeping all Charter `.tex` files 100% read-only and converting unverified citations into `\todo{Verify ...}`)
4. **Follow along & steer:** After each cycle, the chat posts a single timestamped (`HH:MM`) 3–4 bullet update (`<= 140` words) in pure tag-free paper-introduction prose with rendered LaTeX (`$...$` / `$$...$$`). Verified standing steers are saved immediately into `TRACK_CHARTER.md` §6 (with `[YYYY-MM-DD — SUPERSEDES]` when overriding prior steers), unprobed conjectures are quarantined in `IDEA_BACKLOG.md` as `[HYPOTHESIS TO FALSIFY IN NEXT CYCLE]`, and clarifying Q&A is logged in `CONCEPT_GUIDE.md`.

### How Results, Ideas, and Explanations Are Tracked
Each project (or topic track under `auto_notes/tracks/<track>/`) keeps a compact, structured set of plain Markdown and TSV files using **portable file-relative forward-slash links** (`Windows ↔ Linux/macOS ↔ GitHub/Obsidian`) committed automatically via an explicit track-artifact git allowlist on `main` (with optional per-project/per-track `Auto-push on session end`):
- **`PROJECT_CHARTER.md`** *(+ optional per-track `TRACK_CHARTER.md`)* — overarching mathematical vision, explicit **Primary foundation**, **Known baseline** vs. **Original frontier**, §3 File Map tagging `.tex` files `[HUMAN-VETTED]` vs. `[UNVETTED DRAFT — AUDIT FROM SCRATCH]`, §5 Git Sync & Quota policy, and §6 Standing User Steers (with `[YYYY-MM-DD — SUPERSEDES]` precedence and optional `<= N KB` note budget).
- **`RESEARCH_STATE.md`** *(hard anti-gaming cap `<= 14,000` B / `<= 1,800` words, `>= 16` KB bundle floor)* — features **`### Active Working Spine (Provisional — Open to Falsification)`** (`<= 220` w), `<= 5` individual `[CYCLE-AUXILIARY]` symbols (`<= 2`/row), `<= 8` single-theorem §2 rows (`<= 2` links/row), **`### 2b. Verified Reusable Helper Lemmas`**, Charter-anchored §3 Open Frontiers (`[CLOSED BY C<k>]`), §4 Dead Ends & Obstructions, and §5 Superseded & Retired Formulations (with companion results parked in `COMPANION_PARKING.md`).
- **`auto_notes/`** — atomic-question, Gemini-first structured working notes (`~1,200–2,000` words, `< 25.5` KB pre-footer / `28` KB post-footer) with `[Ambient | Foundation | Frozen-Quantifiers]` headers, `[PROVED HERE]`/`[CITES: Author Year]` provenance markers, 1-step-per-line derivations, and one unconditionally overwritten Python **`## Audit & Verification Footer`**. Backed by `{notes_dir}/checks/testbed.py` (executable regression gate), `verify_*.py` verifiers, and `AUDIT_LEDGER.tsv` for `.tex` manuscript audits.
- **`RESULTS.tsv`** — Python-managed append-only ledger recording every cycle's timestamp, target, rigor/clarity/novelty verdicts (auto-synced with Prior-Art demotions), note path, and takeaway (`<= 260` chars).
- **`REFEREE_AUDIT.md`** — Cold Senior Campaign Referee report containing the 4-Bucket Machinery Necessity Verdict, Axiom-Independence Matrix, Fragile Seams checklist, and campaign vetoes.
- **`SESSION_BRIEF.md`** *(<= ~1,100 words / <= 160 lines, pure tag-free journal prose, archived in `auto_notes/briefs/`)* — opens with a 3–5 sentence Executive Summary + 4-Bucket Machinery Necessity Verdict, displays the Ground-Up Same-Input Baseline & boxed definition/theorem directly in Section 1, ranks results via **3-Tier Editorial Triage**, includes a mandatory **`Fragile Seams, Hidden Assumptions & Human Verification Checklist`**, lists paywalled **`Requested PDFs`** (auto-synced into `LITERATURE.md` §1), and offers three pruned single-tension next options.
- **`IDEA_BACKLOG.md`** *(<= ~1,200 words)* — persistent parking lot with `[OPEN]`, `[HUMAN]`, `[NEXT IN LADDER]`, and `[HYPOTHESIS TO FALSIFY IN NEXT CYCLE]` tags plus automatic archival of `closed_backlog_items`.
- **`CONCEPT_GUIDE.md`** *(human-facing only, pure tag-free prose)* — living glossary and Q&A synced atomically with `/mp-spar` and between-run Q&A (skipped by routine cycle agents).
- **`references/LITERATURE.md`** *(shared at repo root, `< 42` KB)* — backed by `export.arxiv.org` XML API resolution, persistent gitignored `references/arxiv_tex/<id>_flat.tex` flattened bundles (`\input`/`\subfile`/`\import` + balanced multi-line `.sty` macros), and permanent `<= 24` KB balanced-brace/`revtex4` theorem outlines in `references/notes/*_outline.md` (and `*_local_outline.md` for Charter `.tex` drafts).

### Adapting `rules/AGENTS.md` to Your Own Taste
`rules/AGENTS.md` is the global research manifesto that shapes how agents prove, critique, and summarize. Edit `rules/AGENTS.md`—or ask your Antigravity agent to tailor it—to match your own field and mathematical taste.

### Design Inspirations & Credits
Several mechanisms in Machina Ponens adapt ideas from classical automated mathematical discovery, philosophy of mathematics, and recent multi-agent research architectures to open-ended conceptual pure mathematics:
- **Simon Colton's `HR` system** (*Automated Theory Formation in Pure Mathematics*, Springer, 2002) — empirical non-equivalence / separating-witness filtering and deductive-fertility criteria.
- **Imre Lakatos** (*Proofs and Refutations*, 1976), **Alison Pease & Simon Colton**, and **Alan Bundy et al.** (*ABC / Conceptual Reformation*) — proof- and obstruction-generated concept invention alongside representational desugaring.
- **`DreamCoder`** (Ellis et al., *PLDI* 2021) and **Freedman et al.** (*"Compression Is All You Need: Modeling Mathematics"*, 2026) — evaluating abstractions by genuine proof and statement compression.
- **Google `AI Co-Scientist`** (Gottweis et al., 2025) and **`ScientistTwo`** (`arXiv:2609.19644`) — tournament and meta-review loops, freezing saturated local basins, and literature-limitation / statement–proof integrity checks.

---

## Installation & Sync Instructions (For Antigravity Agents or Humans)

> **For an Antigravity agent asked to install, pull, or sync `machina-ponens` on this machine:**
> Antigravity automatically discovers global plugins placed under `~/.gemini/config/plugins/<plugin-name>/` with no manual registration required.

### 1. Target Plugin Directory
* **macOS / Linux:** `~/.gemini/config/plugins/machina-ponens`
* **Windows (PowerShell):** `$HOME\.gemini\config\plugins\machina-ponens`

### 2. First-Time Install (If Directory Does Not Exist Yet)
```bash
git clone https://github.com/nestamatician/machina-ponens.git ~/.gemini/config/plugins/machina-ponens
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
Antigravity live-reloads global plugins automatically — once cloned or pulled, `machina-ponens` (`/machina-ponens`, `/mp-day`, `/mp-overnight`, `/mp-deepen`, `/mp-explore`, `/mp-unify`, `/mp-audit`, `/mp-critique`, `/mp-spar`, `/mp-draft`, and `rules/AGENTS.md`) is active immediately across every project on this machine.

### 4. Machine-Local Prerequisites & Verification Suite
1. **Antigravity Permissions:** In **Settings → General → Permissions → This computer**, set to **`Auto`** or **`Default`**.
2. **Keep Awake:** Enable **Keep computer awake** and **Run in background** for unattended multi-hour runs.
3. **Python 3.8+ (recommended Python 3.13):** Needed on `PATH` for stdlib Python finite counterexample checks, arXiv `.tex` flattening, and the `v0.5.0` invariant test suite (`python -m unittest discover -s tests -v`, `< 2s`, `0` LLM tokens).
4. **Verify Plugin Discovery:** Confirm `machina-ponens` (`v0.5.0`) appears enabled in Antigravity Customizations.

*(Per-project state files live inside each individual math project's git repository and sync automatically when you push/pull that project.)*
