# Track Charter: <Track Name>

> Specializes and overrides root `PROJECT_CHARTER.md` for this specific research strand (`auto_notes/tracks/<track>/`).

## 1. Strand Vision & Why We Care
<!-- 3-6 lines in paper-introduction style: What core question does this strand answer, and what would count as a genuine conceptual breakthrough here (as opposed to a technical tangent)? -->
- Core question: ...
- Why it matters / target paper story: ...

## 2. Strand-Specific Conventions & Toy Test Cases
- **Logic / Foundations:** Inherit from `PROJECT_CHARTER.md` *(or explicitly override here, e.g., constructive/point-free required)*.
- **Standing notation & key definitions (paper-introduction style, rendered LaTeX):**
  - ...
- **Standard sanity-check toy models for this strand:**
  - ...

## 3. Strand File Map (Protected `.tex` Files & Key Inputs)
> All `.tex` files remain **READ-ONLY** during autonomous runs unless the user explicitly asks to edit or promote results.

| Relative Path | Role | Where key definitions / results live |
| :--- | :--- | :--- |
| `<relative/path.tex>` | Protected manuscript/draft | Key sections / line ranges |
| `references/LITERATURE.md` | Shared cached literature digest | Check before web searches |

## 4. Strand Boundaries & Known Red Herrings
- **Out of scope / tangents to avoid:** ...
- **Approaches already tried or rejected:** ...

## 5. Track Git Override & Standing User Steers
- **Auto-push on session end:** inherit *(inherit from `PROJECT_CHARTER.md`, or explicitly override with `yes` / `no` for this track)*
- **Standing user steers & framing:**
  - *(Mid-run user taste rules, conceptual framings, and standing constraints for this track are appended here immediately so every fresh cycle and future chat inherits them.)*
