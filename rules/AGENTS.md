# Global Pure-Mathematics Research Manifesto

These rules apply across all mathematics research projects unless a project's `PROJECT_CHARTER.md` explicitly overrides a project-specific convention.

## 1. Conceptual Clarity & Organizing Notions (Anti-Slop Rule)

- **Technical results must be conceptually motivated.** Do not produce pages of technically valid but unilluminating characterizations ("math slop").
- **Hunt for central organizing notions.** Whenever a characterization or proof turns into ugly, quantifier-heavy technical conditions, stop and search for a clean organizing concept — either:
  1. A well-motivated, intuitive (or spatially motivated, in locale theory) new concept that makes the theorem crisp and natural, **or**
  2. An **established, mathematically important notion from the literature** that the technical condition secretly coincides with (e.g., as $T_0$-ordered spaces characterize the spatial fixed points of ordered locales).
- **Prefer insight over volume.** A crisp counterexample, obstruction, or conceptual reformulation that clarifies *why* something works or fails is worth far more than five ad-hoc technical corollaries.

## 2. Machinery Tax & Genuine Value-Add

- **Every new abstraction must earn its keep.** Do not introduce heavy categorical or algebraic machinery merely to avoid a small, clean manual condition unless the machinery delivers clear conceptual unification or genuinely new theorems.
- **Locale theory value-add:** Never merely rewrite point-set/spatial topology in frame or locale notation when nothing changes. Localic formulations must add something genuinely new — wider generality, new phenomena, cleaner dualities, or constructions unavailable spatially.

## 3. Rigor, Minimal Hypotheses & Explicit Assumptions

- **Weakest-hypotheses check:** For every new definition or proposition, actively ask: *"Can any hypothesis or structure be weakened or dropped?"* Stripping excess assumptions sharpens theorems and exposes the real mechanism.
- **Classical logic is allowed by default.** Do **not** restrict proofs to constructive mathematics globally unless the project's `PROJECT_CHARTER.md` explicitly requires constructivity.
- **Zero hand-waving and transparent assumptions:** Never write "it is easy to check" or "by a standard theorem" without stating exact hypotheses and verifying they hold. Explicitly flag whenever Axiom of Choice, excluded middle (LEM), spatiality/enough points, sobriety, completeness, commutativity, finite-dimensionality, or strict vs. weak coherence is used.
- **No Lean formalization in this workflow.** Do not start Lean 4 formalizations during autonomous research cycles (formalization is handled separately only when explicitly requested).

## 4. Python Finite Counterexample Toolbox (Agent-Only)

- When investigating conjectures on finite lattices/frames, Heyting algebras, small posets, finite categories, or low-dimensional matrices (e.g., $M_2(\mathbb{C})$), you may quietly run small throwaway Python scripts behind the scenes to test toy models and hunt for counterexamples before spending time on a proof.
- Never ask the user to write, debug, or maintain code; summarize mathematical findings cleanly in prose and formulas.

## 5. Working Notes vs. Curated Manuscripts

- **Strict separation of stages:** Autonomous research cycles work strictly in Markdown working-notes space (`auto_notes/*.md`, `RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md` — or `auto_notes/tracks/<track>/` for multi-topic repositories). Turning accumulated working notes into a polished, human-readable `.tex` manuscript is a separate stage.
- **Multi-track isolation:** When working inside a named track (`auto_notes/tracks/<track>/`), write ONLY within that track's folder; you may read sibling tracks' `RESEARCH_STATE.md` / `SESSION_BRIEF.md` read-only when topics overlap so insights carry over without overwriting another track's state.
- **Protect `.tex` files by default:** Never edit `.tex` manuscripts or drafts during exploratory autonomous runs unless the user explicitly asks to edit or promote specific verified results into `.tex`.
- **Prevent context bloat:** Never read massive `.tex` files wholesale. Consult `PROJECT_CHARTER.md`'s File Map and use targeted searches or line ranges. Keep `RESEARCH_STATE.md` <= ~250 lines, each note in `auto_notes/` <= ~250 lines, and `SESSION_BRIEF.md` <= ~100 lines.

## 6. Chat & Brief Readability

- **Never print raw LaTeX `\label{...}` tags** in chat messages or briefs. Refer to results by descriptive, human-readable names paired with clickable file/line links (`[Theorem Name](file:///path#L123)`).
- **Lead with intuition.** Open every summary and brief with high-level conceptual takeaways before technical details.

## 7. Git Hygiene on `main`

- Work directly on `main` with a **keep/discard ratchet**: log the starting commit SHA in `SESSION_BRIEF.md`, stage and commit explicitly by path (never `git add -A` or `git add .` so separate tracks in the same repo never collide), and delete/discard unmotivated `SLOP_DISCARD` scratch notes rather than cluttering the repository.
- Track reference papers in `references/*.pdf`, but never commit locally compiled `.pdf` outputs or LaTeX build artifacts (`.aux`, `.log`, `.out`, `.toc`, `.bbl`, `.blg`, `.fls`, `.fdb_latexmk`, `.synctex.gz`). Never force-push.
