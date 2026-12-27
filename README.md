# Machina Ponens

> *Māchina pōnēns* — "the machine that affirms" (cf. *modus ponens*).

**Machina Ponens** (`v0.5.1`) is an Antigravity plugin for **open-ended pure-mathematics research**. Left to themselves over long sessions, language models tend to lose the thread, talk themselves into premature definitions, or pile up pages of technically valid but unilluminating lemmas ("math slop") and decorative categorical wrappers around known results.

Machina Ponens structures multi-hour and overnight runs as a sequence of fresh-context research cycles so context never rots. In each cycle, competing agents probe small examples in Python and pitch directions — a direct prover, a hostile skeptic trying to refute the conjecture or collapse it to simpler classical math, and a unifier looking to compress earlier proofs. A virtual PI checks the literature (pulling arXiv LaTeX sources directly) and picks a single theorem to attack, the winning explorer writes one focused working note, and a cold referee tries to break the proof before anything is kept. Along the way, unification and campaign-referee passes step back to simplify definitions, retire superseded ideas, and leave a readable session brief while keeping your actual `.tex` manuscripts strictly read-only.

*Vibe coded with Gemini 4 Neon.*

---

## Commands

Open any mathematics repository in Antigravity and run:

- **`/machina-ponens`** — Interactive launcher with menus for track, mode, duration, and direction (add `go` to launch with defaults).
- **`/mp-day`** / **`/mp-overnight`** — 4-hour daytime or 8-hour overnight balanced research run.
- **`/mp-explore`** / **`/mp-deepen`** — 4-hour open exploration (converses, separating examples, new concepts) or focused gap-closing on hard proofs.
- **`/mp-unify`** — Step back and factor recent notes into a single cleaner lemma, definition, or weaker ambient setting.
- **`/mp-audit`** — Falsification-first audit of a working `.tex` draft against small counterexamples (100% read-only on `.tex`).
- **`/mp-critique`** — Quick (~15 min) cold referee audit asking candidly whether the current machinery is earning its keep.
- **`/mp-spar`** — Interactive Socratic sparring between runs to test definitions, check finite examples live, and refine framing.
- **`/mp-draft`** — Export a single verified theorem, lemma, or definition as a clean, style-linted `<= 150`-line LaTeX snippet under `auto_notes/manuscript_staging/` without touching your protected `.tex` files.

You can append natural overrides to any preset (for example, `/mp-overnight Option B`, `/mp-day track: algebra`, or `/mp-unify 1 pass`). While a run is underway, each completed pass posts a short rendered-LaTeX update in chat, and any steering remarks you send are picked up between cycles.

---

## How a Project Is Organized

All state lives as plain Markdown, TSV, and Python files inside your math repository (either at the root, or isolated per topic under `auto_notes/tracks/<track>/` in multi-strand repos):

- **`PROJECT_CHARTER.md`** *(+ optional `TRACK_CHARTER.md`)* — The core question, known baseline, protected `.tex` file map, and your standing mathematical steers.
- **`RESEARCH_STATE.md`** — Compact living map of the active provisional working definition, verified results, open frontiers, dead ends, and retired formulations.
- **`auto_notes/`** — Self-contained working notes (written as structured working memory for downstream agents) alongside Python counterexample and regression scripts in `checks/`.
- **`SESSION_BRIEF.md`** & **`REFEREE_AUDIT.md`** — Human-readable paper-style summaries, honest machinery critiques, fragile-seams checklists, and ranked next steps.
- **`IDEA_BACKLOG.md`** & **`CONCEPT_GUIDE.md`** — Parking lot for side leads/conjectures and a living human-facing guide (`§1` synced on spine revisions; `§2` Q&A archive).
- **`references/`** — Compact literature index (`LITERATURE.md`), cached theorem outlines (`notes/`), and local PDFs.

### Tailoring `rules/AGENTS.md`

`rules/AGENTS.md` holds the mathematical taste rules that guide every agent (currently tuned toward algebra, topology/locale theory, mathematical physics, and classical-first rigor without Lean formalization). Edit `rules/AGENTS.md` — or ask Antigravity to adapt it — to fit your own area and style.

### Design Inspirations

- **Simon Colton's `HR`** (*Automated Theory Formation in Pure Mathematics*, 2002) — separating-witness checks so new definitions earn their keep empirically.
- **Imre Lakatos** (*Proofs and Refutations*, 1976) & **Alan Bundy et al.** — proof- and obstruction-generated concepts rather than ad-hoc hypothesis patching.
- **`DreamCoder`** (Ellis et al., 2021) & **Freedman et al.** (2026) — judging abstractions by genuine proof and statement compression.
- **`AI Co-Scientist`** (Gottweis et al., 2025) & **`ScientistTwo`** (2026) — adversarial tournament/referee loops and freezing exhausted search basins.

---

## Installation & Updating

Antigravity automatically discovers global plugins placed under `~/.gemini/config/plugins/machina-ponens`:

```bash
# macOS / Linux install
git clone https://github.com/nestamatician/machina-ponens.git ~/.gemini/config/plugins/machina-ponens

# Update
git -C ~/.gemini/config/plugins/machina-ponens pull --ff-only
```

```powershell
# Windows (PowerShell) install
git clone https://github.com/nestamatician/machina-ponens.git "$HOME\.gemini\config\plugins\machina-ponens"

# Update
git -C "$HOME\.gemini\config\plugins\machina-ponens" pull --ff-only
```

**Prerequisites:** Python 3.8+ on `PATH`, Antigravity computer permissions set to **`Auto`** or **`Default`**, and **Keep computer awake / Run in background** enabled for unattended runs.
