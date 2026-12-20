# Track Charter: <Track Name>

> Specializes and overrides root `PROJECT_CHARTER.md` for this specific research strand (`auto_notes/tracks/<track>/`). Inside all committed Markdown files, use **portable file-relative forward-slash links** (never `file:///` or OS-absolute paths).

## 1. Strand Vision & Novelty Frontier
<!-- 4-8 lines in paper-introduction style: Pose ONE clean mathematical tension, converse, reconstruction, or unification question (never "Lift Paper X" or multi-question conjunctions). -->
- **Core question & target paper story:** ...
- **Known baseline (do NOT spend cycles trivially re-translating):** <!-- Name the 2-3 closest prior papers (Author Year) plus forward citations (Year+1 -> present) and what they already prove once conservative wrappers are peeled off. --> ...
- **Original frontier (target unifying concept, classical converse, or separating witness):** ...

## 2. Strand-Specific Conventions & Concrete Test Prototypes
- **Primary foundation:** inherit *(inherits from `PROJECT_CHARTER.md`; override with `classical (ZFC)` or `constructive (IZF / elementary topos)` only when this track specifically differs)*.
- **Canonical ambient object(s) & standing notation (paper-introduction style, rendered LaTeX):**
  - ...
- **Concrete sanity-check & separating-witness prototypes for this strand:**
  - ...

## 3. Strand File Map (Protected `.tex` Files & Key Inputs)
> All `.tex` files remain **READ-ONLY** during autonomous runs unless the user explicitly asks to edit or promote results (never label unvetted `.tex` drafts "submission-ready").

| Relative Path | Role | Where key definitions / results live |
| :--- | :--- | :--- |
| `../../../<path.tex>` | Protected manuscript/draft | Key sections / line ranges |
| `../../../references/LITERATURE.md` | Shared compact literature index | Check `references/notes/*.md` & `.tex` outlines before web searches (`read_file` on raw `.pdf` only if `<= 2.5` MB & unindexed, caching a 15-line digest) |

## 4. Strand Boundaries, Spatiality Ceilings & Known Red Herrings
- **Out of scope / forbidden primitives:** ...
- **Pre-flight spatiality / conservativity pincer & approaches already rejected:** ...

## 5. Track Git Sync & Quota Override
- **Auto-push on session end:** inherit *(inherit from `PROJECT_CHARTER.md`, or explicitly override with `yes` / `no` for this track)*
- **On low model quota:** inherit *(inherit from `PROJECT_CHARTER.md`, or explicitly override with `wrap_up` / `switch_model`)*

## 6. Standing User Steers & Framing
- *(Mid-run user taste rules, notation conventions, conceptual framings, and standing constraints for this track are appended here immediately so every fresh cycle and future chat inherits them on Turn 1.)*
