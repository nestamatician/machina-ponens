# Cached Literature Index (`references/LITERATURE.md`)

> **Keep this top-level index compact (`< 42` KB; older verbose entries automatically roll over into `references/LITERATURE_ARCHIVE.md`) so every fresh cycle reads it without hitting the 46 KB `read_file` cliff!**
> - **Persistent `.tex` outlines & slices first (`v0.5.0`):** `cycle_workflow.py` auto-fetches open-access `arXiv` sources (including via `export.arxiv.org` XML API author/title resolution), flattens `\input`/`\subfile`/`\import` bundles into persistent gitignored `references/arxiv_tex/<id>_flat.tex`, and saves permanent `<= 24` KB theorem outlines in `references/notes/<Stem>_outline.md` (plus `references/notes/<Stem>_local_outline.md` for Charter §3 `.tex` drafts).
> - Read `references/notes/*_outline.md` and targeted `StartLine`–`EndLine` slices of `references/arxiv_tex/*_flat.tex` **first**. Call `read_file` directly on a raw `references/*.pdf` file **only** when no `.tex` source or `references/notes/` digest exists **and** the PDF is `<= 2.5` MB (`<= ~30` pages; never shell out to `pypdf`/`fitz`/`pdftotext`), immediately caching a `15`-line theorem/hypothesis digest in `references/notes/<Author_Year>.md`.
> - Tag every entry honestly as **`[VERBATIM TEX]`** / **`[VERBATIM PDF]`** or **`[WEB / ABSTRACT ONLY — UNVERIFIED]`** (never treat unverified abstract summaries or web-search syntheses as project dogma!).

## 1. Paywalled / Institutional-Access PDFs Only (Free arXiv Preprints Are Fetched Automatically)

<!-- Keep unchecked paywalled/non-arXiv requests right at the TOP so they are never truncated!
     NEVER list free arXiv preprints here — `cycle_workflow.py` sweeps free `arXiv:` bullets out of §1 automatically and syncs paywalled `SESSION_BRIEF.md` §4 requests here.
- [ ] **Author (Year), *Title*** (Journal/DOI — paywalled) — *Why needed:* ...
-->

## 2. Compact Cached Papers Index (1 Line `<= 250` Chars per Paper)

<!-- Format: - **Author (Year)**, *Short Title* (`arXiv:...` / `DOI:...` | outline/audit: [notes/Author_Year_outline.md](notes/Author_Year_outline.md)) — `[VERBATIM TEX]` / `[VERBATIM PDF]` / `[WEB / ABSTRACT ONLY — UNVERIFIED]`: 1-sentence key theorem & exact delta to our project. -->
