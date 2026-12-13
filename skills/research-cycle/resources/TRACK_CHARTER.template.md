# Track Charter: <Track Name>

> Specializes and overrides root `PROJECT_CHARTER.md` for this specific research strand (`auto_notes/tracks/<track>/`). Inside all committed Markdown files, use **portable file-relative forward-slash links** (never `file:///` or OS-absolute paths).

## 1. Strand Vision & Novelty Frontier
<!-- 4-8 lines in paper-introduction style: What core question does this strand answer, what is already known, and what would count as a genuine conceptual breakthrough? -->
- **Core question & target paper story:** ...
- **Known baseline (do NOT spend cycles trivially re-translating):** <!-- Name the 2-3 closest prior papers (Author Year) and what they already prove once conservative wrappers are peeled off. --> ...
- **Original frontier (target new concept, nontrivial bridge, or theorem):** ...

## 2. Strand-Specific Conventions & Concrete Test Prototypes
- **Primary setting & logic (core-first):** Inherit from `PROJECT_CHARTER.md` *(or explicitly override here, e.g., constructive/point-free required)*.
- **Canonical ambient object(s) & standing notation (paper-introduction style, rendered LaTeX):**
  - ...
- **Concrete sanity-check & separating-witness prototypes for this strand:**
  - ...

## 3. Strand File Map (Protected `.tex` Files & Key Inputs)
> All `.tex` files remain **READ-ONLY** during autonomous runs unless the user explicitly asks to edit or promote results.

| Relative Path | Role | Where key definitions / results live |
| :--- | :--- | :--- |
| `../../../<path.tex>` | Protected manuscript/draft | Key sections / line ranges |
| `../../../references/LITERATURE.md` | Shared compact literature index | Check before web searches; read PDFs via `read_file` |

## 4. Strand Boundaries & Known Red Herrings
- **Out of scope / premature generalizations to avoid:** ...
- **Approaches already tried or rejected:** ...

## 5. Track Git Sync Override
- **Auto-push on session end:** inherit *(inherit from `PROJECT_CHARTER.md`, or explicitly override with `yes` / `no` for this track)*

## 6. Standing User Steers & Framing
- *(Mid-run user taste rules, notation conventions, conceptual framings, and standing constraints for this track are appended here immediately so every fresh cycle and future chat inherits them on Turn 1.)*
