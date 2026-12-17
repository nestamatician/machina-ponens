# Cached Literature Index (`references/LITERATURE.md`)

> **Keep this top-level index compact (`< 42` KB; older verbose entries automatically roll over into `references/LITERATURE_ARCHIVE.md`) so every fresh cycle reads it without hitting the 46 KB `read_file` cliff!**
> - **Digest & `.tex` slices first:** Read `references/notes/<Author_Year>*.md` theorem outlines/digests and flattened `{checks_dir}/_tmp_arxiv_*_flat.tex` `StartLine`–`EndLine` slices **first**. Only call `read_file` directly on a raw `references/*.pdf` file when no `.tex` source or `references/notes/` digest exists **and** the PDF is `<= 2.5` MB (`<= ~30` pages; never shell out to `pypdf`/`fitz`/`pdftotext`), immediately caching a `15`-line theorem/hypothesis digest in `references/notes/<Author_Year>.md` so raw binary PDFs are never re-read across cycles.
> - Store detailed verbatim theorem/definition audits and Python-extracted arXiv `.tex` outlines in **`references/notes/<Author_Year>.md`** / **`references/notes/<Author_Year>_outline.md`** using portable file-relative forward-slash links (`notes/Author_Year.md`).
> - Tag every entry honestly as **`[VERBATIM PDF]`** / **`[VERBATIM TEX]`** or **`[WEB / ABSTRACT ONLY — UNVERIFIED]`** (never treat unverified abstract summaries as project dogma!).

## 1. Paywalled / Institutional-Access PDFs Only (Free arXiv Preprints Are Fetched Automatically)

<!-- Keep unchecked paywalled/non-arXiv requests right at the TOP so they are never truncated! Mirror active paywalled requests in SESSION_BRIEF.md:
- [ ] **Author (Year), *Title*** (Journal/DOI — paywalled) — *Why needed:* ...
-->

## 2. Compact Cached Papers Index (1 Line `<= 250` Chars per Paper)

<!-- Format: - **Author (Year)**, *Short Title* (`arXiv:...` / `DOI:...` | outline/audit: [notes/Author_Year_outline.md](notes/Author_Year_outline.md)) — `[VERBATIM TEX]` / `[VERBATIM PDF]` / `[WEB / ABSTRACT ONLY — UNVERIFIED]`: 1-sentence key theorem & exact delta to our project. -->
