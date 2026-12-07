# Project Charter: <Project Title>

## 1. Overarching Mathematical Vision
<!-- 3-6 lines: What is the central question or conceptual unification this project aims to achieve? -->
- Core question: ...
- What counts as genuine progress here (as opposed to technical bloat): ...

## 2. Logical & Mathematical Conventions
- **Logic / Foundations:** Classical mathematics allowed by default *(change here ONLY if this project specifically requires constructive / topos-valid / point-free proofs)*.
- **Notation & standing conventions:**
  - ...
- **Key organizing notions & recurring toy test cases:**
  - Organizing notions (new or from literature): ...
  - Standard sanity-check toy models (e.g., terminal/empty locale, $2$-element Boolean algebra, Sierpinski space, finite posets, $M_2(\mathbb{C})$): ...

## 3. Protected Manuscripts & File Map
> **Rule:** All `.tex` files listed below are **READ-ONLY** during autonomous `research-cycle` runs unless the user explicitly asks to edit or promote verified results. Never read massive `.tex` files wholesale — read targeted sections/line ranges using this map.

| File | Role | Status | Where key definitions / results live |
| :--- | :--- | :--- | :--- |
| `<path/to/draft.tex>` | Curated draft / working manuscript | Protected (read-only) | Sections / line ranges |
| `references/` | Background papers (PDFs) | Reference only | Key citations |
| `auto_notes/` | Modular autonomous working notes (`.md`) | Editable | Agent-maintained |

## 4. Scope Boundaries & Known Red Herrings
- **Out of scope for now:** ...
- **Approaches already tried / rejected:** ...

## 5. Git Sync & Standing User Steers
- **Auto-push on session end:** no *(set to `yes` for private solo repos to run a plain fast-forward `git push` once after committing `SESSION_BRIEF.md`; `TRACK_CHARTER.md` can override per track)*
- **Standing user steers & framing:**
  - *(Mid-run user taste rules, conceptual framings, and standing constraints are appended here immediately so every fresh cycle and future chat inherits them.)*
