"""Deterministic author-voice & anti-slop style linter for Machina Ponens v0.5.1.

Checks staged `.tex` proof snippets and human-facing Markdown (`SESSION_BRIEF.md`,
`CONCEPT_GUIDE.md`) for em-dashes, leaked harness tags, raw `.tex` macros in Markdown,
American `-ize`/`-or` spellings (when British mode is enabled), and multi-sentence
prose lines in `.tex`.

Usage:
    python lint_author_style.py <file_path> [--no-british]
"""
import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List

LEAKED_HARNESS_TAG_RE = re.compile(
    r"\[(?:PROVED\s+HERE|VERIFIED-INTERNAL\b|CYCLE-AUXILIARY\b|CHARTER-NATIVE\b|"
    r"OBJECT\s+SWITCH\b|CONDITIONAL\s+ON\s+VERBATIM\s+CHECK\b|COORDINATE-DEPENDENT\b|"
    r"UNVETTED\b|LOCKED\b|CITES:)\b",
    flags=re.IGNORECASE,
)
PROMOTIONAL_HYPE_RE = re.compile(
    r"\b(?:flagship|capstone|breakthrough|crown\s+jewel|essentially\s+finished|on\s+solid\s+ground|paper-ready)\b",
    flags=re.IGNORECASE,
)
US_SPELLING_RE = re.compile(
    r"\b(?:analyz(?:e[ds]?|ing)|characteriz(?:e[ds]?|ing|ation)|generaliz(?:e[ds]?|ing|ation)|"
    r"factoriz(?:e[ds]?|ing|ation|able)|normaliz(?:e[ds]?|ing|ation)|"
    r"metriz(?:e[ds]?|ing|able|ability)|axiomatiz(?:e[ds]?|ing|ation)|"
    r"formaliz(?:e[ds]?|ing|ation)|realiz(?:e[ds]?|ing|ation|able)|"
    r"dualiz(?:e[ds]?|ing|ation)|categoriz(?:e[ds]?|ing|ation)|"
    r"stabiliz(?:e[ds]?|ing|ation)|specializ(?:e[ds]?|ing|ation)|"
    r"behavior(?:s|al)?|neighbor(?:s|ing|hoods?)?)\b",
    flags=re.IGNORECASE,
)
MD_TEX_LEAK_RE = re.compile(
    r"\\(?:label|ref|eqref|cite|citet|citep|begin|end)\s*\{|"
    r"\\(?:Opens|Sl|Leq|Clop|Down|Up|Vone|Subloc)\b"
)
TEX_ABBREVS = {
    "e.g", "i.e", "cf", "vs", "eq", "thm", "prop", "lem",
    "cor", "def", "sec", "rem", "ex", "app", "fig", "al",
}
TEX_SENT_CAND_RE = re.compile(r"([A-Za-z][A-Za-z.]*)\.\s+[A-Z][a-z]")


def _has_multi_sentence_tex_line(no_math_tex: str) -> bool:
    for m in TEX_SENT_CAND_RE.finditer(no_math_tex):
        tok = m.group(1).lower()
        if tok not in TEX_ABBREVS and len(tok) > 1:
            return True
    return False


def lint_author_style(
    text: str,
    is_tex: bool = False,
    check_british: bool = True,
) -> Dict[str, Any]:
    """Return structured style issues for human-facing `.tex` snippets or `.md` briefs."""
    issues: List[Dict[str, Any]] = []
    in_fence = False
    in_math_env = False
    lines = str(text or "").splitlines()

    for idx, raw_ln in enumerate(lines, 1):
        s = raw_ln.strip()
        if not is_tex and s.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence or not s:
            continue
        if is_tex:
            if s.startswith("%"):
                continue
            if re.search(r"\\begin\{(?:equation|align|gather|multline|tikzpicture|verbatim)\*?\}", s):
                in_math_env = True
            if re.search(r"\\end\{(?:equation|align|gather|multline|tikzpicture|verbatim)\*?\}", s):
                in_math_env = False
                continue
            if in_math_env:
                continue
            # Strip comments and inline math/commands before prose lint
            prose = re.sub(r"(?<!\\)%.*$", "", raw_ln)
        else:
            if s.startswith("<!--") or re.match(r"^[-*_]{3,}$", s):
                continue
            # Strip inline code spans before spelling/em-dash lint
            prose = re.sub(r"`[^`]*`", " ", raw_ln)

        # 1. Em-dashes (`—` or inline `---`; Markdown `---` HR lines already skipped)
        if "\u2014" in prose or (re.search(r"(?<!-)(---)(?!-)", prose) and not re.match(r"^\|[\s:-]+\|$", s)):
            issues.append({"line": idx, "code": "EM_DASH", "detail": "Em-dash found (use comma, colon, parentheses, or full stop)."})

        # 2. Leaked internal harness tags & promotional hype
        m_tag = LEAKED_HARNESS_TAG_RE.search(raw_ln)
        if m_tag:
            issues.append({"line": idx, "code": "LEAKED_TAG", "detail": f"Internal harness tag leaked: {m_tag.group(0)}"})
        m_hype = PROMOTIONAL_HYPE_RE.search(prose)
        if m_hype:
            issues.append({"line": idx, "code": "PROMO_HYPE", "detail": f"Promotional/closure hype: {m_hype.group(0)}"})

        # 3. Markdown-specific raw LaTeX macro / \label leak check
        if not is_tex:
            m_tex = MD_TEX_LEAK_RE.search(prose)
            if m_tex:
                issues.append({"line": idx, "code": "RAW_TEX_IN_MD", "detail": f"Raw/custom LaTeX macro in Markdown: {m_tex.group(0)}"})

        # 4. British `-ise`/`-our` consistency (skip LaTeX command names & math spans)
        if check_british:
            no_math = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$]*\$|\\[A-Za-z]+", " ", prose)
            m_us = US_SPELLING_RE.search(no_math)
            if m_us:
                issues.append({"line": idx, "code": "US_SPELLING", "detail": f"American spelling '{m_us.group(0)}' (prefer British '-ise'/'-our')."})

        # 5. `.tex` one-sentence-per-line check (skip preamble/headers/macros)
        if is_tex and not s.startswith("\\") and len(s) > 40:
            no_math_tex = re.sub(r"\$[^$]*\$", " X ", prose)
            if _has_multi_sentence_tex_line(no_math_tex):
                issues.append({"line": idx, "code": "MULTI_SENTENCE_TEX_LINE", "detail": "Write one sentence per .tex source line."})

    return {
        "ok": len(issues) == 0,
        "issue_count": len(issues),
        "issues": issues[:40],
        "line_count": len(lines),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Machina Ponens v0.5.1 author-style linter.")
    ap.add_argument("path", help="Path to .tex or .md file to lint")
    ap.add_argument("--no-british", action="store_true", help="Disable British spelling check")
    args = ap.parse_args()
    p = Path(args.path)
    if not p.is_file():
        print(json.dumps({"ok": False, "error": f"File not found: {p}"}))
        return 2
    res = lint_author_style(
        p.read_text(encoding="utf-8", errors="replace"),
        is_tex=(p.suffix.lower() == ".tex"),
        check_british=(not args.no_british),
    )
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
