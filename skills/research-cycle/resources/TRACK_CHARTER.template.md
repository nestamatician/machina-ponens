# Track Charter: <Track Name>

> Specializes and overrides root `PROJECT_CHARTER.md` for this specific research strand (`auto_notes/tracks/<track>/`). Inside all committed Markdown files, use **portable file-relative forward-slash links** (never `file:///` or OS-absolute paths).

## 1. Strand Vision & Novelty Frontier
<!-- 4-8 lines in paper-introduction style: Pose ONE clean mathematical tension, converse, reconstruction, or unification question (never "Lift Paper X" or multi-question conjunctions). -->
- **Core question & target paper story:** ...
- **Known baseline (do NOT spend cycles trivially re-translating):** <!-- Name the 2-3 closest prior papers (Author Year) plus forward citations (Year+1 -> present) and what they already prove once conservative wrappers are peeled off. --> ...
- **Original frontier (target unifying concept, classical converse, or separating witness):** ...

## 2. Strand-Specific Conventions & Concrete Test Prototypes
- **Primary foundation:** inherit *(inherits from `PROJECT_CHARTER.md`; override with `classical (ZFC)` or `constructive (IZF / elementary topos)` only when this track specifically differs)*.
- **Spine archetype:** inherit *(inherits from `PROJECT_CHARTER.md`; set to `axiomatic_framework` when characterizing an axiom class via Objects/Morphisms/Products/Universal Property, OR `concrete_object_program` when studying one concrete object/functor without fabricated post-hoc axiom wrappers)*.
- **Canonical ambient object(s) & standing notation (paper-introduction style, rendered LaTeX):**
  - ...
- **Two-Sided Concrete Prototypes for this strand (mirror in `checks/testbed.py`, importing `stdlib_discovery_primitives` directly):**
  - *Side A (Symmetry-broken non-degenerate inhabitants & false-positive traps):* classical baseline + non-Boolean/non-spatial/rank-$\ge 2$ inhabitant + false-positive trap (empty/$\mathbf{2}$/rank-1 toys do not count).
  - *Side B (Morphisms, products & scaling checks against Finite-Example Collapse Fallacy):* test $p$-morphisms/naturality, binary/monoidal products (height jumps), and infinite scaling before declaring any structure collapsed.

## 3. Strand File Map (Protected `.tex` Files & Key Inputs)
> All `.tex` files remain **READ-ONLY** during autonomous runs (including `/mp-audit` and `/mp-critique`; `/mp-draft` writes strictly to `auto_notes/manuscript_staging/`). Tag every local `.tex` manuscript explicitly as **`[HUMAN-VETTED]`** or **`[UNVETTED DRAFT — AUDIT FROM SCRATCH]`** so startup auto-outlining (`references/notes/*_local_outline.md`) and `AUDIT_LEDGER.tsv` tracking activate cleanly.

| Relative Path | Role | Verification Status (`[HUMAN-VETTED]` / `[UNVETTED DRAFT — AUDIT FROM SCRATCH]`) | Where key definitions / results live |
| :--- | :--- | :--- | :--- |
| `../../../<path.tex>` | Protected manuscript/draft | `[UNVETTED DRAFT — AUDIT FROM SCRATCH]` (Read-only) | Key sections / line ranges |
| `../../../references/LITERATURE.md` | Shared compact literature index | Reference / cache | Check `references/notes/*_outline.md` & `references/arxiv_tex/*_flat.tex` slices before web searches |

## 4. Strand Boundaries, Spatiality Ceilings & Known Red Herrings
- **Out of scope / forbidden primitives:** ...
- **Pre-flight spatiality / conservativity pincer & approaches already rejected:** ...

## 5. Track Git Sync & Quota Override
- **Auto-push on session end:** inherit *(inherit from `PROJECT_CHARTER.md`, or explicitly override with `yes` / `no` for this track)*
- **On low model quota:** inherit *(inherit from `PROJECT_CHARTER.md`, or explicitly override with `wrap_up` / `switch_model`)*

## 6. Standing User Steers & Framing (100% Human / `/mp-spar` Owned)
- *(Mid-run user taste rules, notation conventions, conceptual framings, and standing constraints for this track are appended here immediately so every fresh cycle and future chat inherits them on Turn 1. Autonomous cycle agents NEVER mutate this section; autonomous hypothesis refutations are logged under `RESEARCH_STATE.md` §4.)*
- *(Prefix architectural pivots or verified hypothesis updates with `[YYYY-MM-DD — SUPERSEDES]` so older conflicting steers collapse cleanly; optional note byte cap `Working note budget: <= 32 KB`.)*
