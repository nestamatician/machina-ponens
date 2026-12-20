"""Time-boxed, stateful Virtual-PI pure-mathematics research workflow for Machina Ponens (v0.4.9).

Runs via `run_workflow(ScriptPath=..., Cwd=..., Args=...)`.
Key v0.4.9 upgrades:
  - Unification starvation & single-theorem gates:
      (1) Fix `notes_since_last_unify` reset (`is_unify_pass=is_unify_cycle`, reset only on `is_unify_pass`
          or `>= 2` genuine `retired_formulations`), clamp additive `UNIFYING_CONCEPT` with `0` retirements,
          and reserve opening Carbon #1 for `Foundational Spine Lock` when foundations are unsettled.
      (2) Mechanical single-theorem schemas (`headline_question`, `top_level_theorem_count`, `< 27` KB /
          `360`-line Turn-2b theorem-split gate, `> 34` KB two-chunk Cold Referee reads, `>= 3` theorem clamp).
      (3) Zero-cycle `HORIZONTAL_EXTENSION` block (`ambient_change_kind`: `CHARTER_NATIVE | DOWNWARD_DROP |
          CHARTER_PROTOTYPE | HORIZONTAL_EXTENSION`), Charter-anchored `next_cycle_focal_tension`, and
          `Meta-Strategist` execution across Carbon boundaries (with mid-campaign prior-art & peeling checks).
  - Deep-math discovery & rigor clamps:
      (4) Pre-escalation Carbon brief peeling, sub-object/hull erasure check, ZFC impossibility/independence
          gear, `uses_extra_set_axioms_beyond_charter` clamp at `SHARPENS_PRIOR_ART`, 4-tier Referee rubric,
          `### Canonical Paper Definition Spine` in `RESEARCH_STATE.md` §1, Multi-Paper Split triage,
          2-step `deepen` Lemma Ladders, discovery-first Round-1 probing + reusable `checks/testbed.py`,
          Hypothesis-Sharpness Triad, Cycle-1 unvetted-`.tex` stress-testing, `>= 95` MB git staging guard,
          `On low model quota: wrap_up | switch_model`, legacy `LITERATURE.md` sweep, and inlined word counts.
"""

import asyncio
import ctypes
from datetime import datetime
import gzip
import io
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import tarfile
import time
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple, Union
import urllib.error
import urllib.parse
import urllib.request


# ---------------------------------------------------------------------------
# Resolve track paths first (needed to read `.session_state.json` & `RESULTS.tsv`)
# ---------------------------------------------------------------------------
raw_track = str(args.get("track", "")).strip().lower()
track = re.sub(r"[^a-z0-9_-]+", "-", raw_track).strip("-_")
if track in ("default", "root", "main"):
    track = ""

if track:
    track_label = track
    track_root = f"auto_notes/tracks/{track}"
    track_charter_path = f"{track_root}/TRACK_CHARTER.md"
    state_path = f"{track_root}/RESEARCH_STATE.md"
    results_path = f"{track_root}/RESULTS.tsv"
    brief_path = f"{track_root}/SESSION_BRIEF.md"
    backlog_path = f"{track_root}/IDEA_BACKLOG.md"
    notes_dir = f"{track_root}/notes"
    briefs_dir = f"{track_root}/briefs"
    git_diff_scope = f" -- {track_root}"
    commit_prefix = f"research({track}/cycle-{{cycle}})"
else:
    track_label = "root"
    track_root = "."
    track_charter_path = ""
    state_path = "RESEARCH_STATE.md"
    results_path = "RESULTS.tsv"
    brief_path = "SESSION_BRIEF.md"
    backlog_path = "IDEA_BACKLOG.md"
    notes_dir = "auto_notes"
    briefs_dir = "auto_notes/briefs"
    git_diff_scope = (
        " -- . ':(exclude)auto_notes/tracks'"
        if Path("auto_notes/tracks").exists()
        else ""
    )
    commit_prefix = "research(cycle-{cycle})"

checks_dir = f"{notes_dir}/checks"
repo_root_resolved = Path.cwd().resolve()
repo_root_posix = str(repo_root_resolved).replace("\\", "/")
allow_init = bool(args.get("allow_init", False))
looks_like_project_repo = any(
    (repo_root_resolved / marker).exists()
    for marker in (".git", "PROJECT_CHARTER.md", "auto_notes", "references", "RESEARCH_STATE.md")
)
cwd_guard_failed = not (looks_like_project_repo or allow_init)
if not cwd_guard_failed:
    Path(notes_dir).mkdir(parents=True, exist_ok=True)
    Path(briefs_dir).mkdir(parents=True, exist_ok=True)
    Path(checks_dir).mkdir(parents=True, exist_ok=True)
    Path("references").mkdir(parents=True, exist_ok=True)

session_state_path = Path(notes_dir) / ".session_state.json"
lock_path = Path(notes_dir) / ".running.lock"


# ---------------------------------------------------------------------------
# Compaction-safe `.session_state.json` backfill (`session_id`-scoped)
# ---------------------------------------------------------------------------
CONTINUATION_KEYS = (
    "session_id",
    "session_deadline_epoch",
    "total_session_minutes",
    "cycle_offset",
    "session_start_cycle_offset",
    "verified_passes_this_session",
    "regular_cycles_this_session",
    "notes_since_last_unify",
    "force_inprocess_unify_next",
    "opening_spine_locked",
    "carbon_seq",
    "carbon_draft_path",
    "carbon_draft_meta",
    "meta_interval_minutes",
    "meta_interval_cycles",
    "cycles_since_meta",
    "last_meta_epoch",
    "session_start_sha",
    "recent_cycles",
    "meta_history",
    "requested_pdfs",
    "already_escalated_nodes",
    "carbon_budget_remaining",
    "adaptive_tournament_cycles",
    "adaptive_burst_active",
    "mode",
    "active_mode",
    "strategy",
    "active_strategy",
    "direction",
    "active_direction",
    "last_macro_direction",
    "next_cycle_focal_tension",
    "session_search_ledger",
    "start_context",
    "max_session_cycles",
    "stop_after_one_cycle",
)

eff_args = dict(args)
saved_state: Dict[str, Any] = {}
if session_state_path.is_file() and not bool(args.get("fresh_session", False)):
    try:
        cand = json.loads(session_state_path.read_text(encoding="utf-8"))
        if isinstance(cand, dict) and (time.time() - float(cand.get("saved_at", 0.0))) < 64800.0:
            saved_state = cand
    except Exception:
        saved_state = {}

req_sid = str(args.get("session_id") or "").strip()
saved_sid = str(saved_state.get("session_id") or "").strip()
is_continuation = False
if saved_state:
    if req_sid and req_sid == saved_sid:
        is_continuation = True
    elif not req_sid and (
        args.get("session_deadline_epoch") is not None
        or bool(args.get("synthesize_only", False))
        or bool(args.get("carbon_draft_path"))
    ):
        is_continuation = True

if is_continuation:
    for k in CONTINUATION_KEYS:
        if eff_args.get(k) is None and saved_state.get(k) is not None:
            eff_args[k] = saved_state[k]

start_time = time.time()
session_id = (
    str(eff_args.get("session_id") or "").strip()
    or f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.getpid()}"
)


def save_session_state(state_dict: dict) -> None:
    try:
        payload = {"saved_at": time.time(), **state_dict}
        session_state_path.write_text(
            json.dumps(payload, indent=2), encoding="utf-8"
        )
    except Exception:
        pass


def clear_session_state() -> None:
    try:
        session_state_path.unlink(missing_ok=True)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Auto-detect highest existing cycle & Carbon sequence from disk
# ---------------------------------------------------------------------------
def detect_existing_max_cycle() -> int:
    max_c = 0
    rpath = Path(results_path)
    if rpath.is_file():
        try:
            for ln in rpath.read_text(encoding="utf-8", errors="replace").splitlines()[1:]:
                cols = ln.split("\t")
                if len(cols) >= 2 and cols[1].strip().isdigit():
                    max_c = max(max_c, int(cols[1].strip()))
        except Exception:
            pass
    ndir = Path(notes_dir)
    if ndir.is_dir():
        for nf in ndir.glob("*.md"):
            if nf.name.startswith("_draft_"):
                continue
            m = re.search(r"(?:^|[_-])cycle[-_]?(\d+)(?:[_.-]|$)", nf.name, flags=re.IGNORECASE)
            if m:
                max_c = max(max_c, int(m.group(1)))
    return max_c


def detect_existing_max_carbon_seq() -> int:
    max_k = 0
    rpath = Path(results_path)
    if rpath.is_file():
        try:
            for ln in rpath.read_text(encoding="utf-8", errors="replace").splitlines()[1:]:
                cols = ln.split("\t")
                if len(cols) >= 2:
                    m = re.match(r"^carbon[-_]?(\d+)$", cols[1].strip(), flags=re.IGNORECASE)
                    if m:
                        max_k = max(max_k, int(m.group(1)))
        except Exception:
            pass
    ndir = Path(notes_dir)
    if ndir.is_dir():
        for nf in ndir.glob("*.md"):
            if nf.name.startswith("_draft_"):
                continue
            m = re.search(r"(?:^|[_-])carbon[-_]?(\d+)(?:[_.-]|$)", nf.name, flags=re.IGNORECASE)
            if m:
                max_k = max(max_k, int(m.group(1)))
    return max_k


detected_max_cycle = detect_existing_max_cycle()
requested_cycle_offset = max(0, int(eff_args.get("cycle_offset") or 0))
cycle_offset = max(requested_cycle_offset, detected_max_cycle)

if eff_args.get("session_start_cycle_offset") is None:
    session_start_cycle_offset = cycle_offset
else:
    session_start_cycle_offset = min(
        cycle_offset, max(0, int(eff_args["session_start_cycle_offset"]))
    )

detected_max_carbon = detect_existing_max_carbon_seq()
carbon_seq = max(detected_max_carbon, int(eff_args.get("carbon_seq") or 0))


# ---------------------------------------------------------------------------
# Parse remaining session inputs & timing
# ---------------------------------------------------------------------------
VALID_MODES = ("balanced", "explore", "deepen", "unify")
duration_minutes = max(10.0, float(eff_args.get("duration_minutes") or 240.0))
total_session_minutes = max(
    duration_minutes,
    float(eff_args.get("total_session_minutes") or duration_minutes),
)
mode = str(eff_args.get("mode") or "balanced").strip().lower()
if mode not in VALID_MODES:
    mode = "balanced"

strategy = str(eff_args.get("strategy") or "tournament").strip().lower()
if strategy not in ("tournament", "standard", "adaptive"):
    strategy = "tournament"

GENERIC_DIRECTIONS = {
    "pick the highest-leverage open frontier in research_state.md / idea_backlog.md",
    "auto-pick highest-leverage open frontier",
    "auto-pick the highest-leverage open frontier in research_state.md / idea_backlog.md",
}
direction = str(
    eff_args.get("direction")
    or "Pick the highest-leverage open frontier in RESEARCH_STATE.md / IDEA_BACKLOG.md"
).strip()
active_direction_in = str(eff_args.get("active_direction") or "").strip() or direction
active_mode_in = str(eff_args.get("active_mode") or "").strip().lower()
if active_mode_in not in VALID_MODES:
    active_mode_in = mode

start_context = str(eff_args.get("start_context") or "").strip()[:2000]
meta_interval_minutes = max(
    60.0, float(eff_args.get("meta_interval_minutes") or 180.0)
)
meta_interval_cycles = max(2, int(eff_args.get("meta_interval_cycles") or 3))
carbon_budget_remaining = max(0, int(eff_args.get("carbon_budget_remaining") or 0))
already_escalated_nodes = [
    str(x).strip()
    for x in (eff_args.get("already_escalated_nodes") or [])
    if str(x).strip()
]
already_escalated_lower = {x.lower() for x in already_escalated_nodes}

raw_atc = eff_args.get("adaptive_tournament_cycles")
adaptive_tournament_cycles = (
    max(0, int(raw_atc))
    if raw_atc is not None
    else (3 if session_start_cycle_offset == 0 else 2)
)
adaptive_burst_active = bool(eff_args.get("adaptive_burst_active", False))
active_strategy_in = str(eff_args.get("active_strategy") or "").strip().lower()
if strategy == "adaptive":
    default_init_strat = "tournament" if adaptive_tournament_cycles > 0 else "standard"
    active_strategy = (
        active_strategy_in
        if active_strategy_in in ("tournament", "standard")
        else default_init_strat
    )
else:
    active_strategy = strategy

cycles_since_meta = max(0, int(eff_args.get("cycles_since_meta") or 0))
raw_regular_in = eff_args.get("regular_cycles_this_session")
regular_cycles_this_session = max(
    max(0, cycle_offset - session_start_cycle_offset),
    int(raw_regular_in) if raw_regular_in is not None else 0,
)
verified_passes_this_session = max(
    regular_cycles_this_session,
    int(eff_args.get("verified_passes_this_session") or 0),
)
notes_since_last_unify = max(0, int(eff_args.get("notes_since_last_unify") or 0))
force_inprocess_unify_next = bool(eff_args.get("force_inprocess_unify_next", False))
opening_spine_locked = bool(eff_args.get("opening_spine_locked", False))
incoming_carbon_draft_path = (
    str(eff_args.get("carbon_draft_path") or "").strip().replace("\\", "/")
)
incoming_carbon_draft_meta = (
    eff_args.get("carbon_draft_meta")
    if isinstance(eff_args.get("carbon_draft_meta"), dict)
    else {}
)
saved_last_macro_dir = str(eff_args.get("last_macro_direction") or "").strip()
raw_next_focal_in = str(eff_args.get("next_cycle_focal_tension") or "").strip()
if saved_last_macro_dir and saved_last_macro_dir != active_direction_in:
    next_cycle_focal_tension_in = ""
else:
    next_cycle_focal_tension_in = raw_next_focal_in
last_macro_direction_in = active_direction_in
prior_search_ledger = [
    str(x).strip()
    for x in (eff_args.get("session_search_ledger") or [])
    if str(x).strip()
]

stop_after_one_cycle = bool(eff_args.get("stop_after_one_cycle", True))
synthesize_only = bool(eff_args.get("synthesize_only", False))

default_session_cap = max(1, min(48, int(total_session_minutes / 20) + 2))
if eff_args.get("max_session_cycles") is not None:
    max_session_cycles = max(1, int(eff_args["max_session_cycles"]))
elif eff_args.get("max_total_cycles") is not None or eff_args.get("max_cycles") is not None:
    raw_cap = max(
        1,
        int(
            eff_args.get("max_total_cycles")
            if eff_args.get("max_total_cycles") is not None
            else eff_args.get("max_cycles")
        ),
    )
    if raw_cap <= session_start_cycle_offset:
        max_session_cycles = raw_cap
    else:
        max_session_cycles = max(1, raw_cap - session_start_cycle_offset)
else:
    max_session_cycles = default_session_cap

session_deadline_epoch = float(
    eff_args.get("session_deadline_epoch") or (start_time + duration_minutes * 60.0)
)
last_meta_epoch = float(eff_args.get("last_meta_epoch") or start_time)
wrapup_reserve_min = min(20.0, max(5.0, total_session_minutes * 0.12))
min_cycle_margin_min = wrapup_reserve_min + (
    5.0 if total_session_minutes < 45.0 else 12.0
)

prior_recent_cycles = list(eff_args.get("recent_cycles") or [])
prior_meta_history = list(eff_args.get("meta_history") or [])
prior_requested_pdfs = list(eff_args.get("requested_pdfs") or [])

today = datetime.now().strftime("%Y-%m-%d")
session_stamp = datetime.now().strftime("%Y-%m-%d_%H%M")


# ---------------------------------------------------------------------------
# Git, portable relative-link sanitizer, & Charter parsers
# ---------------------------------------------------------------------------
FORBIDDEN_GIT_EXTS = {
    ".tex",
    ".aux",
    ".log",
    ".out",
    ".toc",
    ".bbl",
    ".blg",
    ".bcf",
    ".fls",
    ".fdb_latexmk",
    ".synctex",
    ".pyc",
    ".pyo",
    ".pyd",
}
MAX_GIT_STAGE_FILE_BYTES = 95_000_000  # 95 MB single-file staging guard (< GitHub 100 MB push limit)


def is_git_repo() -> bool:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        return proc.returncode == 0 and proc.stdout.strip().lower() == "true"
    except Exception:
        return False


def get_git_head() -> str:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except Exception:
        pass
    return "untracked"


start_sha = str(eff_args.get("session_start_sha") or "").strip() or get_git_head()


def get_git_diff_stat(base_sha: str) -> str:
    if not base_sha or base_sha == "untracked" or not is_git_repo():
        return "Unavailable (untracked or non-git repository)."
    try:
        cmd = ["git", "-c", "core.quotePath=false", "diff", "--stat", f"{base_sha}..HEAD"]
        if track:
            cmd.extend(["--", track_root])
        elif Path("auto_notes/tracks").exists():
            cmd.extend(["--", ".", ":(exclude)auto_notes/tracks"])
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        if proc.returncode == 0:
            out = proc.stdout.strip()
            return out if out else "No tracked diff changes yet."
    except Exception:
        pass
    return "Unavailable."


def is_path_allowed_for_track(
    rel_posix: str,
    references_only: bool = False,
    allow_state_with_references: bool = False,
) -> bool:
    p = rel_posix.strip().replace("\\", "/").lstrip("./")
    if not p or p.startswith("../") or "/../" in p:
        return False
    parts = p.split("/")
    name = parts[-1]
    low = p.lower()
    if (
        name.startswith("_draft_")
        or name in (".running.lock", ".session_state.json")
        or name.startswith("_tmp_")
        or name.startswith("tmp_")
    ):
        return False
    if "__pycache__" in parts:
        return False
    if low.endswith(".synctex.gz") or low.endswith(".run.xml"):
        return False
    ext = Path(low).suffix
    if ext in FORBIDDEN_GIT_EXTS:
        return False
    if ext == ".pdf" and not low.startswith("references/"):
        return False
    allowed = False
    if (
        p in ("references/LITERATURE.md", "references/LITERATURE_ARCHIVE.md")
        or (low.startswith("references/") and ext == ".pdf" and len(parts) == 2)
        or (
            len(parts) == 3
            and parts[0] == "references"
            and parts[1] == "notes"
            and ext == ".md"
        )
    ):
        allowed = True
    elif references_only:
        allowed = bool(allow_state_with_references and p == state_path)
    elif p == "PROJECT_CHARTER.md":
        allowed = True
    elif track:
        allowed = p.startswith(f"{track_root}/")
    elif p in {
        "RESEARCH_STATE.md",
        "RESULTS.tsv",
        "SESSION_BRIEF.md",
        "IDEA_BACKLOG.md",
        "CONCEPT_GUIDE.md",
    }:
        allowed = True
    elif p.startswith("auto_notes/tracks/"):
        allowed = False
    elif p.startswith("auto_notes/"):
        allowed = True
    if not allowed:
        return False
    try:
        fp = Path(p)
        if fp.is_file() and fp.stat().st_size >= MAX_GIT_STAGE_FILE_BYTES:
            return False
    except Exception:
        pass
    return True


_FENCE_SPLIT_RE = re.compile(r"(```[\s\S]*?```|~~~[\s\S]*?~~~)")
_MD_LINK_RE = re.compile(
    r"(\[[^\]]*\])\((<[^>]+>|(?:[^()\s]+|\([^()\s]*\))+)\)"
)
_SKIP_SCHEMES = (
    "http://",
    "https://",
    "mailto:",
    "conversation://",
    "customization://",
    "sidecar://",
)


def _resolve_repo_target(
    raw_path_part: str, md_dir: Path, repo_root: Path
) -> Optional[Path]:
    dec = urllib.parse.unquote(raw_path_part.strip())
    if not dec or "$" in dec:
        return None
    low = dec.lower()

    if low.startswith("file://"):
        body = dec[7:]
        if body.startswith("/") and len(body) > 2 and body[2] == ":":
            body = body[1:]
        elif body.startswith("localhost/"):
            body = body[9:]
            if body.startswith("/") and len(body) > 2 and body[2] == ":":
                body = body[1:]
        cand = Path(body)
        try:
            cand_res = cand.resolve()
            cand_res.relative_to(repo_root)
            return cand_res
        except Exception:
            c_norm = str(cand).replace("\\", "/")
            r_norm = str(repo_root).replace("\\", "/")
            if c_norm.lower().startswith(r_norm.lower() + "/"):
                sub = c_norm[len(r_norm) + 1 :]
                return (repo_root / sub).resolve()
            return None

    norm = dec.replace("\\", "/")
    if re.match(r"^/[a-zA-Z]:/", norm):
        norm = norm[1:]
    if re.match(r"^[a-zA-Z]:/", norm) or norm.startswith(("/home/", "/Users/", "/mnt/")):
        cand = Path(norm)
        try:
            cand_res = cand.resolve()
            cand_res.relative_to(repo_root)
            return cand_res
        except Exception:
            r_norm = str(repo_root).replace("\\", "/")
            if norm.lower().startswith(r_norm.lower() + "/"):
                sub = norm[len(r_norm) + 1 :]
                return (repo_root / sub).resolve()
            return None

    had_backslash = "\\" in dec
    rel_cand = md_dir / norm
    if rel_cand.exists():
        return rel_cand.resolve() if had_backslash else None

    clean_rel = norm.lstrip("/")
    if clean_rel:
        for base in (md_dir.parent, md_dir.parent.parent, repo_root):
            alt = base / clean_rel
            if alt.exists():
                try:
                    alt_res = alt.resolve()
                    alt_res.relative_to(repo_root)
                    return alt_res
                except Exception:
                    pass
    return None


def sanitize_portable_links_in_md(md_path: Path, repo_root: Optional[Path] = None) -> int:
    if not md_path.is_file() or md_path.suffix.lower() != ".md":
        return 0
    r_root = (repo_root or repo_root_resolved).resolve()
    md_dir = md_path.parent.resolve()
    try:
        orig = md_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return 0

    rewrites = 0
    chunks = _FENCE_SPLIT_RE.split(orig)
    out_chunks = []
    for i, chunk in enumerate(chunks):
        if i % 2 == 1:
            out_chunks.append(chunk)
            continue

        def _repl(m: Any) -> str:
            nonlocal rewrites
            label, raw_dest = m.group(1), m.group(2).strip()
            was_angled = raw_dest.startswith("<") and raw_dest.endswith(">")
            inner = raw_dest[1:-1].strip() if was_angled else raw_dest
            if not inner or inner.startswith("#") or inner.lower().startswith(_SKIP_SCHEMES):
                return m.group(0)
            path_part, sep, frag = inner.partition("#")
            resolved = _resolve_repo_target(path_part, md_dir, r_root)
            if resolved is None:
                return m.group(0)
            rel = os.path.relpath(resolved, md_dir).replace("\\", "/")
            if was_angled:
                dest_str = f"<{rel}{sep}{frag}>"
            else:
                enc = urllib.parse.quote(rel, safe="/._-~()+,&=@:")
                dest_str = f"{enc}{sep}{frag}"
            if f"{label}({dest_str})" != m.group(0):
                rewrites += 1
            return f"{label}({dest_str})"

        out_chunks.append(_MD_LINK_RE.sub(_repl, chunk))

    updated = "".join(out_chunks)
    if rewrites > 0 and updated != orig:
        try:
            with md_path.open("w", encoding="utf-8", newline="\n") as f:
                f.write(updated)
        except Exception:
            return 0
    return rewrites


def cleanup_tmp_checks(
    include_orphaned_drafts: bool = False,
    preserve_paths: Optional[Set[Path]] = None,
) -> int:
    removed = 0
    preserved = {p.resolve() for p in (preserve_paths or set())}
    cdir = Path(checks_dir)
    if cdir.is_dir():
        for item in list(cdir.iterdir()):
            if item.name == "testbed.py":
                continue
            if item.is_file() and (
                item.name.startswith("_tmp_") or item.name.startswith("tmp_")
            ):
                if item.resolve() in preserved:
                    continue
                try:
                    item.unlink(missing_ok=True)
                    removed += 1
                except Exception:
                    pass
    if include_orphaned_drafts:
        ndir = Path(notes_dir)
        if ndir.is_dir():
            for item in list(ndir.iterdir()):
                if item.is_file() and item.name.startswith("_draft_"):
                    if item.resolve() in preserved:
                        continue
                    try:
                        item.unlink(missing_ok=True)
                        removed += 1
                    except Exception:
                        pass
    return removed


