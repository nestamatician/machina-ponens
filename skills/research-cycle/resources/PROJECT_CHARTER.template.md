# Project Charter: <Project Title>

## 1. Overarching Mathematical Vision & Novelty Frontier
<!-- 4-8 lines in paper-introduction style: What is the central question, what is already known, and what genuinely original concept/theorem are we aiming for? Pose single unresolved mathematical tensions (never "Lift Paper X" or 3-part Question 1/2/3 bundles). -->
- **Core question:** ...
- **Known baseline (do NOT spend cycles trivially re-translating):** <!-- Name the 2-3 closest foundational papers (Author Year) plus recent follow-ups (Year+1 -> present) and what they already settle once functorial wrappers are peeled off. --> ...
- **Original frontier (what counts as genuine progress vs. technical bloat):** <!-- What single unifying concept, classical converse, nontrivial bridge, strict hypothesis drop, or classical-input separating witness do we aim to discover? --> ...

## 2. Logical & Mathematical Conventions
- **Primary foundation:** classical (ZFC) *(set to `constructive (IZF / elementary topos)` ONLY if constructivity or point-free validity itself is a primary research goal; `TRACK_CHARTER.md` may override per track via `inherit` / explicit value)*.
- **Canonical ambient objects & standing notation (rendered LaTeX):**
  - ...
- **Key organizing notions & concrete sanity-check prototypes:**
  - Organizing notions (new or from literature): ...
  - Standard concrete test bank (e.g., $1+1$ Minkowski $\mathbb{R}^{1,1}$, $[0,1]$ with Lebesgue measure, $S^1$, finite posets, $M_2(\mathbb{C})$): ...

## 3. Protected Manuscripts & File Map
> **Rule:** All `.tex` files listed below are **READ-ONLY** during autonomous `research-cycle` runs unless the user explicitly asks to edit or promote verified results (and never describe any `.tex` draft as "submission-ready" unless tagged `[HUMAN-VETTED]` here). Never read massive `.tex` files wholesale — read targeted sections/line ranges using this map. Inside all committed Markdown files, use **portable file-relative forward-slash links** (never `file:///` or OS-absolute paths).

| Relative Path | Role | Status | Where key definitions / results live |
| :--- | :--- | :--- | :--- |
| `<path/to/draft.tex>` | Working manuscript / draft | Protected (read-only) | Sections / line ranges |
| `references/` | Background papers (`LITERATURE.md`, `notes/*.md`, `*.pdf`) | Reference / cache | Read `references/notes/*.md` & `.tex` slices first (`read_file` on raw `.pdf` only if `<= 2.5` MB & unindexed, caching a 15-line digest) |
| `auto_notes/` | Atomic single-question working notes (`~14–22` KB `.md`) | Editable | Agent-maintained |

## 4. Scope Boundaries, Spatiality Ceilings & Known Red Herrings
- **Out of scope / forbidden primitives (avoid premature generality & silent drift):** ...
- **Pre-flight conservativity / spatiality ceilings & approaches already rejected:** ...

## 5. Git Sync & Quota Settings
- **Auto-push on session end:** no *(set to `yes` for private solo repos to run a plain fast-forward `git push` once after committing `SESSION_BRIEF.md`; `TRACK_CHARTER.md` can override per track)*
- **On low model quota:** wrap_up *(default `wrap_up` stays pinned to the user's selected model tier and runs clean `synthesize_only: true` brief wrap-up when remaining quota drops to `<= 5%`; set to `switch_model` to opt into cross-model `swarm` failover)*

## 6. Standing User Steers & Framing
- *(Mid-run user taste rules, notation conventions, conceptual framings, and standing constraints are appended here immediately so every fresh cycle and future chat inherits them on Turn 1.)*
