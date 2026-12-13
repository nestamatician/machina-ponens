# Project Charter: <Project Title>

## 1. Overarching Mathematical Vision & Novelty Frontier
<!-- 4-8 lines in paper-introduction style: What is the central question, what is already known, and what genuinely original concept/theorem are we aiming for? -->
- **Core question:** ...
- **Known baseline (do NOT spend cycles trivially re-translating):** <!-- Name the 2-3 closest foundational papers (Author Year) and what they already settle once functorial wrappers are peeled off. --> ...
- **Original frontier (what counts as a genuine breakthrough here vs. technical bloat):** <!-- What new concept, nontrivial bridge between independent structures, strict hypothesis drop, separating witness, or theorem beyond prior art do we want to discover? --> ...

## 2. Logical & Mathematical Conventions
- **Primary setting & logic (core-first):** Classical mathematics (ZFC) in the primary canonical setting first *(override here ONLY if this project specifically requires constructive / topos-valid / point-free proofs or synthetic generality upfront)*.
- **Canonical ambient objects & standing notation (rendered LaTeX):**
  - ...
- **Key organizing notions & concrete sanity-check prototypes:**
  - Organizing notions (new or from literature): ...
  - Standard concrete test bank (e.g., terminal/empty locale, $2$-element Boolean algebra, Sierpiński space, finite posets, $M_2(\mathbb{C})$, $1+1$ Minkowski $\mathbb{R}^{1,1}$): ...

## 3. Protected Manuscripts & File Map
> **Rule:** All `.tex` files listed below are **READ-ONLY** during autonomous `research-cycle` runs unless the user explicitly asks to edit or promote verified results. Never read massive `.tex` files wholesale — read targeted sections/line ranges using this map. Inside all committed Markdown files, use **portable file-relative forward-slash links** (never `file:///` or OS-absolute paths).

| Relative Path | Role | Status | Where key definitions / results live |
| :--- | :--- | :--- | :--- |
| `<path/to/draft.tex>` | Curated draft / working manuscript | Protected (read-only) | Sections / line ranges |
| `references/` | Background papers (`*.pdf`, `LITERATURE.md`, `notes/*.md`) | Reference / cache | Read PDFs natively via `read_file` |
| `auto_notes/` | Modular autonomous working notes (`.md`) | Editable | Agent-maintained |

## 4. Scope Boundaries & Known Red Herrings
- **Out of scope for now (avoid premature generality):** ...
- **Approaches already tried / rejected:** ...

## 5. Git Sync Settings
- **Auto-push on session end:** no *(set to `yes` for private solo repos to run a plain fast-forward `git push` once after committing `SESSION_BRIEF.md`; `TRACK_CHARTER.md` can override per track)*

## 6. Standing User Steers & Framing
- *(Mid-run user taste rules, notation conventions, conceptual framings, and standing constraints are appended here immediately so every fresh cycle and future chat inherits them on Turn 1.)*
