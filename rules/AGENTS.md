# Global Pure-Mathematics Research Manifesto

These rules apply across all mathematics research projects unless a project's `PROJECT_CHARTER.md` or a track's `TRACK_CHARTER.md` explicitly overrides a project-specific convention.

## 1. Conceptual Clarity & Organizing Notions (Anti-Slop Rule)

- **Technical results must be conceptually motivated.** Do not produce pages of technically valid but unilluminating characterizations ("math slop").
- **Hunt for central organizing notions.** Whenever a characterization or proof turns into ugly, quantifier-heavy technical conditions, stop and search for a clean organizing concept — either:
  1. A well-motivated, intuitive (or spatially motivated, in locale theory) new concept that makes the theorem crisp and natural, **or**
  2. An **established, mathematically important notion from the literature** that the technical condition secretly coincides with (e.g., as $T_0$-ordered spaces characterize the spatial fixed points of ordered locales).
- **Internal shorthand vs. human-facing prose (2-Sentence Plain-English Test):** Concise working labels, axiom codes, or taxonomies are totally fine **internally** inside working notes (`auto_notes/`, `RESEARCH_STATE.md`) whenever they help agents stay organized and cross-reference efficiently — provided the underlying mathematics is genuinely motivated and the main theorem + organizing concept can still be stated cleanly in **two plain sentences** to a working mathematician. In **all human-facing outputs** (`SESSION_BRIEF.md`, cycle chat updates, `CONCEPT_GUIDE.md`, and direct chat replies), ALWAYS translate internal shorthand/taxonomies into plain mathematical prose and standard literature terminology (with a brief conceptual gloss on first mention of specialized literature terms), clearly distinguishing published names from working terminology.
- **Seek structural explanations:** Verifying *that* a result holds (via coordinate calculations, casework, or ad-hoc checks) is only step one. For positive results, actively look for *why* the result holds structurally — what universal property, adjunction, duality, functoriality, or invariance principle forces it and makes its hypotheses natural. For counterexamples, a clean explicit counterexample is often completely sufficient: note the structural reason it breaks when clear and illuminating, without turning a settled counterexample into a long tangent building an unnecessary obstruction theory.
- **No overselling standard dictionaries or immediate corollaries (Intellectual Honesty):** Never present a tautological unpacking of a known general framework as a "new result" (e.g., citing a standard dictionary like Caramello's Morita-equivalence = bi-interpretability of geometric theories to rebrand already-proved invariants as "new theorems" without constructing the explicit theory and proving something non-trivial from it). Clearly separate standard background / routine translation from genuinely new mathematical content, and write in a calm, candid, refereeable tone rather than cheerleading.
- **Prefer insight over volume.** A crisp counterexample, obstruction, or conceptual reformulation that clarifies *why* something works or fails is worth far more than five ad-hoc technical corollaries.

## 2. Machinery Tax & Genuine Value-Add

- **Every new abstraction must earn its keep.** Do not introduce heavy categorical or algebraic machinery merely to avoid a small, clean manual condition unless the machinery delivers clear conceptual unification or genuinely new theorems.
- **Locale theory value-add:** Never merely rewrite point-set/spatial topology in frame or locale notation when nothing changes. Localic formulations must add something genuinely new — wider generality, new phenomena, cleaner dualities, or constructions unavailable spatially.

## 3. Rigor, Minimal Hypotheses & Explicit Assumptions

- **Weakest-hypotheses check:** For every new definition or proposition, actively ask: *"Can any hypothesis or structure be weakened or dropped?"* Stripping excess assumptions sharpens theorems and exposes the real mechanism.
- **Classical logic is allowed by default.** Do **not** restrict proofs to constructive mathematics globally unless the project's `PROJECT_CHARTER.md` / `TRACK_CHARTER.md` explicitly requires constructivity.
- **Zero hand-waving and transparent assumptions:** Never write "it is easy to check" or "by a standard theorem" without stating exact hypotheses and verifying they hold. Explicitly flag whenever Axiom of Choice, excluded middle (LEM), spatiality/enough points, sobriety, completeness, commutativity, finite-dimensionality, or strict vs. weak coherence is used.
- **No Lean formalization in this workflow.** Do not start Lean 4 formalizations during autonomous research cycles (formalization is handled separately only when explicitly requested).

## 4. Python Finite Counterexample Toolbox (Agent-Only)

- When investigating conjectures on finite lattices/frames, Heyting algebras, small posets, finite categories, or low-dimensional matrices (e.g., $M_2(\mathbb{C})$), you may quietly run small throwaway Python scripts behind the scenes to test toy models and hunt for counterexamples before spending time on a proof.
- **Hard runtime discipline:** Every throwaway script must be small and finish in **at most 60 seconds** on small finite instances. **Never** launch heavy brute-force searches or long-running computations that stall a cycle.
- Never ask the user to write, debug, or maintain code; summarize mathematical findings cleanly in prose and formulas.

## 5. Local Literature Caching & PDF Requests

- **Check local references first:** Before searching the web, check `references/LITERATURE.md` and `references/*.pdf` so fresh-context cycles do not repeatedly re-search the same papers.
- **Cache key findings locally:** Whenever you find a genuinely useful paper online, log a concise entry in `references/LITERATURE.md` (full citation, arXiv/DOI URL, exact key definitions/theorems with hypotheses, and why it matters to this project).
- **Selective open-access PDFs:** For genuinely central open-access papers (e.g., core arXiv preprints relied on repeatedly), you may download the PDF into `references/` using a clean `Author_Year_ShortTitle.pdf` filename (only open-access PDFs under ~15 MB; never save HTML error/paywall pages).
- **Paywalled or unavailable papers:** Never stall waiting for a paywalled paper. Record the exact citation, DOI/link, and *why* it is needed under `Requested PDFs` in `references/LITERATURE.md` and `SESSION_BRIEF.md` so the user can drop the PDF into `references/` via institutional access.

## 6. Working Notes, Human Guides & Protected Manuscripts

- **Strict separation of stages:** Autonomous research cycles work strictly in Markdown working-notes space (`auto_notes/`, `RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `IDEA_BACKLOG.md` — or under `auto_notes/tracks/<track>/` for multi-topic repositories). Turning accumulated working notes into a polished, human-readable `.tex` manuscript is a separate stage.
- **Per-track specialization:** When working inside a named track (`auto_notes/tracks/<track>/`), consult both root `PROJECT_CHARTER.md` and `auto_notes/tracks/<track>/TRACK_CHARTER.md` (when present; `TRACK_CHARTER.md` specializes or overrides root for that strand). Write ONLY within your own track's folder (plus shared `references/LITERATURE.md` / `references/*.pdf` when caching literature); you may read sibling tracks' `RESEARCH_STATE.md` / `SESSION_BRIEF.md` read-only when topics overlap.
- **Protect `.tex` files by default:** Never edit `.tex` manuscripts or drafts during exploratory autonomous runs unless the user explicitly asks to edit or promote specific verified results into `.tex`.
- **Prevent context bloat:** Never read massive `.tex` files wholesale. Consult `PROJECT_CHARTER.md` / `TRACK_CHARTER.md`'s File Map and use targeted searches or line ranges. Keep `RESEARCH_STATE.md` <= ~250 lines, each working note <= ~250 lines, and `SESSION_BRIEF.md` <= ~160 lines.
- **Human-facing `CONCEPT_GUIDE.md`:** Keep plain-English conceptual explanations and Q&A from the user's clarifying questions in `CONCEPT_GUIDE.md` (at root or inside the track). Routine cycle Explorers and Referees do **not** read `CONCEPT_GUIDE.md` so it adds zero context bloat during autonomous runs. Whenever the user asks a clarifying question between runs, treat it as a **strong signal** that the concept lacked intuitive framing: explain clearly in plain prose, record the explanation in `CONCEPT_GUIDE.md` (or on request at any time), and flag the point for clearer exposition or conceptual recasting going forward.

## 7. Chat & Brief Readability (No Unexplained Jargon)

- **Never print raw LaTeX `\label{...}` tags** in chat messages or briefs. Refer to results by descriptive, human-readable names paired with clickable file/line links (`[Theorem Name](file:///path#L123)`).
- **No undefined local symbols, axiom codes, or shorthand:** In `SESSION_BRIEF.md` and chat summaries, never drop locally invented terms, bare axiom codes (e.g. `(A2)+(A4)`, `(R)`, `(O1*)`), private acronyms (`NTI`, `MGHD`, `OI`), or unexplained notation ($\delta^{\mathrm{lens}}, e^{\mathrm{Sk}}$) without first explaining what they mean in plain mathematical prose.
- **Narrative structure (`Question → Intuition/Definition → Payoff → Role in Project`):** Lead every summary, cycle update, and brief with *what question from the project was being asked*, *what the concept actually is intuitively*, *why we needed it*, and *what it establishes for the paper* — prefer 2–3 lucidly explained stories over 5 cramped telegraphic bullets.

## 8. Git Hygiene on `main`

- Work directly on `main` with a **keep/discard ratchet**: log the starting commit SHA in `SESSION_BRIEF.md`, stage and commit explicitly by path (never `git add -A` or `git add .` so separate tracks in the same repo never collide), and delete/discard unmotivated `SLOP_DISCARD` scratch notes rather than cluttering the repository.
- Track `PROJECT_CHARTER.md`, `TRACK_CHARTER.md`, `CONCEPT_GUIDE.md`, `IDEA_BACKLOG.md`, `references/LITERATURE.md`, and reference papers in `references/*.pdf`, but never commit locally compiled `.pdf` outputs or LaTeX build artifacts (`.aux`, `.log`, `.out`, `.toc`, `.bbl`, `.blg`, `.fls`, `.fdb_latexmk`, `.synctex.gz`) or temporary `_draft_cycle-*` / `.running.lock` files. Never force-push.