def _scan_allowed_dirty_paths(
    references_only: bool = False,
    allow_state_with_references: bool = False,
) -> Tuple[bool, List[str], str]:
    if not is_git_repo():
        return True, [], "not_a_git_repo"
    try:
        proc = subprocess.run(
            ["git", "-c", "core.quotePath=false", "status", "--porcelain", "-z", "-uall"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
        if proc.returncode != 0:
            return False, [], f"git_status_failed: {proc.stderr.strip()}"
        raw_entries = proc.stdout.split("\0")
        candidates = []
        idx = 0
        while idx < len(raw_entries):
            entry = raw_entries[idx]
            idx += 1
            if len(entry) < 4:
                continue
            xy = entry[:2]
            new_norm = entry[3:].replace("\\", "/")
            if is_path_allowed_for_track(
                new_norm,
                references_only=references_only,
                allow_state_with_references=allow_state_with_references,
            ):
                candidates.append(new_norm)
            if xy[0] in ("R", "C") or xy[1] in ("R", "C"):
                if idx < len(raw_entries):
                    old_norm = raw_entries[idx].replace("\\", "/")
                    idx += 1
                    if is_path_allowed_for_track(
                        old_norm,
                        references_only=references_only,
                        allow_state_with_references=allow_state_with_references,
                    ):
                        candidates.append(old_norm)
        return True, list(dict.fromkeys(candidates)), ""
    except Exception as exc:
        return False, [], f"git_exception: {exc}"


def get_uncommitted_mp_files() -> List[str]:
    ok, files, _ = _scan_allowed_dirty_paths(references_only=False)
    return files if ok else []


def git_commit_track_files(
    commit_msg: str,
    references_only: bool = False,
    allow_state_with_references: bool = False,
) -> Tuple[bool, str]:
    global start_sha
    if not is_git_repo():
        return True, "not_a_git_repo"
    ok, files, err_msg = _scan_allowed_dirty_paths(
        references_only=references_only,
        allow_state_with_references=allow_state_with_references,
    )
    if not ok:
        return False, err_msg
    if not files:
        return True, "nothing_to_commit"

    rewritten_total = 0
    for rel in files:
        fp = Path(rel)
        if fp.is_file() and fp.suffix.lower() == ".md":
            rewritten_total += sanitize_portable_links_in_md(fp, repo_root_resolved)
    if rewritten_total:
        log(f"Sanitized {rewritten_total} non-portable Markdown link(s) before commit")

    index_lock = Path(".git/index.lock")
    last_err = ""
    for attempt in range(4):
        if index_lock.exists():
            time.sleep(2.5)
        add_proc = subprocess.run(
            ["git", "add", "--"] + files,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        if add_proc.returncode != 0:
            last_err = add_proc.stderr.strip() or add_proc.stdout.strip()
            if "index.lock" in last_err.lower() and attempt < 3:
                time.sleep(2.5)
                continue
            return False, f"git_add_failed: {last_err}"

        commit_proc = subprocess.run(
            ["git", "commit", "-m", commit_msg, "--"] + files,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        if commit_proc.returncode == 0:
            sha = get_git_head()
            if start_sha == "untracked" and sha != "untracked":
                start_sha = sha
            log(f"Committed ({sha}): {commit_msg} [{len(files)} file(s)]")
            return True, f"committed:{sha}"
        combined = (
            commit_proc.stderr.strip() + " " + commit_proc.stdout.strip()
        ).strip()
        if "nothing to commit" in combined.lower():
            return True, "nothing_to_commit"
        last_err = combined
        if "index.lock" in last_err.lower() and attempt < 3:
            time.sleep(2.5)
            continue
        return False, f"git_commit_failed: {last_err}"
    return False, f"git_lock_timeout: {last_err}"


def parse_auto_push_setting(charter_file: Path) -> Optional[str]:
    if not charter_file.is_file():
        return None
    try:
        txt = charter_file.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    m = re.search(
        r"auto[- ]?push(?:\s+on\s+session\s+end)?\s*[:\*`\s]+(yes|true|on|no|false|off|inherit)\b",
        txt,
        flags=re.IGNORECASE,
    )
    if not m:
        return None
    val = m.group(1).lower()
    if val in ("yes", "true", "on"):
        return "yes"
    if val in ("no", "false", "off"):
        return "no"
    return "inherit"


def should_auto_push() -> bool:
    if isinstance(eff_args.get("auto_push"), bool):
        return bool(eff_args["auto_push"])
    if track_charter_path:
        track_pref = parse_auto_push_setting(Path(track_charter_path))
        if track_pref == "yes":
            return True
        if track_pref == "no":
            return False
    root_pref = parse_auto_push_setting(Path("PROJECT_CHARTER.md"))
    return root_pref == "yes"


def parse_primary_foundation_file(charter_file: Path) -> Optional[str]:
    if not charter_file.is_file():
        return None
    try:
        txt = charter_file.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    m = re.search(
        r"primary\s+foundation\s*[:\*`\s]+([^\r\n]+)",
        txt,
        flags=re.IGNORECASE,
    )
    if not m:
        return None
    raw_val = m.group(1).split("*(")[0].split("<!--")[0].strip().strip("`*_ ").lower()
    if not raw_val or raw_val.startswith("inherit"):
        return "inherit"
    if any(
        raw_val.startswith(tok)
        for tok in ("constructive", "intuitionistic", "izf", "czf", "topos", "point-free")
    ):
        return "constructive"
    return "classical"


def resolve_primary_foundation() -> str:
    if track_charter_path:
        tp = parse_primary_foundation_file(Path(track_charter_path))
        if tp in ("classical", "constructive"):
            return tp
    rp = parse_primary_foundation_file(Path("PROJECT_CHARTER.md"))
    if rp in ("classical", "constructive"):
        return rp
    return "classical"


primary_foundation = resolve_primary_foundation()


def parse_low_quota_policy_file(charter_file: Path) -> Optional[str]:
    if not charter_file.is_file():
        return None
    try:
        txt = charter_file.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    m = re.search(
        r"on\s+low\s+model\s+quota\s*[:\*`\s]+(wrap[_ -]?up|switch[_ -]?model|inherit)\b",
        txt,
        flags=re.IGNORECASE,
    )
    if not m:
        return None
    val = re.sub(r"[\s-]+", "_", m.group(1).strip().lower())
    if val in ("wrap_up", "switch_model", "inherit"):
        return val
    return None


def resolve_low_quota_policy() -> str:
    arg_pol = str(eff_args.get("low_quota_policy") or "").strip().lower()
    if arg_pol in ("wrap_up", "switch_model"):
        return arg_pol
    if track_charter_path:
        tp = parse_low_quota_policy_file(Path(track_charter_path))
        if tp in ("wrap_up", "switch_model"):
            return tp
    rp = parse_low_quota_policy_file(Path("PROJECT_CHARTER.md"))
    if rp in ("wrap_up", "switch_model"):
        return rp
    return "wrap_up"


low_quota_policy = resolve_low_quota_policy()


def detect_unsettled_foundations(curr_dir: str) -> bool:
    """Detect whether direction, RESEARCH_STATE.md §1, or pre-spine Charter flags unsettled competing foundations."""
    dir_str = str(curr_dir or "")
    if "manuscript audit" in dir_str.lower():
        return False
    UNSETTLED_RE = re.compile(
        r"settle\s+one\s+(?:foundational\s+)?spine|"
        r"foundational\s+spine\s+first|"
        r"one\s+spine\s+first|"
        r"settle\s+foundations?\s+first|"
        r"split\s+formalisms|"
        r"competing\s+formalisms|"
        r"parallel\s+formalisms",
        flags=re.IGNORECASE,
    )
    if UNSETTLED_RE.search(dir_str):
        return True
    sp = Path(state_path)
    if sp.is_file():
        try:
            raw_s = re.sub(r"<!--[\s\S]*?-->", "", sp.read_text(encoding="utf-8", errors="replace"))
            sec1 = re.split(r"^##\s+2\.", raw_s, maxsplit=1, flags=re.MULTILINE)[0]
            aux_cnt = len(re.findall(r"\[CYCLE-AUXILIARY", sec1, flags=re.IGNORECASE))
            if aux_cnt >= 2:
                return True
            m_spine = re.search(
                r"^###\s+Canonical\s+Paper\s+Definition\s+Spine\b[^\r\n]*\r?\n([\s\S]*?)(?=^#{2,3}\s+|^\|[\s:-]*\||\Z)",
                sec1,
                flags=re.IGNORECASE | re.MULTILINE,
            )
            if m_spine is not None:
                spine_lines = [
                    ln.strip()
                    for ln in m_spine.group(1).splitlines()
                    if ln.strip() and not ln.strip().startswith("|")
                ]
                spine_body = " ".join(spine_lines).strip()
                is_placeholder = (
                    not spine_body
                    or spine_body in ("...", "…", "-", "- ...", "* ... *")
                    or bool(
                        re.match(
                            r"^(?:[-*]\s*)?(?:\.\.\.|…|<[^>]+>|pending\b|tbd\b|todo\b)",
                            spine_body,
                            flags=re.IGNORECASE,
                        )
                    )
                )
                if not is_placeholder and aux_cnt < 2:
                    return False
        except Exception:
            pass
    for c_file in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
        if c_file.is_file():
            try:
                raw_c = re.sub(r"<!--[\s\S]*?-->", "", c_file.read_text(encoding="utf-8", errors="replace"))
                if UNSETTLED_RE.search(raw_c):
                    return True
            except Exception:
                pass
    return False


def detect_unvetted_tex_in_charter() -> List[str]:
    """Return unvetted working `.tex` paths listed in Charter §3 (excluding `references/` and `[HUMAN-VETTED]`)."""
    found: List[str] = []
    seen: Set[str] = set()
    for c_file in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
        if not c_file.is_file():
            continue
        try:
            raw_c = re.sub(r"<!--[\s\S]*?-->", "", c_file.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            continue
        in_sec3 = False
        for ln in raw_c.splitlines():
            s = ln.strip()
            if s.startswith("## "):
                in_sec3 = bool(re.match(r"^##\s+3\.", s)) or ("file map" in s.lower() or "manuscript" in s.lower())
                continue
            if not in_sec3 or "human-vetted" in s.lower():
                continue
            for m in re.finditer(r"`?([A-Za-z0-9_./-]+\.tex)`?", s):
                cand = re.sub(r"^(?:\.\./)+", "", m.group(1).strip()).lstrip("./")
                if not cand or cand.startswith("<") or "references/" in cand.lower():
                    continue
                if cand.lower() not in seen:
                    seen.add(cand.lower())
                    found.append(cand)
    return found[:3]


def has_open_charter_frontiers() -> bool:
    """Return True while RESEARCH_STATE.md §3 / [HUMAN] IDEA_BACKLOG.md / uninitialized Charter §1 still has open frontiers."""
    sp = Path(state_path)
    if sp.is_file():
        try:
            raw_s = re.sub(r"<!--[\s\S]*?-->", "", sp.read_text(encoding="utf-8", errors="replace"))
            in_open = False
            saw_open_sec = False
            saw_closed_marker = False
            for ln in raw_s.splitlines():
                s = ln.strip()
                if s.startswith("## "):
                    in_open = bool(re.search(r"^##\s+3\.|open\s+frontiers", s, flags=re.IGNORECASE))
                    if in_open:
                        saw_open_sec = True
                    continue
                if not in_open or not s or s.startswith(">"):
                    continue
                is_bullet = bool(re.match(r"^(?:[-*]|\d+\.)\s+", s))
                body = re.sub(r"^(?:[-*]|\d+\.)\s+", "", s).strip()
                if not body or body.startswith("<"):
                    continue
                norm_low = re.sub(r"^[\*_`\[\(\s]+", "", body).strip().lower()
                if not norm_low or norm_low in ("...", "…"):
                    continue
                if norm_low.startswith(("none", "all closed", "closed")):
                    saw_closed_marker = True
                    continue
                if is_bullet:
                    return True
            if saw_open_sec and saw_closed_marker:
                return any(is_h for is_h, _ in _parse_open_backlog_entries())
        except Exception:
            pass
    for c_file in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
        if c_file.is_file():
            try:
                raw_c = re.sub(r"<!--[\s\S]*?-->", "", c_file.read_text(encoding="utf-8", errors="replace"))
                m = re.search(r"\*\*Original frontier[^*]*\*\*\s*:?\s*([^\r\n]+)", raw_c, flags=re.IGNORECASE)
                if m and m.group(1).strip() not in ("", "..."):
                    return True
            except Exception:
                pass
    return False


def _classify_push_error(err_text: str) -> str:
    low = err_text.lower()
    if any(k in low for k in ("non-fast-forward", "fetch first", "behind its remote", "[rejected]")):
        return f"skipped:remote_ahead (run git pull --rebase && git push): {err_text[:110]}"
    if any(k in low for k in ("credential", "permission denied", "authentication", "publickey", "0x5", "access is denied")):
        return f"skipped:auth_error (prefer SSH remote git@github.com:...): {err_text[:110]}"
    if any(k in low for k in ("could not resolve host", "connection", "timed out", "network")):
        return f"skipped:network_error: {err_text[:120]}"
    return f"skipped:{err_text[:140]}"


def git_push_safe() -> Tuple[bool, str]:
    if not is_git_repo():
        return True, "skipped:not_a_git_repo"
    try:
        rem = subprocess.run(
            ["git", "remote"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        remotes = [r.strip() for r in rem.stdout.splitlines() if r.strip()]
        if not remotes:
            return True, "skipped:no_remote"
        br_proc = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        branch = br_proc.stdout.strip() or "main"
        proc = subprocess.run(
            ["git", "push"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=45,
        )
        if proc.returncode == 0:
            log(f"Auto-pushed cleanly to remote ({branch})")
            return True, f"pushed:{branch}"
        err = (proc.stderr.strip() or proc.stdout.strip()).replace("\n", " ")
        if "no upstream branch" in err.lower() and "origin" in remotes:
            proc2 = subprocess.run(
                ["git", "push", "-u", "origin", branch],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=45,
            )
            if proc2.returncode == 0:
                log(f"Auto-pushed cleanly to origin/{branch}")
                return True, f"pushed:origin/{branch}"
            err = (proc2.stderr.strip() or proc2.stdout.strip()).replace("\n", " ")
        classified = _classify_push_error(err)
        log(f"Auto-push warning (local commits preserved): {classified}")
        return False, classified
    except Exception as exc:
        log(f"Auto-push exception (local commits preserved): {exc}")
        return False, f"skipped:exception:{exc}"


# ---------------------------------------------------------------------------
# Deterministic `RESULTS.tsv`, `< 28` KB Python Context Bundle & Digests
# ---------------------------------------------------------------------------
RESULTS_HEADER = "date\tcycle\tnode\trigor\tclarity\tnote_file\ttakeaway"


def _clean_tsv_cell(val: str, max_len: int) -> str:
    s = re.sub(r"[\t\r\n]+", " ", str(val or "")).strip()
    s = re.sub(r"\s{2,}", " ", s)
    if len(s) <= max_len:
        return s
    return s[: max_len - 3].rstrip() + "..."


def append_results_tsv_row(
    stamp_hm: str,
    cycle_id: Union[int, str],
    node_name: str,
    rigor_v: str,
    clarity_v: str,
    novelty_v: str,
    framework_role_v: str,
    note_rel: str,
    takeaway_str: str,
) -> None:
    rpath = Path(results_path)
    rpath.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    if rpath.is_file():
        try:
            lines = [
                ln
                for ln in rpath.read_text(encoding="utf-8", errors="replace").splitlines()
                if ln.strip()
            ]
        except Exception:
            lines = []
    if not lines:
        lines = [RESULTS_HEADER]
    cid = str(cycle_id).strip()
    while len(lines) > 1:
        cols = lines[-1].split("\t")
        if len(cols) >= 2 and cols[1].strip() == cid:
            lines.pop()
        else:
            break
    clean_note = (note_rel or "-").strip().replace("\\", "/") or "-"
    raw_takeaway = str(takeaway_str or "").strip()
    if (
        framework_role_v
        and framework_role_v != "NOT_APPLICABLE"
        and not raw_takeaway.startswith(f"[{framework_role_v}]")
    ):
        raw_takeaway = f"[{framework_role_v}] {raw_takeaway}"
    row = "\t".join(
        [
            _clean_tsv_cell(stamp_hm, 24),
            _clean_tsv_cell(cid, 24),
            _clean_tsv_cell(node_name, 120),
            _clean_tsv_cell(rigor_v, 24),
            _clean_tsv_cell(f"{clarity_v}|{novelty_v}", 48),
            _clean_tsv_cell(clean_note, 160),
            _clean_tsv_cell(raw_takeaway, 260),
        ]
    )
    lines.append(row)
    with rpath.open("w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def read_results_tail(max_rows: int = 8) -> str:
    rpath = Path(results_path)
    if not rpath.is_file():
        return "(No prior cycles recorded in `RESULTS.tsv` yet.)"
    try:
        lines = [
            ln
            for ln in rpath.read_text(encoding="utf-8", errors="replace").splitlines()
            if ln.strip()
        ]
        if len(lines) <= 1:
            return "(No completed rows in `RESULTS.tsv` yet.)"
        hdr = lines[0]
        tail = lines[1:][-max_rows:]
        return "\n".join([hdr] + tail)
    except Exception:
        return "(Unable to read `RESULTS.tsv`.)"


def sanitize_slug(raw_slug: str, fallback_title: str, max_len: int = 52) -> str:
    base = str(raw_slug or "").strip().lower()
    base = re.sub(r"\.md$", "", base)
    base = re.sub(r"^\d{4}-\d{2}-\d{2}[_-]?(?:cycle|carbon)[-_]?\d+[_-]?", "", base)
    if not base:
        base = str(fallback_title or "result").strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", base).strip("-")
    if not slug:
        slug = "result"
    if len(slug) > max_len:
        cut_plus = slug[: max_len + 1]
        if "-" in cut_plus:
            word_cut = cut_plus.rsplit("-", 1)[0].rstrip("-")
            if len(word_cut) >= 12:
                return word_cut
        return slug[:max_len].rstrip("-")
    return slug.rstrip("-")


def extract_markdown_h1_title(md_path: Path, fallback: str) -> str:
    if not md_path.is_file():
        return fallback
    try:
        in_fence = False
        for ln in md_path.read_text(encoding="utf-8", errors="replace").splitlines()[:45]:
            s = ln.strip()
            if s.startswith(("```", "~~~")):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = re.match(r"^#\s+(.+)$", s)
            if m:
                title = re.sub(r"[*_`]+", "", m.group(1)).strip()
                if title:
                    return title[:115]
    except Exception:
        pass
    return fallback


def promote_cited_tmp_checks(note_rel: str, cycle_id_val: Union[int, str]) -> int:
    """Auto-promote any `_tmp_*.py` / `tmp_*.py` inside `{checks_dir}/` linked in `note_rel`."""
    if not note_rel:
        return 0
    np = Path(note_rel)
    cdir = Path(checks_dir)
    if not np.is_file() or not cdir.is_dir():
        return 0
    try:
        txt = np.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return 0
    cited_names = list(
        dict.fromkeys(re.findall(r"\b(_?tmp_[A-Za-z0-9_.-]+\.py)\b", txt))
    )
    if not cited_names:
        return 0
    cycle_tag = re.sub(r"[^a-z0-9]+", "", str(cycle_id_val).lower()) or "pass"
    promoted = 0
    updated_txt = txt
    for tmp_name in cited_names:
        src = cdir / tmp_name
        if not src.is_file():
            continue
        stem = re.sub(
            r"^_?tmp_(?:(?:cycle|carbon|pitch|pi)[-_]?\d*[_-]?)?",
            "",
            src.stem,
            flags=re.IGNORECASE,
        )
        stem = re.sub(r"[^a-z0-9_]+", "_", stem.lower()).strip("_")[:36] or "check"
        dst_name = f"verify_{cycle_tag}_{stem}.py"
        dst = cdir / dst_name
        if dst.exists() and dst.resolve() != src.resolve():
            dst_name = f"verify_{cycle_tag}_{stem}_{promoted + 1}.py"
            dst = cdir / dst_name
        try:
            src.replace(dst)
            updated_txt = re.sub(r"\b" + re.escape(tmp_name) + r"\b", dst_name, updated_txt)
            promoted += 1
        except Exception:
            pass
    if promoted > 0 and updated_txt != txt:
        try:
            with np.open("w", encoding="utf-8", newline="\n") as f:
                f.write(updated_txt)
        except Exception:
            pass
    return promoted


def ensure_referee_verdict_footer(
    note_rel: str, ref_res: dict, foundation: str = "classical"
) -> None:
    if not note_rel:
        return
    np = Path(note_rel)
    if not np.is_file():
        return
    try:
        txt = np.read_text(encoding="utf-8", errors="replace")
        _OPT_SEC_NUM = r"(?:(?:section\s+)?[0-9IVXLC]+(?:\.\d+)*[.):\s-]+)?"
        has_wrapper_sec = bool(
            re.search(
                rf"^#{{1,3}}\s+{_OPT_SEC_NUM}What\s+Survives\s+Removing",
                txt,
                flags=re.IGNORECASE | re.MULTILINE,
            )
        )
        omit_wrapper_sec = (
            foundation == "classical"
            and str(ref_res.get("framework_role") or "").strip() == "NOT_APPLICABLE"
        )
        surv = str(ref_res.get("what_survives_removing_wrapper") or "").strip()

        verdict_lines = [
            "## Referee Verdict",
            "",
            (
                f"- **Rigor:** `{ref_res['rigor_verdict']}` | "
                f"**Clarity:** `{ref_res['clarity_verdict']}` | "
                f"**Novelty:** `{ref_res['novelty_verdict']}` | "
                f"**Framework Role:** `{ref_res['framework_role']}` | "
                f"**Winning Angle:** `{ref_res['winning_angle']}`"
            ),
            f"- **Takeaway:** {ref_res['takeaway'].strip()}",
        ]
        if ref_res.get("sore_thumbs_and_hypotheses", "").strip():
            verdict_lines.append(
                f"- **Sore Thumbs / Hypotheses:** {ref_res['sore_thumbs_and_hypotheses'].strip()}"
            )
        verdict_block = "\n".join(verdict_lines) + "\n"

        verdict_re = rf"^#{{1,3}}\s+{_OPT_SEC_NUM}Referee\s+Verdict\b[^\r\n]*$"
        updated = txt
        m_verdict = re.search(
            verdict_re,
            updated,
            flags=re.IGNORECASE | re.MULTILINE,
        )
        if surv and not has_wrapper_sec and not omit_wrapper_sec:
            wrap_block = f"## What Survives Removing the Wrapper?\n\n{surv}\n"
            if m_verdict is not None:
                updated = (
                    updated[: m_verdict.start()].rstrip()
                    + "\n\n"
                    + wrap_block
                    + "\n"
                    + updated[m_verdict.start() :]
                )
                m_verdict = re.search(
                    verdict_re,
                    updated,
                    flags=re.IGNORECASE | re.MULTILINE,
                )
            else:
                updated = updated.rstrip() + "\n\n" + wrap_block

        if m_verdict is None:
            updated = updated.rstrip() + "\n\n" + verdict_block
        else:
            after_hdr = updated[m_verdict.end() :]
            next_h2 = re.search(r"^#{1,2}\s+\S", after_hdr, flags=re.MULTILINE)
            sec_body = after_hdr[: next_h2.start()] if next_h2 else after_hdr
            sec_rest = after_hdr[next_h2.start() :] if next_h2 else ""
            is_placeholder = bool(
                re.search(
                    r"\*\(?\s*pending\b|\bpending\s+(?:one-shot|cold|round|referee)",
                    sec_body,
                    flags=re.IGNORECASE,
                )
            ) or not bool(
                re.search(r"\b(?:Rigor|Verdict)\s*:", sec_body, flags=re.IGNORECASE)
            )
            if is_placeholder:
                prefix = updated[: m_verdict.start()].rstrip()
                suffix = ("\n" + sec_rest.lstrip()) if sec_rest.strip() else ""
                updated = prefix + "\n\n" + verdict_block + suffix

        if updated != txt:
            with np.open("w", encoding="utf-8", newline="\n") as f:
                f.write(updated)
    except Exception:
        pass


def clean_retired_formulations_list(raw_items: Any) -> List[str]:
    return [
        str(x).strip()
        for x in (raw_items or [])
        if str(x).strip()
        and str(x).strip().lower() not in ("none", "n/a", "na", "-", "nil", "[]")
    ]


def apply_verdict_clamp(
    ref_res: dict, foundation: str, is_unify_pass: bool = False
) -> Tuple[List[str], bool]:
    """Deterministic v0.4.9 anti-inflation, extra-axiom, additive-unify, theorem-count & clause-debt clamp."""
    clamps: List[str] = []
    clause_debt = False
    rig = str(ref_res.get("rigor_verdict") or "GAP").strip()
    f_role = str(ref_res.get("framework_role") or "NOT_APPLICABLE").strip()
    nov = str(ref_res.get("novelty_verdict") or "KNOWN_BACKGROUND").strip()
    clar = str(ref_res.get("clarity_verdict") or "CRISP").strip()
    clauses = max(0, int(ref_res.get("unbundled_clause_count") or 0))
    thm_cnt = max(1, int(ref_res.get("top_level_theorem_count") or 1))
    num_cert = bool(ref_res.get("relies_on_unconceptualized_numerical_certificate", False))
    extra_axioms = bool(ref_res.get("uses_extra_set_axioms_beyond_charter", False))
    retired = clean_retired_formulations_list(ref_res.get("retired_formulations"))

    # §1.1: Additive pass with 0 genuine retirements cannot claim UNIFYING_CONCEPT
    if f_role == "UNIFYING_CONCEPT" and not is_unify_pass and len(retired) == 0:
        surv_low = str(ref_res.get("what_survives_removing_wrapper") or "").strip().lower()
        purely_elem = surv_low.startswith(("purely classical", "no elevated wrapper", "n/a"))
        target_role = (
            "NOT_APPLICABLE"
            if (purely_elem or foundation != "classical")
            else "LOAD_BEARING_CLASSICAL"
        )
        ref_res["framework_role"] = target_role
        clamps.append(
            f"clamped framework_role UNIFYING_CONCEPT -> {target_role} (non-unify pass with 0 retired formulations)"
        )
        f_role = target_role

    if f_role == "DECORATIVE_PORT" and nov in ("GENUINELY_NEW", "NONTRIVIAL_BRIDGE"):
        ref_res["novelty_verdict"] = "TRIVIAL_REPACKAGING"
        clamps.append(f"clamped novelty {nov} -> TRIVIAL_REPACKAGING on DECORATIVE_PORT")
        nov = "TRIVIAL_REPACKAGING"

    if (
        foundation == "classical"
        and f_role == "CONSTRUCTIVE_ONLY"
        and nov in ("GENUINELY_NEW", "NONTRIVIAL_BRIDGE")
    ):
        ref_res["novelty_verdict"] = "SHARPENS_PRIOR_ART"
        clamps.append(
            f"clamped novelty {nov} -> SHARPENS_PRIOR_ART on classical-default CONSTRUCTIVE_ONLY"
        )
        nov = "SHARPENS_PRIOR_ART"

    # §1.4: Extra set-theoretic axioms beyond Charter (CH, MA, cov(M)=c, V=L, etc.) clamp at SHARPENS_PRIOR_ART
    if extra_axioms and nov in ("GENUINELY_NEW", "NONTRIVIAL_BRIDGE"):
        ref_res["novelty_verdict"] = "SHARPENS_PRIOR_ART"
        clamps.append(
            f"clamped novelty {nov} -> SHARPENS_PRIOR_ART (uses extra set-theoretic axioms beyond Charter)"
        )
        nov = "SHARPENS_PRIOR_ART"
    if extra_axioms:
        ax_tag = "[EXTRA SET AXIOMS BEYOND CHARTER]"
        cur_st = str(ref_res.get("sore_thumbs_and_hypotheses") or "").strip()
        if ax_tag.lower() not in cur_st.lower():
            ref_res["sore_thumbs_and_hypotheses"] = f"{ax_tag} {cur_st}".strip()

    if rig in ("GAP", "REFUTED") and nov == "GENUINELY_NEW":
        target_nov = (
            "NONTRIVIAL_BRIDGE"
            if (f_role in ("LOAD_BEARING_CLASSICAL", "UNIFYING_CONCEPT") and not extra_axioms)
            else "SHARPENS_PRIOR_ART"
        )
        ref_res["novelty_verdict"] = target_nov
        clamps.append(f"clamped novelty GENUINELY_NEW -> {target_nov} on {rig} rigor")
        nov = target_nov

    if nov in ("KNOWN_BACKGROUND", "TRIVIAL_REPACKAGING") and f_role in (
        "LOAD_BEARING_CLASSICAL",
        "UNIFYING_CONCEPT",
    ):
        target_role = "DECORATIVE_PORT" if foundation == "classical" else "NOT_APPLICABLE"
        ref_res["framework_role"] = target_role
        clamps.append(f"clamped framework_role {f_role} -> {target_role} on {nov}")
        f_role = target_role

    if num_cert:
        if f_role == "UNIFYING_CONCEPT":
            target_role = (
                "LOAD_BEARING_CLASSICAL" if foundation == "classical" else "NOT_APPLICABLE"
            )
            ref_res["framework_role"] = target_role
            clamps.append(
                f"clamped framework_role UNIFYING_CONCEPT -> {target_role} on unconceptualized numerical certificate"
            )
            f_role = target_role
        if nov == "GENUINELY_NEW":
            ref_res["novelty_verdict"] = "SHARPENS_PRIOR_ART"
            clamps.append(
                "clamped novelty GENUINELY_NEW -> SHARPENS_PRIOR_ART on unconceptualized numerical certificate"
            )
            nov = "SHARPENS_PRIOR_ART"
        cert_tag = "[COMPUTATIONAL CERTIFICATE — conceptual proof open]"
        cur_st = str(ref_res.get("sore_thumbs_and_hypotheses") or "").strip()
        if cert_tag.lower() not in cur_st.lower():
            ref_res["sore_thumbs_and_hypotheses"] = (
                f"{cert_tag} {cur_st}".strip()
            )

    # §1.2: Multi-theorem bundle clamp (`top_level_theorem_count >= 3` on non-unification pass)
    if thm_cnt >= 3 and not is_unify_pass:
        clause_debt = True
        if clar == "CRISP":
            ref_res["clarity_verdict"] = "NEEDS_RECAST"
            clar = "NEEDS_RECAST"
            clamps.append(
                f"clamped clarity CRISP -> NEEDS_RECAST ({thm_cnt} bundled top-level theorems on non-unify pass)"
            )

    if clauses >= 7 and not retired and f_role != "UNIFYING_CONCEPT":
        clause_debt = True
        if clauses >= 8 and clar == "CRISP":
            ref_res["clarity_verdict"] = "NEEDS_RECAST"
            clamps.append(
                f"clamped clarity CRISP -> NEEDS_RECAST ({clauses} unbundled clauses with 0 retired lists)"
            )

    return clamps, clause_debt


def _utf8_line_truncate(text: str, max_bytes: int) -> Tuple[str, bool]:
    raw_b = text.encode("utf-8")
    if len(raw_b) <= max_bytes:
        return text, False
    lines = text.splitlines(keepends=True)
    acc: List[str] = []
    used = 0
    for ln in lines:
        lb = len(ln.encode("utf-8"))
        if used + lb > max_bytes:
            break
        acc.append(ln)
        used += lb
    return "".join(acc).rstrip() + "\n...(truncated at UTF-8 byte cap)...\n", True


def _extract_charter_core_sections(md_text: str) -> str:
    """Keep §6, §1, §4, §2 of a Charter (prioritizing Steers & Frontier, skipping §3 File Map & §5 Git)."""
    cleaned = re.sub(r"<!--[\s\S]*?-->", "", md_text)
    sections: Dict[int, List[str]] = {}
    order_seen: List[int] = []
    cur_sec = 0
    sections[0] = []
    order_seen.append(0)
    for ln in cleaned.splitlines():
        m = re.match(r"^##\s+(\d+)\.", ln.strip())
        if m:
            cur_sec = int(m.group(1))
            if cur_sec not in sections:
                sections[cur_sec] = []
                order_seen.append(cur_sec)
        if cur_sec in (3, 5):
            continue
        sections[cur_sec].append(ln)

    priority_order = [0, 6, 1, 4, 2]
    ordered_keys = [k for k in priority_order if k in sections] + [
        k for k in order_seen if k not in priority_order and k not in (3, 5)
    ]
    out_blocks: List[str] = []
    for k in ordered_keys:
        blk = "\n".join(sections[k]).strip()
        if blk:
            out_blocks.append(blk)
    return "\n\n".join(out_blocks).strip()


def build_charter_and_state_bundle(max_bytes: int = 44000) -> Tuple[str, bool]:
    """0-second Python Charter + RESEARCH_STATE.md bundle (Track-first & §6-first, <= 44 KB)."""
    charter_budget = min(26500, max(10000, max_bytes - 14000))
    charter_parts: List[str] = []
    included_charters: List[str] = []
    truncated_charters: List[str] = []
    used_charter_bytes = 0

    charter_sources: List[Tuple[str, str]] = []
    if track_charter_path and Path(track_charter_path).is_file():
        charter_sources.append((track_charter_path, "Track (specializes root; §6->§1->§4->§2)"))
    if Path("PROJECT_CHARTER.md").is_file():
        charter_sources.append(("PROJECT_CHARTER.md", "Root (§6->§1->§4->§2)"))

    for c_path_str, c_desc in charter_sources:
        try:
            raw_core = _extract_charter_core_sections(
                Path(c_path_str).read_text(encoding="utf-8", errors="replace")
            )
        except Exception:
            continue
        block = f"### `{c_path_str}` — {c_desc}\n{raw_core}"
        rem_b = charter_budget - used_charter_bytes - (4 if charter_parts else 0)
        if rem_b < 800:
            truncated_charters.append(c_path_str)
            continue
        capped, was_trunc = _utf8_line_truncate(block, rem_b)
        charter_parts.append(capped)
        included_charters.append(c_path_str)
        used_charter_bytes += len(capped.encode("utf-8")) + (2 if len(charter_parts) > 1 else 0)
        if was_trunc:
            truncated_charters.append(c_path_str)

    charter_block = (
        "\n\n".join(charter_parts)
        if charter_parts
        else "(No Charter file found yet; inspect workspace files.)"
    )
    charter_bytes = len(charter_block.encode("utf-8"))

    rem_for_state = max(8000, max_bytes - charter_bytes - 460)
    sp = Path(state_path)
    state_oversized = False
    state_words = 0
    state_lines = 0
    if sp.is_file():
        try:
            s_full = sp.read_text(encoding="utf-8", errors="replace")
            s_raw = re.sub(r"<!--[\s\S]*?-->", "", s_full).strip()
            state_words = len(s_raw.split())
            state_lines = len(s_full.splitlines())
            state_capped, state_oversized = _utf8_line_truncate(s_raw, rem_for_state)
        except Exception:
            state_capped = "(Unable to read `RESEARCH_STATE.md`.)"
    else:
        state_capped = "(No `RESEARCH_STATE.md` created yet — Cycle 1 initializes it.)"

    if truncated_charters:
        charter_hdr = (
            f"INLINED CHARTER CONSTRAINTS (`Primary foundation: {primary_foundation}` | "
            f"⚠️ TRUNCATED/OMITTED AT BYTE CAP: {', '.join(truncated_charters)} — call `read_file` "
            f"on omitted/truncated sections only if needed)"
        )
    elif included_charters:
        charter_hdr = (
            f"INLINED CHARTER CONSTRAINTS (100% of {', '.join(included_charters)} §1, §2, §4, §6; "
            f"`Primary foundation: {primary_foundation}` — DO NOT re-read Charter §1/§2/§4/§6 unless checking §3 File Map)"
        )
    else:
        charter_hdr = f"INLINED CHARTER CONSTRAINTS (`Primary foundation: {primary_foundation}`)"

    state_budget_hdr = (
        f"INLINED `{state_path}` (currently {state_words} words, {state_lines} lines — "
        f"budget <= 1,800w / 250L; DO NOT run shell wc / Measure-Object!)"
    )
    bundle = (
        f"{charter_hdr}\n"
        f"{charter_block}\n\n"
        f"{state_budget_hdr}\n"
        f"{state_capped}"
    )
    final_bundle, extra_trunc = _utf8_line_truncate(bundle, max_bytes)
    return final_bundle, (state_oversized or extra_trunc)


def discover_recent_kept_notes(limit: int = 4) -> List[Tuple[str, int]]:
    """Return oldest-to-newest `[(rel_posix_path, size_bytes), ...]` up to `limit`."""
    found_rev: List[Tuple[str, int]] = []
    seen: Set[str] = set()
    rpath = Path(results_path)
    if rpath.is_file():
        try:
            rows = rpath.read_text(encoding="utf-8", errors="replace").splitlines()[1:]
            for ln in reversed(rows):
                cols = ln.split("\t")
                if len(cols) >= 6:
                    cand = cols[5].strip().replace("\\", "/")
                    if cand and cand != "-" and cand not in seen:
                        cp = Path(cand)
                        if cp.is_file() and not cp.name.startswith("_draft_"):
                            seen.add(cand)
                            found_rev.append((cand, cp.stat().st_size))
                            if len(found_rev) >= limit:
                                break
        except Exception:
            pass

    if len(found_rev) < limit:
        ndir = Path(notes_dir)
        if ndir.is_dir():
            md_files = sorted(
                (
                    p
                    for p in ndir.glob("*.md")
                    if p.is_file() and not p.name.startswith("_draft_")
                ),
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            for p in md_files:
                rel = os.path.relpath(p, repo_root_resolved).replace("\\", "/")
                if rel not in seen:
                    seen.add(rel)
                    found_rev.append((rel, p.stat().st_size))
                    if len(found_rev) >= limit:
                        break

    found_rev.reverse()
    return found_rev


def format_recent_notes_for_proof_reading(notes_list: List[Tuple[str, int]]) -> str:
    if not notes_list:
        return "No prior cycle notes on disk yet (Cycle 1)."
    lines = []
    for rel_p, sz in notes_list:
        sz_kb = max(1, sz // 1024)
        if sz <= 35000:
            lines.append(
                f"- `{rel_p}` (`{sz_kb} KB` — fits in ONE single `read_file` call; read the full proof!)"
            )
        else:
            lines.append(
                f"- `{rel_p}` (`{sz_kb} KB` legacy >35 KB note — read in TWO `read_file` chunks: "
                f"`StartLine=1, EndLine=130` and `StartLine=131, EndLine=320` so bottom theorems are NOT truncated!)"
            )
    return "\n".join(lines)


_ARXIV_TAGGED_ID_RE = re.compile(
    r"(?:arxiv\s*[:/]\s*|arxiv\.org/(?:abs|pdf|e-print)/)"
    r"((?:\d{4}\.\d{4,5}|[a-z-]+(?:\.[a-z]{2})?/\d{7})(?:v\d+)?)",
    flags=re.IGNORECASE,
)
_ARXIV_BARE_ID_RE = re.compile(
    r"^((?:\d{4}\.\d{4,5}|[a-z-]+(?:\.[a-z]{2})?/\d{7})(?:v\d+)?)(?:\.pdf)?$",
    flags=re.IGNORECASE,
)


def extract_arxiv_ids(items: Iterable[str]) -> List[str]:
    found: List[str] = []
    seen: Set[str] = set()
    for raw in items or ():
        s = str(raw or "").strip()
        if not s:
            continue
        m_bare = _ARXIV_BARE_ID_RE.match(s)
        candidates = [m_bare.group(1)] if m_bare else _ARXIV_TAGGED_ID_RE.findall(s)
        for cid in candidates:
            clean = re.sub(r"\.pdf$", "", cid.strip(), flags=re.IGNORECASE)
            key = re.sub(r"v\d+$", "", clean.lower())
            if clean and key not in seen:
                seen.add(key)
                found.append(clean)
    return found


def _safe_arxiv_slug(arxiv_id: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", arxiv_id.strip()).strip("_") or "preprint"


def unpack_arxiv_eprint_bytes(
    raw_bytes: bytes, max_unpacked_bytes: int = 10_000_000
) -> Tuple[str, bytes, Dict[str, str]]:
    """Classify & unpack arXiv `/e-print/<id>` payload (`tar.gz`, plain `.gz`, `%PDF-`, or raw `.tex`)."""
    if not raw_bytes or len(raw_bytes) < 32:
        return "invalid", b"", {}
    head_l = raw_bytes[:512].lstrip().lower()
    if raw_bytes.startswith(b"%PDF-"):
        return "pdf", raw_bytes, {}
    if head_l.startswith((b"<!doctype", b"<html", b"<?xml")):
        return "html", b"", {}

    files_map: Dict[str, str] = {}
    total_unpacked = 0
    try:
        with tarfile.open(fileobj=io.BytesIO(raw_bytes), mode="r:*") as tf:
            for member in tf.getmembers():
                if not member.isfile() or member.size <= 0 or member.size > max_unpacked_bytes:
                    continue
                rel_name = member.name.replace("\\", "/").lstrip("./")
                if not rel_name or rel_name.startswith("/") or ".." in rel_name.split("/"):
                    continue
                ext = Path(rel_name.lower()).suffix
                if ext not in (".tex", ".sty", ".bbl", ".ltx", ""):
                    continue
                f_obj = tf.extractfile(member)
                if f_obj is None:
                    continue
                chunk = f_obj.read(max_unpacked_bytes - total_unpacked + 1)
                if len(chunk) + total_unpacked > max_unpacked_bytes:
                    break
                if chunk.startswith(b"%PDF-"):
                    continue
                if b"\x00" in chunk[:1024]:
                    continue
                total_unpacked += len(chunk)
                files_map[rel_name] = chunk.decode("utf-8", errors="replace")
        if files_map:
            return "latex", b"", files_map
    except (tarfile.TarError, EOFError, OSError):
        pass

    # ~12% of math arXiv preprints are a single `.tex` file compressed with plain `gzip` (`\x1f\x8b`)
    if raw_bytes[:2] == b"\x1f\x8b":
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(raw_bytes)) as gz:
                decomp = gz.read(max_unpacked_bytes + 1)
            if len(decomp) <= max_unpacked_bytes:
                if decomp.startswith(b"%PDF-"):
                    return "pdf", decomp, {}
                if decomp[:512].lstrip().lower().startswith((b"<!doctype", b"<html")):
                    return "html", b"", {}
                if b"\x00" not in decomp[:1024]:
                    return "latex", b"", {"main.tex": decomp.decode("utf-8", errors="replace")}
        except Exception:
            pass

    if b"\\documentclass" in raw_bytes[:8192] or b"\\begin{document}" in raw_bytes[:16384]:
        return "latex", b"", {"main.tex": raw_bytes[:max_unpacked_bytes].decode("utf-8", errors="replace")}

    return "unknown", b"", {}


_LATEX_INPUT_RE = re.compile(
    r"^\s*\\(?:input|include)\s*(?:\{\s*([^}\s]+)\s*\}|([^\s%{}]+))",
    flags=re.MULTILINE,
)
_STY_MACRO_RE = re.compile(
    r"^\s*\\(?:newcommand|renewcommand|providecommand|DeclareMathOperator|DeclareRobustCommand|def|let)\b[^\r\n]*$"
)


def _strip_latex_comments_and_blobs(tex_src: str) -> str:
    # Omit bulky figure / embedded-data environments (>25 lines) while keeping math intact
    def _omit_big_env(m: Any) -> str:
        env_name = m.group(1)
        body = m.group(0)
        if body.count("\n") > 20 or env_name.lower().startswith("filecontents"):
            return f"% [{env_name} block omitted for compact theorem reading]"
        return body

    cleaned = re.sub(
        r"\\begin\{(tikzpicture|pgfpicture|filecontents\*?)\}[\s\S]*?\\end\{\1\}",
        _omit_big_env,
        tex_src,
    )
    out_lines: List[str] = []
    blank_run = 0
    for raw_ln in cleaned.splitlines():
        if re.match(r"^\s*%", raw_ln):
            continue
        # Strip unescaped trailing `%` comment
        ln = re.sub(r"(?<!\\)%.*$", "", raw_ln).rstrip()
        if not ln.strip():
            blank_run += 1
            if blank_run <= 1:
                out_lines.append("")
        else:
            blank_run = 0
            out_lines.append(ln)
    return "\n".join(out_lines).strip() + "\n"


def flatten_arxiv_latex_bundle(files_map: Dict[str, str], max_chars: int = 450_000) -> str:
    r"""Inline local `.sty` macro lines and `\input`/`\include` `.tex` files into one flat `.tex`."""
    if not files_map:
        return ""
    norm_map = {k.replace("\\", "/").lstrip("./"): v for k, v in files_map.items()}
    lower_lookup = {k.lower(): k for k in norm_map}

    macro_lines: List[str] = []
    seen_macros: Set[str] = set()
    for fname, content in sorted(norm_map.items()):
        if fname.lower().endswith(".sty"):
            for ln in content.splitlines():
                s = re.sub(r"(?<!\\)%.*$", "", ln).strip()
                if s and _STY_MACRO_RE.match(s) and s not in seen_macros:
                    seen_macros.add(s)
                    macro_lines.append(s)

    tex_candidates = [
        k for k in norm_map if k.lower().endswith((".tex", ".ltx")) or "." not in Path(k).name
    ] or list(norm_map.keys())

    def _root_score(k: str) -> Tuple[int, int, int]:
        txt = norm_map[k]
        has_begin = 1 if "\\begin{document}" in txt else 0
        has_cls = 1 if "\\documentclass" in txt else 0
        pref_name = 1 if Path(k).stem.lower() in ("main", "paper", "article", "ms") else 0
        return (has_begin + has_cls, pref_name, len(txt))

    root_key = max(tex_candidates, key=_root_score)

    def _resolve_include(target_raw: str, cur_dir: str) -> Optional[str]:
        t = target_raw.strip().strip("\"'").replace("\\", "/").lstrip("./")
        cands = []
        if cur_dir:
            cands.extend([f"{cur_dir}/{t}", f"{cur_dir}/{t}.tex"])
        cands.extend([t, f"{t}.tex"])
        for c in cands:
            c_clean = os.path.normpath(c).replace("\\", "/").lstrip("./")
            if c_clean in norm_map:
                return c_clean
            if c_clean.lower() in lower_lookup:
                return lower_lookup[c_clean.lower()]
        base_only = Path(t).name.lower()
        for cand_name in (base_only, f"{base_only}.tex"):
            for k_low, k_orig in lower_lookup.items():
                if Path(k_low).name == cand_name:
                    return k_orig
        return None

    def _expand(key: str, stack: Tuple[str, ...], depth: int) -> str:
        if depth > 8 or key in stack:
            return f"% [skipped cyclic/deep include: {key}]"
        src = norm_map.get(key, "")
        cur_dir = str(Path(key).parent).replace("\\", "/")
        if cur_dir == ".":
            cur_dir = ""

        def _sub(m: Any) -> str:
            tok = (m.group(1) or m.group(2) or "").strip()
            resolved = _resolve_include(tok, cur_dir)
            if resolved is None:
                return m.group(0)
            return f"\n% --- begin inlined {resolved} ---\n" + _expand(
                resolved, stack + (key,), depth + 1
            ) + f"\n% --- end inlined {resolved} ---\n"

        return _LATEX_INPUT_RE.sub(_sub, src)

    expanded = _expand(root_key, (), 0)
    header_macros = (
        "% --- Local .sty macro definitions ---\n" + "\n".join(macro_lines[:180]) + "\n\n"
        if macro_lines
        else ""
    )
    flat = _strip_latex_comments_and_blobs(header_macros + expanded)
    if len(flat) > max_chars:
        flat = flat[:max_chars].rsplit("\n", 1)[0] + "\n% ...(truncated at max_chars)...\n"
    return flat


_ENV_NAMES_PRIMARY = (
    "theorem",
    "thm",
    "lemma",
    "lem",
    "proposition",
    "prop",
    "corollary",
    "cor",
    "definition",
    "defn",
    "conjecture",
    "question",
)
_ENV_NAMES_SECONDARY = ("remark", "rem", "example", "ex")
_ALL_OUTLINE_ENVS = _ENV_NAMES_PRIMARY + _ENV_NAMES_SECONDARY
_ENV_BEGIN_RE = re.compile(
    r"\\begin\{(" + "|".join(_ALL_OUTLINE_ENVS) + r")\*?\}(?:\[([^\]]*)\])?",
    flags=re.IGNORECASE,
)
_SEC_HEADING_RE = re.compile(
    r"^\s*\\(section|subsection)\*?\{([^}\r\n]{1,140})\}",
    flags=re.IGNORECASE,
)


def extract_latex_outline_markdown(
    flat_tex: str,
    arxiv_id: str,
    flat_rel_path: str = "",
    max_bytes: int = 4400,
) -> str:
    """0-token pure-Python regex outline of sections & theorem/definition headers with line ranges."""
    lines = flat_tex.splitlines()
    head_chunk = "\n".join(lines[:180])
    m_title = re.search(r"\\title(?:\[[^\]]*\])?\{([^{}]{1,220})\}", head_chunk, flags=re.DOTALL)
    title_clean = (
        re.sub(r"\s+", " ", m_title.group(1)).strip() if m_title else f"arXiv:{arxiv_id}"
    )

    ptr_hint = (
        f"Read targeted 40-80 line slices from `{flat_rel_path}` via `read_file(StartLine=..., EndLine=...)`!"
        if flat_rel_path
        else "Verbatim theorem/definition index extracted from arXiv LaTeX source."
    )
    hdr = [
        f"# Verbatim LaTeX Outline — `arXiv:{arxiv_id}` ({title_clean})",
        f"> {ptr_hint}",
        "",
    ]

    entries: List[Tuple[bool, int, str]] = []
    n_lines = len(lines)
    i = 0
    while i < n_lines:
        ln = lines[i]
        m_sec = _SEC_HEADING_RE.match(ln)
        if m_sec:
            lvl = "##" if m_sec.group(1).lower() == "section" else "###"
            sec_title = re.sub(r"\s+", " ", m_sec.group(2)).strip()
            entries.append((True, i + 1, f"{lvl} {sec_title} (`L{i + 1}`)"))
            i += 1
            continue

        m_env = _ENV_BEGIN_RE.search(ln)
        if m_env:
            env_raw = m_env.group(1)
            opt_name = re.sub(r"\s+", " ", (m_env.group(2) or "")).strip()
            start_ln = i + 1
            end_pat = re.compile(r"\\end\{" + re.escape(env_raw) + r"\*?\}", flags=re.IGNORECASE)
            j = i
            body_chunks: List[str] = []
            found_label = ""
            while j < min(n_lines, i + 80):
                cur_l = lines[j]
                if not found_label:
                    ml = re.search(r"\\label\{([^}\s]{1,80})\}", cur_l)
                    if ml:
                        found_label = ml.group(1)
                if j == i:
                    after_b = cur_l[m_env.end() :]
                    body_chunks.append(after_b)
                else:
                    m_end_here = end_pat.search(cur_l)
                    if m_end_here:
                        body_chunks.append(cur_l[: m_end_here.start()])
                        break
                    body_chunks.append(cur_l)
                if j == i and end_pat.search(cur_l[m_env.end() :]):
                    break
                j += 1
            end_ln = min(n_lines, j + 1)
            preview = re.sub(r"\\label\{[^}]*\}", "", " ".join(body_chunks))
            preview = re.sub(r"\s+", " ", preview).strip()[:210]
            is_primary = env_raw.lower() in _ENV_NAMES_PRIMARY
            opt_str = f" [{opt_name}]" if opt_name else ""
            lbl_str = f" (`{found_label}`)" if found_label else ""
            bullet = (
                f"- **{env_raw.capitalize()}**{opt_str}{lbl_str} "
                f"(`L{start_ln}-L{end_ln}`): {preview}"
            )
            entries.append((is_primary, start_ln, bullet))
            i = max(i + 1, j + 1)
            continue
        i += 1

    # Keep primary theorems/definitions + section headers if outline exceeds byte cap
    selected_lines = [txt for _, _, txt in entries]
    body_txt = "\n".join(hdr + selected_lines) + "\n"
    if len(body_txt.encode("utf-8")) > max_bytes:
        prim_lines = [txt for is_p, _, txt in entries if is_p]
        body_txt = "\n".join(hdr + prim_lines) + "\n"
    capped, _ = _utf8_line_truncate(body_txt, max_bytes)
    return capped


def fetch_and_index_arxiv_preprints(
    arxiv_ids: List[str],
    permanent_notes_map: Optional[Dict[str, str]] = None,
    max_fetch: int = 2,
) -> Tuple[List[str], Set[Path]]:
    """Fetch whitelisted `arxiv.org` `/e-print/<id>` source -> flat `.tex` + 0-token regex outline."""
    perm_map = permanent_notes_map or {}
    summaries: List[str] = []
    preserved: Set[Path] = set()
    ref_notes_dir = Path("references/notes")

    for aid in extract_arxiv_ids(arxiv_ids)[:max_fetch]:
        safe_id = _safe_arxiv_slug(aid)
        flat_rel = f"{checks_dir}/_tmp_arxiv_{safe_id}_flat.tex"
        tmp_outline_rel = f"{checks_dir}/_tmp_arxiv_{safe_id}_outline.md"
        perm_outline_rel = perm_map.get(aid, "")

        # Reuse already-cached permanent outline on disk if present and no flat slice needed at startup
        if perm_outline_rel and Path(perm_outline_rel).is_file():
            summaries.append(
                f"- `arXiv:{aid}`: permanent outline already cached at `{perm_outline_rel}`."
            )
            continue

        eprint_url = f"https://arxiv.org/e-print/{aid}"
        req = urllib.request.Request(
            eprint_url,
            headers={"User-Agent": "MachinaPonens/0.4.8 (academic theorem outline indexer)"},
        )
        raw_data = b""
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                raw_data = resp.read(15_000_001)
        except Exception as exc:
            log(f"arXiv e-print fetch skipped for {aid}: {str(exc)[:100]}")
            continue

        if len(raw_data) > 15_000_000:
            log(f"arXiv e-print {aid} > 15 MB; skipping auto-unpack")
            continue

        kind, pdf_bytes, files_map = unpack_arxiv_eprint_bytes(raw_data)
        if kind == "latex" and files_map:
            flat_tex = flatten_arxiv_latex_bundle(files_map)
            if flat_tex.strip():
                fp = Path(flat_rel)
                fp.parent.mkdir(parents=True, exist_ok=True)
                with fp.open("w", encoding="utf-8", newline="\n") as f:
                    f.write(flat_tex)
                preserved.add(fp)

                outline_md = extract_latex_outline_markdown(
                    flat_tex, aid, flat_rel_path=flat_rel
                )
                op = Path(tmp_outline_rel)
                with op.open("w", encoding="utf-8", newline="\n") as f:
                    f.write(outline_md)
                preserved.add(op)

                if perm_outline_rel:
                    ref_notes_dir.mkdir(parents=True, exist_ok=True)
                    perm_md = extract_latex_outline_markdown(flat_tex, aid, flat_rel_path="")
                    with Path(perm_outline_rel).open("w", encoding="utf-8", newline="\n") as f:
                        f.write(perm_md)
                    summaries.append(
                        f"- `arXiv:{aid}`: unpacked LaTeX source (`{flat_rel}`) + permanent theorem outline `{perm_outline_rel}` (read `{perm_outline_rel}` first, then targeted `StartLine`-`EndLine` slices of `{flat_rel}`!)."
                    )
                else:
                    summaries.append(
                        f"- `arXiv:{aid}`: unpacked LaTeX source (`{flat_rel}`) + 0-token theorem outline `{tmp_outline_rel}` (read `{tmp_outline_rel}` first, then targeted 40-80 line slices of `{flat_rel}` — zero binary PDF overhead!)."
                    )
                continue

        if kind == "pdf" and pdf_bytes:
            sz_mb = len(pdf_bytes) / (1024.0 * 1024.0)
            if len(pdf_bytes) <= 2_500_000:
                tmp_pdf_rel = f"{checks_dir}/_tmp_pdf_{safe_id}.pdf"
                pp = Path(tmp_pdf_rel)
                pp.parent.mkdir(parents=True, exist_ok=True)
                pp.write_bytes(pdf_bytes)
                preserved.add(pp)
                summaries.append(
                    f"- `arXiv:{aid}`: PDF-only submission (`{sz_mb:.1f} MB`, `<= 2.5 MB`) saved to `{tmp_pdf_rel}` (if read via `read_file`, cache a 15-line theorem digest in `references/notes/` immediately)."
                )
            else:
                summaries.append(
                    f"- `arXiv:{aid}`: PDF-only submission (`{sz_mb:.1f} MB > 2.5 MB`); skipped raw PDF caching to avoid 100k-token multimodal context blowup."
                )

    return summaries, preserved


def _parse_paper_stem_key(raw_stem: str) -> Tuple[str, str, str]:
    """Return `(clean_base, '<first_author>_<year>', '<first_title_token>')` for symmetric PDF/note matching."""
    norm = re.sub(r"[^a-z0-9_-]+", "_", raw_stem.strip().lower()).strip("_")
    base = re.sub(r"_(?:outline|digest|audit|notes?)$", "", norm)
    tokens = [t for t in re.split(r"[_-]+", base) if t]
    yr_idx = next(
        (i for i, t in enumerate(tokens) if re.match(r"^(?:19|20)\d{2}[a-z]?$", t)),
        None,
    )
    if yr_idx is None or yr_idx < 1:
        return base, "", ""
    ay = f"{tokens[0]}_{tokens[yr_idx]}"
    after = [
        t
        for t in tokens[yr_idx + 1 :]
        if t not in ("outline", "notes", "note", "audit", "digest", "et", "al", "etal")
    ]
    return base, ay, (after[0] if after else "")


def _pdf_stem_already_indexed(pdf_stem: str, existing_note_lows: Set[str]) -> bool:
    """Match PDF stem against `references/notes/*.md` without multi-author `<Author1>_<Author2>` collisions."""
    if not pdf_stem.strip() or not existing_note_lows:
        return False
    p_base, p_ay, p_title = _parse_paper_stem_key(pdf_stem)
    if not p_base:
        return False
    p_trunc = p_base[:48].strip("_")
    for n in existing_note_lows:
        n_base, n_ay, n_title = _parse_paper_stem_key(n)
        if not n_base:
            continue
        if p_base in n_base or n_base in p_base or (p_trunc and p_trunc in n_base):
            return True
        if p_ay and p_ay == n_ay:
            if not p_title or not n_title or p_title == n_title:
                return True
    return False


def index_unindexed_local_arxiv_pdfs_on_startup(max_startup_fetch: int = 2) -> int:
    """For local `references/*.pdf` linked to an `arXiv:` ID in `LITERATURE.md` without a `references/notes/` digest, cache a 0-token outline."""
    ref_dir = Path("references")
    lit_file = ref_dir / "LITERATURE.md"
    if not ref_dir.is_dir() or not lit_file.is_file():
        return 0
    local_pdfs = sorted(p.name for p in ref_dir.glob("*.pdf"))
    if not local_pdfs:
        return 0
    notes_sub = ref_dir / "notes"
    existing_note_lows = (
        {p.stem.lower() for p in notes_sub.glob("*.md")} if notes_sub.is_dir() else set()
    )
    try:
        lit_lines = lit_file.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return 0

    perm_targets: Dict[str, str] = {}
    ordered_ids: List[str] = []
    for pdf_name in local_pdfs:
        stem = Path(pdf_name).stem
        if _pdf_stem_already_indexed(stem, existing_note_lows):
            continue
        matching_lines = [ln for ln in lit_lines if pdf_name.lower() in ln.lower()]
        aids = extract_arxiv_ids(matching_lines)
        if aids:
            aid = aids[0]
            clean_note_stem = re.sub(r"[^A-Za-z0-9_-]+", "_", stem)[:48].strip("_")
            perm_targets[aid] = f"references/notes/{clean_note_stem}_outline.md"
            ordered_ids.append(aid)
            if len(ordered_ids) >= max_startup_fetch:
                break

    if not ordered_ids:
        return 0
    sums, tmp_created = fetch_and_index_arxiv_preprints(
        ordered_ids, permanent_notes_map=perm_targets, max_fetch=max_startup_fetch
    )
    for tp in tmp_created:
        try:
            tp.unlink(missing_ok=True)
        except Exception:
            pass
    return len(sums)


def compact_oversized_literature_md(max_bytes: int = 42_000) -> Optional[str]:
    """Block-boundary-safe compaction of `> 42` KB `references/LITERATURE.md` into `LITERATURE_ARCHIVE.md`."""
    lit_path = Path("references/LITERATURE.md")
    if not lit_path.is_file():
        return None
    try:
        raw = lit_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    if len(raw.encode("utf-8")) <= max_bytes:
        return None

    # Gather protected tokens from Charters, `RESEARCH_STATE.md`, local PDFs, and `references/notes/`
    ref_texts: List[str] = []
    for p_cand in (
        Path("PROJECT_CHARTER.md"),
        Path(track_charter_path) if track_charter_path else None,
        Path(state_path),
    ):
        if p_cand is not None and p_cand.is_file():
            try:
                ref_texts.append(p_cand.read_text(encoding="utf-8", errors="replace"))
            except Exception:
                pass
    protected_corpus_low = "\n".join(ref_texts).lower()
    local_pdf_names = [
        p.name.lower() for p in Path("references").glob("*.pdf")
    ] if Path("references").is_dir() else []
    local_note_stems = [
        p.stem.lower().replace("_outline", "")
        for p in Path("references/notes").glob("*.md")
    ] if Path("references/notes").is_dir() else []

    lines = raw.splitlines()
    # Locate start of Section 2 (or first non-Requested-PDFs main body section)
    body_start_idx = None
    seen_h2 = 0
    for idx, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("## "):
            seen_h2 += 1
            if not re.search(r"requested\s+pdfs?|paywalled|missing\s+pdfs?", s, flags=re.IGNORECASE) and (
                seen_h2 >= 2 or idx > 4
            ):
                body_start_idx = idx + 1
                break
    if body_start_idx is None:
        return None

    header_lines = lines[:body_start_idx]
    body_lines = lines[body_start_idx:]

    # Split strictly on top-level paper entry boundaries (`### ` or top-level `- **` / `* **` / `1. **`)
    preamble_lines: List[str] = []
    blocks: List[List[str]] = []
    cur_block: Optional[List[str]] = None
    in_comment = False
    for ln in body_lines:
        s = ln.strip()
        if "<!--" in s and "-->" not in s:
            in_comment = True
        if in_comment:
            if cur_block is None:
                preamble_lines.append(ln)
            else:
                cur_block.append(ln)
            if "-->" in s:
                in_comment = False
            continue

        is_entry_start = bool(
            re.match(r"^###\s+\S", ln)
            or re.match(r"^(?:[-*]|\d+\.)\s+\*\*", ln)
        )
        if is_entry_start:
            if cur_block is not None:
                blocks.append(cur_block)
            cur_block = [ln]
        elif re.match(r"^##\s+\S", ln) and cur_block is not None:
            # Sub-section divider inside large legacy literature files: attach cleanly before next entry
            blocks.append(cur_block)
            cur_block = [ln]
        else:
            if cur_block is None:
                preamble_lines.append(ln)
            else:
                cur_block.append(ln)
    if cur_block is not None:
        blocks.append(cur_block)

    if len(blocks) <= 35:
        return None

    recent_cutoff = len(blocks) - 35
    kept_blocks: List[List[str]] = []
    archived_blocks: List[List[str]] = []

    for b_idx, blk in enumerate(blocks):
        blk_txt = "\n".join(blk).strip()
        blk_low = blk_txt.lower()
        is_recent = b_idx >= recent_cutoff
        is_verbatim = "verbatim pdf" in blk_low
        has_local_pdf = any(pn in blk_low for pn in local_pdf_names)
        has_local_note = any(ns and ns in blk_low for ns in local_note_stems)
        aids = extract_arxiv_ids([blk_txt])
        cited_by_arxiv = any(aid.lower() in protected_corpus_low for aid in aids)
        m_ay = re.search(r"\*\*([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ' -]{1,32}?)\s*\((\d{4}[a-z]?)\)", blk_txt)
        cited_by_author_year = False
        if m_ay:
            surname = m_ay.group(1).strip().split()[0].lower()
            yr = m_ay.group(2).lower()
            if len(surname) >= 3 and surname in protected_corpus_low and yr in protected_corpus_low:
                cited_by_author_year = True

        if (
            is_recent
            or is_verbatim
            or has_local_pdf
            or has_local_note
            or cited_by_arxiv
            or cited_by_author_year
        ):
            kept_blocks.append(blk)
        else:
            archived_blocks.append(blk)

    if not archived_blocks:
        return None

    arch_path = Path("references/LITERATURE_ARCHIVE.md")
    arch_chunk = "\n\n".join("\n".join(b).rstrip() for b in archived_blocks).strip() + "\n"
    if arch_path.is_file():
        existing_arch = arch_path.read_text(encoding="utf-8", errors="replace").rstrip()
        new_arch = f"{existing_arch}\n\n<!-- Archived {today} -->\n\n{arch_chunk}"
    else:
        new_arch = (
            "# Archived Background & Unverified Literature Entries (`references/LITERATURE_ARCHIVE.md`)\n\n"
            "> Rolled over intact from `references/LITERATURE.md` to keep the active index below the 46 KB single-read limit.\n\n"
            + arch_chunk
        )
    with arch_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(new_arch)

    pointer_line = (
        "> Older `[UNVERIFIED]` / inactive background entries archived intact in "
        "[LITERATURE_ARCHIVE.md](LITERATURE_ARCHIVE.md)."
    )
    has_pointer = "literature_archive.md" in "\n".join(header_lines + preamble_lines).lower()
    rebuilt_parts = ["\n".join(header_lines).rstrip()]
    if not has_pointer:
        rebuilt_parts.append(pointer_line)
    if "\n".join(preamble_lines).strip():
        rebuilt_parts.append("\n".join(preamble_lines).strip())
    rebuilt_parts.append("\n\n".join("\n".join(b).rstrip() for b in kept_blocks).strip())
    new_lit = "\n\n".join(p for p in rebuilt_parts if p) + "\n"
    with lit_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(new_lit)

    return (
        f"Archived {len(archived_blocks)} older unverified entry block(s) to `references/LITERATURE_ARCHIVE.md` "
        f"(`LITERATURE.md`: {len(raw.encode('utf-8')) // 1024} KB -> {len(new_lit.encode('utf-8')) // 1024} KB)"
    )


def _extract_citation_dedup_key(raw_cit: str) -> Tuple[str, str, str, str]:
    """Extract `(first_author_surname_low, 4_digit_year, first_title_tok, doi_tok)` from a citation line."""
    clean = re.sub(r"^[-*\d.\[\]\s]+", "", str(raw_cit or "").strip())
    clean = re.sub(r"[*_`]+", " ", clean)
    m_doi = re.search(r"\b(10\.\d{4,9}/[^\s,;)\]]+)", clean, flags=re.IGNORECASE)
    doi_tok = m_doi.group(1).lower().rstrip(".") if m_doi else ""
    m_yr = re.search(r"\b((?:19|20)\d{2})[a-z]?\b", clean)
    if not m_yr:
        alnum = re.sub(r"[^a-z0-9]+", " ", clean.lower()).strip()
        return alnum[:80], "", "", doi_tok
    yr = m_yr.group(1)
    before = clean[: m_yr.start()].strip()
    first_chunk = re.split(
        r"\s*(?:&|\band\b|\bet\s+al\b|[–—/;])\s*",
        before,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0].strip(" ([{-")
    skip_particles = {
        "van", "von", "de", "del", "der", "di", "la", "le", "st", "da", "du", "dos", "das"
    }
    author = ""
    if "," in first_chunk:
        pre_comma = first_chunk.split(",", 1)[0]
        cand_words = [
            w
            for w in re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'-]*", pre_comma)
            if len(re.sub(r"[^A-Za-zÀ-ÿ]", "", w)) >= 2
            and w.lower() not in skip_particles
        ]
        if cand_words:
            author = re.sub(r"[^a-z0-9]+", "", cand_words[0].lower())
    else:
        cand_words = [
            w
            for w in re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'-]*", first_chunk)
            if len(re.sub(r"[^A-Za-zÀ-ÿ]", "", w)) >= 2
            and w.lower() not in skip_particles
        ]
        if cand_words:
            author = re.sub(r"[^a-z0-9]+", "", cand_words[-1].lower())
    if not author:
        fallback_words = re.findall(r"[A-Za-zÀ-ÿ]{2,}", before)
        if fallback_words:
            author = re.sub(r"[^a-z0-9]+", "", fallback_words[-1].lower())

    after = clean[m_yr.end() :]
    after_no_doi = re.sub(
        r"\b(?:doi\s*[:=]?\s*)?10\.\d{4,9}/[^\s,;)\]]+",
        " ",
        after,
        flags=re.IGNORECASE,
    )
    stop_title = {
        "the", "and", "for", "with", "from", "into", "over", "via", "some",
        "note", "notes", "on", "of", "in", "to", "a", "an", "why", "needed",
        "part", "vol", "arxiv", "doi",
    }
    title_words = [
        re.sub(r"[^a-z0-9]+", "", w.lower())
        for w in re.findall(r"[A-Za-z]{3,}", after_no_doi)
        if w.lower() not in stop_title
    ]
    title_tok = title_words[0] if title_words else ""
    return author, yr, title_tok, doi_tok


def _citation_already_cached_locally(raw_cit: str) -> bool:
    """Return True if a requested citation already has a matching `references/notes/*.md` digest or `references/*.pdf`."""
    author, yr, title_tok, _ = _extract_citation_dedup_key(raw_cit)
    if not author or not yr:
        return False
    ay = f"{author}_{yr}"
    ref_dir = Path("references")
    stems: List[str] = []
    if (ref_dir / "notes").is_dir():
        stems.extend(p.stem.lower() for p in (ref_dir / "notes").glob("*.md"))
    if ref_dir.is_dir():
        stems.extend(p.stem.lower() for p in ref_dir.glob("*.pdf"))
    for st in stems:
        _, n_ay, n_title = _parse_paper_stem_key(st)
        if n_ay == ay:
            if not title_tok or not n_title or title_tok == n_title:
                return True
        elif author in st and yr in st and (not title_tok or title_tok[:6] in st):
            return True
    return False


def normalize_requested_pdf_list(
    existing: Iterable[str], new_items: Iterable[str]
) -> List[str]:
    """Deduplicate paywalled `requested_pdfs` by `(first_author_surname, year)` and drop free `arXiv:` or already-digested papers."""
    result: List[str] = []
    seen_exact: Set[str] = set()
    # Entries: [author, yr, title_tok, doi_tok, result_idx]
    seen_ay: List[List[Any]] = []
    for raw in list(existing or []) + list(new_items or []):
        clean = re.sub(r"\s+", " ", str(raw or "")).strip()
        if not clean:
            continue
        # Free arXiv preprints belong to automatic `.tex` outline fetching, never paywalled Requested PDFs
        if extract_arxiv_ids([clean]):
            continue
        if _citation_already_cached_locally(clean):
            continue
        low = clean.lower()
        if low in seen_exact:
            continue
        author, yr, title_tok, doi_tok = _extract_citation_dedup_key(clean)
        dup_rec: Optional[List[Any]] = None
        if author and yr:
            for rec in seen_ay:
                e_auth, e_yr, e_title, e_doi, _ = rec
                if e_auth == author and e_yr == yr:
                    doi_match = bool(doi_tok and e_doi and doi_tok == e_doi)
                    title_match = bool(not title_tok or not e_title or title_tok == e_title)
                    if doi_match or title_match:
                        dup_rec = rec
                        break
        if dup_rec is not None:
            # Prefer whichever citation string carries an explicit DOI
            if doi_tok and not dup_rec[3]:
                idx_existing = dup_rec[4]
                seen_exact.discard(result[idx_existing].lower())
                result[idx_existing] = clean
                seen_exact.add(low)
                dup_rec[2] = dup_rec[2] or title_tok
                dup_rec[3] = doi_tok
            elif title_tok and not dup_rec[2]:
                dup_rec[2] = title_tok
            continue
        seen_exact.add(low)
        if author and yr:
            seen_ay.append([author, yr, title_tok, doi_tok, len(result)])
        result.append(clean)
    return result


def sanitize_legacy_literature_md() -> Tuple[int, Dict[str, str]]:
    """Upgrade legacy v0.4.6/v0.4.7 `LITERATURE.md` headers and sweep unchecked `arXiv:` entries out of §1 into §2."""
    lit_path = Path("references/LITERATURE.md")
    if not lit_path.is_file():
        return 0, {}
    try:
        orig = lit_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return 0, {}

    lines = orig.splitlines()
    changed = False
    new_header_quote = (
        "> **Keep this index compact (`< 42` KB; older entries roll into `references/LITERATURE_ARCHIVE.md`).** "
        "Read `references/notes/<Author_Year>*.md` theorem outlines/digests and flattened `.tex` slices **first**; "
        "only call `read_file` directly on raw `references/*.pdf` when `<= 2.5` MB and unindexed (never `pypdf`), "
        "immediately caching a 15-line digest in `references/notes/<Author_Year>.md`."
    )

    sec1_idx = None
    sec2_idx = None
    for idx, ln in enumerate(lines):
        s = ln.strip()
        if idx < 12 and "read local pdfs natively via `read_file`" in s.lower():
            lines[idx] = new_header_quote
            changed = True
        if s.startswith("## "):
            if sec1_idx is None and re.search(
                r"requested\s+pdfs?|paywalled|missing\s+pdfs?", s, flags=re.IGNORECASE
            ):
                sec1_idx = idx
                if "paywalled" not in s.lower():
                    lines[idx] = "## 1. Paywalled / Institutional-Access PDFs Only (Free arXiv Preprints Are Fetched Automatically)"
                    changed = True
            elif sec1_idx is not None and sec2_idx is None:
                sec2_idx = idx

    swept_entries: List[str] = []
    swept_arxiv_targets: Dict[str, str] = {}
    if sec1_idx is not None:
        end1 = sec2_idx if sec2_idx is not None else len(lines)
        kept_sec1: List[str] = []
        for ln in lines[sec1_idx + 1 : end1]:
            s = ln.strip()
            is_unchecked_bullet = bool(
                re.match(r"^[-*]\s*\[\s*\]\s+", s)
                or (
                    re.match(r"^(?:[-*]|\d+\.)\s+\*\*", s)
                    and not re.match(r"^[-*]\s*\[[xX]\]", s)
                )
            )
            aids = extract_arxiv_ids([s]) if is_unchecked_bullet else []
            if aids:
                aid = aids[0]
                author, yr, title_tok, _ = _extract_citation_dedup_key(s)
                stem_parts = [p for p in (author.capitalize() if author else "", yr, title_tok[:18]) if p]
                stem = "_".join(stem_parts) if len(stem_parts) >= 2 else f"arxiv_{_safe_arxiv_slug(aid)}"
                clean_stem = re.sub(r"[^A-Za-z0-9_-]+", "_", stem)[:48].strip("_")
                perm_rel = f"references/notes/{clean_stem}_outline.md"
                swept_arxiv_targets[aid] = perm_rel
                cleaned_item = re.sub(r"^([-*])\s*\[\s*\]\s+", r"\1 ", s)
                cleaned_item = re.sub(r"\s*[—-]\s*\*?Why needed:\*?.*$", "", cleaned_item, flags=re.IGNORECASE).strip()
                swept_entries.append(
                    f"{cleaned_item[:210]} — `[OPEN-ACCESS ARXIV — AUTO-INDEXED]` (`arXiv:{aid}`)."
                )
                changed = True
            else:
                kept_sec1.append(ln)

        if swept_entries:
            if sec2_idx is not None:
                after_sec2 = lines[sec2_idx + 1 :]
                lines = (
                    lines[: sec1_idx + 1]
                    + kept_sec1
                    + [lines[sec2_idx], ""]
                    + swept_entries
                    + after_sec2
                )
            else:
                lines = (
                    lines[: sec1_idx + 1]
                    + kept_sec1
                    + ["", "## 2. Compact Cached Papers Index", ""]
                    + swept_entries
                )

    updated = "\n".join(lines).rstrip() + "\n"
    if changed and updated != orig:
        try:
            with lit_path.open("w", encoding="utf-8", newline="\n") as f:
                f.write(updated)
        except Exception:
            return 0, {}
    return len(swept_entries), swept_arxiv_targets


def build_literature_digest() -> str:
    ref_dir = Path("references")
    pdfs = [
        (p.name, p.stat().st_size) for p in sorted(ref_dir.glob("*.pdf"))
    ] if ref_dir.is_dir() else []
    notes_sub = ref_dir / "notes"
    vnotes = sorted(p.name for p in notes_sub.glob("*.md")) if notes_sub.is_dir() else []
    lit_file = ref_dir / "LITERATURE.md"
    arch_file = ref_dir / "LITERATURE_ARCHIVE.md"

    parts = []
    if vnotes:
        parts.append(
            f"- Verbatim theorem digests/outlines in `references/notes/` (READ THESE FIRST!): {', '.join(vnotes[:22])}"
            + (f" (+{len(vnotes) - 22} more)" if len(vnotes) > 22 else "")
        )
    if pdfs:
        fmt_pdfs = [
            f"{nm} ({sz / (1024 * 1024):.1f}MB{'; >2.5MB AVOID raw read_file!' if sz > 2_500_000 else ''})"
            for nm, sz in pdfs[:18]
        ]
        shown = ", ".join(fmt_pdfs) + (f" (+{len(pdfs) - 18} more)" if len(pdfs) > 18 else "")
        parts.append(
            f"- Local PDFs in `references/` (check `references/notes/` or flattened `.tex` slices FIRST; only `read_file` raw `.pdf` if `<= 2.5 MB` and unindexed, then cache a 15-line `references/notes/` digest): {shown}"
        )
    else:
        parts.append("- Local PDFs in `references/`: none yet.")

    req_items = []
    if lit_file.is_file():
        sz_kb = lit_file.stat().st_size // 1024
        arch_note = " (+ `references/LITERATURE_ARCHIVE.md`)" if arch_file.is_file() else ""
        if sz_kb > 35:
            parts.append(
                f"- `references/LITERATURE.md`{arch_note} is `{sz_kb} KB` (>35 KB): DO NOT read wholesale; use targeted line ranges!"
            )
        else:
            parts.append(
                f"- `references/LITERATURE.md`{arch_note} (`{sz_kb} KB`): check before web searches."
            )
        try:
            raw = re.sub(r"<!--[\s\S]*?-->", "", lit_file.read_text(encoding="utf-8", errors="replace"))
            in_req = False
            for ln in raw.splitlines():
                s = ln.strip()
                if not s:
                    continue
                if s.startswith("#"):
                    in_req = bool(
                        re.search(r"requested\s+pdfs?|missing\s+pdfs?|paywalled", s, flags=re.IGNORECASE)
                    )
                    continue
                if re.match(r"^[-*]\s*\[\s*\]\s+", s):
                    req_items.append(s[:150])
                elif in_req and re.match(r"^(?:[-*]|\d+\.)\s+", s) and not re.match(r"^[-*]\s*\[[xX]\]", s):
                    req_items.append(s[:150])
        except Exception:
            pass
    else:
        parts.append(
            "- `references/LITERATURE.md`: not created yet (create with `## 1. Paywalled / Institutional-Access PDFs Only` at TOP)."
        )

    if req_items:
        dedup_req = list(dict.fromkeys(req_items))[:6]
        parts.append("- Open `Paywalled / Requested PDFs`: " + " | ".join(dedup_req))
    return "\n".join(parts)


def _parse_open_backlog_entries() -> List[Tuple[bool, List[str]]]:
    bp = Path(backlog_path)
    if not bp.is_file():
        return []
    try:
        raw = re.sub(r"<!--[\s\S]*?-->", "", bp.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return []
    entries: List[Tuple[bool, List[str]]] = []
    cur: Optional[Tuple[bool, List[str]]] = None
    for ln in raw.splitlines():
        s = ln.strip()
        if not s or s.startswith(">"):
            continue
        if s.startswith("#") or re.match(r"^[-*]\s+\*\*`?\[(?:OPEN|IN-PROGRESS|DONE|DROPPED)", s):
            if cur:
                entries.append(cur)
                cur = None
            if re.search(r"`?\[(?:OPEN|IN-PROGRESS)\]`?", s):
                is_human = bool(re.search(r"`?\[HUMAN\]`?", s, flags=re.IGNORECASE))
                cur = (is_human, [re.sub(r"^#{1,4}\s*", "", s)[:180]])
        elif cur is not None and len(cur[1]) < 2 and s.startswith(("-", "*")):
            cur[1].append("  " + s[:180])
    if cur:
        entries.append(cur)
    entries.sort(key=lambda x: (0 if x[0] else 1))
    return entries


def get_backlog_word_line_counts() -> Tuple[int, int]:
    bp = Path(backlog_path)
    if not bp.is_file():
        return 0, 0
    try:
        full = bp.read_text(encoding="utf-8", errors="replace")
        raw = re.sub(r"<!--[\s\S]*?-->", "", full).strip()
        return len(raw.split()), len(full.splitlines())
    except Exception:
        return 0, 0


def build_open_backlog_digest(max_chars: int = 1500) -> str:
    bl_words, bl_lines = get_backlog_word_line_counts()
    hdr = f"(currently {bl_words}w, {bl_lines}L — budget <= 1,200w; NO shell wc/Measure-Object)"
    entries = _parse_open_backlog_entries()
    if not entries:
        return f"{hdr}\nNo `[OPEN]` items in `IDEA_BACKLOG.md` yet."
    out_lines = [hdr]
    used = 0
    for _, lines_list in entries[:8]:
        block = "\n".join(lines_list)
        if used + len(block) > max_chars and len(out_lines) > 1:
            break
        out_lines.append("- " + block)
        used += len(block) + 3
    return "\n".join(out_lines)


def build_testbed_hint() -> str:
    tb = Path(checks_dir) / "testbed.py"
    if tb.is_file():
        try:
            lc = len(tb.read_text(encoding="utf-8", errors="replace").splitlines())
        except Exception:
            lc = 0
        return f"`{checks_dir}/testbed.py` (`{lc}L <= 250L` reusable stdlib helpers — import in discovery/verifier scripts!)"
    return f"`{checks_dir}/testbed.py` (optional `<= 250L` reusable stdlib helper module)"


def extract_default_focal_target(
    curr_active_dir: str,
    curr_mode: str,
    referee_focal_override: str = "",
) -> str:
    """Deterministic immediate focal target (`next_cycle_focal_tension` advances across macro stages)."""
    if curr_mode == "unify":
        return (
            "UNIFICATION TARGET: Read the full proofs of the recent cycle notes, peel conservative "
            "wrappers, factor repeated sub-proofs or multi-clause lists into ONE common engine lemma, "
            "closure, adjunction, or weaker ambient structure (NO Master Survey Tables!), and retire "
            "superseded formulations into `RESEARCH_STATE.md` §5."
        )
    clean_ref_focal = str(referee_focal_override or "").strip()
    if clean_ref_focal:
        return clean_ref_focal[:420]

    clean_dir = str(curr_active_dir or "").strip()
    if clean_dir and clean_dir.lower() not in GENERIC_DIRECTIONS:
        return clean_dir

    backlog_entries = _parse_open_backlog_entries()
    for is_human, bl_lines in backlog_entries:
        if is_human:
            return " ".join(x.strip() for x in bl_lines)[:360]

    sp = Path(state_path)
    if sp.is_file():
        try:
            raw_s = re.sub(r"<!--[\s\S]*?-->", "", sp.read_text(encoding="utf-8", errors="replace"))
            in_open = False
            for ln in raw_s.splitlines():
                s = ln.strip()
                if s.startswith("## "):
                    in_open = bool(re.search(r"^##\s+3\.|open\s+frontiers", s, flags=re.IGNORECASE))
                    continue
                if in_open and re.match(r"^(?:[-*]|\d+\.)\s+", s):
                    cand = re.sub(r"^(?:[-*]|\d+\.)\s+", "", s).strip()
                    if cand and cand != "..." and not cand.startswith("<"):
                        return cand[:360]
        except Exception:
            pass

    if backlog_entries:
        return " ".join(x.strip() for x in backlog_entries[0][1])[:360]

    for c_file in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
        if c_file.is_file():
            try:
                c_txt = re.sub(r"<!--[\s\S]*?-->", "", c_file.read_text(encoding="utf-8", errors="replace"))
                m = re.search(r"\*\*Original frontier[^*]*\*\*\s*:?\s*([^\r\n]+)", c_txt, flags=re.IGNORECASE)
                if m and m.group(1).strip() and m.group(1).strip() != "...":
                    return m.group(1).strip()[:360]
            except Exception:
                pass
    return clean_dir or "Advance Charter §1's primary `Original frontier` with one crisp theorem or counterexample."


def charter_read_desc() -> str:
    has_root = Path("PROJECT_CHARTER.md").exists()
    has_track = bool(track_charter_path and Path(track_charter_path).exists())
    if has_root and has_track:
        return (
            f"`PROJECT_CHARTER.md` and `{track_charter_path}` "
            f"(`{track_charter_path}` specializes/overrides root for this strand)"
        )
    if has_track:
        return f"`{track_charter_path}`"
    if has_root:
        return "`PROJECT_CHARTER.md`"
    return "(no charter file found yet; inspect existing track state and repo files)"


# ---------------------------------------------------------------------------
# Cross-OS `.running.lock` verification (checks process is alive AND `python`)
# ---------------------------------------------------------------------------
def is_python_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if pid == os.getpid():
        return True
    try:
        if os.name == "nt":
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            STILL_ACTIVE = 259
            handle = ctypes.windll.kernel32.OpenProcess(
                PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid)
            )
            if not handle:
                return False
            try:
                code = ctypes.c_ulong()
                ok = ctypes.windll.kernel32.GetExitCodeProcess(
                    handle, ctypes.byref(code)
                )
                if not (ok and code.value == STILL_ACTIVE):
                    return False
                buf = ctypes.create_unicode_buffer(1024)
                sz = ctypes.c_ulong(1024)
                if ctypes.windll.kernel32.QueryFullProcessImageNameW(
                    handle, 0, buf, ctypes.byref(sz)
                ):
                    exe_name = Path(buf.value).name.lower()
                    if exe_name and "python" not in exe_name:
                        return False
                return True
            finally:
                ctypes.windll.kernel32.CloseHandle(handle)
        else:
            proc_comm = Path(f"/proc/{pid}/comm")
            proc_cmd = Path(f"/proc/{pid}/cmdline")
            if proc_comm.is_file():
                try:
                    comm = proc_comm.read_text(encoding="utf-8", errors="replace").lower()
                    if comm.strip() and "python" not in comm:
                        return False
                except Exception:
                    pass
            elif proc_cmd.is_file():
                try:
                    cmd = proc_cmd.read_text(encoding="utf-8", errors="replace").lower()
                    if cmd.strip() and "python" not in cmd:
                        return False
                except Exception:
                    pass
            try:
                os.kill(pid, 0)
                return True
            except PermissionError:
                return True
            except ProcessLookupError:
                return False
    except Exception:
        return False


lock_conflict_pid = None
if not cwd_guard_failed and lock_path.exists():
    try:
        lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
        old_pid = int(lock_data.get("pid", 0))
        old_ts = float(lock_data.get("started_at", 0.0))
        if (
            old_pid != os.getpid()
            and is_python_pid_alive(old_pid)
            and (time.time() - old_ts) < 21600.0
        ):
            lock_conflict_pid = old_pid
        else:
            lock_path.unlink(missing_ok=True)
    except Exception:
        try:
            lock_path.unlink(missing_ok=True)
        except Exception:
            pass

if cwd_guard_failed:
    cwd_err = (
        f"Refusing to start Machina Ponens in '{repo_root_posix}': directory does not contain "
        ".git, PROJECT_CHARTER.md, RESEARCH_STATE.md, auto_notes/, or references/. Always pass "
        "explicit Cwd='<abs_repo_root>' to run_workflow (or pass allow_init=True on a fresh folder)."
    )
    log(cwd_err)
    print(
        json.dumps(
            {
                "status": "error",
                "track": track_label,
                "error": cwd_err,
            },
            indent=2,
        )
    )
elif lock_conflict_pid is not None:
    msg = (
        f"Another Machina Ponens process (pid={lock_conflict_pid}) is already "
        f"active for track '{track_label}'; exiting to prevent duplicate runs."
    )
    log(msg)
    print(
        json.dumps(
            {
                "status": "already_running",
                "track": track_label,
                "active_pid": lock_conflict_pid,
                "message": msg,
            },
            indent=2,
        )
    )
else:
    try:
        lock_path.write_text(
            json.dumps(
                {
                    "pid": os.getpid(),
                    "started_at": start_time,
                    "track": track_label,
                    "session_id": session_id,
                    "cycle_offset": cycle_offset,
                }
            ),
            encoding="utf-8",
        )

        # Preserve an incoming `_draft_carbon-<k>.md` across startup cleanup!
        startup_preserve: Set[Path] = set()
        if incoming_carbon_draft_path and Path(incoming_carbon_draft_path).exists():
            startup_preserve.add(Path(incoming_carbon_draft_path))

        cleaned_startup = cleanup_tmp_checks(
            include_orphaned_drafts=True, preserve_paths=startup_preserve
        )
        if cleaned_startup:
            log(f"Cleaned {cleaned_startup} leftover draft/_tmp_ file(s) on startup")
        swept_cnt, swept_targets = sanitize_legacy_literature_md()
        if swept_cnt:
            log(f"Swept {swept_cnt} free arXiv item(s) out of LITERATURE.md §1 into §2")
            if not synthesize_only and swept_targets:
                s_sums, s_tmp = fetch_and_index_arxiv_preprints(
                    list(swept_targets.keys()),
                    permanent_notes_map=swept_targets,
                    max_fetch=2,
                )
                for tp in s_tmp:
                    try:
                        tp.unlink(missing_ok=True)
                    except Exception:
                        pass
                if s_sums:
                    log(f"Auto-indexed {len(s_sums)} swept arXiv outline(s) into references/notes/")
        lit_compaction_note = compact_oversized_literature_md(42_000)
        if lit_compaction_note:
            log(lit_compaction_note)
        if not synthesize_only:
            indexed_startup = index_unindexed_local_arxiv_pdfs_on_startup(2)
            if indexed_startup:
                log(f"Indexed {indexed_startup} local arXiv PDF outline(s) into references/notes/")
        pre_ok, pre_git_detail = git_commit_track_files(
            f"research({track_label}): pre-cycle sync (charter, literature index & backlog)"
        )
        if not pre_ok:
            log(f"Pre-cycle git sync warning: {pre_git_detail}")

        def discover_sibling_tracks() -> List[str]:
            siblings = []
            if track and Path("RESEARCH_STATE.md").exists():
                siblings.append("root: `RESEARCH_STATE.md`")
            tracks_base = Path("auto_notes/tracks")
            if tracks_base.is_dir():
                for child in sorted(tracks_base.iterdir()):
                    if child.is_dir() and child.name != track and (child / "RESEARCH_STATE.md").exists():
                        siblings.append(
                            f"{child.name}: `auto_notes/tracks/{child.name}/RESEARCH_STATE.md`"
                        )
            return siblings

        sibling_tracks = discover_sibling_tracks()
        sibling_tracks_block = (
            "Read-only sibling tracks in this repo: " + ", ".join(sibling_tracks)
            if sibling_tracks
            else "No sibling tracks in this repo."
        )

        MODE_GUIDANCE = {
            "balanced": (
                "BALANCED: Advance the #1 Charter frontier via classical-first converses, "
                "subtractive organizing notions, downward ambient drops, and functorial peeling."
            ),
            "explore": (
                "EXPLORE: Hunt high-upside classical converses, 100% classical-input separating "
                "witnesses forcing non-classical structure, or proof-generated concepts."
            ),
            "deepen": (
                "DEEPEN: Hammer one hard `GAP`, downward drop, or 2-step Lemma Ladder "
                "(`[LADDER 1/2]` local obstruction test -> `[LADDER 2/2]` witness -> `unify` assembly)."
            ),
            "unify": (
                "UNIFY (ENGINE-LEMMA ONLY — NO SURVEY TABLES, NO HORIZONTAL PORTS!): "
                "Read recent full proofs, peel wrappers, and prove ONE common engine lemma, "
                "closure/adjunction, or 2-level ambient drop retiring older rows to §5."
            ),
        }

        WORKSPACE_TOOL_PATH_RULE = (
            f"WORKSPACE BOUNDARY: Repo root is `{repo_root_posix}`. Every file tool `Path` MUST resolve "
            f"inside `{repo_root_posix}/` (never touch sibling repos, never swap `{track_label}` for repo root, "
            f"never emit dummy `edit_file` calls)."
        )

        ROLE_SAFETY_REMINDER = (
            f"{WORKSPACE_TOOL_PATH_RULE} Follow `AGENTS.md`: (1) Portable file-relative forward-slash links ONLY "
            f"inside repo `.md` files (never `file:///` or OS paths); (2) Read `references/notes/*.md` & flattened "
            f"`{checks_dir}/_tmp_arxiv_*_flat.tex` slices FIRST (never `pypdf`/`fitz`; `read_file` raw `references/*.pdf` "
            f"only if `<= 2.5 MB` & unindexed, caching a 15-line `references/notes/` digest); (3) Write stdlib-only "
            f"Python scripts in `{checks_dir}/` (reusing `{checks_dir}/testbed.py` `<= 250L` when helpful; NO `numpy`/`scipy`/`sympy`, "
            f"NO inline `python -c`, `WaitMsBeforeAsync: 10000`, `NotificationTimeoutSeconds: 60`, 45s loop guard); "
            f"(4) ONE atomic question & ONE theorem per note (`~1,200-2,000` words, `14-22` KB, `< 27` KB / `360`L, "
            f"1 intuition sentence per definition, `<= 120`-word paragraphs, 1 step/line — NO `\"X, Y, and Z\"` 3-theorem "
            f"bundles, NO `Get-Item`/`Measure-Object`/`wc` shell byte/word-count checks on notes/state/backlog, NO raw "
            f"`\\label{{}}`, promotional labels, or Title-Case slogans); (5) Verify pointed equivalences on chosen data "
            f"$(I,\\otimes,\\dagger)$ and audit transitive `[CITES: Author Year]` pillars; (6) After `finish`, reply `Done.`"
        )

        STAGE_TIMEOUT_PITCH_SEC = 20 * 60.0
        STAGE_TIMEOUT_PI_CRITIC_SEC = 18 * 60.0
        STAGE_TIMEOUT_PROVER_SEC = 70 * 60.0
        STAGE_TIMEOUT_TRIM_SEC = 20 * 60.0
        STAGE_TIMEOUT_REBUTTAL_SEC = 18 * 60.0
        STAGE_TIMEOUT_REFEREE_SEC = 35 * 60.0
        STAGE_TIMEOUT_META_SEC = 35 * 60.0
        STAGE_TIMEOUT_PRIOR_ART_SEC = 35 * 60.0
        STAGE_TIMEOUT_SYNTH_SEC = 35 * 60.0

        class StageWallTimeoutError(Exception):
            """Non-retryable catastrophe wall-clock ceiling for a single subagent turn."""
            pass

        RETRYABLE_KEYWORDS = (
            "403",
            "429",
            "500",
            "502",
            "503",
            "504",
            "529",
            "transport",
            "timeout",
            "temporar",
            "rate limit",
            "rate-limit",
            "ratelimit",
            "connection",
            "unavailable",
            "overloaded",
            "capacity",
            "reset",
            "eof",
            "deadline",
            "output token limit",
            "without calling finish",
            "no summary",
        )

        def _is_retryable_exc(exc: Exception) -> bool:
            if isinstance(exc, StageWallTimeoutError):
                return False
            err_low = str(exc).lower()
            return any(k in err_low for k in RETRYABLE_KEYWORDS)

        def pop_and_free_handle(handles_dict: Dict[str, Any], key: str) -> None:
            h = handles_dict.pop(key, None)
            if h is not None:
                del h

        def free_all_handles(handles_dict: Dict[str, Any]) -> None:
            for k in list(handles_dict.keys()):
                h = handles_dict.pop(k, None)
                if h is not None:
                    del h

        async def run_agent_with_retry(
            prompt_text: str,
            schema: dict,
            role: str = "",
            stage_timeout_sec: float = STAGE_TIMEOUT_REFEREE_SEC,
            resume_nudge_text: Optional[str] = None,
        ):
            """Stateful-handle retry so post-edit `'no summary'` hiccups nudge the SAME agent before fresh fallback."""
            role_name = role or "Workflow Agent"
            backoffs = [
                15.0 + random.uniform(0.0, 8.0),
                45.0 + random.uniform(0.0, 15.0),
            ]
            default_nudge = (
                "Your turn ended before completion. Check current disk contents before re-editing "
                "any file you already updated, immediately call `finish` matching the required JSON "
                "schema, and reply with ONE word (`Done.`)."
            )
            nudge_txt = resume_nudge_text or default_nudge
            one_box: Dict[str, Any] = {"_h": agent(role=role_name)}
            nudged_once = False
            last_exc = None
            try:
                for attempt in range(len(backoffs) + 1):
                    h = one_box.get("_h")
                    if h is None:
                        h = agent(role=role_name)
                        one_box["_h"] = h
                    has_conv = getattr(h, "conversation_id", None) is not None
                    if attempt > 0 and has_conv and not nudged_once:
                        call_prompt = nudge_txt
                        nudged_once = True
                    else:
                        call_prompt = prompt_text
                    try:
                        return await asyncio.wait_for(
                            h(call_prompt, schema), timeout=stage_timeout_sec
                        )
                    except asyncio.TimeoutError:
                        pop_and_free_handle(one_box, "_h")
                        raise StageWallTimeoutError(
                            f"Stage '{role_name}' exceeded {stage_timeout_sec / 60.0:.0f}m wall-clock ceiling"
                        )
                    except Exception as exc:
                        last_exc = exc
                        if not _is_retryable_exc(exc) or attempt >= len(backoffs):
                            raise
                        wait_s = backoffs[attempt]
                        log(
                            f"Transient error on '{role_name}' (attempt {attempt + 1}: {str(exc)[:110]}); "
                            f"retrying in {wait_s:.0f}s..."
                        )
                        await asyncio.sleep(wait_s)
                        if nudged_once:
                            pop_and_free_handle(one_box, "_h")
                            one_box["_h"] = agent(role=f"{role_name} (Fresh Retry)")
                raise last_exc
            finally:
                free_all_handles(one_box)

        async def call_stateful_turn_with_retry(
            handles_dict: Dict[str, Any],
            key: str,
            prompt_text: str,
            schema: dict,
            role_name: str,
            resume_nudge_text: str,
            cold_fallback_prompt: Optional[str] = None,
            stage_timeout_sec: float = STAGE_TIMEOUT_PROVER_SEC,
        ):
            """Duplicate-safe retry for stateful `agent()` handles (+ wall-clock timeout & optional cold fallback)."""
            backoffs = [
                15.0 + random.uniform(0.0, 8.0),
                45.0 + random.uniform(0.0, 15.0),
            ]
            last_exc = None
            for attempt in range(len(backoffs) + 1):
                h = handles_dict.get(key)
                if h is None:
                    h = agent(role=role_name)
                    handles_dict[key] = h
                call_prompt = (
                    prompt_text
                    if (attempt == 0 or getattr(h, "conversation_id", None) is None)
                    else resume_nudge_text
                )
                try:
                    return await asyncio.wait_for(
                        h(call_prompt, schema), timeout=stage_timeout_sec
                    )
                except asyncio.TimeoutError:
                    pop_and_free_handle(handles_dict, key)
                    raise StageWallTimeoutError(
                        f"Stateful stage '{role_name}' exceeded {stage_timeout_sec / 60.0:.0f}m wall-clock ceiling"
                    )
                except Exception as exc:
                    last_exc = exc
                    if not _is_retryable_exc(exc):
                        raise
                    if attempt < len(backoffs):
                        wait_s = backoffs[attempt]
                        log(
                            f"Transient error on stateful '{role_name}' (attempt {attempt + 1}: "
                            f"{str(exc)[:100]}); retrying in {wait_s:.0f}s..."
                        )
                        await asyncio.sleep(wait_s)
                        if attempt == 1 and cold_fallback_prompt is None:
                            pop_and_free_handle(handles_dict, key)
                            handles_dict[key] = agent(role=role_name)
                        continue
                    if cold_fallback_prompt is not None:
                        log(
                            f"Stateful '{role_name}' exhausted retries; freeing handle and running fresh cold fallback"
                        )
                        pop_and_free_handle(handles_dict, key)
                        return await run_agent_with_retry(
                            cold_fallback_prompt,
                            schema,
                            role=f"{role_name} (Cold Fallback)",
                            stage_timeout_sec=stage_timeout_sec,
                        )
                    raise
            raise last_exc

        # -------------------------------------------------------------------
        # JSON Schemas (v0.4.9 — Single-Theorem, 0-Cycle Drift-Gated & Lean: <= +2 net fields/schema)
        # -------------------------------------------------------------------
        NOVELTY_ENUM = [
            "KNOWN_BACKGROUND",
            "TRIVIAL_REPACKAGING",
            "PROVISIONAL_UNREAD",
            "NONTRIVIAL_BRIDGE",
            "SHARPENS_PRIOR_ART",
            "GENUINELY_NEW",
        ]
        FRAMEWORK_ROLE_ENUM = [
            "DECORATIVE_PORT",
            "CONSTRUCTIVE_ONLY",
            "LOAD_BEARING_CLASSICAL",
            "UNIFYING_CONCEPT",
            "NOT_APPLICABLE",
        ]
        AMBIENT_CHANGE_ENUM = [
            "CHARTER_NATIVE",
            "DOWNWARD_DROP",
            "CHARTER_PROTOTYPE",
            "HORIZONTAL_EXTENSION",
        ]

        PITCH_SCHEMA = {
            "type": "object",
            "properties": {
                "angle": {"type": "string"},
                "headline_question": {"type": "string"},
                "ambient_change_kind": {"type": "string", "enum": AMBIENT_CHANGE_ENUM},
                "concrete_obstruction_or_toy_failure": {"type": "string"},
                "mechanism_in_two_plain_sentences": {"type": "string"},
                "minimal_ambient_drop_check": {"type": "string"},
                "classical_statement_after_peeling": {"type": "string"},
                "candidate_theorem_or_reduction": {"type": "string"},
                "proposed_title": {"type": "string"},
                "bonus_side_leads": {"type": "array", "items": {"type": "string"}},
                "blocked_on_human": {"type": "boolean"},
            },
            "required": [
                "angle",
                "headline_question",
                "ambient_change_kind",
                "concrete_obstruction_or_toy_failure",
                "mechanism_in_two_plain_sentences",
                "minimal_ambient_drop_check",
                "classical_statement_after_peeling",
                "candidate_theorem_or_reduction",
                "proposed_title",
                "bonus_side_leads",
                "blocked_on_human",
            ],
        }

        PI_CRITIC_SCHEMA = {
            "type": "object",
            "properties": {
                "desugared_queries_and_hits": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "arxiv_ids_to_fetch": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "gate_audit_summary": {"type": "string"},
                "selected_angle": {"type": "string"},
                "headline_question": {"type": "string"},
                "ambient_change_kind": {"type": "string", "enum": AMBIENT_CHANGE_ENUM},
                "single_theorem_contract": {"type": "string"},
                "pi_pushbacks": {"type": "array", "items": {"type": "string"}},
                "deferred_leads": {"type": "array", "items": {"type": "string"}},
                "requested_pdfs": {"type": "array", "items": {"type": "string"}},
            },
            "required": [
                "desugared_queries_and_hits",
                "arxiv_ids_to_fetch",
                "gate_audit_summary",
                "selected_angle",
                "headline_question",
                "ambient_change_kind",
                "single_theorem_contract",
                "pi_pushbacks",
                "deferred_leads",
                "requested_pdfs",
            ],
        }

        EXPLORER_SCHEMA = {
            "type": "object",
            "properties": {
                "angle": {"type": "string"},
                "node_name": {"type": "string"},
                "status": {
                    "type": "string",
                    "enum": [
                        "completed",
                        "stalled",
                        "blocked_on_human",
                        "session_complete",
                    ],
                },
                "draft_path": {"type": "string"},
                "top_level_theorem_count": {"type": "integer"},
                "used_hypotheses_audit": {"type": "string"},
                "delicate_step_to_check": {"type": "string"},
                "summary": {"type": "string"},
                "deferred_leads": {"type": "array", "items": {"type": "string"}},
                "requested_pdfs": {"type": "array", "items": {"type": "string"}},
                "escalate_to_carbon": {"type": "boolean"},
                "escalation_reason": {"type": "string"},
            },
            "required": [
                "angle",
                "node_name",
                "status",
                "draft_path",
                "top_level_theorem_count",
                "used_hypotheses_audit",
                "delicate_step_to_check",
                "summary",
                "deferred_leads",
                "requested_pdfs",
                "escalate_to_carbon",
                "escalation_reason",
            ],
        }

        REFEREE_SCHEMA = {
            "type": "object",
            "properties": {
                "what_survives_removing_wrapper": {"type": "string"},
                "top_level_theorem_count": {"type": "integer"},
                "unbundled_clause_count": {"type": "integer"},
                "ambient_change_kind": {"type": "string", "enum": AMBIENT_CHANGE_ENUM},
                "uses_extra_set_axioms_beyond_charter": {"type": "boolean"},
                "relies_on_unconceptualized_numerical_certificate": {"type": "boolean"},
                "hostile_rejection_case": {"type": "string"},
                "clean_slug": {"type": "string"},
                "rigor_verdict": {
                    "type": "string",
                    "enum": ["VERIFIED", "GAP", "REFUTED"],
                },
                "clarity_verdict": {
                    "type": "string",
                    "enum": ["CRISP", "NEEDS_RECAST", "SLOP_DISCARD"],
                },
                "novelty_verdict": {"type": "string", "enum": NOVELTY_ENUM},
                "framework_role": {"type": "string", "enum": FRAMEWORK_ROLE_ENUM},
                "retired_formulations": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "sore_thumbs_and_hypotheses": {"type": "string"},
                "gaps_or_counterexamples": {"type": "string"},
                "requested_pdfs": {"type": "array", "items": {"type": "string"}},
                "escalate_to_carbon": {"type": "boolean"},
                "carbon_prompt_brief": {"type": "string"},
                "next_cycle_focal_tension": {"type": "string"},
                "takeaway": {"type": "string"},
                "chat_update": {"type": "string"},
                "should_stop_session": {"type": "boolean"},
            },
            "required": [
                "what_survives_removing_wrapper",
                "top_level_theorem_count",
                "unbundled_clause_count",
                "ambient_change_kind",
                "uses_extra_set_axioms_beyond_charter",
                "relies_on_unconceptualized_numerical_certificate",
                "hostile_rejection_case",
                "clean_slug",
                "rigor_verdict",
                "clarity_verdict",
                "novelty_verdict",
                "framework_role",
                "retired_formulations",
                "sore_thumbs_and_hypotheses",
                "gaps_or_counterexamples",
                "requested_pdfs",
                "escalate_to_carbon",
                "carbon_prompt_brief",
                "next_cycle_focal_tension",
                "takeaway",
                "chat_update",
                "should_stop_session",
            ],
        }

        META_SCHEMA = {
            "type": "object",
            "properties": {
                "desugared_prior_art_and_peeling_checks": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "health_assessment": {
                    "type": "string",
                    "enum": ["PRODUCTIVE", "PIVOT_RECOMMENDED", "STOP_EARLY"],
                },
                "updated_mode": {
                    "type": "string",
                    "enum": ["balanced", "explore", "deepen", "unify"],
                },
                "updated_strategy": {
                    "type": "string",
                    "enum": ["standard", "tournament"],
                },
                "updated_direction": {"type": "string"},
                "substance_verdict": {"type": "string"},
                "plain_english_summary": {"type": "string"},
                "requested_pdfs": {"type": "array", "items": {"type": "string"}},
                "escalate_to_carbon": {"type": "boolean"},
                "carbon_escalation_kind": {
                    "type": "string",
                    "enum": ["proof_crux", "concept_unify"],
                },
                "carbon_node_name": {"type": "string"},
                "carbon_prompt_brief": {"type": "string"},
            },
            "required": [
                "desugared_prior_art_and_peeling_checks",
                "health_assessment",
                "updated_mode",
                "updated_strategy",
                "updated_direction",
                "substance_verdict",
                "plain_english_summary",
                "requested_pdfs",
                "escalate_to_carbon",
                "carbon_escalation_kind",
                "carbon_node_name",
                "carbon_prompt_brief",
            ],
        }

        PRIOR_ART_SCHEMA = {
            "type": "object",
            "properties": {
                "audited_claims": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "claim": {"type": "string"},
                            "desugared_core": {"type": "string"},
                            "status": {
                                "type": "string",
                                "enum": [
                                    "KNOWN_RECOVERED",
                                    "TRIVIAL_REPACKAGING",
                                    "EXTENDS_PRIOR_ART",
                                    "NONTRIVIAL_BRIDGE",
                                    "NEEDS_PRIOR_ART_CHECK",
                                    "APPARENTLY_NEW",
                                ],
                            },
                            "citation_and_delta": {"type": "string"},
                        },
                        "required": [
                            "claim",
                            "desugared_core",
                            "status",
                            "citation_and_delta",
                        ],
                    },
                },
                "requested_pdfs": {"type": "array", "items": {"type": "string"}},
                "summary_note": {"type": "string"},
            },
            "required": ["audited_claims", "requested_pdfs", "summary_note"],
        }

        SYNTH_SCHEMA = {
            "type": "object",
            "properties": {
                "brief_path": {"type": "string"},
                "backlog_updated": {"type": "boolean"},
                "headline": {"type": "string"},
                "substance_verdict": {"type": "string"},
                "carbon_escalations_count": {"type": "integer"},
            },
            "required": [
                "brief_path",
                "backlog_updated",
                "headline",
                "substance_verdict",
                "carbon_escalations_count",
            ],
        }

        TOURNAMENT_PITCH_ROLES = [
            {
                "key": "direct",
                "role": "Direct Classical-First Prover",
            },
            {
                "key": "skeptic",
                "role": "Hostile Skeptic & Classical Reducer",
            },
            {
                "key": "unifier",
                "role": "Unchained Proof-Reading Unifier",
            },
        ]

        log(
            f"Starting research-cycle v0.4.9 | session={session_id} | track={track_label} "
            f"| foundation={primary_foundation} | quota_policy={low_quota_policy} | mode={active_mode_in} "
            f"| strategy={strategy} (active={active_strategy}) "
            f"| rem={(session_deadline_epoch - start_time) / 60.0:.0f}m "
            f"| offset={cycle_offset} (passes={verified_passes_this_session}/{max_session_cycles}, "
            f"reg={regular_cycles_this_session}) "
            f"| notes_since_unify={notes_since_last_unify} | carbon={carbon_budget_remaining} "
            f"| carbon_draft={bool(incoming_carbon_draft_path)} | synth_only={synthesize_only}"
        )

        active_mode = active_mode_in
        active_direction = active_direction_in
        last_macro_direction = last_macro_direction_in
        next_cycle_focal_tension = next_cycle_focal_tension_in
        session_search_ledger: List[str] = list(prior_search_ledger)
        cycle_history = list(prior_recent_cycles)
        meta_history = list(prior_meta_history)
        requested_pdfs = normalize_requested_pdf_list([], prior_requested_pdfs)
        consecutive_errors = 0
        stop_reason = "synthesize_only" if synthesize_only else ""
        last_completed_cycle = cycle_offset
        pending_carbon_escalation: Optional[Dict[str, Any]] = None
        pending_carbon_rebuttal: Optional[Dict[str, Any]] = None
        carbon_worker_to_kill: str = ""
        active_carbon_draft_path = incoming_carbon_draft_path
        active_carbon_draft_meta = dict(incoming_carbon_draft_meta)
        last_chat_update = ""
        last_meta_update = ""
        last_cycle_record: Optional[Dict[str, Any]] = None
        last_completed_at_hm = datetime.now().strftime("%H:%M")
        last_commit_sha = get_git_head()

        def merge_pdfs(new_items: List[str]) -> None:
            merged = normalize_requested_pdf_list(requested_pdfs, new_items or [])
            requested_pdfs[:] = merged

        def append_to_search_ledger(cycle_tag: str, queries_hits: Iterable[str]) -> None:
            existing_low = {x.lower() for x in session_search_ledger}
            for qh in queries_hits or ():
                s = re.sub(r"\s+", " ", str(qh or "")).strip()[:220]
                if not s:
                    continue
                entry = f"[{cycle_tag}] {s}"
                if entry.lower() not in existing_low:
                    session_search_ledger.append(entry)
                    existing_low.add(entry.lower())
            # Bound ledger under ~6 KB (`<= 28` entries)
            if len(session_search_ledger) > 28:
                del session_search_ledger[:-28]

        def is_decorative_or_noncharter_port(rec: dict) -> bool:
            f_role = rec.get("framework_role", "")
            nov = rec.get("novelty_verdict", "")
            if f_role == "DECORATIVE_PORT":
                return True
            if primary_foundation == "classical" and f_role == "CONSTRUCTIVE_ONLY":
                return True
            if nov in ("KNOWN_BACKGROUND", "TRIVIAL_REPACKAGING"):
                return True
            return False

        def detect_post_meta_repackaging_drift() -> bool:
            valid_recent = [c for c in cycle_history if "error" not in c]
            if valid_recent and valid_recent[-1].get("ambient_change_kind") == "HORIZONTAL_EXTENSION" and has_open_charter_frontiers():
                return True
            if cycles_since_meta < 2 or len(valid_recent) < 2:
                return False
            recent_post_meta = [
                c for c in cycle_history[-cycles_since_meta:] if "error" not in c
            ]
            if len(recent_post_meta) < 2:
                return False
            last_two = recent_post_meta[-2:]
            return all(
                is_decorative_or_noncharter_port(c)
                or c.get("clarity_verdict") == "NEEDS_RECAST"
                or (c.get("ambient_change_kind") == "HORIZONTAL_EXTENSION" and has_open_charter_frontiers())
                for c in last_two
            )

        def build_anti_port_steer_block() -> str:
            valid_prev = [c for c in cycle_history if "error" not in c]
            if not valid_prev:
                return ""
            prev = valid_prev[-1]
            if prev.get("ambient_change_kind") == "HORIZONTAL_EXTENSION" and has_open_charter_frontiers():
                return (
                    "\n⚠️ 0-CYCLE HORIZONTAL-DRIFT BLOCK: Previous pass introduced an unrequested "
                    "`HORIZONTAL_EXTENSION` while Charter §1/§6 frontiers remain open! Return "
                    "IMMEDIATELY to Charter §1/§2 (`CHARTER_NATIVE`, `DOWNWARD_DROP`, or `CHARTER_PROTOTYPE`).\n"
                )
            if detect_post_meta_repackaging_drift():
                return (
                    "\n⚠️ DRIFT & REPACKAGING CIRCUIT-BREAKER ACTIVE: Recent cycles produced "
                    "decorative ports, non-charter constructive reproofs, or `NEEDS_RECAST` bloat! "
                    "FORBIDDEN THIS CYCLE: adding horizontal dictionary rows or plugging pointless "
                    "inputs into known spatial theorems. Pitch EITHER: (a) a classical-in -> classical-out "
                    "theorem/converse, (b) a 100% classical-input -> forced-nonclassical obstruction, "
                    "(c) a 6-10 line Collapse Theorem, OR (d) ONE subtractive engine lemma!\n"
                )
            if is_decorative_or_noncharter_port(prev):
                return (
                    f"\n⚠️ ANTI-PORT PIVOT STEER (after `{prev.get('framework_role')}` / "
                    f"`{prev.get('novelty_verdict')}`): Do NOT pitch another wrapper translation or "
                    f"non-charter constructive lift! Pivot to a classical converse, a 100% classical-input "
                    f"separating witness, a Collapse Theorem, or subtractive engine-lemma unification.\n"
                )
            return ""

        def wrap_proof_crux_brief(raw_brief: str) -> str:
            return (
                f"{raw_brief.strip()}\n\n"
                "PRE-ESCALATION BRIEF PEELING & ZFC OBSTRUCTION GUARD (MANDATORY BEFORE PROVING!):\n"
                "1. Peel every input proposed above: confirm all inputs are 100% Charter-native/spatial "
                "(do NOT smuggle pointless sublocale meets like `L(R1) /\\ L(R2)` when a single spatial `R` was "
                "asked, and do NOT assume extra set axioms `CH`, `MA`, `cov(M)=c`, `V=L` beyond Charter ZFC!).\n"
                "2. Check functorial sub-object/hull erasure first (whether `P` preserves meets/closures so "
                "restricted outcome subsets collapse to compact/classical hulls). If a cardinal/structural "
                "lower bound blocks ZFC existence, prove the sharp **ZFC impossibility / collapse / "
                "necessary-condition obstruction** directly instead of weakening inputs!"
            )

        def build_unify_brief(
            recent_notes_list: List[Tuple[str, int]], focus_hint: str = ""
        ) -> str:
            notes_fmt = format_recent_notes_for_proof_reading(recent_notes_list)
            focus_blk = (
                f"\n4. Focal Unification Tension: {focus_hint.strip()}"
                if focus_hint.strip()
                else ""
            )
            return (
                "ENGINE-LEMMA SUBTRACTIVE UNIFICATION & CANONICAL SPINE LOCK (ZERO SURVEY TABLES!):\n"
                "1. Read the ACTUAL FULL PROOFS of the recent kept notes below end-to-end:\n"
                f"{notes_fmt}\n"
                "2. Prove ONE unifying engine lemma, closure operator, adjunction, or 1-2 level downward "
                "ambient drop (`~1,200-1,900` words, `14-20` KB) + `2-3` short corollaries retiring `>= 2` "
                "older rows/lists into `RESEARCH_STATE.md` §5:\n"
                "   - Whenever `>= 2` `[CYCLE-AUXILIARY]` formalisms coexist in `RESEARCH_STATE.md` §1 for "
                "the same target phenomenon, state and prove the exact comparison/forgetful functor between "
                "them and retire the dominated formalism(s) to §5 so `### Canonical Paper Definition Spine` "
                "in §1 prints ONE clean paper-ready §2 definition!\n"
                "3. STRICT BAN: Zero 10-row Master Survey Tables, zero horizontal ports, zero 4th parallel lists!"
                + focus_blk
            )

        def build_round1_pitch_prompt(
            cycle_num: int,
            angle_key: str,
            bundle_txt: str,
            macro_agenda: str,
            focal_target: str,
            recent_notes_2: List[Tuple[str, int]],
            anti_port_block: str,
            active_chat_block: str,
            lit_digest: str,
            backlog_digest: str,
            results_tail: str,
            eff_mode: str,
        ) -> str:
            notes_fmt = format_recent_notes_for_proof_reading(recent_notes_2)
            unvetted_tex = detect_unvetted_tex_in_charter()
            is_audit_agenda = "audit" in macro_agenda.lower()
            tex_list_fmt = ", ".join(f"`{t}`" for t in unvetted_tex)
            tex_audit_line = (
                f" On opening/audit passes, stress-test read-only Charter §3 draft(s) {tex_list_fmt} claims against non-$T_1$/non-Boolean/sheaf prototypes!"
                if (unvetted_tex and (regular_cycles_this_session == 0 or is_audit_agenda))
                else ""
            )
            if eff_mode == "unify" and angle_key in ("direct", "skeptic", "unifier"):
                if angle_key == "direct":
                    stance_block = f"""STANCE — UNIFY ANGLE 1 (`ENGINE-LEMMA FACTORIZER`):
- Read full proofs first:
{notes_fmt}
- Extract ONE repeated proof engine (closure, adjunction, or bare-functor lemma; compare & retire competing `[CYCLE-AUXILIARY]` formalisms to §5; NO Survey Tables!)."""
                elif angle_key == "skeptic":
                    stance_block = f"""STANCE — UNIFY ANGLE 2 (`WRAPPER-PEELING & COLLAPSE REDUCER`):
- Read full proofs first:
{notes_fmt}
- Expose which wrapper, subobject restriction, or helper class collapses classically or erases to hulls in 5-10 lines, retiring duplicate rows to §5."""
                else:
                    stance_block = f"""STANCE — UNIFY ANGLE 3 (`2-LEVEL AMBIENT DROPPER`):
- Read full proofs first:
{notes_fmt}
- Drop ambient structure 1-2 levels downward (sober locale -> join-semilattice/poset; monad -> bare functor), proving ONE minimal-ambient lemma retiring older rows."""
            elif angle_key == "unifier":
                if recent_notes_2:
                    stance_block = f"""STANCE — ANGLE 3 (`UNCHAINED PROOF-READING UNIFIER`):
- Free to ignore Focal Target and simplify downward (`DOWNWARD_DROP`). Read full proofs first:
{notes_fmt}
- Pick ONE natural move: 2-level ambient drop, 1-variable closure/adjunction, functorial hull-erasure collapse, or comparing `[CYCLE-AUXILIARY]` twins to retire one (NO Survey Tables or 4th parallel lists!)."""
                else:
                    stance_block = f"""STANCE — ANGLE 3 (`MINIMAL-AMBIENT FRAMER` — Cycle 1):
- Test the weakest ambient structure (`DOWNWARD_DROP`: poset, join-semilattice, plain category, or classical prototype) where `{focal_target}` already lives, and pitch ONE crisp theorem."""
            elif angle_key == "skeptic":
                stance_block = f"""STANCE — ANGLE 2 (`HOSTILE SKEPTIC, ZFC OBSTRUCTION & 6-LINE REDUCER` — CAN WIN!):
- Collide HEAD-ON with Angle 1 on `FOCAL TARGET` (dismiss degenerate $d=1$/disconnected noise in 1 line).{tex_audit_line}
- EITHER: (a) run a `< 5s` discovery probe (`{checks_dir}/_tmp_pitch_c{cycle_num}_skeptic.py`) to REFUTE the conjecture, (b) prove a 4-8 line subobject/hull-erasure or classical collapse, OR (c) when ZFC existence hits a cardinal/structural bound, pitch the **ZFC impossibility/independence obstruction** (never smuggle pointless meets or `CH`/`MA`!)."""
            else:
                direct_audit_extra = tex_audit_line if is_audit_agenda else ""
                stance_block = f"""STANCE — `{angle_key.upper()}` (`CLASSICAL-FIRST DISCOVERY PROVER`):
- Attack `FOCAL TARGET` on a concrete classical prototype FIRST (`CHARTER_NATIVE` or `CHARTER_PROTOTYPE`), isolate the toy obstacle, and pitch ONE atomic theorem (park extras in `bonus_side_leads`; ZERO `"X, Y, and Z"` bundles!).{direct_audit_extra}"""

            return f"""Round-1 pitch for **Cycle {cycle_num}** (`{track_label}`, mode `{eff_mode}`, `{primary_foundation}`).
Write ZERO `.md` files and run ZERO `search_web` calls! Think in `PITCH_SCHEMA` order and return `~450-700` words via `finish` (reply `Done.`).

{stance_block}

SESSION MACRO-AGENDA
{macro_agenda}

IMMEDIATE FOCAL TARGET (ANGLES 1 & 2)
{focal_target}
{anti_port_block}{active_chat_block}
{MODE_GUIDANCE[eff_mode]}

{bundle_txt}

OPEN `IDEA_BACKLOG.md` LEADS
{backlog_digest}

LITERATURE & `RESULTS.tsv`
{lit_digest}
```
{results_tail}
```

ROUND-1 RULES (`<= 4` MIN, `0-2` TOOL CALLS)
1. Charter & `{state_path}` are inlined above — do NOT re-read them! Only `read_file` recent notes, `references/notes/*.md`, or 1 Charter §3 slice (`.tex` is 100% read-only).
2. **Discovery-First Probe:** On finite/frame/polytope questions, run ONE `< 5s` stdlib discovery script `{checks_dir}/_tmp_pitch_c{cycle_num}_{angle_key}.py` (importing `{checks_dir}/testbed.py` if present) mining small frames `<= 7`, vertices, or LP duals *before* pitching!
3. Pose ONE `headline_question` (`<= 220` chars ending in `?`, zero `"and whether"` or `"X, Y, and Z"` titles). Set `ambient_change_kind` against **Charter §1-§2**: **`HORIZONTAL_EXTENSION` is FORBIDDEN** while Charter §1/§6 frontiers remain open (`DOWNWARD_DROP` & `CHARTER_PROTOTYPE` allowed). In `minimal_ambient_drop_check`, test whether $P(O_m)$ preserves meets/closures erasing subobjects to hulls.
4. {WORKSPACE_TOOL_PATH_RULE} After `finish`, reply `Done.`
"""

        def build_pi_critic_prompt(
            cycle_num: int,
            pitches: List[dict],
            bundle_txt: str,
            macro_agenda: str,
            focal_target: str,
            eff_mode: str,
            lit_digest: str,
        ) -> str:
            valid_angles = [p["angle"] for p in pitches]
            open_frontiers_flag = has_open_charter_frontiers()
            return f"""You are the **Virtual PI Critic & Single-Finalist Prior-Art Falsifier** for Cycle {cycle_num} (track: `{track_label}`, mode: `{eff_mode}`, primary foundation: `{primary_foundation}`).
Interrogate the Round-1 pitch(es) below like a sharp pure-mathematics Principal Investigator: eliminate weaker/off-Charter pitches FIRST, spend **4-6 live `search_web` queries** trying to *falsify novelty* of your single finalist's core lemma (including `Year+1 -> present` follow-ups!), optionally run at most **1 `< 5s` stdlib Python sanity check** (`{checks_dir}/_tmp_pi_c{cycle_num}.py`), and hand **ONE atomic single-question contract** to Round 2.
Write ZERO `.md` files!

SESSION MACRO-AGENDA
{macro_agenda}

THIS CYCLE'S IMMEDIATE FOCAL TARGET
{focal_target}

ROUND-1 PITCH(ES) TO INTERROGATE
```json
{json.dumps(pitches, indent=2)}
```

{bundle_txt}

LOCAL LITERATURE DIGEST
{lit_digest}

FOUR ORTHOGONAL PI GATES (MANDATORY!)
1. **Gate 1 — 0-Cycle `HORIZONTAL_EXTENSION` Block, Sub-Object Erasure & No-Smuggled-Inputs Filter (`open_charter_frontiers={open_frontiers_flag}`):**
   - Measure `ambient_change_kind` strictly against **Charter §1, §2 & §6** (NEVER Cycle {cycle_num - 1}!): **`HORIZONTAL_EXTENSION` is FORBIDDEN** while any Charter §1/§6 frontier remains open! Explicitly ALLOW `CHARTER_NATIVE`, `DOWNWARD_DROP` (stripping unused structure to answer Charter §1/§6), and `CHARTER_PROTOTYPE` (explicit Charter §2/§6 prototypes).
   - **Sub-Object / Hull Erasure & Smuggled-Input Check:** If a pitch restricts outcome subsets/subobjects inside $P(O_m)$ or a fiber, verify it checked whether $P$ preserves meets/closures/embeddings (collapsing subobjects to hulls); reject smuggled pointless meets ($\\mathsf{{L}}R_1 \\wedge \\mathsf{{L}}R_2$ when spatial $R$ was asked), unrequested `CH`/`MA` axioms on ZFC problems (preferring ZFC impossibility/obstruction theorems), and trivial $d=1$/disconnected witnesses.
2. **Gate 2 — Subtractive Simplicity & Optional 2-Step Lemma Ladder (`ASYMMETRIC TASTE RULE`):**
   - **Reject ADDITIVE bloat:** bolted-on clauses, 3rd/4th parallel axiom lists, Master Survey Tables, and `"X, Y, and Z"` 3-theorem bundles.
   - **Protect SUBTRACTIVE engines, ZFC obstructions & `skeptic` collapses:** if a hard Charter target (especially in `deepen` mode) needs a multi-stage build, authorize **Step 1 (`[LADDER 1/2]`, `8-14` KB)** isolating the local necessary-and-sufficient obstruction test (so Step 2 builds the witness and Step 3 `unify` assembles the full theorem) instead of a shallow 3-clause hedge!
3. **Gate 3 — Non-Circular Classical Payoff ("What Survives Removing the Wrapper?"):**
   - On `Primary foundation: classical` tracks, circular pointless inputs or Choice-free reproofs of known spatial results score `DECORATIVE_PORT` / `CONSTRUCTIVE_ONLY` — reject them whenever another pitch offers a classical converse, a 100% classical-input -> forced-nonclassical obstruction, a Collapse Theorem, or genuine proof compression.
4. **Gate 4 — Single-Finalist `search_web` Falsification (`4-6` Queries) & "Pivot Above Routine Synthesis":**
   - Desugar your finalist (`selected_angle` in `{valid_angles}`) into neighboring-field terminology and spend **all `4-6` `search_web` queries** hunting its core lemma in existing literature AND `2020-2026` follow-ups.
   - If the claim follows routinely from `Paper A + Paper B`, state that 3-line baseline and task `single_theorem_contract` strictly with the **separation, obstruction, or converse above it**!
   - Put open-access `arXiv:` IDs in `arxiv_ids_to_fetch` (Python unpacks `.tex` outlines automatically!) and genuinely **paywalled** non-arXiv papers only in `requested_pdfs`.

STRICT SINGLE-QUESTION CONTRACT RULES
- `headline_question`: ONE crisp question (`<= 220` chars, ending in `?`, zero `"and whether"` compound questions, zero `"X, Y, and Z"` titles).
- `single_theorem_contract`: Authorize **ONE atomic theorem, engine lemma, or counterexample** (`14-22` KB, `top_level_theorem_count = 1`). **NEVER stitch unchosen angles' theorems into the contract!** Park unchosen theorems in `deferred_leads` and put only `skeptic`'s sharpest counterexample/hull-erasure challenge in `pi_pushbacks`.
- {WORKSPACE_TOOL_PATH_RULE} After `finish`, reply `Done.`
"""

        def build_round2_turn_prompt(
            cycle_num: int,
            draft_rel_path: str,
            pi_res: dict,
            remaining_min: float,
            fetched_arxiv_summaries: List[str],
            is_unify_cycle_flag: bool,
        ) -> str:
            pushbacks_fmt = "\n".join(
                f"- {pb}" for pb in (pi_res.get("pi_pushbacks") or [])
            ) or "- Verify every deduction and boundary case cleanly."
            hits_list = [
                str(x).strip()
                for x in (pi_res.get("desugared_queries_and_hits") or [])
                if str(x).strip()
            ]
            lit_blocks: List[str] = []
            if fetched_arxiv_summaries:
                lit_blocks.append(
                    "UNPACKED ARXIV `.tex` OUTLINES (READ OUTLINE FIRST, THEN 40-80L `.tex` SLICES — ZERO `search_web`!)\n"
                    + "\n".join(fetched_arxiv_summaries)
                )
            if hits_list:
                lit_blocks.append(
                    "PI PRIOR-ART CHECKS (CITE ONLY IF DIRECTLY SHARPENED/INVOKED — NO LITERATURE DUMPS!)\n"
                    + "\n".join(f"- {h}" for h in hits_list[:6])
                )
            quiet_lit_section = "\n\n" + "\n\n".join(lit_blocks) + "\n" if lit_blocks else ""
            hq_line = (
                f"HEADLINE QUESTION: {pi_res.get('headline_question', '').strip()}\n"
                if str(pi_res.get("headline_question") or "").strip()
                else ""
            )
            wrapper_prose_rule = (
                "- **Wrapper Rule:** If using an elevated localic/topos/categorical wrapper, state its classical specialization after the 2-paragraph opening and end with `## What Survives Removing the Wrapper?` (`3-5` lines). **If purely classical with no elevated wrapper, OMIT both wrapper sections!**"
                if primary_foundation == "classical"
                else "- **Prototype Anchor:** Anchor your theorem on 1-2 concrete models after the opening and end with `## What Survives Removing the Wrapper?`."
            )
            unify_extra = (
                "\n- **Engine-Lemma Unification (`14-20` KB):** Prove ONE common engine lemma / comparison functor retiring dominated `[CYCLE-AUXILIARY]` formalisms — **NO Survey Tables!**"
                if is_unify_cycle_flag
                else ""
            )
            return f"""Round 2 (**Full Proof & Paper Exposition**) of Cycle {cycle_num} (`~{max(0.0, remaining_min):.0f}m` left). Run ZERO `search_web` calls!

{hq_line}SINGLE-THEOREM CONTRACT (`top_level_theorem_count = 1` — PARK EXTRA THEOREMS IN `deferred_leads`!)
{pi_res['single_theorem_contract']}{quiet_lit_section}
PI PUSHBACKS TO RESOLVE OR RESTRICT HONESTLY
{pushbacks_fmt}

MID-PROOF REFACTOR LICENSE
- If writing the proof reveals that your argument factors through a simpler 1-variable closure, adjunction, hull-erasure meet preservation, or weaker ambient structure (join-semilattice, bare functor, finite powerset), **refactor `{draft_rel_path}` before `finish`**: prove that minimal-ambient engine lemma FIRST and deduce the target claim as a `4-6` line corollary!

WRITING & VERIFICATION RULES (`{draft_rel_path}`, TARGET `14-22` KB, HARD `< 27` KB / `360` LINES)
1. Write ONLY to `{draft_rel_path}` (plus stdlib `{checks_dir}/verify_cycle{cycle_num}_<slug>.py`, `_tmp_cycle{cycle_num}_probe.py`, or reusable `{checks_dir}/testbed.py <= 250L`). Never edit `{state_path}`, `{results_path}`, `{backlog_path}`, `LITERATURE.md`, or `.tex` files; never run `git` or shell `Get-Item`/`Measure-Object`/`wc` loops.
2. **Single-Question Structure (NO Top Gate Blockquote, NO `"X, Y, and Z"` 3-Theorem Titles):**
   - Open (`# <Single-Question Title>`) with **two short plain-math paragraphs (`<= 150`w, `0-2` delta `Author Year` citations, zero Title-Case slogans)** stating the question, single Main Theorem, and Charter-anchored setting (`[OBJECT SWITCH: ...]` if modified from Charter §1-§2).
   - Put **1 plain intuition sentence after every new definition** and write `1` justified step per line (`<= 2` helper lemmas -> `1` Main Theorem + `<= 1-2` short corollaries; omit `## Referee Verdict`).
   {wrapper_prose_rule}{unify_extra}
3. **Certificate Honesty:** State in 1 sentence what finite checks verified vs. your infinitary proof; symmetry-average any LP dual vector into a human-checkable proof.
4. **Hypothesis-Sharpness Triad (`used_hypotheses_audit`) & `delicate_step_to_check`:** For EVERY hypothesis $H$ in your Main Theorem header, either **(a)** drop $H$ if unused, **(b)** include a `2-5` line separating counterexample failing without $H$, or **(c)** state `Open sharpness:` in 1 candid sentence; flag your single most delicate deduction step in `delicate_step_to_check`.
5. {ROLE_SAFETY_REMINDER}
"""

        def build_cold_referee_prompt(
            cycle_id_label: str,
            draft_rel_path: str,
            node_title_hint: str,
            winning_angle_hint: str,
            bundle_txt: str,
            macro_agenda: str,
            state_oversized: bool,
            deferred_leads_list: List[str],
            explorer_carbon_note: str,
            prover_audit_notes: str,
            pi_search_notes: str,
            lit_digest: str,
            results_tail: str,
            is_unify_pass: bool,
            rebuttal_context: str = "",
        ) -> str:
            dp_obj = Path(draft_rel_path)
            d_bytes = dp_obj.stat().st_size if dp_obj.is_file() else 0
            d_lines = (
                len(dp_obj.read_text(encoding="utf-8", errors="replace").splitlines())
                if dp_obj.is_file()
                else 0
            )
            if d_bytes > 34_000 or d_lines > 650:
                mid_l = max(1, d_lines // 2)
                end_l = max(mid_l + 1, d_lines)
                draft_read_instr = (
                    f"Read `{draft_rel_path}` (`{d_bytes // 1024} KB`, `{d_lines}` lines `> 34 KB` safety threshold) "
                    f"in **TWO exact `read_file` calls** — `(1) StartLine=1, EndLine={mid_l}` and "
                    f"`(2) StartLine={mid_l + 1}, EndLine={end_l}` — so ZERO bottom proof lines are truncated at 46 KB"
                )
            else:
                draft_read_instr = f"Read `{draft_rel_path}` in full (`1` `read_file` call)"
            bl_w, bl_l = get_backlog_word_line_counts()
            prune_alert = (
                f"\n⚠️ MANDATORY `{state_path}` PRUNING: `{state_path}` exceeded its byte budget! "
                f"Use `write_file(Overwrite=True)` to rewrite `{state_path}` cleanly below `1,600` words "
                f"(`<= 8` active rows in §2), moving superseded rows into `## 5. Superseded & Retired Formulations`!\n"
                if state_oversized
                else ""
            )
            deferred_block = (
                f"Deferred single-tension side-leads to park selectively (top 1-3 genuine leads, 2-3 lines each) in `{backlog_path}` "
                f"(currently {bl_w} words, {bl_l} lines — budget <= 1,200w; DO NOT run shell wc/Measure-Object!):\n"
                + "\n".join(f"- {dl}" for dl in deferred_leads_list[:4])
                if deferred_leads_list
                else f"No new `deferred_leads` to add to `{backlog_path}` (currently {bl_w}w, {bl_l}L — budget <= 1,200w)."
            )
            unify_check = (
                "\n- **UNIFICATION PASS AUDIT:** Verify this draft proves ONE unifying engine lemma / comparison functor / downward drop (NO Master Survey Tables, NO horizontal ports!), updates `### Canonical Paper Definition Spine` in `RESEARCH_STATE.md` §1, and moves `>= 2` subsumed lists/rows into `## 5. Superseded & Retired Formulations` (`retired_formulations`)!"
                if is_unify_pass
                else ""
            )
            carbon_guidance = (
                f"CARBON HIGH ESCALATION (`carbon_budget_remaining={carbon_budget_remaining}`): "
                "Set `escalate_to_carbon: true` ONLY for a deep unresolved `GAP` crux on a core Charter theorem, "
                "AND verify in `carbon_prompt_brief` that all proposed inputs are **100% Charter-native/spatial** "
                "(zero smuggled pointless meets like `L(R1) /\\ L(R2)` and zero unrequested `CH`/`MA` axioms!)."
                if (carbon_budget_remaining > 0 and not str(cycle_id_label).startswith("carbon-"))
                else "CARBON HIGH ESCALATION: Set `escalate_to_carbon: false`."
            )
            rebuttal_hdr = (
                f"\nPOST-REBUTTAL RE-VERIFICATION CONTEXT (CHECK WHETHER THE EXACT GAP WAS CLOSED OR HONESTLY RESTRICTED! "
                f"When updating `{state_path}` §2, replace or update `{cycle_id_label}`'s pre-rebuttal `[GAP]` row in place rather than duplicating it.):\n{rebuttal_context}\n"
                if rebuttal_context
                else ""
            )
            return f"""You are the **One-Shot Cold Hostile Referee & Subtractive State Ratchet** for `{cycle_id_label}` (track: `{track_label}`, primary foundation: `{primary_foundation}`).
You have a fresh context window and ZERO authorship loyalty to `{draft_rel_path}` (candidate: `{node_title_hint}`, angle: `{winning_angle_hint}`).{rebuttal_hdr}

CANDIDATE DRAFT & PROVER CRUX HANDOFF (DO NOT REWRITE OR COPY `{draft_rel_path}` — PYTHON RENAMES IT AUTOMATICALLY!)
- {draft_read_instr}, plus any cited `references/notes/*.md` outlines, `{checks_dir}/testbed.py` (`<= 250L` stdlib if edited), or flattened `{checks_dir}/_tmp_arxiv_*_flat.tex` slices needed to verify every deduction and citation (avoid raw `read_file` on `> 2.5 MB` binary PDFs!).
- **DO NOT call `write_file` to copy `{draft_rel_path}` to a new filename!** Python atomically renames `{draft_rel_path}` using `clean_slug` (or deletes it on `SLOP_DISCARD`). Only use `edit_file` on `{draft_rel_path}` if patching a minor `<= 5`-line localized erratum or restricting an over-broad header quantifier to the verified domain.
{prover_audit_notes}

SESSION MACRO-AGENDA
{macro_agenda}

{bundle_txt}
{prune_alert}
{sibling_tracks_block}

PRIOR-ART SEARCH LEDGER FROM PI CRITIC (DO NOT RE-RUN THESE QUERIES; CAP `search_web` TO `0-3` SUB-LEMMA CHECKS!)
{pi_search_notes}

LOCAL LITERATURE DIGEST & `RESULTS.tsv` TAIL (DO NOT edit `{results_path}`!)
{lit_digest}
```
{results_tail}
```

ORDER-ENFORCED HOSTILE AUDIT (COMMIT TO FACTS BEFORE VERDICT ENUMS!)
1. **Fill `what_survives_removing_wrapper`, `top_level_theorem_count`, `unbundled_clause_count`, `ambient_change_kind`, `uses_extra_set_axioms_beyond_charter`, `relies_on_unconceptualized_numerical_certificate`, and `hostile_rejection_case` FIRST:**
   - State what `{draft_rel_path}` says on concrete classical objects once wrappers are removed + closest `Author Year` (`"Purely classical note (no elevated wrapper)."` if `framework_role == "NOT_APPLICABLE"`).
   - `top_level_theorem_count`: count distinct non-equivalent claims/clauses (`(i) <=> (ii) <=> (iii)` on *one* ambient object = `1`; bundled clauses on separate setups/hypotheses = `2` or `3`; `>= 3` on a non-unification pass clamps to `NEEDS_RECAST`!).
   - `unbundled_clause_count`: count unbundled atomic axiom/condition clauses (`0` if not an axiomatisation/condition list; `>= 6` without a unifying universal property -> `NEEDS_RECAST`).
   - `ambient_change_kind`: classify strictly vs. **Charter §1, §2 & §6** (`CHARTER_NATIVE` | `DOWNWARD_DROP` | `CHARTER_PROTOTYPE` | `HORIZONTAL_EXTENSION` — flag any unrequested problem family like off-Charter DAGs as `HORIZONTAL_EXTENSION`!).
   - `uses_extra_set_axioms_beyond_charter`: `true` if the headline proof assumes `CH`, `MA`, $\\operatorname{{cov}}(\\mathcal{{M}})=\\mathfrak{{c}}$, $\\operatorname{{non}}(\\mathcal{{N}})=\\mathfrak{{c}}$, $V=L$, etc. not authorized by Charter §2.
   - `relies_on_unconceptualized_numerical_certificate`: `true` if the headline claim depends on a hardcoded `>= 8`-term numerical/LP dual table without a human-checkable structural proof.
   - `hostile_rejection_case`: strongest case for an unclosed proof gap (aim a `< 10s` stdlib probe `{checks_dir}/verify_{str(cycle_id_label).replace('-', '')}_<slug>.py` at `delicate_step_to_check` when finite-testable!), missing Hypothesis-Sharpness witness, subobject/hull erasure, smuggled pointless input, or reduction to `Author Year`.{unify_check}
2. **Rigor (`VERIFIED` | `GAP` | `REFUTED`):**
   - Verify pointed/structured equivalences on chosen data $(I,\\otimes,\\dagger,\\text{{cone}})$, Hypothesis-Sharpness Triad accuracy, and transitive `[CITES: Author Year]` pillars. Patch `<= 5`-line localized errata inline (`VERIFIED`); grade unresolved bottlenecks **`GAP`** honestly.
3. **4-Tier Novelty & `framework_role` Decision Table (DO NOT RUBBER-STAMP `NONTRIVIAL_BRIDGE`!):**
   - **Tier 1 (`TRIVIAL_REPACKAGING` + `DECORATIVE_PORT`):** Peeling conservative wrappers reduces to a known classical theorem with zero proof compression.
   - **Tier 2 (`SHARPENS_PRIOR_ART` + `DECORATIVE_PORT` / `CONSTRUCTIVE_ONLY`):** Pointlessness/non-classicality was smuggled into the input hypothesis (e.g. disjoint-dense sublocale meet $\\mathsf{{L}}R_1 \\wedge \\mathsf{{L}}R_2$ instead of one spatial $R$), or Choice-free reproof of a known classical theorem on a classical-default track.
   - **Tier 3 (`SHARPENS_PRIOR_ART` + `LOAD_BEARING_CLASSICAL` | `UNIFYING_CONCEPT` | `NOT_APPLICABLE`) — *Expected default for `~60-70%` of solid verified passes*:** Incremental generalizations within an already-opened framework (e.g. tree/star -> laminar/quotient); finite-prototype switchboard calculations; constructions requiring extra set axioms (`CH`, `MA`, $\\operatorname{{cov}}(\\mathcal{{M}})=\\mathfrak{{c}}$) beyond Charter ZFC; cleaner reproofs of an existing project lemma.
   - **Tier 4 (`NONTRIVIAL_BRIDGE` / `GENUINELY_NEW`):** Strictly reserved for **(a)** a non-trivial equivalence/obstruction between **two independently defined structures** in pure Charter foundations, OR **(b)** one minimal-ambient engine lemma retiring **`>= 2` prior notes/proof chains** into `{state_path}` §5 (note: `"UNIFYING_CONCEPT"` with `0` `retired_formulations` on a non-unify pass is automatically clamped!).
4. **Charter-Anchored `next_cycle_focal_tension` & Delta-Only `chat_update` (`<= 140` words, `0-2` external citations):**
   - Prefix `next_cycle_focal_tension` with the exact Charter anchor it serves (e.g. `[Charter §1] ...` or `[Charter §6 #2] ...`). **FORBIDDEN:** setting a `HORIZONTAL_EXTENSION` `next_cycle_focal_tension` while any Charter §1/§6 frontier remains open! Advance across `SESSION MACRO-AGENDA` / `{state_path}` §3 with a 1-line `Pruned so far:` necessary condition.
   - {explorer_carbon_note} {carbon_guidance}
   - **`chat_update` (`3-4` bullets, `<= 140` words, max `3-4` symbols, `0-2` delta-only external citations):** Strict rendered LaTeX (`$...$` / `$$...$$`, escape JSON backslashes as `\\\\`, ZERO backticked math, expand acronyms on first use, 1 plain sentence anchoring any new object concretely).

SUBTRACTIVE `RESEARCH_STATE.md`, `IDEA_BACKLOG.md` & `LITERATURE.md` UPDATE (NO `RESULTS.tsv` EDIT, NO `git`, NO SHELL `wc`/`Measure-Object`!)
1. Update `{state_path}` (`<= ~1,800` words, `<= 250` lines — **prefer `write_file(Overwrite=True)`** when retiring multiple §2 rows into §5!):
   - Maintain a **`### Canonical Paper Definition Spine`** (`8-14` lines of self-contained math prose/LaTeX in §1 stating the single active foundational definition §2 of the paper would print), keep `<= 1-2` active lists per Charter target object, `<= 3` `[CYCLE-AUXILIARY: C<k>]` concepts total, and `<= 8` active §2 rows, moving superseded formulations to `## 5. Superseded & Retired Formulations` (`retired_formulations`).
   - NEVER stamp `[CHARTER-NATIVE]` onto cycle-introduced auxiliary objects. Keep `## 3. Open Frontiers` anchored to **Charter §1's `Original frontier` at #1** with `Pruned so far:` annotations!
2. {deferred_block}
3. Cache newly verified papers as 1-line (`<= 250` chars) entries in `references/LITERATURE.md` (`## 1. Paywalled / Institutional-Access PDFs Only` at TOP; never list free `arXiv:` links under §1!).
4. {ROLE_SAFETY_REMINDER}
"""

        async def run_step_b_referee_and_commit(
            cycle_id_val: Union[int, str],
            draft_rel_path: str,
            node_title_val: str,
            winning_angle_val: str,
            strategy_label: str,
            mode_label: str,
            deferred_leads_list: List[str],
            explorer_carbon_note: str,
            is_unify_pass: bool,
            prover_audit_notes: str = "",
            pi_search_notes: str = "None recorded in this pass.",
            cycle_temp_preserve: Optional[Set[Path]] = None,
            hot_prover_handles: Optional[Dict[str, Any]] = None,
            hot_prover_key: str = "",
            is_carbon_pass: bool = False,
            defer_commit_on_first_carbon_gap: bool = False,
            rebuttal_context: str = "",
        ) -> dict:
            """Step B Cold Hostile Referee (+ 0-cost-when-verified hot-cache `GAP` rescue), Clamp, Promotion & Commit."""
            global consecutive_errors, cycles_since_meta, last_completed_at_hm
            global last_commit_sha, last_chat_update, last_cycle_record
            global verified_passes_this_session, regular_cycles_this_session, notes_since_last_unify
            global next_cycle_focal_tension, last_macro_direction, opening_spine_locked

            bundle_now, state_oversized_now = build_charter_and_state_bundle(44000)
            lit_now = build_literature_digest()
            tail_now = read_results_tail(8)

            ref_prompt = build_cold_referee_prompt(
                str(cycle_id_val),
                draft_rel_path,
                node_title_val,
                winning_angle_val,
                bundle_now,
                active_direction,
                state_oversized_now,
                deferred_leads_list,
                explorer_carbon_note,
                prover_audit_notes,
                pi_search_notes,
                lit_now,
                tail_now,
                is_unify_pass=is_unify_pass,
                rebuttal_context=rebuttal_context,
            )
            ref_res = await run_agent_with_retry(
                ref_prompt,
                REFEREE_SCHEMA,
                role=f"Cold Hostile Referee ({track_label}/{cycle_id_val})",
                stage_timeout_sec=STAGE_TIMEOUT_REFEREE_SEC,
            )
            merge_pdfs(ref_res.get("requested_pdfs", []))

            # Branch 1: Conditional Hot-Cache In-Workflow Round-2 `GAP` Rebuttal (`0` cost on `VERIFIED`!)
            rem_for_rebuttal = (session_deadline_epoch - time.time()) / 60.0
            if (
                not is_carbon_pass
                and hot_prover_handles is not None
                and hot_prover_key in hot_prover_handles
                and ref_res["rigor_verdict"] in ("GAP", "REFUTED")
                and ref_res["clarity_verdict"] != "SLOP_DISCARD"
                and Path(draft_rel_path).is_file()
                and rem_for_rebuttal >= 35.0
            ):
                phase(f"Cycle {cycle_id_val} Round 2c: Hot-Cache GAP Rebuttal ({hot_prover_key}, {track_label})")
                log(
                    f"Cycle {cycle_id_val} hit {ref_res['rigor_verdict']}; running 1 surgical hot-cache Prover rebuttal turn (rem={rem_for_rebuttal:.1f}m)"
                )
                rebuttal_prompt = f"""The Cold Hostile Referee audited `{draft_rel_path}` and graded it **`{ref_res['rigor_verdict']}`** (`{ref_res['clarity_verdict']}`).

HOSTILE REFEREE OBJECTION & EXACT GAP / COUNTEREXAMPLE
- Hostile rejection case: {ref_res['hostile_rejection_case']}
- Exact gaps or counterexamples: {ref_res['gaps_or_counterexamples']}
- Sore thumbs / hypotheses: {ref_res['sore_thumbs_and_hypotheses']}

ONE-TURN SURGICAL REPAIR OR DOMAIN RESTRICTION (`<= 15` MINUTES — ZERO HAND-WAVING!)
1. Update `{draft_rel_path}` in place: EITHER (a) supply the exact missing rigorous proof step / finite check closing the Referee's objection cleanly, OR (b) restrict your theorem's quantifiers/hypotheses honestly to the exact verified domain (recording the counterexample boundary cleanly as a sharp obstruction).
2. Do NOT bloat `{draft_rel_path}`, do NOT run shell byte-counting commands, and do NOT touch `{state_path}`, `{results_path}`, or `git`.
3. {WORKSPACE_TOOL_PATH_RULE} Call `finish` matching `EXPLORER_SCHEMA` and reply with ONE word (`Done.`).
"""
                reb_ok = False
                reb_summary = ""
                try:
                    reb_res = await call_stateful_turn_with_retry(
                        hot_prover_handles,
                        hot_prover_key,
                        rebuttal_prompt,
                        EXPLORER_SCHEMA,
                        f"Cycle {cycle_id_val} Prover Rebuttal ({hot_prover_key})",
                        f"Finish updating `{draft_rel_path}`, call `finish` matching `EXPLORER_SCHEMA`, and reply `Done.`",
                        stage_timeout_sec=STAGE_TIMEOUT_REBUTTAL_SEC,
                    )
                    reb_ok = True
                    reb_summary = (
                        f"Prover rebuttal summary: {reb_res.get('summary', '')}\n"
                        f"Updated used-hypotheses audit: {reb_res.get('used_hypotheses_audit', '')}\n"
                        f"Delicate step: {reb_res.get('delicate_step_to_check', '')}"
                    )
                    merge_pdfs(reb_res.get("requested_pdfs", []))
                except Exception as reb_exc:
                    log(f"Hot-cache rebuttal warning ({cycle_id_val}, keeping initial verdict): {reb_exc}")
                finally:
                    free_all_handles(hot_prover_handles)

                if reb_ok and Path(draft_rel_path).is_file():
                    phase(f"Cycle {cycle_id_val}: Cold Referee Post-Rebuttal Verification ({track_label})")
                    bundle_reb, state_over_reb = build_charter_and_state_bundle(44000)
                    recheck_ctx = (
                        f"Initial Referee `{ref_res['rigor_verdict']}` objection: {ref_res['gaps_or_counterexamples']}\n"
                        f"{reb_summary}"
                    )
                    recheck_prompt = build_cold_referee_prompt(
                        str(cycle_id_val),
                        draft_rel_path,
                        node_title_val,
                        winning_angle_val,
                        bundle_reb,
                        active_direction,
                        state_over_reb,
                        [],
                        explorer_carbon_note,
                        prover_audit_notes,
                        pi_search_notes,
                        build_literature_digest(),
                        read_results_tail(8),
                        is_unify_pass=is_unify_pass,
                        rebuttal_context=recheck_ctx,
                    )
                    try:
                        ref_res = await run_agent_with_retry(
                            recheck_prompt,
                            REFEREE_SCHEMA,
                            role=f"Cold Referee Re-Verify ({track_label}/{cycle_id_val})",
                            stage_timeout_sec=25 * 60.0,
                        )
                        merge_pdfs(ref_res.get("requested_pdfs", []))
                    except Exception as rev_exc:
                        log(f"Post-rebuttal Referee re-verify failed ({cycle_id_val}, keeping initial verdict): {rev_exc}")
            elif hot_prover_handles is not None:
                free_all_handles(hot_prover_handles)

            # Branch 2: Carbon High `swarm` `GAP` Deferral (`0` extra Carbon budget; worker still asleep on board!)
            rem_carbon_reb = (session_deadline_epoch - time.time()) / 60.0
            if (
                is_carbon_pass
                and defer_commit_on_first_carbon_gap
                and ref_res["rigor_verdict"] == "GAP"
                and ref_res["clarity_verdict"] != "SLOP_DISCARD"
                and Path(draft_rel_path).is_file()
                and rem_carbon_reb >= 30.0
            ):
                log(
                    f"Carbon draft '{draft_rel_path}' ({cycle_id_val}) hit GAP on first audit; "
                    f"deferring promotion for 1 targeted Carbon swarm rebuttal (rem={rem_carbon_reb:.1f}m)"
                )
                cleanup_tmp_checks(
                    include_orphaned_drafts=False,
                    preserve_paths={Path(draft_rel_path)} | (cycle_temp_preserve or set()),
                )
                git_commit_track_files(
                    f"research({track_label}/{cycle_id_val}): pre-rebuttal referee state & literature sync"
                )
                last_commit_sha = get_git_head()
                ref_res["_carbon_rebuttal_deferred"] = True
                return ref_res

            consecutive_errors = 0
            cycles_since_meta += 1

            clamps, clause_debt = apply_verdict_clamp(
                ref_res, primary_foundation, is_unify_pass=is_unify_pass
            )
            if clamps:
                log(f"Referee verdict clamp ({cycle_id_val}): " + "; ".join(clamps))

            dp = Path(draft_rel_path)
            kept_note = ""
            if ref_res["clarity_verdict"] == "SLOP_DISCARD" or not ref_res["clean_slug"].strip():
                ref_res["winning_angle"] = "none_discarded"
                try:
                    dp.unlink(missing_ok=True)
                except Exception:
                    pass
            else:
                ref_res["winning_angle"] = str(ref_res.get("winning_angle") or winning_angle_val)
                if dp.is_file():
                    slug = sanitize_slug(ref_res["clean_slug"], node_title_val)
                    if isinstance(cycle_id_val, int):
                        final_name = f"{today}_cycle-{cycle_id_val}_{slug}.md"
                    else:
                        final_name = f"{today}_{cycle_id_val}_{slug}.md"
                    final_path = Path(notes_dir) / final_name
                    if final_path.exists() and final_path.resolve() != dp.resolve():
                        final_name = f"{today}_{cycle_id_val}_{slug}_{datetime.now().strftime('%H%M')}.md"
                        final_path = Path(notes_dir) / final_name
                    dp.replace(final_path)
                    kept_note = str(final_path).replace("\\", "/")
                    promoted_cnt = promote_cited_tmp_checks(kept_note, cycle_id_val)
                    if promoted_cnt:
                        log(f"Auto-promoted {promoted_cnt} cited _tmp_*.py check script(s) to verify_*.py")
                    ensure_referee_verdict_footer(kept_note, ref_res, primary_foundation)

            # Clean any leftover `_draft_*` or `_tmp_*` files
            cleaned_tmp = cleanup_tmp_checks(include_orphaned_drafts=True)
            if cleaned_tmp:
                log(f"Cleaned {cleaned_tmp} temporary _tmp_/_draft_ file(s)")

            last_completed_at_hm = datetime.now().strftime("%H:%M")
            stamp_full_hm = f"{datetime.now().strftime('%Y-%m-%d')} {last_completed_at_hm}"
            append_results_tsv_row(
                stamp_full_hm,
                cycle_id_val,
                node_title_val,
                ref_res["rigor_verdict"],
                ref_res["clarity_verdict"],
                ref_res["novelty_verdict"],
                ref_res["framework_role"],
                kept_note,
                ref_res["takeaway"],
            )

            short_node = re.sub(r"\s+", " ", node_title_val).strip()[:64]
            if isinstance(cycle_id_val, int):
                c_prefix = commit_prefix.format(cycle=cycle_id_val)
            else:
                c_prefix = (
                    f"research({track}/{cycle_id_val})"
                    if track
                    else f"research({cycle_id_val})"
                )
            cycle_commit_msg = (
                f"{c_prefix}: {short_node} "
                f"[{ref_res['rigor_verdict']}/{ref_res['clarity_verdict']}/{ref_res['novelty_verdict']}/{ref_res['framework_role']}]"
            )
            git_ok, git_detail = git_commit_track_files(cycle_commit_msg)
            if not git_ok:
                log(f"Git commit warning ({cycle_id_val}): {git_detail}")
            last_commit_sha = get_git_head()
            verified_passes_this_session += 1
            if not is_carbon_pass:
                regular_cycles_this_session += 1

            retired_clean = clean_retired_formulations_list(
                ref_res.get("retired_formulations")
            )
            if kept_note:
                if is_unify_pass:
                    opening_spine_locked = True
                if (
                    (is_unify_pass or len(retired_clean) >= 2)
                    and ref_res["rigor_verdict"] == "VERIFIED"
                    and ref_res["clarity_verdict"] == "CRISP"
                ):
                    notes_since_last_unify = 0
                    opening_spine_locked = True
                else:
                    notes_since_last_unify += 1

            amb_kind = str(ref_res.get("ambient_change_kind") or "CHARTER_NATIVE").strip()
            new_focal = str(ref_res.get("next_cycle_focal_tension") or "").strip()
            if amb_kind == "HORIZONTAL_EXTENSION" and has_open_charter_frontiers():
                if new_focal and re.match(r"^\[charter\b", new_focal, flags=re.IGNORECASE):
                    next_cycle_focal_tension = new_focal[:420]
                    last_macro_direction = active_direction
                else:
                    log(
                        f"Blocked HORIZONTAL_EXTENSION next_cycle_focal_tension on {cycle_id_val}; "
                        "snapping focal target back to open Charter frontier"
                    )
                    next_cycle_focal_tension = ""
            elif new_focal:
                next_cycle_focal_tension = new_focal[:420]
                last_macro_direction = active_direction

            last_chat_update = ref_res["chat_update"].strip()
            last_cycle_record = {
                "cycle": cycle_id_val,
                "completed_at": last_completed_at_hm,
                "strategy": strategy_label,
                "next_active_strategy": active_strategy,
                "mode": mode_label,
                "node": node_title_val,
                "winning_angle": ref_res["winning_angle"],
                "ambient_change_kind": amb_kind,
                "top_level_theorem_count": max(
                    1, int(ref_res.get("top_level_theorem_count") or 1)
                ),
                "uses_extra_set_axioms": bool(
                    ref_res.get("uses_extra_set_axioms_beyond_charter", False)
                ),
                "retired_count": len(retired_clean),
                "note_path": kept_note,
                "rigor_verdict": ref_res["rigor_verdict"],
                "clarity_verdict": ref_res["clarity_verdict"],
                "novelty_verdict": ref_res["novelty_verdict"],
                "framework_role": ref_res["framework_role"],
                "unbundled_clause_count": int(ref_res.get("unbundled_clause_count") or 0),
                "clause_debt": clause_debt,
                "what_survives": ref_res["what_survives_removing_wrapper"][:240],
                "sore_thumbs": ref_res["sore_thumbs_and_hypotheses"][:200],
                "gaps_or_counterexamples": ref_res["gaps_or_counterexamples"][:220],
                "escalate_to_carbon": bool(ref_res["escalate_to_carbon"]),
                "commit_sha": last_commit_sha,
                "git_commit": git_detail,
                "takeaway": _clean_tsv_cell(ref_res["takeaway"], 260),
            }
            cycle_history.append(last_cycle_record)
            log(
                f"Referee ({cycle_id_val}): {ref_res['rigor_verdict']}/{ref_res['clarity_verdict']} "
                f"| novelty={ref_res['novelty_verdict']} | role={ref_res['framework_role']} "
                f"| sha={last_commit_sha}"
            )
            return ref_res

        async def maybe_run_meta_strategist(
            at_cycle_label: Union[int, str],
            agent_claimed_done: bool = False,
        ) -> None:
            """Charter-Anchored Meta-Strategist + Mid-Campaign Adversarial Prior-Art & Peeling Check (runs across Carbon boundaries too!)."""
            global last_meta_epoch, cycles_since_meta, last_meta_update, last_commit_sha
            global active_strategy, adaptive_burst_active, stop_reason
            global active_mode, active_direction, last_macro_direction, next_cycle_focal_tension
            global carbon_seq, pending_carbon_escalation

            rem_meta_min = (session_deadline_epoch - time.time()) / 60.0
            since_meta_min = (time.time() - last_meta_epoch) / 60.0
            drift_triggered = detect_post_meta_repackaging_drift()
            force_meta_unstick = drift_triggered or agent_claimed_done
            due_by_cycles = cycles_since_meta >= meta_interval_cycles
            due_by_time = (
                since_meta_min >= meta_interval_minutes and cycles_since_meta >= 2
            )
            min_rem_for_meta = (
                max(wrapup_reserve_min + 12.0, 25.0)
                if force_meta_unstick
                else max(wrapup_reserve_min + 35.0, 50.0)
            )
            if not (
                (due_by_cycles or due_by_time or force_meta_unstick)
                and verified_passes_this_session < max_session_cycles
                and rem_meta_min >= min_rem_for_meta
            ):
                return

            kept_for_meta = discover_recent_kept_notes(4)
            trigger_tag = (
                "CHARTER-DRIFT & REPACKAGING UNSTICK"
                if drift_triggered
                else (
                    "COMPLETION-VERIFY / FRONTIER PIVOT"
                    if agent_claimed_done
                    else "Scheduled Mid-Campaign Audit"
                )
            )
            phase(f"Meta-Strategist ({trigger_tag} after {at_cycle_label})")
            log(
                f"Running Meta-Strategist [{trigger_tag}] after {cycles_since_meta}c / "
                f"{since_meta_min:.1f}m (rem={rem_meta_min:.1f}m)"
            )
            meta_bundle, _ = build_charter_and_state_bundle(44000)
            recent_notes_meta_fmt = format_recent_notes_for_proof_reading(kept_for_meta)
            ledger_tail_fmt = (
                "\n".join(f"- {x}" for x in session_search_ledger[-16:])
                if session_search_ledger
                else "No in-cycle search ledger entries yet."
            )
            adaptive_meta_rule = (
                'ADAPTIVE STRATEGY STEERING: Set `updated_strategy` to `"standard"` for '
                'focused linear proving atop a clean spine, OR `"tournament"` when '
                "pivoting frontiers, unsticking decorative ports, or recasting sore thumbs."
                if strategy == "adaptive"
                else f'Fixed strategy (`{strategy}`); set `updated_strategy` to `"{strategy}"`.'
            )
            unstick_mandate = ""
            if drift_triggered:
                unstick_mandate = (
                    "\n⚠️ UNSTICK & 0-CYCLE HORIZONTAL-DRIFT MANDATE:\n"
                    "Recent pass(es) triggered `HORIZONTAL_EXTENSION`, `DECORATIVE_PORT`, non-charter "
                    "`CONSTRUCTIVE_ONLY`, `TRIVIAL_REPACKAGING`, or `NEEDS_RECAST` bloat! Freeze any "
                    f"off-Charter or exhausted basin under `## 4. Dead Ends, Obstructions & Saturated Translation Basins` in `{state_path}`, "
                    "remove unrequested off-Charter rows from §2, and return strictly to **Charter §1 & §6** "
                    "(or call `STOP_EARLY` if the Charter agenda is genuinely exhausted)!\n"
                )
            elif agent_claimed_done:
                unstick_mandate = (
                    f"\n⚠️ EARLY-COMPLETION AUDIT (`{rem_meta_min:.0f}m` remaining):\n"
                    "Check whether core results are genuinely `LOAD_BEARING_CLASSICAL` / `UNIFYING_CONCEPT` "
                    "(not `DECORATIVE_PORT`), and whether any Charter §1 or `IDEA_BACKLOG.md` item remains open. "
                    "Call `STOP_EARLY` cleanly if finished!\n"
                )

            meta_prompt = f"""You are the **Meta-Strategist, Mid-Campaign Prior-Art Auditor & Editorial Unsticker** [{trigger_tag}] (track: `{track_label}`, primary foundation: `{primary_foundation}`).
{unstick_mandate}
SESSION STATUS
- Remaining time: {rem_meta_min:.1f}m | Carbon budget: {carbon_budget_remaining}
- Original user direction: {direction} | Active direction: {active_direction}
- Strategy: {strategy} (active={active_strategy}) | Active mode: {active_mode} | Completed pass: {at_cycle_label}

{meta_bundle}

RECENT KEPT NOTE PATHS
{recent_notes_meta_fmt}

IN-CYCLE SEARCH LEDGER (DO NOT REPEAT IDENTICAL QUERIES!) & LITERATURE DIGEST
{ledger_tail_fmt}
{build_literature_digest()}

OPEN `IDEA_BACKLOG.md` FRONTIERS & `RESULTS.tsv` TAIL
{build_open_backlog_digest()}
```
{read_results_tail(8)}
```

RECENT CYCLES
{json.dumps(cycle_history[-6:], indent=2)}

TASK
1. **Mid-Campaign Adversarial Prior-Art (`2-4` `search_web` Queries) & Cross-Note Functorial Peeling Audit:**
   - Desugar newly added `{state_path}` §2 rows into neighboring-field classical terms and run **`2-4` `search_web` queries** (skipping queries already in the ledger above, checking `Year+1 -> present` follow-ups!) to catch literature collisions or `Paper A + Paper B` stitchings mid-run (record queries/hits in `desugared_prior_art_and_peeling_checks`).
   - **Cross-Note Sub-Object / Hull Erasure & Multi-Paper Split Check:** Test whether any recent construction erases restricted outcome/subobject data via meet/closure preservation, smuggles a pointless meet ($\\mathsf{{L}}R_1 \\wedge \\mathsf{{L}}R_2$), or branches into a separate companion paper outside Charter §1. Immediately demote unmasked `NONTRIVIAL_BRIDGE` rows in `{state_path}` §2 to `[SHARPENS Author Year]` or `[TRIVIAL_REPACKAGING / DECORATIVE_PORT]`, cache 1-line entries in `references/LITERATURE.md`, and freeze off-Charter `HORIZONTAL_EXTENSION` arcs in §4!
2. **Enforce Subtractive `{state_path}` Hygiene (`<= ~1,800` words, `<= 8` active §2 rows — prefer `write_file(Overwrite=True)` when retiring rows; NO shell `wc`/`Measure-Object`!):**
   - Maintain **`### Canonical Paper Definition Spine`** (`8-14` lines in §1 printing the single active foundational §2 paper definition); if `>= 2` `[CYCLE-AUXILIARY]` formalisms coexist for one target, schedule `updated_mode = "unify"` (or Carbon `concept_unify`) to prove the comparison functor and retire dominated formalisms to §5.
3. **Macro-Steer, ZFC Impossibility Gear & Pre-Peeled Carbon Brief:**
   - Choose `PRODUCTIVE`, `PIVOT_RECOMMENDED`, or `STOP_EARLY`. Pose `updated_direction` as **ONE** Charter-anchored question (or a 2-step `[LADDER 1/2]` obstruction test in `deepen` mode; if ZFC existence hit a cardinal lower bound, steer toward proving a **ZFC impossibility/collapse/forcing-independence obstruction** rather than weakening hypotheses!).
   - {adaptive_meta_rule}
   - If setting `escalate_to_carbon: true` (`"concept_unify"` or `"proof_crux"`), **peel your own `carbon_prompt_brief` first**: verify 100% Charter-native/spatial inputs (zero smuggled pointless meets like $\\mathsf{{L}}R_1 \\wedge \\mathsf{{L}}R_2$ when spatial $R$ is asked, zero unrequested `CH`/`MA` axioms).
   - Write `plain_english_summary` (`<= 70` words, strict rendered LaTeX `$...$`). Do NOT run `git`!
4. {WORKSPACE_TOOL_PATH_RULE} After `finish`, reply `Done.`
"""
            try:
                meta_res = await run_agent_with_retry(
                    meta_prompt,
                    META_SCHEMA,
                    role=f"Meta-Strategist ({track_label})",
                    stage_timeout_sec=STAGE_TIMEOUT_META_SEC,
                )
                last_meta_epoch = time.time()
                cycles_since_meta = 0
                merge_pdfs(meta_res.get("requested_pdfs", []))
                append_to_search_ledger(
                    f"Meta-{at_cycle_label}",
                    meta_res.get("desugared_prior_art_and_peeling_checks") or [],
                )
                last_meta_update = meta_res["plain_english_summary"].strip()
                m_ok, m_git = git_commit_track_files(
                    f"research({track_label}): meta-strategist steer & mid-campaign audit ({at_cycle_label})"
                )
                if not m_ok:
                    log(f"Meta-Strategist git commit warning: {m_git}")
                last_commit_sha = get_git_head()
                meta_history.append(
                    {
                        "at_cycle": at_cycle_label,
                        "trigger": trigger_tag,
                        "prior_art_checks": len(
                            meta_res.get("desugared_prior_art_and_peeling_checks") or []
                        ),
                        "health_assessment": meta_res["health_assessment"],
                        "updated_mode": meta_res["updated_mode"],
                        "updated_strategy": meta_res["updated_strategy"],
                        "updated_direction": meta_res["updated_direction"],
                        "substance_verdict": meta_res["substance_verdict"],
                        "plain_english_summary": last_meta_update,
                    }
                )
                if (
                    strategy == "adaptive"
                    and meta_res.get("updated_strategy") in ("standard", "tournament")
                ):
                    active_strategy = meta_res["updated_strategy"]
                    adaptive_burst_active = (
                        active_strategy == "tournament"
                        and regular_cycles_this_session >= adaptive_tournament_cycles
                    )
                log(
                    f"Meta-Strategist: {meta_res['health_assessment']} "
                    f"| next_mode={meta_res['updated_mode']} | next_strategy={active_strategy}"
                )
                if meta_res["health_assessment"] == "STOP_EARLY":
                    stop_reason = (
                        f"meta_strategist_stop_early ({meta_res['substance_verdict'][:120]})"
                    )
                    log(f"Stopping session cleanly: {stop_reason}")
                    return
                active_mode = meta_res["updated_mode"]
                active_direction = meta_res["updated_direction"]
                last_macro_direction = active_direction
                next_cycle_focal_tension = ""

                meta_node = (
                    meta_res["carbon_node_name"].strip()
                    or "Meta-Strategist Unification / Crux"
                )
                meta_kind = meta_res.get("carbon_escalation_kind") or "concept_unify"
                opening_lock_now = (
                    (not opening_spine_locked)
                    and detect_unsettled_foundations(active_direction)
                    and (max_session_cycles - verified_passes_this_session) >= 2
                )
                if opening_lock_now and meta_kind == "proof_crux" and len(kept_for_meta) >= 2:
                    meta_kind = "concept_unify"
                    meta_node = f"Foundational Spine Lock ({at_cycle_label})"
                if (
                    carbon_budget_remaining > 0
                    and meta_res["escalate_to_carbon"]
                    and meta_res["carbon_prompt_brief"].strip()
                    and not (opening_lock_now and meta_kind == "proof_crux")
                    and (meta_kind != "concept_unify" or len(kept_for_meta) >= 2)
                    and meta_node.lower() not in already_escalated_lower
                    and (session_deadline_epoch - time.time()) / 60.0
                    >= max(wrapup_reserve_min + 18.0, 28.0)
                ):
                    carbon_seq += 1
                    c_id = f"carbon-{carbon_seq}"
                    c_draft = f"{notes_dir}/_draft_{c_id}.md"
                    pending_carbon_escalation = {
                        "source": f"meta_strategist_{at_cycle_label}",
                        "escalation_kind": meta_kind,
                        "carbon_id": c_id,
                        "carbon_draft_path": c_draft,
                        "node_name": meta_node,
                        "crux_brief": (
                            build_unify_brief(
                                kept_for_meta,
                                focus_hint=meta_res["carbon_prompt_brief"].strip(),
                            )
                            if meta_kind == "concept_unify"
                            else wrap_proof_crux_brief(meta_res["carbon_prompt_brief"].strip())
                        ),
                        "recent_note_paths": [p for p, _ in kept_for_meta],
                        "note_path": state_path,
                        "state_path": state_path,
                        "results_path": results_path,
                        "notes_dir": notes_dir,
                        "track": track_label,
                    }
                    stop_reason = "pause_for_carbon"
                    log(f"Meta-Strategist escalated '{meta_node}' [{meta_kind}] to Carbon High ({c_id})")
            except Exception as exc:
                log(f"Meta-Strategist failed (continuing run): {exc}")
                last_meta_epoch = time.time()
                cycles_since_meta = 0

        # -------------------------------------------------------------------
        # Pre-Loop Branch A: Verify Incoming Carbon High Draft (`carbon_draft_path`)!
        # (Supports 1 conditional Carbon `swarm` GAP rebuttal before final promotion!)
        # -------------------------------------------------------------------
        just_finished_carbon_referee = False
        if active_carbon_draft_path:
            c_path_obj = Path(active_carbon_draft_path)
            c_id_label = str(
                active_carbon_draft_meta.get("carbon_id") or f"carbon-{max(1, carbon_seq)}"
            )
            c_kind = str(
                active_carbon_draft_meta.get("escalation_kind") or "proof_crux"
            )
            raw_c_node = str(
                active_carbon_draft_meta.get("node_name")
                or f"Carbon High Pass ({c_kind})"
            )
            c_already_rebutted = bool(
                active_carbon_draft_meta.get("carbon_rebuttal_done", False)
            )
            if c_path_obj.is_file():
                c_node = extract_markdown_h1_title(c_path_obj, raw_c_node)
                phase(f"Cold Hostile Referee on Carbon High Draft ({c_id_label}, {track_label})")
                log(
                    f"Auditing incoming Carbon High draft '{active_carbon_draft_path}' "
                    f"[{c_kind}, rebutted={c_already_rebutted}] via Cold Hostile Referee"
                )
                try:
                    c_ref_res = await run_step_b_referee_and_commit(
                        cycle_id_val=c_id_label,
                        draft_rel_path=active_carbon_draft_path,
                        node_title_val=c_node,
                        winning_angle_val=f"carbon_{c_kind}",
                        strategy_label=f"carbon_{c_kind}",
                        mode_label="unify" if c_kind == "concept_unify" else active_mode,
                        deferred_leads_list=[],
                        explorer_carbon_note="Draft produced by Gemini 4 Carbon (High); do not re-escalate.",
                        is_unify_pass=(c_kind == "concept_unify"),
                        is_carbon_pass=True,
                        defer_commit_on_first_carbon_gap=(
                            not c_already_rebutted and not synthesize_only
                        ),
                        rebuttal_context=(
                            "Re-auditing Carbon High draft after 1 targeted swarm rebuttal; update/replace any pre-rebuttal [GAP] row for this node in RESEARCH_STATE.md §2."
                            if c_already_rebutted
                            else ""
                        ),
                    )
                    if c_ref_res.get("_carbon_rebuttal_deferred"):
                        verify_scripts = sorted(
                            str(p).replace("\\", "/")
                            for p in Path(checks_dir).glob("verify_*.py")
                        )[-3:]
                        pending_carbon_rebuttal = {
                            "carbon_id": c_id_label,
                            "escalation_kind": c_kind,
                            "carbon_draft_path": active_carbon_draft_path,
                            "node_name": c_node,
                            "rigor_verdict": c_ref_res["rigor_verdict"],
                            "clarity_verdict": c_ref_res["clarity_verdict"],
                            "hostile_rejection_case": c_ref_res["hostile_rejection_case"],
                            "gaps_or_counterexamples": c_ref_res["gaps_or_counterexamples"],
                            "sore_thumbs_and_hypotheses": c_ref_res["sore_thumbs_and_hypotheses"],
                            "referee_verify_scripts": verify_scripts,
                            "draft_meta": {
                                **active_carbon_draft_meta,
                                "carbon_id": c_id_label,
                                "escalation_kind": c_kind,
                                "node_name": c_node,
                                "carbon_rebuttal_done": True,
                            },
                        }
                        stop_reason = "carbon_rebuttal_needed"
                    else:
                        carbon_worker_to_kill = c_id_label
                        just_finished_carbon_referee = True
                except Exception as exc:
                    carbon_worker_to_kill = c_id_label
                    log(f"Referee failed on Carbon draft '{active_carbon_draft_path}': {exc}")
                    stop_reason = f"carbon_referee_error ({exc})"
            else:
                carbon_worker_to_kill = c_id_label
                log(
                    f"Warning: expected Carbon draft '{active_carbon_draft_path}' not found on disk; "
                    "clearing carbon_draft_path and continuing"
                )

            if pending_carbon_rebuttal is None:
                active_carbon_draft_path = ""
                active_carbon_draft_meta = {}

            if just_finished_carbon_referee:
                await maybe_run_meta_strategist(
                    c_id_label,
                    agent_claimed_done=bool(c_ref_res.get("should_stop_session")),
                )
                if not stop_reason:
                    rem_after_c = (session_deadline_epoch - time.time()) / 60.0
                    if verified_passes_this_session >= max_session_cycles:
                        stop_reason = f"max_session_cycles_reached ({max_session_cycles} passes this session)"
                    elif rem_after_c < min_cycle_margin_min:
                        stop_reason = f"time_budget_reached ({rem_after_c:.1f}m left, reserving wrap-up)"
                    elif stop_after_one_cycle:
                        stop_reason = "cycle_continue"

        # -------------------------------------------------------------------
        # Main Research Loop (1 cycle per chunk when stop_after_one_cycle=True)
        # -------------------------------------------------------------------
        while not synthesize_only and not stop_reason:
            remaining_min = (session_deadline_epoch - time.time()) / 60.0

            if verified_passes_this_session >= max_session_cycles:
                stop_reason = (
                    f"max_session_cycles_reached ({max_session_cycles} passes this session)"
                )
                log(f"Stopping loop: {stop_reason}")
                break

            if (
                verified_passes_this_session > 0
                and remaining_min < min_cycle_margin_min
            ):
                stop_reason = (
                    f"time_budget_reached ({remaining_min:.1f}m left, reserving wrap-up)"
                )
                log(f"Stopping loop before next cycle: {stop_reason}")
                break

            recent_kept_4 = discover_recent_kept_notes(4)
            # Immediate Carbon High Unifier trigger on `/mp-unify` when budget & prior notes exist!
            if (
                active_mode == "unify"
                and carbon_budget_remaining > 0
                and len(recent_kept_4) >= 1
                and remaining_min >= max(wrapup_reserve_min + 15.0, 25.0)
            ):
                latest_stem = re.sub(
                    r"^\d{4}-\d{2}-\d{2}_", "", Path(recent_kept_4[-1][0]).stem
                )[:36]
                unify_node = f"Subtractive Unification ({latest_stem})"
                if unify_node.lower() not in already_escalated_lower:
                    carbon_seq += 1
                    c_id = f"carbon-{carbon_seq}"
                    c_draft = f"{notes_dir}/_draft_{c_id}.md"
                    unify_focus = (
                        active_direction
                        if (
                            active_direction.strip()
                            and active_direction.strip().lower() not in GENERIC_DIRECTIONS
                            and "read the full proofs" not in active_direction.lower()
                        )
                        else ""
                    )
                    pending_carbon_escalation = {
                        "source": "mp_unify_launch",
                        "escalation_kind": "concept_unify",
                        "carbon_id": c_id,
                        "carbon_draft_path": c_draft,
                        "node_name": unify_node,
                        "crux_brief": build_unify_brief(recent_kept_4, focus_hint=unify_focus),
                        "recent_note_paths": [p for p, _ in recent_kept_4],
                        "note_path": recent_kept_4[-1][0],
                        "state_path": state_path,
                        "results_path": results_path,
                        "notes_dir": notes_dir,
                        "track": track_label,
                    }
                    stop_reason = "pause_for_carbon"
                    log(
                        f"Escalating `/mp-unify` directly to Carbon High ({c_id} -> {c_draft})"
                    )
                    break

            cycle = last_completed_cycle + 1
            eff_cycle_mode = (
                "unify"
                if (active_mode == "unify" or force_inprocess_unify_next)
                else active_mode
            )
            is_unify_cycle = eff_cycle_mode == "unify"
            force_inprocess_unify_next = False

            bundle_txt, state_was_oversized = build_charter_and_state_bundle(44000)
            if state_was_oversized:
                log(
                    f"Warning: {state_path} exceeded inlined UTF-8 bundle cap; flagging Referee prune"
                )
            focal_target = extract_default_focal_target(
                active_direction, eff_cycle_mode, next_cycle_focal_tension
            )
            anti_port_block = "" if is_unify_cycle else build_anti_port_steer_block()
            active_chat_block = (
                f"\nHandoff / User / Carbon Context:\n{start_context}\n"
                if start_context
                else ""
            )
            lit_digest_block = build_literature_digest()
            backlog_digest_block = build_open_backlog_digest()
            results_tail_block = read_results_tail(8)
            recent_notes_for_pitch = (
                recent_kept_4 if is_unify_cycle else recent_kept_4[-2:]
            )

            resolved_base_strat = active_strategy if strategy == "adaptive" else strategy
            if is_unify_cycle:
                cycle_strategy_used = (
                    "tournament" if resolved_base_strat == "tournament" else "standard_unify"
                )
            else:
                cycle_strategy_used = resolved_base_strat

            # ---------------------------------------------------------------
            # Step A: Stateful Virtual-PI Loop (Pitch -> PI Critic -> arXiv .tex Index -> Turn-2 Proof)
            # ---------------------------------------------------------------
            handles: Dict[str, Any] = {}
            pitches: List[dict] = []
            draft_cycle_path = f"{notes_dir}/_draft_cycle-{cycle}.md"
            cycle_arxiv_temp_paths: Set[Path] = set()
            fetched_arxiv_summaries: List[str] = []

            try:
                # --- Round 1: Fast In-Memory Stateful Pitch(es) ---
                if cycle_strategy_used == "tournament":
                    phase(f"Cycle {cycle} Round 1: 3-Angle Parallel Pitches ({track_label})")
                    log(
                        f"Cycle {cycle} Round 1 starting (tournament, mode={eff_cycle_mode}) "
                        f"| focal='{focal_target[:72]}' | rem={max(0.0, remaining_min):.1f}m"
                    )
                    for r_cfg in TOURNAMENT_PITCH_ROLES:
                        handles[r_cfg["key"]] = agent(
                            role=f"Cycle {cycle} {r_cfg['role']} ({track_label})"
                        )

                    async def run_pitch_key_safe(a_key: str) -> dict:
                        r_title = next(
                            r["role"] for r in TOURNAMENT_PITCH_ROLES if r["key"] == a_key
                        )
                        p_txt = build_round1_pitch_prompt(
                            cycle,
                            a_key,
                            bundle_txt,
                            active_direction,
                            focal_target,
                            recent_notes_for_pitch,
                            anti_port_block,
                            active_chat_block,
                            lit_digest_block,
                            backlog_digest_block,
                            results_tail_block,
                            eff_cycle_mode,
                        )
                        nudge = (
                            "Your Round-1 pitch turn was interrupted before `finish`. Do NOT write any "
                            "`.md` file; immediately call `finish` matching `PITCH_SCHEMA` and reply `Done.`"
                        )
                        try:
                            res = await call_stateful_turn_with_retry(
                                handles,
                                a_key,
                                p_txt,
                                PITCH_SCHEMA,
                                f"Cycle {cycle} {r_title}",
                                nudge,
                                stage_timeout_sec=STAGE_TIMEOUT_PITCH_SEC,
                            )
                            res["angle"] = a_key
                            return res
                        except Exception as p_exc:
                            pop_and_free_handle(handles, a_key)
                            return {"_error": str(p_exc), "angle": a_key}

                    angle_keys = [r["key"] for r in TOURNAMENT_PITCH_ROLES]
                    raw_pitches = await parallel(angle_keys, run_pitch_key_safe)
                    valid_pitches = [p for p in raw_pitches if "_error" not in p]
                    for fp in [p for p in raw_pitches if "_error" in p]:
                        log(
                            f"Cycle {cycle} pitch '{fp['angle']}' failed: {fp['_error'][:110]}"
                        )
                    if len(valid_pitches) >= 2:
                        pitches = valid_pitches
                    elif len(valid_pitches) == 1:
                        log(
                            f"Cycle {cycle}: 1/3 tournament pitch survived ({valid_pitches[0]['angle']}); continuing with surviving handle"
                        )
                        pitches = valid_pitches
                        cycle_strategy_used = "standard_fallback"
                    else:
                        raise RuntimeError("0/3 tournament pitches succeeded")

                if not pitches:
                    single_key = "unifier" if is_unify_cycle else "standard"
                    single_role_label = (
                        f"Cycle {cycle} Proof-Reading Unifier ({track_label})"
                        if is_unify_cycle
                        else f"Cycle {cycle} Explorer ({track_label}/{eff_cycle_mode})"
                    )
                    phase(f"Cycle {cycle} Round 1: Mathematical Pitch ({track_label})")
                    log(
                        f"Cycle {cycle} Round 1 starting ({cycle_strategy_used}) "
                        f"| rem={max(0.0, remaining_min):.1f}m"
                    )
                    handles[single_key] = agent(role=single_role_label)
                    p_txt = build_round1_pitch_prompt(
                        cycle,
                        single_key,
                        bundle_txt,
                        active_direction,
                        focal_target,
                        recent_notes_for_pitch,
                        anti_port_block,
                        active_chat_block,
                        lit_digest_block,
                        backlog_digest_block,
                        results_tail_block,
                        eff_cycle_mode,
                    )
                    nudge = (
                        "Your Round-1 pitch was interrupted before `finish`. Do NOT write any `.md` "
                        "file; immediately call `finish` matching `PITCH_SCHEMA` and reply `Done.`"
                    )
                    s_pitch = await call_stateful_turn_with_retry(
                        handles,
                        single_key,
                        p_txt,
                        PITCH_SCHEMA,
                        single_role_label,
                        nudge,
                        stage_timeout_sec=STAGE_TIMEOUT_PITCH_SEC,
                    )
                    s_pitch["angle"] = single_key
                    pitches = [s_pitch]

                if all(bool(p.get("blocked_on_human")) for p in pitches):
                    free_all_handles(handles)
                    stop_reason = "explorer_blocked_on_human"
                    log(f"Stopping session on Round-1 human blocker: {stop_reason}")
                    break

                # Clean any temporary `_tmp_pitch_*` scripts before Round 1.5
                cleanup_tmp_checks(include_orphaned_drafts=False)

                # --- Round 1.5: Dedicated Virtual PI Critic & Single-Finalist Falsifier ---
                phase(f"Cycle {cycle} Round 1.5: Virtual PI Critic & Prior-Art Search ({track_label})")
                try:
                    pi_res = await run_agent_with_retry(
                        build_pi_critic_prompt(
                            cycle,
                            pitches,
                            bundle_txt,
                            active_direction,
                            focal_target,
                            eff_cycle_mode,
                            lit_digest_block,
                        ),
                        PI_CRITIC_SCHEMA,
                        role=f"Cycle {cycle} Virtual PI Critic ({track_label})",
                        stage_timeout_sec=STAGE_TIMEOUT_PI_CRITIC_SEC,
                    )
                    merge_pdfs(pi_res.get("requested_pdfs", []))
                    append_to_search_ledger(
                        f"C{cycle}", pi_res.get("desugared_queries_and_hits") or []
                    )
                    log(
                        f"Cycle {cycle} PI Critic selected '{pi_res['selected_angle']}' "
                        f"({len(pi_res.get('desugared_queries_and_hits') or [])} search queries)"
                    )
                except Exception as pi_exc:
                    log(
                        f"Cycle {cycle} PI Critic hit persistent error ({pi_exc}); "
                        "using self-interrogation fallback"
                    )
                    pref_order = (
                        ["unifier", "skeptic", "direct", "standard"]
                        if (is_unify_cycle or notes_since_last_unify >= 2)
                        else ["direct", "unifier", "skeptic", "standard"]
                    )
                    avail = {p["angle"]: p for p in pitches}
                    non_horiz = [
                        k
                        for k in pref_order
                        if k in avail
                        and avail[k].get("ambient_change_kind") != "HORIZONTAL_EXTENSION"
                    ]
                    chosen_k = (
                        non_horiz[0]
                        if (non_horiz and has_open_charter_frontiers())
                        else next((k for k in pref_order if k in avail), pitches[0]["angle"])
                    )
                    pi_res = {
                        "desugared_queries_and_hits": [],
                        "arxiv_ids_to_fetch": [],
                        "gate_audit_summary": "Fallback self-interrogation.",
                        "selected_angle": chosen_k,
                        "headline_question": str(
                            avail[chosen_k].get("headline_question") or focal_target
                        )[:220],
                        "ambient_change_kind": str(
                            avail[chosen_k].get("ambient_change_kind") or "CHARTER_NATIVE"
                        ),
                        "single_theorem_contract": avail[chosen_k]["candidate_theorem_or_reduction"],
                        "pi_pushbacks": [
                            "Verify against root Charter §1 forbidden primitives and peel all conservative wrappers candidly.",
                            "Restrict quantifiers strictly to what your proof steps prove without hand-waving.",
                        ],
                        "deferred_leads": [],
                        "requested_pdfs": [],
                    }

                # Clean any optional `_tmp_pi_*` probe before unpacking arXiv `.tex` outlines
                cleanup_tmp_checks(include_orphaned_drafts=False)

                arxiv_candidates = list(pi_res.get("arxiv_ids_to_fetch") or []) + list(
                    pi_res.get("requested_pdfs") or []
                )
                if arxiv_candidates:
                    fetched_arxiv_summaries, cycle_arxiv_temp_paths = (
                        fetch_and_index_arxiv_preprints(arxiv_candidates, max_fetch=2)
                    )
                    if fetched_arxiv_summaries:
                        log(
                            f"Cycle {cycle}: unpacked {len(fetched_arxiv_summaries)} arXiv preprint outline(s) for Round 2 & Referee"
                        )

                avail_map = {p["angle"]: p for p in pitches}
                selected_key = str(pi_res.get("selected_angle") or "").strip()
                if selected_key not in avail_map:
                    selected_key = pitches[0]["angle"]
                    pi_res["selected_angle"] = selected_key
                selected_pitch = avail_map[selected_key]

                # §1.3 Deterministic 0-cycle HORIZONTAL_EXTENSION block while Charter frontiers remain open
                if has_open_charter_frontiers() and (
                    selected_pitch.get("ambient_change_kind") == "HORIZONTAL_EXTENSION"
                    or pi_res.get("ambient_change_kind") == "HORIZONTAL_EXTENSION"
                ):
                    alt_pitch = next(
                        (
                            p
                            for p in pitches
                            if p.get("ambient_change_kind") != "HORIZONTAL_EXTENSION"
                        ),
                        None,
                    )
                    if alt_pitch is not None and alt_pitch["angle"] != selected_key:
                        blocked_k = selected_key
                        selected_key = alt_pitch["angle"]
                        selected_pitch = alt_pitch
                        pi_res["selected_angle"] = selected_key
                        pi_res["headline_question"] = str(
                            alt_pitch.get("headline_question") or focal_target
                        )[:220]
                        pi_res["ambient_change_kind"] = str(
                            alt_pitch.get("ambient_change_kind") or "CHARTER_NATIVE"
                        )
                        pi_res["single_theorem_contract"] = alt_pitch[
                            "candidate_theorem_or_reduction"
                        ]
                        log(
                            f"Cycle {cycle}: blocked 0-cycle HORIZONTAL_EXTENSION pitch '{blocked_k}'; "
                            f"redirected to '{selected_key}' ({pi_res['ambient_change_kind']})"
                        )
                    else:
                        pi_res["ambient_change_kind"] = "CHARTER_NATIVE"
                        pi_res["single_theorem_contract"] = (
                            f"[0-CYCLE HORIZONTAL_EXTENSION BLOCKED: Work strictly on Charter §1-§2's primary object "
                            f"to answer `{focal_target}` — do NOT introduce unrequested off-Charter problem families!] "
                            + str(pi_res.get("single_theorem_contract") or "")
                        )
                        log(
                            f"Cycle {cycle}: clamped single-pitch HORIZONTAL_EXTENSION contract back to Charter §1-§2"
                        )

                # Immediately pop and `del` all unchosen Explorer handles (holding ONLY `selected_key` alive)
                for k in list(handles.keys()):
                    if k != selected_key:
                        pop_and_free_handle(handles, k)

                # Gather unchosen bonus leads so nothing is lost
                collected_deferred: List[str] = list(pi_res.get("deferred_leads") or [])
                for p in pitches:
                    for bl in (p.get("bonus_side_leads") or []):
                        if str(bl).strip():
                            collected_deferred.append(str(bl).strip())

                # --- Round 2: Hot-Cache Turn 2 on `selected_agent` -> `_draft_cycle-<k>.md` ---
                phase(f"Cycle {cycle} Round 2: Hot-Cache Proof ({selected_key}, {track_label})")
                rem_r2 = (session_deadline_epoch - time.time()) / 60.0
                turn2_prompt = build_round2_turn_prompt(
                    cycle,
                    draft_cycle_path,
                    pi_res,
                    rem_r2,
                    fetched_arxiv_summaries,
                    is_unify_cycle,
                )
                turn2_nudge = (
                    f"Your Round-2 proof turn was interrupted before calling `finish`. Check if "
                    f"`{draft_cycle_path}` already exists on disk before rewriting it; finish your "
                    f"single-theorem proof (NO shell byte-golfing!), call `finish` matching `EXPLORER_SCHEMA`, "
                    f"and reply `Done.`"
                )
                cold_turn2_fallback = (
                    f"You are completing Round 2 of Cycle {cycle} (`{track_label}`) from a saved Round-1 pitch.\n\n"
                    f"{bundle_txt}\n\n"
                    f"SELECTED PITCH:\n```json\n{json.dumps(selected_pitch, indent=2)}\n```\n\n"
                    f"{turn2_prompt}"
                )
                exp_res = await call_stateful_turn_with_retry(
                    handles,
                    selected_key,
                    turn2_prompt,
                    EXPLORER_SCHEMA,
                    f"Cycle {cycle} Prover ({selected_key})",
                    turn2_nudge,
                    cold_fallback_prompt=cold_turn2_fallback,
                    stage_timeout_sec=STAGE_TIMEOUT_PROVER_SEC,
                )
                merge_pdfs(exp_res.get("requested_pdfs", []))
                for dl in (exp_res.get("deferred_leads") or []):
                    if str(dl).strip():
                        collected_deferred.append(str(dl).strip())

                actual_draft = (
                    str(exp_res.get("draft_path") or draft_cycle_path)
                    .strip()
                    .replace("\\", "/")
                )
                if not Path(actual_draft).is_file() and Path(draft_cycle_path).is_file():
                    actual_draft = draft_cycle_path

                # §1.2 Mechanical Single-Theorem & `< 27` KB / `360`-line Turn-2b Theorem-Split Gate
                draft_size_b = (
                    Path(actual_draft).stat().st_size if Path(actual_draft).is_file() else 0
                )
                draft_line_cnt = (
                    len(
                        Path(actual_draft)
                        .read_text(encoding="utf-8", errors="replace")
                        .splitlines()
                    )
                    if Path(actual_draft).is_file()
                    else 0
                )
                exp_thm_cnt = max(1, int(exp_res.get("top_level_theorem_count") or 1))
                needs_theorem_split = (
                    draft_size_b > 27_000
                    or draft_line_cnt > 360
                    or (exp_thm_cnt >= 2 and not is_unify_cycle)
                )
                if (
                    Path(actual_draft).is_file()
                    and needs_theorem_split
                    and selected_key in handles
                ):
                    sz_kb = draft_size_b // 1024
                    log(
                        f"Cycle {cycle} draft is {sz_kb} KB / {draft_line_cnt}L / {exp_thm_cnt} thm(s) "
                        "(>27 KB / 360L / >=2-thm gate); running 1-edit Turn-2b theorem split"
                    )
                    trim_prompt = (
                        f"`{actual_draft}` is `{sz_kb} KB` (`{draft_line_cnt}` lines, `top_level_theorem_count={exp_thm_cnt}`), "
                        f"exceeding the `< 27 KB / 360-line / single-theorem` gate. In ONE clean edit (ZERO shell byte-counting "
                        f"commands, and NEVER squeeze multiple theorems into 400-byte lines!), **move all secondary theorems/clauses "
                        f"in full into `deferred_leads`**, keeping ONLY your single primary theorem/engine lemma and its complete "
                        f"unpacked 1-step-per-line proof + Hypothesis-Sharpness Triad (`15-22` KB, `< 320` lines, "
                        f"`top_level_theorem_count = 1`), call `finish`, and reply `Done.`"
                    )
                    try:
                        trim_res = await call_stateful_turn_with_retry(
                            handles,
                            selected_key,
                            trim_prompt,
                            EXPLORER_SCHEMA,
                            f"Cycle {cycle} Prover Split ({selected_key})",
                            f"Finish splitting secondary theorems out of `{actual_draft}` to `deferred_leads`, call `finish`, and reply `Done.`",
                            stage_timeout_sec=STAGE_TIMEOUT_TRIM_SEC,
                        )
                        for dl in (trim_res.get("deferred_leads") or []):
                            if str(dl).strip():
                                collected_deferred.append(str(dl).strip())
                        exp_res = trim_res
                        cand_after = (
                            str(trim_res.get("draft_path") or actual_draft)
                            .strip()
                            .replace("\\", "/")
                        )
                        if Path(cand_after).is_file():
                            actual_draft = cand_after
                    except Exception as trim_exc:
                        log(f"Hot split warning (continuing to Referee): {trim_exc}")

            except Exception as exc:
                free_all_handles(handles)
                try:
                    Path(draft_cycle_path).unlink(missing_ok=True)
                except Exception:
                    pass
                cleanup_tmp_checks(include_orphaned_drafts=True)
                consecutive_errors += 1
                log(f"Cycle {cycle} Step A failed: {exc}")
                cycle_history.append(
                    {"cycle": cycle, "error": f"Step A failed: {exc}"}
                )
                if consecutive_errors >= 2 or stop_after_one_cycle:
                    stop_reason = f"explorer_error ({exc})"
                    break
                continue

            if exp_res.get("status") == "blocked_on_human":
                free_all_handles(handles)
                try:
                    Path(actual_draft).unlink(missing_ok=True)
                except Exception:
                    pass
                cleanup_tmp_checks(include_orphaned_drafts=True)
                stop_reason = "explorer_blocked_on_human"
                log(f"Stopping session on Round-2 human blocker: {stop_reason}")
                break

            # ---------------------------------------------------------------
            # Step B: Cold Hostile Referee (+ Conditional Hot-Cache `GAP` Rebuttal) & Atomic Promotion
            # ---------------------------------------------------------------
            phase(f"Cycle {cycle}: Cold Hostile Referee & Subtractive Ratchet ({track_label})")
            node_title = (
                str(exp_res.get("node_name") or "").strip()
                or selected_pitch.get("proposed_title", f"Cycle {cycle}")
            )
            dedup_deferred = list(dict.fromkeys(collected_deferred))[:5]
            exp_carbon_note = (
                f"Prover requested Carbon escalation: {exp_res['escalation_reason']}"
                if (exp_res.get("escalate_to_carbon") and exp_res.get("escalation_reason"))
                else "Prover did not request Carbon escalation."
            )
            prover_audit_block = (
                f"- Prover `top_level_theorem_count`: {exp_res.get('top_level_theorem_count', 1)}\n"
                f"- Prover Hypothesis-Sharpness Triad (`used_hypotheses_audit`): {exp_res.get('used_hypotheses_audit', 'n/a')}\n"
                f"- Prover `delicate_step_to_check` (aim your hostile verification / finite Python probe here!): "
                f"{exp_res.get('delicate_step_to_check', 'n/a')}"
            )
            pi_search_lines = [
                f"- {qh}" for qh in (pi_res.get("desugared_queries_and_hits") or [])[:6]
            ] + fetched_arxiv_summaries
            pi_search_block = (
                "\n".join(pi_search_lines)
                if pi_search_lines
                else "No prior-art collisions recorded by PI Critic in Round 1.5."
            )

            try:
                referee_res = await run_step_b_referee_and_commit(
                    cycle_id_val=cycle,
                    draft_rel_path=actual_draft,
                    node_title_val=node_title,
                    winning_angle_val=selected_key,
                    strategy_label=cycle_strategy_used,
                    mode_label=eff_cycle_mode,
                    deferred_leads_list=dedup_deferred,
                    explorer_carbon_note=exp_carbon_note,
                    is_unify_pass=is_unify_cycle,
                    prover_audit_notes=prover_audit_block,
                    pi_search_notes=pi_search_block,
                    cycle_temp_preserve=cycle_arxiv_temp_paths,
                    hot_prover_handles=handles,
                    hot_prover_key=selected_key,
                )
                last_completed_cycle = cycle
            except Exception as exc:
                free_all_handles(handles)
                consecutive_errors += 1
                log(f"Cycle {cycle} Referee failed: {exc}")
                try:
                    Path(actual_draft).unlink(missing_ok=True)
                except Exception:
                    pass
                cleanup_tmp_checks(include_orphaned_drafts=True)
                cycle_history.append(
                    {
                        "cycle": cycle,
                        "node": node_title,
                        "strategy": cycle_strategy_used,
                        "error": f"Referee failed: {exc}",
                    }
                )
                if consecutive_errors >= 2 or stop_after_one_cycle:
                    stop_reason = f"referee_error ({exc})"
                    break
                continue
            finally:
                free_all_handles(handles)

            # Bounded 1-cycle Adaptive Tournament transitions (counted strictly on `regular_cycles_this_session`!)
            if strategy == "adaptive" and not is_unify_cycle:
                needs_tournament_burst = (
                    referee_res["rigor_verdict"] == "GAP"
                    or referee_res["clarity_verdict"] == "NEEDS_RECAST"
                    or is_decorative_or_noncharter_port(referee_res)
                )
                clean_tournament_resolution = (
                    cycle_strategy_used == "tournament"
                    and not needs_tournament_burst
                    and referee_res["clarity_verdict"] == "CRISP"
                )
                if regular_cycles_this_session >= adaptive_tournament_cycles:
                    if needs_tournament_burst:
                        active_strategy = "tournament"
                        adaptive_burst_active = True
                    elif active_strategy == "tournament" and (
                        regular_cycles_this_session == adaptive_tournament_cycles
                        or (adaptive_burst_active and clean_tournament_resolution)
                    ):
                        active_strategy = "standard"
                        adaptive_burst_active = False
                if last_cycle_record is not None:
                    last_cycle_record["next_active_strategy"] = active_strategy

            remaining_after_min = (session_deadline_epoch - time.time()) / 60.0
            kept_after_cycle = discover_recent_kept_notes(4)
            clause_debt_now = bool(last_cycle_record and last_cycle_record.get("clause_debt"))

            # ---------------------------------------------------------------
            # Step B.5: Carbon High Proof-Crux OR Gated Proof-Reading Unification (+ Opening Spine-Lock Reservation!)
            # ---------------------------------------------------------------
            opening_spine_lock_active = (not opening_spine_locked) and detect_unsettled_foundations(
                active_direction
            )
            ref_escalate = bool(referee_res["escalate_to_carbon"])
            carbon_brief = (
                referee_res["carbon_prompt_brief"].strip()
                or (
                    str(exp_res.get("escalation_reason") or "").strip()
                    if exp_res.get("escalate_to_carbon")
                    else ""
                )
            )
            can_reserve_for_spine_lock = (
                opening_spine_lock_active
                and (max_session_cycles - verified_passes_this_session) >= 2
            )
            if can_reserve_for_spine_lock and ref_escalate and carbon_budget_remaining > 0:
                log(
                    f"Cycle {cycle}: reserving opening Carbon High slot for Foundational Spine Lock "
                    "(deferring early proof_crux escalation until spine is unified)"
                )
            elif (
                carbon_budget_remaining > 0
                and ref_escalate
                and carbon_brief
                and node_title.lower() not in already_escalated_lower
                and remaining_after_min >= max(wrapup_reserve_min + 18.0, 28.0)
            ):
                carbon_seq += 1
                c_id = f"carbon-{carbon_seq}"
                c_draft = f"{notes_dir}/_draft_{c_id}.md"
                pending_carbon_escalation = {
                    "source": f"referee_cycle_{cycle}",
                    "escalation_kind": "proof_crux",
                    "carbon_id": c_id,
                    "carbon_draft_path": c_draft,
                    "node_name": node_title,
                    "crux_brief": wrap_proof_crux_brief(carbon_brief),
                    "recent_note_paths": [p for p, _ in kept_after_cycle[-2:]],
                    "note_path": (last_cycle_record or {}).get("note_path", ""),
                    "state_path": state_path,
                    "results_path": results_path,
                    "notes_dir": notes_dir,
                    "track": track_label,
                }
                stop_reason = "pause_for_carbon"
                log(
                    f"Pausing for Carbon High [proof_crux] ({c_id}) on '{node_title}' "
                    f"(rem={remaining_after_min:.1f}m, budget={carbon_budget_remaining})"
                )
                break

            # Gated automatic `"concept_unify"` (+ 2-note trigger for `/mp-day`, Opening Spine-Lock, & 2-step `deepen` Lemma Ladders!)
            ladder_active = (
                active_mode == "deepen"
                and "[ladder" in f"{active_direction} {next_cycle_focal_tension}".lower()
            )
            unify_note_threshold = (
                2
                if (
                    total_session_minutes <= 260.0
                    or opening_spine_lock_active
                    or ladder_active
                )
                else 3
            )
            unify_due = len(kept_after_cycle) >= 2 and (
                notes_since_last_unify >= unify_note_threshold
                or (
                    notes_since_last_unify >= 2
                    and (
                        referee_res["clarity_verdict"] == "NEEDS_RECAST"
                        or clause_debt_now
                    )
                )
            )
            if (
                unify_due
                and verified_passes_this_session < max_session_cycles
                and remaining_after_min >= max(wrapup_reserve_min + 18.0, 28.0)
            ):
                unify_tag = (
                    f"Foundational Spine Lock after Cycle {cycle}"
                    if opening_spine_lock_active
                    else f"Unify Spine after Cycle {cycle}"
                )
                unify_hint = (
                    "FOUNDATIONAL SPINE LOCK: Settle ONE canonical §2 paper definition in `RESEARCH_STATE.md` §1 (`### Canonical Paper Definition Spine`), prove the comparison/forgetful functor across competing `[CYCLE-AUXILIARY]` formalisms, and retire dominated formalisms into §5!"
                    if opening_spine_lock_active
                    else (
                        "LEMMA LADDER STEP-3 ASSEMBLY: Combine the recent 2-step Lemma Ladder notes into the complete Main Theorem + classical specialization and retire scaffolding notes to §5!"
                        if ladder_active
                        else ""
                    )
                )
                if (
                    carbon_budget_remaining > 0
                    and unify_tag.lower() not in already_escalated_lower
                ):
                    carbon_seq += 1
                    c_id = f"carbon-{carbon_seq}"
                    c_draft = f"{notes_dir}/_draft_{c_id}.md"
                    pending_carbon_escalation = {
                        "source": f"auto_unify_cycle_{cycle}",
                        "escalation_kind": "concept_unify",
                        "carbon_id": c_id,
                        "carbon_draft_path": c_draft,
                        "node_name": unify_tag,
                        "crux_brief": build_unify_brief(
                            kept_after_cycle, focus_hint=unify_hint
                        ),
                        "recent_note_paths": [p for p, _ in kept_after_cycle],
                        "note_path": (last_cycle_record or {}).get("note_path", ""),
                        "state_path": state_path,
                        "results_path": results_path,
                        "notes_dir": notes_dir,
                        "track": track_label,
                    }
                    stop_reason = "pause_for_carbon"
                    log(
                        f"Triggering automatic Carbon High [concept_unify] ({c_id}: '{unify_tag}') after "
                        f"{notes_since_last_unify} additive notes (rem={remaining_after_min:.1f}m)"
                    )
                    break
                else:
                    force_inprocess_unify_next = True
                    log(
                        f"Scheduling in-process Proof-Reading Unification for next cycle "
                        f"({notes_since_last_unify} additive notes, carbon_budget=0)"
                    )

            agent_claimed_done = bool(referee_res["should_stop_session"]) or (
                exp_res.get("status") == "session_complete"
            )
            if agent_claimed_done and (
                max_session_cycles <= 1 or remaining_after_min < min_cycle_margin_min
            ):
                stop_reason = "session_goal_completed"
                log(f"Ending session cleanly: {stop_reason}")
                break

            # ---------------------------------------------------------------
            # Step C: Charter-Anchored Meta-Strategist (+ Mid-Campaign Prior-Art Audit)
            # ---------------------------------------------------------------
            await maybe_run_meta_strategist(
                cycle, agent_claimed_done=agent_claimed_done
            )
            if stop_reason:
                break

            remaining_now_min = (session_deadline_epoch - time.time()) / 60.0
            if (
                stop_after_one_cycle
                and verified_passes_this_session < max_session_cycles
                and remaining_now_min >= min_cycle_margin_min
            ):
                stop_reason = "cycle_continue"
                break

        # -------------------------------------------------------------------
        # Handback: carbon_rebuttal_needed | pause_for_carbon | cycle_continue | End-of-Session Audit & Synthesis
        # -------------------------------------------------------------------
        remaining_final_min = max(
            0.0, (session_deadline_epoch - time.time()) / 60.0
        )
        end_sha = get_git_head()

        def build_resume_args(
            new_carbon_budget: int,
            new_escalated: List[str],
            handoff_context: Optional[str] = None,
            for_synthesize_only: bool = False,
            next_carbon_draft_path: str = "",
            next_carbon_draft_meta: Optional[dict] = None,
        ) -> dict:
            ctx = start_context if handoff_context is None else str(handoff_context).strip()[:2000]
            res = {
                "session_id": session_id,
                "duration_minutes": round(max(10.0, remaining_final_min), 1),
                "total_session_minutes": total_session_minutes,
                "session_deadline_epoch": session_deadline_epoch,
                "mode": mode,
                "active_mode": active_mode,
                "strategy": strategy,
                "active_strategy": active_strategy,
                "session_start_cycle_offset": session_start_cycle_offset,
                "verified_passes_this_session": verified_passes_this_session,
                "regular_cycles_this_session": regular_cycles_this_session,
                "notes_since_last_unify": notes_since_last_unify,
                "force_inprocess_unify_next": force_inprocess_unify_next,
                "opening_spine_locked": opening_spine_locked,
                "low_quota_policy": low_quota_policy,
                "carbon_seq": carbon_seq,
                "carbon_draft_path": next_carbon_draft_path,
                "carbon_draft_meta": next_carbon_draft_meta or {},
                "adaptive_tournament_cycles": adaptive_tournament_cycles,
                "adaptive_burst_active": adaptive_burst_active,
                "track": track,
                "direction": direction,
                "active_direction": active_direction,
                "last_macro_direction": last_macro_direction,
                "next_cycle_focal_tension": next_cycle_focal_tension,
                "session_search_ledger": session_search_ledger[-28:],
                "start_context": ctx,
                "meta_interval_minutes": meta_interval_minutes,
                "meta_interval_cycles": meta_interval_cycles,
                "cycles_since_meta": cycles_since_meta,
                "last_meta_epoch": last_meta_epoch,
                "carbon_budget_remaining": new_carbon_budget,
                "already_escalated_nodes": new_escalated,
                "cycle_offset": last_completed_cycle,
                "max_session_cycles": max_session_cycles,
                "stop_after_one_cycle": stop_after_one_cycle,
                "session_start_sha": start_sha,
                "recent_cycles": cycle_history[-12:],
                "meta_history": meta_history[-6:],
                "requested_pdfs": requested_pdfs,
            }
            if for_synthesize_only:
                res["synthesize_only"] = True
            return res

        if pending_carbon_rebuttal is not None:
            rebuttal_resume_dict = build_resume_args(
                carbon_budget_remaining,
                already_escalated_nodes,
                next_carbon_draft_path=pending_carbon_rebuttal["carbon_draft_path"],
                next_carbon_draft_meta=pending_carbon_rebuttal["draft_meta"],
            )
            save_session_state(rebuttal_resume_dict)
            payload = {
                "status": "carbon_rebuttal_needed",
                "session_id": session_id,
                "track": track_label,
                "low_quota_policy": low_quota_policy,
                "carbon_id": pending_carbon_rebuttal["carbon_id"],
                "escalation_kind": pending_carbon_rebuttal["escalation_kind"],
                "carbon_draft_path": pending_carbon_rebuttal["carbon_draft_path"],
                "node_name": pending_carbon_rebuttal["node_name"],
                "rigor_verdict": pending_carbon_rebuttal["rigor_verdict"],
                "clarity_verdict": pending_carbon_rebuttal["clarity_verdict"],
                "hostile_rejection_case": pending_carbon_rebuttal["hostile_rejection_case"],
                "gaps_or_counterexamples": pending_carbon_rebuttal["gaps_or_counterexamples"],
                "sore_thumbs_and_hypotheses": pending_carbon_rebuttal["sore_thumbs_and_hypotheses"],
                "referee_verify_scripts": pending_carbon_rebuttal["referee_verify_scripts"],
                "remaining_minutes": round(remaining_final_min, 1),
                "commit_sha": end_sha,
                "carbon_rebuttal": pending_carbon_rebuttal,
                "resume_args": rebuttal_resume_dict,
            }
            log(
                f"Requesting 1 Carbon High swarm rebuttal on '{pending_carbon_rebuttal['carbon_draft_path']}' "
                f"({pending_carbon_rebuttal['carbon_id']}) | rem={payload['remaining_minutes']}m"
            )
            print(json.dumps(payload, indent=2))

        elif pending_carbon_escalation is not None:
            new_escalated = already_escalated_nodes + [
                pending_carbon_escalation["node_name"]
            ]
            c_meta = {
                "carbon_id": pending_carbon_escalation["carbon_id"],
                "escalation_kind": pending_carbon_escalation["escalation_kind"],
                "node_name": pending_carbon_escalation["node_name"],
                "source": pending_carbon_escalation["source"],
                "carbon_rebuttal_done": False,
            }
            resume_dict = build_resume_args(
                max(0, carbon_budget_remaining - 1),
                new_escalated,
                next_carbon_draft_path=pending_carbon_escalation["carbon_draft_path"],
                next_carbon_draft_meta=c_meta,
            )
            save_session_state(resume_dict)
            uncommitted_now = get_uncommitted_mp_files()
            lc = last_cycle_record or {}
            payload = {
                "status": "pause_for_carbon",
                "session_id": session_id,
                "track": track_label,
                "low_quota_policy": low_quota_policy,
                "cycle": lc.get("cycle", last_completed_cycle),
                "highest_cycle": last_completed_cycle,
                "completed_at": last_completed_at_hm,
                "strategy": strategy,
                "active_strategy": active_strategy,
                "rigor_verdict": lc.get("rigor_verdict", ""),
                "clarity_verdict": lc.get("clarity_verdict", ""),
                "novelty_verdict": lc.get("novelty_verdict", ""),
                "framework_role": lc.get("framework_role", ""),
                "note_path": lc.get("note_path", ""),
                "kept_note_path": lc.get("note_path", ""),
                "commit_sha": end_sha,
                "uncommitted_mp_files": uncommitted_now,
                "chat_update": last_chat_update,
                "meta_update": last_meta_update,
                "last_cycle": last_cycle_record,
                "remaining_minutes": round(remaining_final_min, 1),
                "session_start_sha": start_sha,
                "end_sha": end_sha,
                "kill_carbon_worker": carbon_worker_to_kill,
                "escalation_kind": pending_carbon_escalation["escalation_kind"],
                "carbon_escalation": pending_carbon_escalation,
                "resume_args": resume_dict,
            }
            log(
                f"Paused for Carbon High [{pending_carbon_escalation['escalation_kind']}] "
                f"on '{pending_carbon_escalation['node_name']}' -> "
                f"'{pending_carbon_escalation['carbon_draft_path']}' | rem={payload['remaining_minutes']}m"
            )
            print(json.dumps(payload, indent=2))

        elif stop_reason == "cycle_continue":
            next_dict = build_resume_args(
                carbon_budget_remaining, already_escalated_nodes
            )
            save_session_state(next_dict)
            uncommitted_now = get_uncommitted_mp_files()
            lc = last_cycle_record or {}
            done_id = lc.get("cycle", last_completed_cycle)
            payload = {
                "status": "cycle_continue",
                "session_id": session_id,
                "track": track_label,
                "low_quota_policy": low_quota_policy,
                "cycle": done_id,
                "highest_cycle": last_completed_cycle,
                "verified_passes_this_session": verified_passes_this_session,
                "regular_cycles_this_session": regular_cycles_this_session,
                "completed_at": last_completed_at_hm,
                "strategy": strategy,
                "active_strategy": active_strategy,
                "rigor_verdict": lc.get("rigor_verdict", ""),
                "clarity_verdict": lc.get("clarity_verdict", ""),
                "novelty_verdict": lc.get("novelty_verdict", ""),
                "framework_role": lc.get("framework_role", ""),
                "note_path": lc.get("note_path", ""),
                "kept_note_path": lc.get("note_path", ""),
                "commit_sha": end_sha,
                "uncommitted_mp_files": uncommitted_now,
                "remaining_minutes": round(remaining_final_min, 1),
                "session_start_sha": start_sha,
                "end_sha": end_sha,
                "kill_carbon_worker": carbon_worker_to_kill,
                "chat_update": last_chat_update,
                "meta_update": last_meta_update,
                "last_cycle": last_cycle_record,
                "next_args": next_dict,
            }
            log(
                f"Pass {done_id} complete at {last_completed_at_hm} (sha={end_sha}); "
                f"handing back (rem={payload['remaining_minutes']}m, next={active_strategy})"
            )
            print(json.dumps(payload, indent=2))

        else:
            # Cold Adversarial Prior-Art & Forward-Citation Auditor on runs with >= 2 verified passes
            cycles_done_this_session = max(
                verified_passes_this_session,
                max(0, last_completed_cycle - session_start_cycle_offset),
            )
            prior_art_res = None
            if cycles_done_this_session >= 2:
                phase(f"Adversarial Prior-Art & Wrapper-Peeling Audit ({track_label})")
                log(
                    f"Running Cold Prior-Art Auditor ({cycles_done_this_session} verified passes this session)"
                )
                pa_bundle, _ = build_charter_and_state_bundle(40000)
                ledger_fmt = (
                    "\n".join(f"- {x}" for x in session_search_ledger[-24:])
                    if session_search_ledger
                    else "No in-cycle search ledger entries recorded."
                )
                prior_art_prompt = f"""You are a cold, skeptical **Adversarial Prior-Art & Functorial-Peeling Auditor** reviewing a {cycles_done_this_session}-pass pure-mathematics session (track: `{track_label}`, primary foundation: `{primary_foundation}`).
Your SOLE job is to play a tough referee testing whether the session's top 3-5 claimed results are already known in the literature (including **recent `Year+1 -> present` follow-up preprints**!) OR reduce to known classical results once conservative wrappers are peeled off.

{pa_bundle}

SESSION CYCLE CLAIMS
{json.dumps(cycle_history[-12:], indent=2)}

ALREADY-EXECUTED IN-CYCLE SEARCH LEDGER (DO NOT REPEAT THESE IDENTICAL QUERIES — AUDIT UNCOVERED & CROSS-CYCLE CLAIMS!)
{ledger_fmt}

LOCAL LITERATURE DIGEST & `RESULTS.tsv` TAIL
{build_literature_digest()}
```
{read_results_tail(10)}
```

TASK (fast & surgical — target <= 7 minutes!)
1. Pick the top 3-5 headline theorems/constructions from this session (inspecting targeted slices of 1-3 notes or `references/notes/*.md` digests if checking exact hypotheses; avoid raw `read_file` on `> 2.5 MB` binary PDFs; NEVER edit `.tex` or `{brief_path}`, NEVER run `git`).
2. **MANDATORY FUNCTORIAL PEELING & FORWARD-CITATION SEARCH:** First write `desugared_core` (peeling off spatial $\\mathcal{{O}}(X) \\leftrightarrow X$, $\\operatorname{{Sub}}(1)$, Yoneda, $\\mathcal{{C}}^{{\\mathrm{{op}}}}$, Stone/Gleason/Riesz dualities into standard neighboring-field terminology). Run targeted `search_web` queries ONLY on uncovered angles and `2018-2026` follow-ups not already settled in the ledger above!
3. Classify each claim candidly (`KNOWN_RECOVERED` | `TRIVIAL_REPACKAGING` | `EXTENDS_PRIOR_ART` | `NONTRIVIAL_BRIDGE` | `NEEDS_PRIOR_ART_CHECK` | `APPARENTLY_NEW`).
4. **PERSIST LATE DEMOTIONS INTO `{state_path}` §2 & CACHE LITERATURE:** If any active row in `{state_path}` §2 is `KNOWN_RECOVERED` or `TRIVIAL_REPACKAGING` (or should be downgraded to `[SHARPENS Author Year]`), annotate that badge correction directly into `{state_path}` §2 right now so future sessions inherit it! Append newly discovered papers as compact 1-line (`<= 250` chars) entries in `references/LITERATURE.md` (listing genuinely paywalled papers only under §1; portable relative links only).
5. {WORKSPACE_TOOL_PATH_RULE} After calling `finish`, reply with ONE word (`Done.`).
"""
                try:
                    prior_art_res = await run_agent_with_retry(
                        prior_art_prompt,
                        PRIOR_ART_SCHEMA,
                        role=f"Adversarial Prior-Art Auditor ({track_label})",
                        stage_timeout_sec=STAGE_TIMEOUT_PRIOR_ART_SEC,
                    )
                    merge_pdfs(prior_art_res.get("requested_pdfs", []))
                    pa_ok, pa_git = git_commit_track_files(
                        f"research({track_label}): prior-art audit state demotions & literature cache",
                        references_only=True,
                        allow_state_with_references=True,
                    )
                    if not pa_ok:
                        log(f"Prior-Art git commit warning: {pa_git}")
                    end_sha = get_git_head()
                    log(
                        f"Prior-Art Auditor classified {len(prior_art_res['audited_claims'])} claim(s)"
                    )
                except Exception as exc:
                    log(f"Prior-Art Auditor skipped on error (continuing to brief): {exc}")
                    prior_art_res = None

            # Final Phase: Session Synthesizer -> Editorial-Triage SESSION_BRIEF.md + IDEA_BACKLOG.md
            phase(f"Final Synthesis: Editorial-Triage Session Brief ({track_label})")
            archived_brief_rel = f"{briefs_dir}/{session_stamp}_brief.md"
            track_hint = f" track: {track}" if track else ""
            diff_stat_block = get_git_diff_stat(start_sha)
            session_end_hm = datetime.now().strftime("%H:%M")
            synth_bundle, _ = build_charter_and_state_bundle(40000)
            prior_art_block = (
                json.dumps(prior_art_res, indent=2)
                if prior_art_res
                else "Not run (< 2 passes this session); apply functorial peeling and separate known background from genuine deltas candidly."
            )

            synth_prompt = f"""You are the **Session Synthesizer & Editorial Triage Lead** writing `{brief_path}` and updating `{backlog_path}` (`{track_label}`, primary foundation: `{primary_foundation}`).

SESSION METADATA
- Date & time: {today} ({session_end_hm}) | Track: {track_label} | Strategy: {strategy} (ended active={active_strategy})
- Brief path to write: `{brief_path}` *(DO NOT write `{archived_brief_rel}` — Python copies `{brief_path}` and adjusts relative link depth automatically!)*
- Idea backlog path: `{backlog_path}`
- Mode: {mode} -> {active_mode} | Original direction: {direction}
- Stop reason: {stop_reason or "time_budget_reached"}
- Starting SHA: {start_sha} | Pre-brief HEAD SHA: {end_sha}
- Highest numeric cycle: {last_completed_cycle} ({cycles_done_this_session} verified passes this session, after Cycle {session_start_cycle_offset})
- Carbon High escalations: {json.dumps(already_escalated_nodes)}
- Paywalled / Requested PDFs collected: {json.dumps(requested_pdfs)}

{synth_bundle}

GIT DIFF STAT (`git diff --stat {start_sha}..HEAD{git_diff_scope}`)
```
{diff_stat_block}
```

ADVERSARIAL PRIOR-ART & WRAPPER-PEELING AUDIT (HONOR EVERY DEMOTION & SCOPE NOTE CANDIDLY!)
{prior_art_block}

SESSION HANDOFF / USER / CARBON CONTEXT
{start_context or "None."}

META-STRATEGIST LOG & SESSION CYCLE LOG
{json.dumps(meta_history, indent=2) if meta_history else "None."}
{json.dumps(cycle_history[-12:], indent=2)}

RECENT `RESULTS.tsv` TAIL
```
{read_results_tail(10)}
```

TASK 1 — WRITE A CONCISE, ARTIFACT-FIRST, EDITORIAL-TRIAGE `{brief_path}` (`<= ~1,100` WORDS & `<= 160` LINES!)
1. Inspect `{backlog_path}` (if present) and targeted slices of key notes only as needed to quote exact main theorem/spine statements accurately. Do NOT read `{results_path}` or run `git`, and NEVER run shell byte/word-count loops.
2. **HARD EXPOSITION, PORTABILITY & HONESTY RULES:**
   - **Portable file-relative forward-slash links ONLY** (NEVER `file:///` or OS paths, NEVER raw `\\label{{}}` tags, NEVER call any `.tex` file "submission-ready" unless tagged `[HUMAN-VETTED]` in the Charter!).
   - **Strict Rendered LaTeX (`$...$` / `$$...$$`) & KaTeX table hygiene:** Render ALL math in LaTeX (zero backticked math spans; inside Markdown table cells use `\\vert` / `\\lVert\\cdot\\rVert`, never bare `|`; expand acronyms on first use; zero promotional labels like *"flagship"*/*"capstone"* or coined Title-Case buzzwords).
   - **Organize by *current mathematical state*, NOT cycle chronology:** Prune superseded versions, show the actual compact self-contained ("screenshottable") core definition/axiom spine/theorem statement in Section 1, and honor every Prior-Art Auditor demotion.
3. Required sections of `{brief_path}`:
   - **Header:** `{today} {session_end_hm}`, track `{track_label}`, strategy, mode, verified passes completed, Carbon escalations, `git diff {start_sha}..HEAD{git_diff_scope}`.
   - **Executive Summary (3-5 short sentences, `<= 120` words, max 2-3 clean symbols):** **Sentence 1 MUST name central prior-art precursors (`Author Year`)** and what was already known; middle sentences state our verified mathematical state and non-circular framework role; final sentence gives a candid **Substance Verdict**.
   - **1. Current Mathematical Spine:** Display the actual compact self-contained spine/statement/table (binding exact Charter-anchored ambient objects and inline `Author Year` provenance). Include an explicit **`What Survives Removing the Wrapper?`** paragraph whenever the session used elevated localic/topos/categorical wrappers (omit that duplicate paragraph on purely classical tracks where all results have `framework_role == "NOT_APPLICABLE"`).
   - **2. Ranked 3-Tier Editorial Triage & Multi-Paper Scope Split (What to Build Around vs. Split Out vs. Cut):**
     - First state explicitly in 1 sentence whether the track coheres as **one paper** or has branched into **`>= 2` distinct papers** (separating the **Primary Paper Spine** from results that belong in a **Companion / Sibling-Track Paper**).
     - *Tier 1 — Core Primary-Paper Spine (lead with this):* Strongest non-circular theorems / unifying concepts (`[GENUINELY_NEW]` / `[NONTRIVIAL_BRIDGE]` / `[UNIFYING_CONCEPT]`).
     - *Tier 2 — Supporting Lemmas & Sharpenings (with Scope Honesty):* Credible `[SHARPENS Author Year]`, extra-axiom (`CH`/`MA`), or constructive/low-regularity results.
     - *Tier 3 — Companion-Paper Splits, 1-Paragraph Remarks, or Cuts:* Explicitly separate *(a) Companion / Sibling-Track Paper Splits* (solid standalone results outside Charter §1's primary paper story) from *(b) 1-Paragraph Remarks / Cuts* (decorative ports, smuggled-input artifacts, unconceptualized numerical certificates, retired formulations, or unrequested horizontal tangents).
   - **3. Open Gaps, Sore Thumbs & Necessary-Condition Conjecture Pruning:** Exact missing implication/witness for open gaps, PLUS a quick **necessary condition** ruling out naive candidate counterexamples/extensions before the next session!
   - **4. Paywalled / Requested PDFs (Drop into `references/`)** *(omit if empty; list genuinely paywalled sources only)*: Citation, DOI/URL, why needed.
   - **5. Next Session Options (3 Ranked Single-Tension Leads) + Quick-Queue Line:** Each option poses **ONE** sharp question/witness pruned by Section 3's necessary condition (`mode: balanced/explore/deepen/unify | strategy: tournament/adaptive/standard`), ending with e.g. `Quick queue: /mp-day Option A{track_hint}`, `/mp-overnight Option A{track_hint}`, or `/mp-unify{track_hint}`.

TASK 2 — UPDATE `{backlog_path}` (`<= ~1,200` WORDS — CURRENTLY {get_backlog_word_line_counts()[0]}w / {get_backlog_word_line_counts()[1]}L; NO SHELL `wc`/`Measure-Object`, NO `git`!)
- Keep ~15 concise **single-tension** `[OPEN]` items (preserving `[HUMAN]` leads and unchosen Options `B`, `C`; never 3-part conjunctions); collapse `[DONE]`/`[DROPPED]` items to 1-line archive titles.
- {WORKSPACE_TOOL_PATH_RULE} After calling `finish`, reply with ONE word (`Done.`).
"""

            try:
                synth_res = await run_agent_with_retry(
                    synth_prompt,
                    SYNTH_SCHEMA,
                    role=f"Session Synthesizer ({track_label})",
                    stage_timeout_sec=STAGE_TIMEOUT_SYNTH_SEC,
                )
                bp = Path(brief_path)
                abp = Path(archived_brief_rel)
                if bp.is_file():
                    sanitize_portable_links_in_md(bp, repo_root_resolved)
                    abp.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(bp, abp)
                    sanitize_portable_links_in_md(abp, repo_root_resolved)

                cleanup_tmp_checks(include_orphaned_drafts=True)
                git_ok, git_detail = git_commit_track_files(
                    f"research({track_label}): session brief {today}"
                )
                if not git_ok:
                    log(f"Session brief git commit warning: {git_detail}")
                final_sha = get_git_head()
                if should_auto_push():
                    _, push_detail = git_push_safe()
                else:
                    push_detail = "disabled"
                clear_session_state()
                uncommitted_end = get_uncommitted_mp_files()
                completed_hm = datetime.now().strftime("%H:%M")
                log(
                    f"Session complete at {completed_hm} | track={track_label} "
                    f"| sha={final_sha} | auto_push={push_detail}"
                )
                print(
                    json.dumps(
                        {
                            "status": "completed",
                            "session_id": session_id,
                            "completed_at": completed_hm,
                            "track": track_label,
                            "strategy": strategy,
                            "active_strategy": active_strategy,
                            "highest_cycle": last_completed_cycle,
                            "cycles_completed_this_session": cycles_done_this_session,
                            "meta_checkpoints": len(meta_history),
                            "prior_art_audited": bool(prior_art_res),
                            "prior_art_audit": prior_art_res,
                            "stop_reason": stop_reason or "time_budget_reached",
                            "start_sha": start_sha,
                            "end_sha": final_sha,
                            "commit_sha": final_sha,
                            "git_commit": git_detail,
                            "uncommitted_mp_files": uncommitted_end,
                            "auto_push": push_detail,
                            "kill_carbon_worker": carbon_worker_to_kill,
                            "brief_path": brief_path,
                            "archived_brief_path": archived_brief_rel,
                            "backlog_path": backlog_path,
                            "headline": synth_res["headline"],
                            "substance_verdict": synth_res["substance_verdict"],
                            "chat_update": last_chat_update,
                            "carbon_escalations_count": synth_res[
                                "carbon_escalations_count"
                            ],
                        },
                        indent=2,
                    )
                )
            except Exception as exc:
                log(f"Synthesizer failed (preserving commits & prior-art audit): {exc}")
                cleanup_tmp_checks(include_orphaned_drafts=True)
                fb_ok, fb_git = git_commit_track_files(
                    f"research({track_label}): preserve pre-brief state {today}"
                )
                final_sha = get_git_head()
                if should_auto_push():
                    _, push_detail = git_push_safe()
                else:
                    push_detail = "disabled"
                retry_synth_dict = build_resume_args(
                    carbon_budget_remaining,
                    already_escalated_nodes,
                    for_synthesize_only=True,
                )
                save_session_state(retry_synth_dict)
                uncommitted_err = get_uncommitted_mp_files()
                print(
                    json.dumps(
                        {
                            "status": "error",
                            "session_id": session_id,
                            "completed_at": datetime.now().strftime("%H:%M"),
                            "track": track_label,
                            "strategy": strategy,
                            "active_strategy": active_strategy,
                            "highest_cycle": last_completed_cycle,
                            "cycles_completed_this_session": cycles_done_this_session,
                            "stop_reason": stop_reason,
                            "start_sha": start_sha,
                            "end_sha": final_sha,
                            "commit_sha": final_sha,
                            "git_commit": fb_git,
                            "uncommitted_mp_files": uncommitted_err,
                            "auto_push": push_detail,
                            "kill_carbon_worker": carbon_worker_to_kill,
                            "prior_art_audit": prior_art_res,
                            "retry_synthesize_args": retry_synth_dict,
                            "error": str(exc),
                        },
                        indent=2,
                    )
                )
    finally:
        try:
            if lock_path.exists():
                data = json.loads(lock_path.read_text(encoding="utf-8"))
                if int(data.get("pid", -1)) == os.getpid():
                    lock_path.unlink(missing_ok=True)
        except Exception:
            try:
                lock_path.unlink(missing_ok=True)
            except Exception:
                pass
