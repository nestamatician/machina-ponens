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
  - Standard concrete test bank (e.g., finite posets, Stone spaces, compact Hausdorff spaces, $L^2([0,1])$, $M_2(\mathbb{C})$): ...

## 3. Protected Manuscripts & File Map
> **Rule:** All `.tex` files listed below are **READ-ONLY** during autonomous runs unless the user explicitly asks to edit or promote results (staged drafts go strictly to `auto_notes/manuscript_staging/` via `/mp-draft`). Tag every working `.tex` file explicitly as **`[HUMAN-VETTED]`** or **`[UNVETTED DRAFT — AUDIT FROM SCRATCH]`** (unvetted drafts are auto-outlined to `references/notes/*_local_outline.md` and tracked in `AUDIT_LEDGER.tsv`; never label an unvetted draft "submission-ready"). Inside all committed Markdown files, use **portable file-relative forward-slash links** (never `file:///` or OS-absolute paths).

| Relative Path | Role | Verification Status (`[HUMAN-VETTED]` / `[UNVETTED DRAFT — AUDIT FROM SCRATCH]`) | Where key definitions / results live |
| :--- | :--- | :--- | :--- |
| `<path/to/draft.tex>` | Working manuscript / draft | `[UNVETTED DRAFT — AUDIT FROM SCRATCH]` (Read-only) | Sections / line ranges |
| `references/` | Background papers (`LITERATURE.md`, `notes/*.md`, `*.pdf`, gitignored `arxiv_tex/`) | Reference / cache | Read `references/notes/*_outline.md` & `references/arxiv_tex/*_flat.tex` slices first (`read_file` on raw `.pdf` only if `<= 2.5` MB & unindexed) |
| `auto_notes/` | Atomic single-question working notes & `checks/testbed.py` | Editable | Agent-maintained (`checks/testbed.py` enforces regression gates) |

## 4. Scope Boundaries, Spatiality Ceilings & Known Red Herrings
- **Out of scope / forbidden primitives (avoid premature generality & silent drift):** ...
- **Pre-flight conservativity / spatiality ceilings & approaches already rejected:** ...

## 5. Git Sync & Quota Settings
- **Auto-push on session end:** no *(set to `yes` for private solo repos to run a plain fast-forward `git push` once after committing `SESSION_BRIEF.md`; `TRACK_CHARTER.md` can override per track)*
- **On low model quota:** wrap_up *(default `wrap_up` stays pinned to the user's selected model tier and runs clean `fast_wrap_up` / `synthesize_only: true` brief wrap-up when remaining quota drops to `<= 5%`; set to `switch_model` to opt into cross-model `swarm` failover)*

## 6. Standing User Steers & Framing
- *(Mid-run user taste rules, notation conventions, conceptual framings, and standing constraints are appended here immediately so every fresh cycle and future chat inherits them on Turn 1.)*
- *(Superseding old steers: prefix decisive architectural pivots with `[YYYY-MM-DD — SUPERSEDES]` so `cycle_workflow.py` collapses superseded older steers cleanly and triggers fresh spine verification.)*
- *(Optional note byte-budget override: e.g., `Working note budget: <= 28 KB` — default `28` KB, floor `18` KB, reserving `2.5` KB for Python's `## Audit & Verification Footer`.)*
