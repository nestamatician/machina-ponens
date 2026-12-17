"""Time-boxed, stateful Virtual-PI pure-mathematics research workflow for Machina Ponens (v0.4.7).

Runs via `run_workflow(ScriptPath=..., Cwd=..., Args=...)`.
Key v0.4.7 upgrades:
  - 4-stage stateful Virtual-PI Sparring Loop inside every cycle:
      (0) 0-second Python Charter+State Bundle (Track-first & §6-first, <= 44 KB UTF-8 cap) & Default Focal Target
          (eliminating the sequential LLM TargetPicker hop in both Standard and Tournament modes).
      (1) Fast in-memory Round-1 stateful Pitch(es) (`PITCH_SCHEMA`, zero `.md` writes; Angles 1 & 2
          collide head-on on Default Focal Target while Angle 3 reads the last 2 full proofs unchained).
      (2) Dedicated Round-1.5 Virtual PI Critic & Live `search_web` Challenger (`PI_CRITIC_SCHEMA`,
          schema-enforced forward-citation & desugared web searches, 4 Orthogonal Gates + Asymmetric
          Taste Rule protecting subtractive wild-shots, issuing a 1-theorem contract + `deferred_leads`).
      (3) Hot-cache Turn-2 Deep Prover (`_draft_cycle-<k>.md`, < 28 KB hot byte guard, plain-math
          2-paragraph opening, upfront classical specialization, post-proof Used-Hypotheses Audit, and
          duplicate-safe stateful retry nudge + cold one-shot fallback).
      (4) One-shot Cold Hostile Referee + Python atomic `_draft_*` promotion (zero Referee Franken-merge
          rewrite bloat, commitment fields before verdict enums, deterministic Python verdict clamp,
          and subtractive `RESEARCH_STATE.md` debt ceiling with `## 5. Superseded & Retired Formulations`).
  - Proof-Reading Subtractive Unification Engine (`pause_for_carbon` `escalation_kind: "concept_unify"`
    + `/mp-unify` `mode="unify"` + seamless in-process Unifier fallback when `carbon_budget_remaining == 0`),
    pre-saving deterministic `_draft_carbon-<k>.md` in `.session_state.json` and routing Carbon High
    drafts straight through Step B's Cold Hostile Referee.
  - Layer-5 Editorial Triage (`What Survives Removing the Wrapper?`, 3-tier ranking, and necessary-condition
    conjecture pruning) in `SESSION_BRIEF.md`, plus `rigor_verdict`/`clarity_verdict`/`note_path` handback fix.
"""

import asyncio
import ctypes
from datetime import datetime
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import time
from typing import Any, Dict, List, Optional, Set, Tuple, Union
import urllib.parse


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
    "session_start_cycle_offset",
    "verified_passes_this_session",
    "notes_since_last_unify",
    "force_inprocess_unify_next",
    "carbon_seq",
    "carbon_draft_path",
    "carbon_draft_meta",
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
    "start_context",
    "max_session_cycles",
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
verified_passes_this_session = max(
    max(0, cycle_offset - session_start_cycle_offset),
    int(eff_args.get("verified_passes_this_session") or 0),
)
notes_since_last_unify = max(0, int(eff_args.get("notes_since_last_unify") or 0))
force_inprocess_unify_next = bool(eff_args.get("force_inprocess_unify_next", False))
incoming_carbon_draft_path = (
    str(eff_args.get("carbon_draft_path") or "").strip().replace("\\", "/")
)
incoming_carbon_draft_meta = (
    eff_args.get("carbon_draft_meta")
    if isinstance(eff_args.get("carbon_draft_meta"), dict)
    else {}
)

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
repo_root_resolved = Path.cwd().resolve()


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
}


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
    rel_posix: str, references_only: bool = False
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
    if (
        p == "references/LITERATURE.md"
        or (low.startswith("references/") and ext == ".pdf" and len(parts) == 2)
        or (
            len(parts) == 3
            and parts[0] == "references"
            and parts[1] == "notes"
            and ext == ".md"
        )
    ):
        return True
    if references_only:
        return False
    if p == "PROJECT_CHARTER.md":
        return True
    if track:
        return p.startswith(f"{track_root}/")
    if p in {
        "RESEARCH_STATE.md",
        "RESULTS.tsv",
        "SESSION_BRIEF.md",
        "IDEA_BACKLOG.md",
        "CONCEPT_GUIDE.md",
    }:
        return True
    if p.startswith("auto_notes/tracks/"):
        return False
    if p.startswith("auto_notes/"):
        return True
    return False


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


def _scan_allowed_dirty_paths(references_only: bool = False) -> Tuple[bool, List[str], str]:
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
            if is_path_allowed_for_track(new_norm, references_only=references_only):
                candidates.append(new_norm)
            if xy[0] in ("R", "C") or xy[1] in ("R", "C"):
                if idx < len(raw_entries):
                    old_norm = raw_entries[idx].replace("\\", "/")
                    idx += 1
                    if is_path_allowed_for_track(old_norm, references_only=references_only):
                        candidates.append(old_norm)
        return True, list(dict.fromkeys(candidates)), ""
    except Exception as exc:
        return False, [], f"git_exception: {exc}"


def get_uncommitted_mp_files() -> List[str]:
    ok, files, _ = _scan_allowed_dirty_paths(references_only=False)
    return files if ok else []


def git_commit_track_files(
    commit_msg: str, references_only: bool = False
) -> Tuple[bool, str]:
    global start_sha
    if not is_git_repo():
        return True, "not_a_git_repo"
    ok, files, err_msg = _scan_allowed_dirty_paths(references_only=references_only)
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


def sanitize_slug(raw_slug: str, fallback_title: str) -> str:
    base = str(raw_slug or "").strip().lower()
    base = re.sub(r"\.md$", "", base)
    base = re.sub(r"^\d{4}-\d{2}-\d{2}[_-]?(?:cycle|carbon)[-_]?\d+[_-]?", "", base)
    if not base:
        base = str(fallback_title or "result").strip().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", base).strip("-")
    if not slug:
        slug = "result"
    return slug[:56].rstrip("-")


def ensure_referee_verdict_footer(note_rel: str, ref_res: dict) -> None:
    if not note_rel:
        return
    np = Path(note_rel)
    if not np.is_file():
        return
    try:
        txt = np.read_text(encoding="utf-8", errors="replace")
        has_wrapper_sec = bool(
            re.search(
                r"^#{1,3}\s+What Survives Removing",
                txt,
                flags=re.IGNORECASE | re.MULTILINE,
            )
        )
        has_verdict_sec = bool(
            re.search(r"^#{1,3}\s+Referee Verdict\b", txt, flags=re.IGNORECASE | re.MULTILINE)
        )
        extra = ""
        surv = str(ref_res.get("what_survives_removing_wrapper") or "").strip()
        if surv and not has_wrapper_sec:
            extra += f"\n\n## What Survives Removing the Wrapper?\n\n{surv}\n"
        if not has_verdict_sec:
            extra += (
                f"\n\n## Referee Verdict\n\n"
                f"- **Rigor:** `{ref_res['rigor_verdict']}` | "
                f"**Clarity:** `{ref_res['clarity_verdict']}` | "
                f"**Novelty:** `{ref_res['novelty_verdict']}` | "
                f"**Framework Role:** `{ref_res['framework_role']}` | "
                f"**Winning Angle:** `{ref_res['winning_angle']}`\n"
                f"- **Takeaway:** {ref_res['takeaway'].strip()}\n"
            )
            if ref_res.get("sore_thumbs_and_hypotheses", "").strip():
                extra += f"- **Sore Thumbs / Hypotheses:** {ref_res['sore_thumbs_and_hypotheses'].strip()}\n"
        if extra:
            with np.open("w", encoding="utf-8", newline="\n") as f:
                f.write(txt.rstrip() + extra)
    except Exception:
        pass


def apply_verdict_clamp(ref_res: dict, foundation: str) -> Tuple[List[str], bool]:
    """Deterministic v0.4.7 anti-inflation clamp & clause-debt detector."""
    clamps: List[str] = []
    clause_debt = False
    f_role = str(ref_res.get("framework_role") or "NOT_APPLICABLE").strip()
    nov = str(ref_res.get("novelty_verdict") or "KNOWN_BACKGROUND").strip()
    clar = str(ref_res.get("clarity_verdict") or "CRISP").strip()
    clauses = max(0, int(ref_res.get("unbundled_clause_count") or 0))
    retired = [
        str(x).strip()
        for x in (ref_res.get("retired_formulations") or [])
        if str(x).strip()
    ]

    if f_role == "DECORATIVE_PORT" and nov in ("GENUINELY_NEW", "NONTRIVIAL_BRIDGE"):
        ref_res["novelty_verdict"] = "TRIVIAL_REPACKAGING"
        clamps.append(f"clamped novelty {nov} -> TRIVIAL_REPACKAGING on DECORATIVE_PORT")
        nov = "TRIVIAL_REPACKAGING"

    if foundation == "classical" and f_role == "CONSTRUCTIVE_ONLY" and nov == "GENUINELY_NEW":
        ref_res["novelty_verdict"] = "SHARPENS_PRIOR_ART"
        clamps.append(
            "clamped novelty GENUINELY_NEW -> SHARPENS_PRIOR_ART on classical-default CONSTRUCTIVE_ONLY"
        )
        nov = "SHARPENS_PRIOR_ART"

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

    rem_for_state = max(8000, max_bytes - charter_bytes - 380)
    sp = Path(state_path)
    state_oversized = False
    if sp.is_file():
        try:
            s_raw = re.sub(
                r"<!--[\s\S]*?-->",
                "",
                sp.read_text(encoding="utf-8", errors="replace"),
            ).strip()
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

    bundle = (
        f"{charter_hdr}\n"
        f"{charter_block}\n\n"
        f"INLINED `{state_path}`\n"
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


def build_literature_digest() -> str:
    ref_dir = Path("references")
    pdfs = sorted(p.name for p in ref_dir.glob("*.pdf")) if ref_dir.is_dir() else []
    notes_sub = ref_dir / "notes"
    vnotes = sorted(p.name for p in notes_sub.glob("*.md")) if notes_sub.is_dir() else []
    lit_file = ref_dir / "LITERATURE.md"

    parts = []
    if pdfs:
        shown = ", ".join(pdfs[:22]) + (f" (+{len(pdfs) - 22} more)" if len(pdfs) > 22 else "")
        parts.append(f"- Local PDFs in `references/` (read natively via `read_file`, NEVER `pypdf`): {shown}")
    else:
        parts.append("- Local PDFs in `references/`: none yet.")
    if vnotes:
        parts.append(f"- Verbatim PDF audit notes in `references/notes/`: {', '.join(vnotes[:18])}")

    req_items = []
    if lit_file.is_file():
        sz_kb = lit_file.stat().st_size // 1024
        if sz_kb > 35:
            parts.append(
                f"- `references/LITERATURE.md` is `{sz_kb} KB` (>35 KB): DO NOT read wholesale; use targeted line ranges!"
            )
        else:
            parts.append(f"- `references/LITERATURE.md` (`{sz_kb} KB`): check before web searches.")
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
        parts.append("- `references/LITERATURE.md`: not created yet (create with `Requested PDFs` at TOP).")

    if req_items:
        dedup_req = list(dict.fromkeys(req_items))[:6]
        parts.append("- Open `Requested PDFs`: " + " | ".join(dedup_req))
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


def build_open_backlog_digest(max_chars: int = 1500) -> str:
    entries = _parse_open_backlog_entries()
    if not entries:
        return "No `[OPEN]` items in `IDEA_BACKLOG.md` yet."
    out_lines = []
    used = 0
    for _, lines_list in entries[:8]:
        block = "\n".join(lines_list)
        if used + len(block) > max_chars and out_lines:
            break
        out_lines.append("- " + block)
        used += len(block) + 3
    return "\n".join(out_lines)


def extract_default_focal_target(curr_active_dir: str, curr_mode: str) -> str:
    """Deterministic `#1` focal lead for head-on collision between Angles 1 and 2."""
    if curr_mode == "unify":
        return (
            "UNIFICATION TARGET: Read the full proofs of the recent cycle notes, peel conservative "
            "wrappers, factor repeated sub-proofs or multi-clause lists into ONE common lemma, "
            "closure, adjunction, or weaker ambient structure, and retire superseded formulations "
            "into `RESEARCH_STATE.md` §5."
        )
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
if lock_path.exists():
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

if lock_conflict_pid is not None:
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
        pre_ok, pre_git_detail = git_commit_track_files(
            f"research({track_label}): pre-cycle sync (charter, guide & backlog)"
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
                "BALANCED MODE: Advance the highest-leverage open frontier — combining "
                "classical-first converses, subtractive organizing concepts, weakest-hypothesis "
                "downward simplification, and non-circular functorial-peeling checks."
            ),
            "explore": (
                "EXPLORE MODE: Prioritize high-upside mathematical discovery — hunt for "
                "classical-first converses, classical-input separating witnesses forcing "
                "exit from the classical baseline, or subtractive organizing concepts."
            ),
            "deepen": (
                "DEEPEN MODE: Prioritize focused mathematical hammering — close an unresolved "
                "`GAP`, simplify ambient assumptions downward, construct sharp counterexamples, "
                "or compress a clunky multi-clause list into one canonical spine."
            ),
            "unify": (
                "UNIFY MODE (STRICTLY SUBTRACTIVE — NO HORIZONTAL LITERATURE PORTS!): "
                "Read the actual full proofs of recent cycle notes, peel decorative wrappers, "
                "factor repeated sub-proofs into ONE common lemma/closure/adjunction on the "
                "weakest sufficient ambient structure, or compress competing multi-clause lists "
                "into one modular spine (retiring superseded formulations to `RESEARCH_STATE.md` §5)."
            ),
        }

        ROLE_SAFETY_REMINDER = (
            f"Follow `AGENTS.md` strictly: (1) Inside ALL repo Markdown files, use **portable "
            f"file-relative forward-slash links** (NEVER `file:///` or OS paths); (2) Read "
            f"`references/*.pdf` directly with `read_file` (NEVER `pypdf`/`fitz`); (3) Write "
            f"any Python checks via `write_file` inside `{checks_dir}/` using **Python stdlib "
            f"ONLY** (NO `numpy`/`scipy`/`sympy`, NO multi-line inline `python -c` strings; "
            f"run with `WaitMsBeforeAsync: 10000`, `NotificationTimeoutSeconds: 60`, and a 45s "
            f"loop guard); (4) Scope notes strictly to ONE headline theorem/lemma/counterexample "
            f"(`< 28` KB, ~1,200-2,400 words, max 3 tightly coupled parts, short <=120-word "
            f"paragraphs, 1 proof step per line — NO 2,000-char single-line walls, NO raw "
            f"`\\label{{}}` tags, NO promotional labels or Title-Case slogans); (5) Verify "
            f"pointed/structured equivalences when chosen data $(I,\\otimes,\\dagger)$ appears "
            f"and audit transitive `[CITES: Author Year]` pillars before claiming Choice/HB-freeness."
        )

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
            "rate",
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
            err_low = str(exc).lower()
            return any(k in err_low for k in RETRYABLE_KEYWORDS)

        async def run_agent_with_retry(prompt_text: str, schema: dict, role: str = ""):
            role_name = role or "Workflow Agent"
            backoffs = [
                15.0 + random.uniform(0.0, 8.0),
                45.0 + random.uniform(0.0, 15.0),
            ]
            last_exc = None
            for attempt in range(len(backoffs) + 1):
                try:
                    return await agent(prompt_text, schema=schema, role=role_name)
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
            raise last_exc

        def pop_and_free_handle(handles_dict: Dict[str, Any], key: str) -> None:
            h = handles_dict.pop(key, None)
            if h is not None:
                del h

        def free_all_handles(handles_dict: Dict[str, Any]) -> None:
            for k in list(handles_dict.keys()):
                h = handles_dict.pop(k, None)
                if h is not None:
                    del h

        async def call_stateful_turn_with_retry(
            handles_dict: Dict[str, Any],
            key: str,
            prompt_text: str,
            schema: dict,
            role_name: str,
            resume_nudge_text: str,
            cold_fallback_prompt: Optional[str] = None,
        ):
            """Duplicate-safe retry for stateful `agent()` handles (+ optional cold fallback)."""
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
                    return await h(call_prompt, schema)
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
                        # If Turn 1 failed twice on a corrupted handle with no cold fallback, refresh handle on last try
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
                        )
                    raise
            raise last_exc

        # -------------------------------------------------------------------
        # JSON Schemas (v0.4.7 — Order-Enforced & Lean)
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

        PITCH_SCHEMA = {
            "type": "object",
            "properties": {
                "angle": {"type": "string"},
                "proposed_title": {"type": "string"},
                "ambient_object_and_charter_switch": {"type": "string"},
                "classical_statement_after_peeling": {"type": "string"},
                "candidate_theorem_or_reduction": {"type": "string"},
                "proof_mechanism_and_toy_check": {"type": "string"},
                "subtractive_payoff": {"type": "string"},
                "bonus_side_leads": {"type": "array", "items": {"type": "string"}},
                "blocked_on_human": {"type": "boolean"},
            },
            "required": [
                "angle",
                "proposed_title",
                "ambient_object_and_charter_switch",
                "classical_statement_after_peeling",
                "candidate_theorem_or_reduction",
                "proof_mechanism_and_toy_check",
                "subtractive_payoff",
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
                "gate_audit_summary": {"type": "string"},
                "selected_angle": {"type": "string"},
                "single_theorem_contract": {"type": "string"},
                "pi_pushbacks": {"type": "array", "items": {"type": "string"}},
                "deferred_leads": {"type": "array", "items": {"type": "string"}},
                "requested_pdfs": {"type": "array", "items": {"type": "string"}},
            },
            "required": [
                "desugared_queries_and_hits",
                "gate_audit_summary",
                "selected_angle",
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
                "used_hypotheses_audit": {"type": "string"},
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
                "used_hypotheses_audit",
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
                "unbundled_clause_count": {"type": "integer"},
                "hostile_rejection_case": {"type": "string"},
                "winning_angle": {"type": "string"},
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
                "takeaway": {"type": "string"},
                "chat_update": {"type": "string"},
                "should_stop_session": {"type": "boolean"},
            },
            "required": [
                "what_survives_removing_wrapper",
                "unbundled_clause_count",
                "hostile_rejection_case",
                "winning_angle",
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
                "takeaway",
                "chat_update",
                "should_stop_session",
            ],
        }

        META_SCHEMA = {
            "type": "object",
            "properties": {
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
            f"Starting research-cycle v0.4.7 | session={session_id} | track={track_label} "
            f"| foundation={primary_foundation} | mode={active_mode_in} "
            f"| strategy={strategy} (active={active_strategy}) "
            f"| rem={(session_deadline_epoch - start_time) / 60.0:.0f}m "
            f"| offset={cycle_offset} (passes={verified_passes_this_session}/{max_session_cycles}) "
            f"| notes_since_unify={notes_since_last_unify} | carbon={carbon_budget_remaining} "
            f"| carbon_draft={bool(incoming_carbon_draft_path)} | synth_only={synthesize_only}"
        )

        active_mode = active_mode_in
        active_direction = active_direction_in
        cycle_history = list(prior_recent_cycles)
        meta_history = list(prior_meta_history)
        requested_pdfs = list(prior_requested_pdfs)
        consecutive_errors = 0
        stop_reason = "synthesize_only" if synthesize_only else ""
        last_completed_cycle = cycle_offset
        pending_carbon_escalation: Optional[Dict[str, Any]] = None
        active_carbon_draft_path = incoming_carbon_draft_path
        active_carbon_draft_meta = dict(incoming_carbon_draft_meta)
        last_chat_update = ""
        last_meta_update = ""
        last_cycle_record: Optional[Dict[str, Any]] = None
        last_completed_at_hm = datetime.now().strftime("%H:%M")
        last_commit_sha = get_git_head()

        def merge_pdfs(new_items: List[str]) -> None:
            seen = {p.lower().strip() for p in requested_pdfs}
            for item in new_items or []:
                clean = str(item).strip()
                if clean and clean.lower() not in seen:
                    requested_pdfs.append(clean)
                    seen.add(clean.lower())

        def is_decorative_or_noncharter_port(rec: dict) -> bool:
            f_role = rec.get("framework_role", "")
            nov = rec.get("novelty_verdict", "")
            if f_role in ("DECORATIVE_PORT", "DETACHABLE"):
                return True
            if primary_foundation == "classical" and f_role == "CONSTRUCTIVE_ONLY":
                return True
            if nov in ("KNOWN_BACKGROUND", "TRIVIAL_REPACKAGING"):
                return True
            return False

        def detect_post_meta_repackaging_drift() -> bool:
            if cycles_since_meta < 2 or len(cycle_history) < 2:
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
                for c in last_two
            )

        def build_anti_port_steer_block() -> str:
            valid_prev = [c for c in cycle_history if "error" not in c]
            if not valid_prev:
                return ""
            if detect_post_meta_repackaging_drift():
                return (
                    "\n⚠️ DRIFT & REPACKAGING CIRCUIT-BREAKER ACTIVE: Recent cycles produced "
                    "decorative ports, non-charter constructive reproofs, or `NEEDS_RECAST` bloat! "
                    "FORBIDDEN THIS CYCLE: adding horizontal dictionary rows or plugging pointless "
                    "inputs into known spatial theorems. You MUST pitch EITHER: (a) a genuinely new "
                    "theorem/converse on 100% classical inputs, (b) a 100% classical-input problem "
                    "that FORCES exit from the classical category, (c) a sharp 6-10 line Collapse "
                    "Theorem exposing why the wrapper reduces classically, OR (d) ONE subtractive "
                    "lemma compressing recent multi-clause lists!\n"
                )
            prev = valid_prev[-1]
            if is_decorative_or_noncharter_port(prev):
                return (
                    f"\n⚠️ ANTI-PORT PIVOT STEER (after `{prev.get('framework_role')}` / "
                    f"`{prev.get('novelty_verdict')}`): Do NOT pitch another wrapper translation or "
                    f"non-charter constructive lift! Pivot to a classical-in/classical-out converse, "
                    f"a classical-in -> forced-nonclassical separating witness, a sharp Collapse "
                    f"Theorem, or subtractive unification.\n"
                )
            return ""

        def build_unify_brief(recent_notes_list: List[Tuple[str, int]]) -> str:
            notes_fmt = format_recent_notes_for_proof_reading(recent_notes_list)
            return (
                "PROOF-READING SUBTRACTIVE UNIFICATION PASS (ZERO HORIZONTAL PORTS ALLOWED!):\n"
                "1. Read the ACTUAL FULL PROOFS of the recent kept notes below end-to-end:\n"
                f"{notes_fmt}\n"
                "2. Hunt strictly for SUBTRACTIVE UNIFICATION across these proofs — succeed ONLY by "
                "doing at least one of:\n"
                "   (a) Factoring a sub-argument repeated across 2+ proofs into ONE common lemma, "
                "closure operator, or adjunction;\n"
                "   (b) Downward ambient simplification: proving the core mechanism on a strictly "
                "weaker structure (e.g. complete join-semilattice instead of coframe/sober locale, "
                "plain category instead of enriched/monoidal wrapper, or direct classical space);\n"
                "   (c) Compressing >= 6 unbundled clauses or competing axiom lists into ONE modular "
                "spine (explicitly listing which superseded lists move to `RESEARCH_STATE.md` §5);\n"
                "   (d) Proving a sharp Collapse / Equivalence Theorem showing two project definitions "
                "or an elevated wrapper and classical formulation coincide.\n"
                "3. Do NOT add new literature ports, bonus topics, or 4th parallel definitions!"
            )

        def build_round1_pitch_prompt(
            cycle_num: int,
            angle_key: str,
            bundle_txt: str,
            focal_target: str,
            recent_notes_2: List[Tuple[str, int]],
            anti_port_block: str,
            active_chat_block: str,
            lit_digest: str,
            backlog_digest: str,
            results_tail: str,
            eff_mode: str,
        ) -> str:
            if angle_key == "unifier":
                if recent_notes_2:
                    notes_fmt = format_recent_notes_for_proof_reading(recent_notes_2)
                    stance_block = f"""YOUR STANCE — ANGLE 3 (`UNCHAINED PROOF-READING UNIFIER & DOWNWARD SIMPLIFIER`):
- You have FULL AUTHORITY to ignore the Default Focal Target below and simplify the ambient object downward!
- Read the actual full proofs of these recent note(s) first:
{notes_fmt}
- Ask: What sub-argument was proved twice in different clothing? Which ambient assumptions (sobriety, coframes, local compactness, extra connectives, Choice) were never actually needed? Can competing multi-clause lists or definitions collapse into ONE common lemma, closure operator, or adjunction that RETIRES older rows into `RESEARCH_STATE.md` §5?
- ForBIDDEN: pitching a horizontal literature port or adding a parallel axiom list."""
                else:
                    stance_block = f"""YOUR STANCE — ANGLE 3 (`MINIMAL-AMBIENT FRAMER & DOWNWARD SIMPLIFIER` — Cycle 1):
- Before heavy localic/categorical machinery is built for `{focal_target}`, test what is the **weakest, cleanest ambient structure** (poset, complete join-semilattice, plain category, or concrete classical prototype) on which the core mathematical mechanism already lives, and pitch one crisp unifying definition + theorem."""
            elif angle_key == "skeptic":
                stance_block = f"""YOUR STANCE — ANGLE 2 (`HOSTILE SKEPTIC & 6-LINE CLASSICAL REDUCER` — EMPOWERED TO WIN THE CYCLE!):
- Collide HEAD-ON with Angle 1 on the EXACT `Default Focal Target` below!
- Try to EITHER: (a) REFUTE the natural conjecture on a concrete toy prototype or tiny `< 5s` stdlib Python script (`{checks_dir}/_tmp_pitch_c{cycle_num}_skeptic.py`), OR (b) prove a **5–10 line classical reduction / spatiality or conservativity collapse** showing what survives removing the elevated wrapper (and exposing any hidden `[CITES: ...]` pillar or pointed-equivalence trap)."""
            else:
                stance_block = f"""YOUR STANCE — `{angle_key.upper()}` (`CLASSICAL-FIRST PROVER`):
- Attack the `Default Focal Target` below starting on the **concrete classical prototype FIRST** (smooth manifold, compact Hausdorff space, finite poset, $M_2(\\mathbb{{C}})$), then extract the cleanest general proof spine.
- Do NOT bundle 3 separate sub-problems: pitch ONE sharp theorem/converse (park bonus ideas in `bonus_side_leads`)."""

            return f"""You are pitching a Round-1 mathematical plan for **Cycle {cycle_num}** (track: `{track_label}`, mode: `{eff_mode}`, primary foundation: `{primary_foundation}`).
DO NOT write any `.md` note in Round 1! Return a sharp `~500–800`-word mathematical pitch via `finish` (`PITCH_SCHEMA`) so the Virtual PI Critic can stress-test it against live web literature and root Charter rules before Round 2 writes the full proof.

{stance_block}

DEFAULT FOCAL TARGET FOR ANGLES 1 & 2
{focal_target}
{anti_port_block}{active_chat_block}
{MODE_GUIDANCE[eff_mode]}

{bundle_txt}

OPEN `IDEA_BACKLOG.md` LEADS (`[HUMAN]` prioritized)
{backlog_digest}

LOCAL LITERATURE DIGEST & `RESULTS.tsv` TAIL
{lit_digest}
```
{results_tail}
```

ROUND-1 PITCH RULES (FAST — TARGET `<= 4` MINUTES, `0–2` TOOL CALLS!)
1. The Charter & `RESEARCH_STATE.md` are ALREADY inlined above — do NOT waste tool calls re-reading them! Only call `read_file` if Angle 3 is reading the recent note(s) above or you need 1 targeted slice from Charter §3.
2. Do NOT write any `.md` file! Run at most ONE optional `< 5s` stdlib Python toy probe in `{checks_dir}/_tmp_pitch_c{cycle_num}_{angle_key}.py` if testing a finite counterexample.
3. Measure `[OBJECT SWITCH]` strictly against **Charter §1–§2** (NEVER relative to Cycle {cycle_num - 1}!) and state `classical_statement_after_peeling` candidly (what the claim says on classical objects once wrappers are removed + closest `Author Year`).
"""

        def build_pi_critic_prompt(
            cycle_num: int,
            pitches: List[dict],
            bundle_txt: str,
            focal_target: str,
            eff_mode: str,
            lit_digest: str,
        ) -> str:
            valid_angles = [p["angle"] for p in pitches]
            return f"""You are the **Virtual PI Critic & Live `search_web` Challenger** for Cycle {cycle_num} (track: `{track_label}`, mode: `{eff_mode}`, primary foundation: `{primary_foundation}`).
Your SOLE job is to interrogate the Round-1 mathematical pitch(es) below like a sharp, tasteful pure-mathematics Principal Investigator — running **3–5 live `search_web` queries** on the desugared claims (including `Year+1 -> present` forward citations!), selecting the highest-substance `selected_angle` (must be one of `{valid_angles}`), and handing a strict **1-theorem contract + 2–3 blunt PI pushbacks** to Round 2.
Write ZERO `.md` files and run ZERO Python scripts!

DEFAULT FOCAL TARGET
{focal_target}

ROUND-1 PITCH(ES) TO INTERROGATE
```json
{json.dumps(pitches, indent=2)}
```

{bundle_txt}

LOCAL LITERATURE DIGEST
{lit_digest}

FOUR ORTHOGONAL PI GATES (MANDATORY!)
1. **Gate 1 — Live Prior-Art & Forward-Citation Search (`search_web`, 3–5 queries REQUIRED):**
   - Peel off project jargon, locales, toposes, and categorical wrappers into standard neighboring-field terminology.
   - Run **3–5 `search_web` queries** checking BOTH classical theorems AND **subsequent papers / forward citations (`Year+1` -> present, e.g. 2020–2026 arXiv preprints)** by baseline authors or follow-up groups. Record every query + top hit in `desugared_queries_and_hits`.
2. **Gate 2 — Root-Charter Forbidden-Primitive & No-Smuggled-Inputs Check:**
   - Check strictly against **Charter §1 & §4** (NEVER relative to Cycle {cycle_num - 1}!): reject any pitch that drifts into Charter-forbidden primitives (e.g. explicit norm-ball analysis in an analysis-free axiomatisation charter) or smuggles classical points / an embedded classical subcategory into a definition instead of deriving them.
3. **Gate 3 — Non-Circular Classical Payoff ("What Survives Removing the Wrapper?"):**
   - On `Primary foundation: classical` tracks, plugging a circular pointless locale into a known spatial theorem or giving a Choice-free reproof with zero new classical output is `DECORATIVE_PORT` / `CONSTRUCTIVE_ONLY` — reject it if another pitch offers a real classical converse, a 100% classical-input -> forced-nonclassical obstruction, a sharp Collapse Theorem, or genuine proof/clause compression!
4. **Gate 4 — Subtractive Simplicity vs. Additive Proliferation (`ASYMMETRIC TASTE RULE`):**
   - **Be ruthless against ADDITIVE complexity:** reject bolted-on ad-hoc clauses, adding a 3rd/4th competing axiom list for the same object without retiring old ones, or 4-theorem monograph bundles.
   - **Actively PROTECT SUBTRACTIVE wild-shots & crisp classical converses/counterexamples:** if an angle proposes ONE unifying operator, closure, adjunction, or downward ambient simplification (e.g. complete join-semilattice / poset / plain category) that collapses multiple clauses or proofs — OR a sharp counterexample / 6-line classical collapse from `skeptic` — **PREFER IT over a safe incremental lemma** even if one technical sub-lemma still needs proving in Round 2 (put that exact sub-lemma test in `pi_pushbacks`!).

OUTPUT CONTRACT
- `single_theorem_contract`: Authorize **ONE** headline theorem, unifying lemma, or counterexample (at most `3` tightly coupled parts; strictly forbid secondary sections on extra logics/games/corollaries so Round 2 stays `< 25` KB!).
- `deferred_leads`: Collect 1–3 worthwhile unchosen or bonus ideas from the pitches so they are safely parked in `IDEA_BACKLOG.md`.
"""

        def build_round2_turn_prompt(
            cycle_num: int,
            draft_rel_path: str,
            pi_res: dict,
            remaining_min: float,
        ) -> str:
            pushbacks_fmt = "\n".join(
                f"- {pb}" for pb in (pi_res.get("pi_pushbacks") or [])
            ) or "- Verify every step and boundary case cleanly."
            classical_upfront_rule = (
                "- **Classical Specialization Upfront:** Right after the 2-paragraph opening, state what your main theorem says on concrete classical objects (smooth manifolds, compact Hausdorff spaces, matrices, posets) BEFORE introducing any heavier wrapper!"
                if primary_foundation == "classical"
                else "- **Concrete Prototype Anchor Upfront:** Anchor your main theorem on 1–2 concrete models right after the 2-paragraph opening."
            )
            return f"""The Virtual PI Critic selected your pitch for **Round 2 (Full Proof & Verification)** of Cycle {cycle_num} (`~{max(0.0, remaining_min):.0f}m` remaining).

APPROVED SINGLE-THEOREM CONTRACT (STRICT SCOPE — DO NOT ADD EXTRA THEOREMS!)
{pi_res['single_theorem_contract']}

LIVE PRIOR-ART / FORWARD-CITATION HITS FOUND BY PI CRITIC (CITE & CONTRAST HONESTLY!)
{json.dumps(pi_res.get('desugared_queries_and_hits') or [], indent=2)}

BLUNT PI PUSHBACKS YOU MUST RESOLVE OR RESTRICT HONESTLY IN YOUR PROOF
{pushbacks_fmt}

ROUND-2 WRITING & VERIFICATION RULES (`{draft_rel_path}`, STRICTLY `< 26` KB / `~1,200–2,300` WORDS!)
1. Write ONLY to `{draft_rel_path}` (plus optional stdlib Python check `{checks_dir}/_tmp_cycle{cycle_num}_verify.py` or `{checks_dir}/verify_cycle{cycle_num}_<slug>.py`). Do NOT edit `{state_path}`, `{results_path}`, `{backlog_path}`, `references/LITERATURE.md`, or `.tex` files, and do NOT run `git`.
2. **NO TOP `Conceptual & Novelty Gate` BLOCKQUOTE & NO COINED SLOGANS:**
   - Open `{draft_rel_path}` (`# <Clear Mathematical Title>`) directly with **two short plain-mathematics paragraphs (`<= 150` words total, max `2–3` symbols, zero coined Title-Case buzzwords)** stating: (i) the motivating mathematical question and main result with inline `Author Year` citations, and (ii) the exact Charter-anchored ambient setting (`[OBJECT SWITCH: ...]` if modified from Charter §1–§2) and what survives removing any elevated wrapper.
   {classical_upfront_rule}
3. Prove the single approved result with unpacked **1-step-per-line** modular arguments (short `<= 120`-word paragraphs; if a PI pushback exposes an over-broad quantifier, restrict the theorem honestly to the verified domain or prove the exact counterexample!).
4. End `{draft_rel_path}` with a crisp **`## What Survives Removing the Wrapper?`** section (`3–6` lines stating exact classical survival, any retired/subsumed definitions, and foundational pillars used).
5. **MANDATORY POST-PROOF USED-HYPOTHESES AUDIT (BEFORE CALLING `finish`):** Check every ambient assumption in your theorem header (sobriety, coframe distributivity, local compactness, extra monoidal/dagger data, Choice); if your proof steps only invoked a weaker ambient structure (e.g. a complete join-semilattice, plain category, or ordinary space), simplify the theorem statement downward to that minimal level and report it in `used_hypotheses_audit`!
6. {ROLE_SAFETY_REMINDER}
7. Set `draft_path` to `"{draft_rel_path}"` and park any unproved side-ideas in `deferred_leads`.
"""

        def build_cold_referee_prompt(
            cycle_id_label: str,
            draft_rel_path: str,
            node_title_hint: str,
            winning_angle_hint: str,
            bundle_txt: str,
            state_oversized: bool,
            deferred_leads_list: List[str],
            explorer_carbon_note: str,
            lit_digest: str,
            results_tail: str,
            is_unify_pass: bool,
        ) -> str:
            prune_alert = (
                f"\n⚠️ MANDATORY `{state_path}` PRUNING: `{state_path}` exceeded its byte budget! "
                f"Trim `{state_path}` back below `1,600` words (`<= 8` active rows in §2), collapsing "
                f"older/superseded rows into `## 5. Superseded & Retired Formulations`!\n"
                if state_oversized
                else ""
            )
            deferred_block = (
                "Deferred single-tension side-leads from Round 1.5/Round 2 to park selectively (top 1-3 genuine leads, 2-3 lines each) in `"
                + backlog_path
                + "`:\n"
                + "\n".join(f"- {dl}" for dl in deferred_leads_list[:4])
                if deferred_leads_list
                else f"No new `deferred_leads` to add to `{backlog_path}`."
            )
            unify_check = (
                "\n- **UNIFICATION PASS AUDIT:** This draft comes from a Proof-Reading Unification pass. Verify that it genuinely compresses/unifies prior proofs or simplifies ambient structure downward WITHOUT introducing unproved horizontal ports, AND move every subsumed axiom list / theorem row out of `RESEARCH_STATE.md` §1–§2 into `## 5. Superseded & Retired Formulations` (listing retired names in `retired_formulations`)!"
                if is_unify_pass
                else ""
            )
            carbon_guidance = (
                f"CARBON HIGH ESCALATION (`carbon_budget_remaining={carbon_budget_remaining}`): "
                "Set `escalate_to_carbon: true` ONLY for a genuinely deep, unresolved `GAP` crux on a "
                "core Charter theorem that resisted serious proof attempts and was not already escalated."
                if (carbon_budget_remaining > 0 and not str(cycle_id_label).startswith("carbon-"))
                else "CARBON HIGH ESCALATION: Set `escalate_to_carbon: false`."
            )
            return f"""You are the **One-Shot Cold Hostile Referee & Subtractive State Ratchet** for `{cycle_id_label}` (track: `{track_label}`, primary foundation: `{primary_foundation}`).
You have a fresh context window and ZERO authorship loyalty to `{draft_rel_path}` (candidate: `{node_title_hint}`, angle: `{winning_angle_hint}`).

CANDIDATE DRAFT TO AUDIT COLD (DO NOT REWRITE OR FRANKEN-MERGE — PYTHON RENAMES `{draft_rel_path}` AUTOMATICALLY!)
- Read `{draft_rel_path}` in full (`< 28` KB, 1 `read_file` call) plus any cited local `references/*.pdf` / `references/notes/*.md` slices needed to verify every deduction and citation.
- **DO NOT call `write_file` to copy `{draft_rel_path}` to a new filename!** Python atomically renames `{draft_rel_path}` using your `clean_slug` (or deletes `{draft_rel_path}` if `clarity_verdict == "SLOP_DISCARD"` and `clean_slug == ""`). Only use `edit_file` on `{draft_rel_path}` if patching a minor `<= 5`-line localized erratum or restricting an over-broad header quantifier to the verified domain!

{bundle_txt}
{prune_alert}
{sibling_tracks_block}

LOCAL LITERATURE DIGEST & `RESULTS.tsv` TAIL (DO NOT edit `{results_path}`!)
{lit_digest}
```
{results_tail}
```

ORDER-ENFORCED HOSTILE AUDIT (COMMIT TO FACTS BEFORE VERDICT ENUMS!)
1. **Fill `what_survives_removing_wrapper`, `unbundled_clause_count`, and `hostile_rejection_case` FIRST:**
   - State what `{draft_rel_path}` says on concrete classical objects once locales/toposes/categorical wrappers are removed and name the closest `Author Year` theorem.
   - Count unbundled atomic clauses honestly (`0` if not an axiomatisation/condition list; `>= 6` unbundled clauses without a unifying universal property MUST get `clarity_verdict = "NEEDS_RECAST"`).
   - Write the strongest mathematical case that a step in `{draft_rel_path}` has an unclosed gap, violates Charter §1 forbidden primitives, smuggles classical points/subcategories, or reduces to `Author Year`.{unify_check}
2. **Rigor (`VERIFIED` | `GAP` | `REFUTED`):**
   - Check pointed/structured equivalence precision whenever chosen data $(I,\\otimes,\\dagger,\\text{{cone}})$ appears and audit transitive `[CITES: Author Year]` pillars.
   - Patch `<= 5`-line self-contained errata inline on `{draft_rel_path}` (`VERIFIED`); grade genuine unresolved proof bottlenecks **`GAP`** honestly (do NOT rubber-stamp broken directed-join, compactness, or base-change steps!).
3. **5-Way `framework_role` & Calibrated `novelty_verdict` (Baseline presumption: `SHARPENS_PRIOR_ART` / `DECORATIVE_PORT`; `GENUINELY_NEW` is rare and earned!):**
   - `DECORATIVE_PORT`: Ports a known spatial/classical theorem into heavier machinery (or plugs a circular pointless input in) with zero new classical output and zero proof compression (pair with `TRIVIAL_REPACKAGING` or `SHARPENS_PRIOR_ART` — NEVER `GENUINELY_NEW` or `NONTRIVIAL_BRIDGE`!).
   - `CONSTRUCTIVE_ONLY`: Valid Choice-free / point-free proof whose classical specialization was already known (on `Primary foundation: classical` tracks, novelty is at most `SHARPENS_PRIOR_ART`).
   - `LOAD_BEARING_CLASSICAL`: Proves a **Classical-In -> Classical-Out** new theorem/converse OR a **Classical-In -> Forced Non-Classical** universal fiber/diagram obstruction!
   - `UNIFYING_CONCEPT`: Strictly compresses 2+ prior proofs, drops ambient structure downward (e.g. to a join-semilattice/poset), or collapses competing multi-clause lists into one spine while retiring superseded lists.
   - `NOT_APPLICABLE`: Purely classical track with no elevated wrapper.
4. **Carbon Check & Concise Rendered-LaTeX `chat_update` (`3–4` bullets, `<= ~180` words, max `3–4` symbols):**
   - {explorer_carbon_note} {carbon_guidance}
   - Use **STRICT RENDERED LaTeX** (`$...$` / `$$...$$`, escape JSON backslashes as `\\\\`, ZERO backticked math, zero promotional labels, expand acronyms on first use, inline `Author Year` citations, 1 plain sentence anchoring any new object concretely).

SUBTRACTIVE `RESEARCH_STATE.md`, `IDEA_BACKLOG.md` & `LITERATURE.md` UPDATE (NO `RESULTS.tsv` EDIT, NO `git`!)
1. Update `{state_path}` (`<= ~1,800` words, `<= 250` lines, `<= 50` words/row):
   - **Hard Active-Spine Cap:** Keep **`<= 1–2` active candidate definitions/axiom lists per Charter-named target object** and **`<= 3` `[CYCLE-AUXILIARY: C<k>]` concepts total** (`<= 8` active rows in §2). Move any superseded list or subsumed theorem row into **`## 5. Superseded & Retired Formulations (1-Line Archive)`** right now and list retired names in `retired_formulations`!
   - **NEVER stamp `[CHARTER-NATIVE]` onto cycle-introduced auxiliary objects** (tag them `[CYCLE-AUXILIARY: C<k> — Charter rent: ...]`).
   - Keep `## 3. Open Frontiers` anchored to **Charter §1's `Original frontier` at #1** ahead of cycle-generated sub-questions!
2. {deferred_block}
3. Cache any newly verified papers as 1-line (`<= 250` chars) entries in `references/LITERATURE.md` (`[VERBATIM PDF]` vs `[WEB / ABSTRACT ONLY — UNVERIFIED]`; `Requested PDFs` at TOP). If you verified a decisive stdlib Python check worth keeping, save it as `{checks_dir}/verify_{str(cycle_id_label).replace('-', '')}_<slug>.py`.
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
        ) -> Optional[dict]:
            """Shared Step B Cold Hostile Referee, Python Verdict Clamp, Atomic Promotion & Git Commit."""
            nonlocal consecutive_errors, cycles_since_meta, last_completed_at_hm
            nonlocal last_commit_sha, last_chat_update, last_cycle_record
            nonlocal verified_passes_this_session, notes_since_last_unify

            bundle_now, state_oversized_now = build_charter_and_state_bundle(44000)
            lit_now = build_literature_digest()
            tail_now = read_results_tail(8)

            ref_prompt = build_cold_referee_prompt(
                str(cycle_id_val),
                draft_rel_path,
                node_title_val,
                winning_angle_val,
                bundle_now,
                state_oversized_now,
                deferred_leads_list,
                explorer_carbon_note,
                lit_now,
                tail_now,
                is_unify_pass=is_unify_pass,
            )
            ref_res = await run_agent_with_retry(
                ref_prompt,
                REFEREE_SCHEMA,
                role=f"Cold Hostile Referee ({track_label}/{cycle_id_val})",
            )
            consecutive_errors = 0
            cycles_since_meta += 1
            merge_pdfs(ref_res.get("requested_pdfs", []))

            clamps, clause_debt = apply_verdict_clamp(ref_res, primary_foundation)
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
            elif dp.is_file():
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
                ensure_referee_verdict_footer(kept_note, ref_res)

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

            if kept_note:
                if is_unify_pass or ref_res["framework_role"] == "UNIFYING_CONCEPT":
                    notes_since_last_unify = 0
                else:
                    notes_since_last_unify += 1

            last_chat_update = ref_res["chat_update"].strip()
            last_cycle_record = {
                "cycle": cycle_id_val,
                "completed_at": last_completed_at_hm,
                "strategy": strategy_label,
                "next_active_strategy": active_strategy,
                "mode": mode_label,
                "node": node_title_val,
                "winning_angle": ref_res["winning_angle"],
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

        # -------------------------------------------------------------------
        # Pre-Loop Branch A: Verify Incoming Carbon High Draft (`carbon_draft_path`)!
        # (Runs even if `synthesize_only=True` was requested while Carbon was in flight,
        #  so a completed Carbon proof is ALWAYS refereed and committed before brief synthesis!)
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
            c_node = str(
                active_carbon_draft_meta.get("node_name")
                or f"Carbon High Pass ({c_kind})"
            )
            if c_path_obj.is_file():
                phase(f"Cold Hostile Referee on Carbon High Draft ({c_id_label}, {track_label})")
                log(
                    f"Auditing incoming Carbon High draft '{active_carbon_draft_path}' "
                    f"[{c_kind}] via Cold Hostile Referee"
                )
                try:
                    await run_step_b_referee_and_commit(
                        cycle_id_val=c_id_label,
                        draft_rel_path=active_carbon_draft_path,
                        node_title_val=c_node,
                        winning_angle_val=f"carbon_{c_kind}",
                        strategy_label=f"carbon_{c_kind}",
                        mode_label="unify" if c_kind == "concept_unify" else active_mode,
                        deferred_leads_list=[],
                        explorer_carbon_note="Draft produced by Gemini 4 Carbon (High); do not re-escalate.",
                        is_unify_pass=(c_kind == "concept_unify"),
                    )
                    just_finished_carbon_referee = True
                except Exception as exc:
                    log(f"Referee failed on Carbon draft '{active_carbon_draft_path}': {exc}")
                    stop_reason = f"carbon_referee_error ({exc})"
            else:
                log(
                    f"Warning: expected Carbon draft '{active_carbon_draft_path}' not found on disk; "
                    "clearing carbon_draft_path and continuing"
                )
            active_carbon_draft_path = ""
            active_carbon_draft_meta = {}

            if just_finished_carbon_referee:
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
                unify_node = f"Subtractive Unification Pass ({len(recent_kept_4)} notes)"
                if unify_node.lower() not in already_escalated_lower:
                    carbon_seq += 1
                    c_id = f"carbon-{carbon_seq}"
                    c_draft = f"{notes_dir}/_draft_{c_id}.md"
                    pending_carbon_escalation = {
                        "source": "mp_unify_launch",
                        "escalation_kind": "concept_unify",
                        "carbon_id": c_id,
                        "carbon_draft_path": c_draft,
                        "node_name": unify_node,
                        "crux_brief": build_unify_brief(recent_kept_4),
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
            focal_target = extract_default_focal_target(active_direction, eff_cycle_mode)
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

            cycle_strategy_used = (
                "standard_unify"
                if is_unify_cycle
                else (active_strategy if strategy == "adaptive" else strategy)
            )

            # ---------------------------------------------------------------
            # Step A: 3-Round Stateful Virtual-PI Loop (Pitch -> PI Critic -> Turn-2 Proof)
            # ---------------------------------------------------------------
            handles: Dict[str, Any] = {}
            pitches: List[dict] = []
            draft_cycle_path = f"{notes_dir}/_draft_cycle-{cycle}.md"

            try:
                # --- Round 1: Fast In-Memory Stateful Pitch(es) ---
                if cycle_strategy_used == "tournament":
                    phase(f"Cycle {cycle} Round 1: 3-Angle Parallel Pitches ({track_label})")
                    log(
                        f"Cycle {cycle} Round 1 starting (tournament) | focal='{focal_target[:72]}' "
                        f"| rem={max(0.0, remaining_min):.1f}m"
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
                            "`.md` file; immediately call `finish` matching `PITCH_SCHEMA`."
                        )
                        try:
                            res = await call_stateful_turn_with_retry(
                                handles,
                                a_key,
                                p_txt,
                                PITCH_SCHEMA,
                                f"Cycle {cycle} {r_title}",
                                nudge,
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
                        "file; immediately call `finish` matching `PITCH_SCHEMA`."
                    )
                    s_pitch = await call_stateful_turn_with_retry(
                        handles,
                        single_key,
                        p_txt,
                        PITCH_SCHEMA,
                        single_role_label,
                        nudge,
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

                # --- Round 1.5: Dedicated Virtual PI Critic & Live `search_web` Challenger ---
                phase(f"Cycle {cycle} Round 1.5: Virtual PI Critic & Prior-Art Search ({track_label})")
                try:
                    pi_res = await run_agent_with_retry(
                        build_pi_critic_prompt(
                            cycle,
                            pitches,
                            bundle_txt,
                            focal_target,
                            eff_cycle_mode,
                            lit_digest_block,
                        ),
                        PI_CRITIC_SCHEMA,
                        role=f"Cycle {cycle} Virtual PI Critic ({track_label})",
                    )
                    merge_pdfs(pi_res.get("requested_pdfs", []))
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
                    chosen_k = next(
                        (k for k in pref_order if k in avail), pitches[0]["angle"]
                    )
                    pi_res = {
                        "desugared_queries_and_hits": [],
                        "gate_audit_summary": "Fallback self-interrogation.",
                        "selected_angle": chosen_k,
                        "single_theorem_contract": avail[chosen_k]["candidate_theorem_or_reduction"],
                        "pi_pushbacks": [
                            "Verify against root Charter §1 forbidden primitives and peel all conservative wrappers candidly.",
                            "Restrict quantifiers strictly to what your proof steps prove without hand-waving.",
                        ],
                        "deferred_leads": [],
                        "requested_pdfs": [],
                    }

                avail_map = {p["angle"]: p for p in pitches}
                selected_key = str(pi_res.get("selected_angle") or "").strip()
                if selected_key not in avail_map:
                    selected_key = pitches[0]["angle"]
                    pi_res["selected_angle"] = selected_key
                selected_pitch = avail_map[selected_key]

                # Immediately pop and `del` all unchosen Explorer handles!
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
                    cycle, draft_cycle_path, pi_res, rem_r2
                )
                turn2_nudge = (
                    f"Your Round-2 proof turn was interrupted before calling `finish`. Check if "
                    f"`{draft_cycle_path}` already exists on disk before rewriting it; finish any "
                    f"remaining proof/check (`< 26` KB, 1 theorem) and call `finish` matching `EXPLORER_SCHEMA`."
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

                # Hot `< 28` KB Byte-Size Guard BEFORE freeing `selected_agent`!
                if (
                    Path(actual_draft).is_file()
                    and Path(actual_draft).stat().st_size > 29500
                    and selected_key in handles
                ):
                    sz_kb = Path(actual_draft).stat().st_size // 1024
                    log(
                        f"Cycle {cycle} draft is {sz_kb} KB (>28 KB cap); running hot Turn-2b trim before Referee"
                    )
                    trim_prompt = (
                        f"`{actual_draft}` is `{sz_kb} KB`, exceeding the strict `28 KB` single-theorem limit! "
                        f"Trim `{actual_draft}` below `25 KB` right now: keep ONLY the single primary theorem "
                        f"from the PI contract and its unpacked proof + `## What Survives Removing the Wrapper?`, "
                        f"move any secondary theorems/corollaries into `deferred_leads`, and call `finish`."
                    )
                    try:
                        trim_res = await call_stateful_turn_with_retry(
                            handles,
                            selected_key,
                            trim_prompt,
                            EXPLORER_SCHEMA,
                            f"Cycle {cycle} Prover Trim ({selected_key})",
                            f"Finish trimming `{actual_draft}` below 25 KB and call `finish`.",
                        )
                        for dl in (trim_res.get("deferred_leads") or []):
                            if str(dl).strip():
                                collected_deferred.append(str(dl).strip())
                    except Exception as trim_exc:
                        log(f"Hot trim warning (continuing to Referee): {trim_exc}")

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
            finally:
                # Always free `selected_agent` before Step B's Cold Referee starts!
                free_all_handles(handles)

            if exp_res.get("status") == "blocked_on_human":
                try:
                    Path(actual_draft).unlink(missing_ok=True)
                except Exception:
                    pass
                stop_reason = "explorer_blocked_on_human"
                log(f"Stopping session on Round-2 human blocker: {stop_reason}")
                break

            # ---------------------------------------------------------------
            # Step B: One-Shot Cold Hostile Referee & Atomic Promotion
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
                    is_unify_pass=(is_unify_cycle or selected_key == "unifier"),
                )
                last_completed_cycle = cycle
            except Exception as exc:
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

            # Bounded 1-cycle Adaptive Tournament transitions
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
                if verified_passes_this_session >= adaptive_tournament_cycles:
                    if needs_tournament_burst:
                        active_strategy = "tournament"
                        adaptive_burst_active = True
                    elif active_strategy == "tournament" and (
                        verified_passes_this_session == adaptive_tournament_cycles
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
            # Step B.5: Carbon High Proof-Crux OR Gated Proof-Reading Unification
            # ---------------------------------------------------------------
            ref_escalate = bool(referee_res["escalate_to_carbon"])
            carbon_brief = (
                referee_res["carbon_prompt_brief"].strip()
                or (
                    str(exp_res.get("escalation_reason") or "").strip()
                    if exp_res.get("escalate_to_carbon")
                    else ""
                )
            )
            if (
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
                    "crux_brief": carbon_brief,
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

            # Gated automatic `"concept_unify"`: requires >= 2 kept notes since last unify!
            unify_note_threshold = 2 if total_session_minutes <= 260.0 else 3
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
                unify_tag = f"Unify Spine after Cycle {cycle}"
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
                        "crux_brief": build_unify_brief(kept_after_cycle),
                        "recent_note_paths": [p for p, _ in kept_after_cycle],
                        "note_path": (last_cycle_record or {}).get("note_path", ""),
                        "state_path": state_path,
                        "results_path": results_path,
                        "notes_dir": notes_dir,
                        "track": track_label,
                    }
                    stop_reason = "pause_for_carbon"
                    log(
                        f"Triggering automatic Carbon High [concept_unify] ({c_id}) after "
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
            # Step C: Charter-Anchored Meta-Strategist
            # ---------------------------------------------------------------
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

            if (
                (due_by_cycles or due_by_time or force_meta_unstick)
                and verified_passes_this_session < max_session_cycles
                and remaining_after_min >= min_rem_for_meta
            ):
                trigger_tag = (
                    "CHARTER-DRIFT & REPACKAGING UNSTICK"
                    if drift_triggered
                    else ("COMPLETION-VERIFY / FRONTIER PIVOT" if agent_claimed_done else "Scheduled Check-In")
                )
                phase(f"Meta-Strategist ({trigger_tag} after Cycle {cycle})")
                log(
                    f"Running Meta-Strategist [{trigger_tag}] after {cycles_since_meta}c / "
                    f"{since_meta_min:.1f}m (rem={remaining_after_min:.1f}m)"
                )
                meta_bundle, _ = build_charter_and_state_bundle(44000)
                recent_notes_meta_fmt = format_recent_notes_for_proof_reading(kept_after_cycle)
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
                        "\n⚠️ UNSTICK MODE MANDATE:\n"
                        "Recent cycles drifted into `DECORATIVE_PORT`, non-charter `CONSTRUCTIVE_ONLY`, "
                        "`TRIVIAL_REPACKAGING`, or `NEEDS_RECAST` bloat! Freeze the exhausted translation "
                        f"basin under `## 4. Dead Ends, Obstructions & Saturated Translation Basins` in `{state_path}`, "
                        "check goal/primitive alignment strictly against **Charter §1 & §4**, and either "
                        "pivot to a genuinely non-circular classical converse / separating witness / "
                        "`updated_mode = \"unify\"` spine pass, OR call `STOP_EARLY` if the entire track "
                        "direction is thin or genuinely exhausted!\n"
                    )
                elif agent_claimed_done:
                    unstick_mandate = (
                        f"\n⚠️ EARLY-COMPLETION AUDIT (`{remaining_after_min:.0f}m` remaining):\n"
                        "Check whether (a) the core results are genuinely `LOAD_BEARING_CLASSICAL` / `UNIFYING_CONCEPT` "
                        "(not `DECORATIVE_PORT`), and (b) any high-value single-tension items remain in Charter §1 or "
                        "`IDEA_BACKLOG.md`. Call `STOP_EARLY` cleanly if the agenda is genuinely finished or thin!\n"
                    )

                meta_prompt = f"""You are the **Meta-Strategist & Editorial Unsticker** [{trigger_tag}] (track: `{track_label}`, primary foundation: `{primary_foundation}`).
{unstick_mandate}
SESSION STATUS
- Remaining time: {remaining_after_min:.1f}m | Carbon budget: {carbon_budget_remaining}
- Original user direction: {direction} | Active direction: {active_direction}
- Strategy: {strategy} (active={active_strategy}) | Active mode: {active_mode} | Completed cycle: {cycle}

{meta_bundle}

RECENT KEPT NOTE PATHS (inspect targeted slices if checking statement-proof / wrapper survival)
{recent_notes_meta_fmt}

OPEN `IDEA_BACKLOG.md` FRONTIERS & `RESULTS.tsv` TAIL
{build_open_backlog_digest()}
```
{read_results_tail(8)}
```

RECENT CYCLES
{json.dumps(cycle_history[-6:], indent=2)}

TASK
1. **Charter-Anchored Drift & Wrapper-Removal Audit:** Check recent claims strictly against **Charter §1 & §4** (flagging any forbidden-primitive drift or cycle-laundered `[CHARTER-NATIVE]` tags!). Peel off conservative wrappers and downgrade disguised ports in `{state_path}`.
2. **Enforce Subtractive `{state_path}` Hygiene (`<= ~1,800` words, `<= 8` active §2 rows):** Ensure `<= 1–2` active candidate definitions/axiom lists per Charter target object and `<= 3` `[CYCLE-AUXILIARY: C<k>]` concepts total, retiring superseded lists to `## 5. Superseded & Retired Formulations` and anchoring `## 3. Open Frontiers` to Charter §1 first.
3. **Macro-Steer & Candid `substance_verdict` (2 crisp sentences):**
   - Choose `PRODUCTIVE`, `PIVOT_RECOMMENDED`, or `STOP_EARLY` (stop early cleanly when a direction proves thin or genuinely exhausted!).
   - Pose `updated_direction` as **ONE** crisp mathematical tension (never a 3-part conjunction).
   - {adaptive_meta_rule}
   - Set `escalate_to_carbon: true` (`carbon_escalation_kind`: `"concept_unify"` or `"proof_crux"`) only if `carbon_budget_remaining > 0` and a high-payoff unification or deep proof crux warrants Carbon High.
   - Write `plain_english_summary` (2-3 sentences, `<= 70` words, strict rendered LaTeX `$...$`, zero backticked math). Do NOT run `git`!
"""
                try:
                    meta_res = await run_agent_with_retry(
                        meta_prompt,
                        META_SCHEMA,
                        role=f"Meta-Strategist ({track_label})",
                    )
                    last_meta_epoch = time.time()
                    cycles_since_meta = 0
                    merge_pdfs(meta_res.get("requested_pdfs", []))
                    last_meta_update = meta_res["plain_english_summary"].strip()
                    m_ok, m_git = git_commit_track_files(
                        f"research({track_label}): meta-strategist steer & subtractive state cleanup (cycle {cycle})"
                    )
                    if not m_ok:
                        log(f"Meta-Strategist git commit warning: {m_git}")
                    last_commit_sha = get_git_head()
                    meta_history.append(
                        {
                            "at_cycle": cycle,
                            "trigger": trigger_tag,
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
                            and verified_passes_this_session >= adaptive_tournament_cycles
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
                        break
                    active_mode = meta_res["updated_mode"]
                    active_direction = meta_res["updated_direction"]

                    meta_node = (
                        meta_res["carbon_node_name"].strip()
                        or "Meta-Strategist Unification / Crux"
                    )
                    meta_kind = meta_res.get("carbon_escalation_kind") or "concept_unify"
                    if (
                        carbon_budget_remaining > 0
                        and meta_res["escalate_to_carbon"]
                        and meta_res["carbon_prompt_brief"].strip()
                        and (meta_kind != "concept_unify" or len(kept_after_cycle) >= 2)
                        and meta_node.lower() not in already_escalated_lower
                        and (session_deadline_epoch - time.time()) / 60.0
                        >= max(wrapup_reserve_min + 18.0, 28.0)
                    ):
                        carbon_seq += 1
                        c_id = f"carbon-{carbon_seq}"
                        c_draft = f"{notes_dir}/_draft_{c_id}.md"
                        pending_carbon_escalation = {
                            "source": f"meta_strategist_cycle_{cycle}",
                            "escalation_kind": meta_kind,
                            "carbon_id": c_id,
                            "carbon_draft_path": c_draft,
                            "node_name": meta_node,
                            "crux_brief": (
                                build_unify_brief(kept_after_cycle)
                                + "\n\nMeta-Strategist Focus:\n"
                                + meta_res["carbon_prompt_brief"].strip()
                                if meta_kind == "concept_unify"
                                else meta_res["carbon_prompt_brief"].strip()
                            ),
                            "recent_note_paths": [p for p, _ in kept_after_cycle],
                            "note_path": state_path,
                            "state_path": state_path,
                            "results_path": results_path,
                            "notes_dir": notes_dir,
                            "track": track_label,
                        }
                        stop_reason = "pause_for_carbon"
                        log(f"Meta-Strategist escalated '{meta_node}' [{meta_kind}] to Carbon High ({c_id})")
                        break
                except Exception as exc:
                    log(f"Meta-Strategist failed (continuing run): {exc}")
                    last_meta_epoch = time.time()
                    cycles_since_meta = 0

            remaining_now_min = (session_deadline_epoch - time.time()) / 60.0
            if (
                stop_after_one_cycle
                and verified_passes_this_session < max_session_cycles
                and remaining_now_min >= min_cycle_margin_min
            ):
                stop_reason = "cycle_continue"
                break

        # -------------------------------------------------------------------
        # Handback: pause_for_carbon | cycle_continue | End-of-Session Audit & Synthesis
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
                "notes_since_last_unify": notes_since_last_unify,
                "force_inprocess_unify_next": force_inprocess_unify_next,
                "carbon_seq": carbon_seq,
                "carbon_draft_path": next_carbon_draft_path,
                "carbon_draft_meta": next_carbon_draft_meta or {},
                "adaptive_tournament_cycles": adaptive_tournament_cycles,
                "adaptive_burst_active": adaptive_burst_active,
                "track": track,
                "direction": direction,
                "active_direction": active_direction,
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

        if pending_carbon_escalation is not None:
            new_escalated = already_escalated_nodes + [
                pending_carbon_escalation["node_name"]
            ]
            c_meta = {
                "carbon_id": pending_carbon_escalation["carbon_id"],
                "escalation_kind": pending_carbon_escalation["escalation_kind"],
                "node_name": pending_carbon_escalation["node_name"],
                "source": pending_carbon_escalation["source"],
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
                "cycle": done_id,
                "highest_cycle": last_completed_cycle,
                "verified_passes_this_session": verified_passes_this_session,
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
                prior_art_prompt = f"""You are a cold, skeptical **Adversarial Prior-Art & Functorial-Peeling Auditor** reviewing a {cycles_done_this_session}-pass pure-mathematics session (track: `{track_label}`, primary foundation: `{primary_foundation}`).
Your SOLE job is to play a tough referee testing whether the session's top 3-5 claimed results are already known in the literature (including **recent `Year+1 -> present` follow-up preprints**!) OR reduce to known classical results once conservative wrappers are peeled off.

{pa_bundle}

SESSION CYCLE CLAIMS
{json.dumps(cycle_history[-12:], indent=2)}

LOCAL LITERATURE DIGEST & `RESULTS.tsv` TAIL
{build_literature_digest()}
```
{read_results_tail(10)}
```

TASK (fast & surgical — target <= 7 minutes!)
1. Pick the top 3-5 headline theorems/constructions from this session (inspecting targeted slices of 1-3 notes if checking exact hypotheses; NEVER edit `.tex` or `{brief_path}`, NEVER run `git`).
2. **MANDATORY FUNCTORIAL PEELING & FORWARD-CITATION SEARCH:** First write `desugared_core` (peeling off spatial $\\mathcal{{O}}(X) \\leftrightarrow X$, $\\operatorname{{Sub}}(1)$, Yoneda, $\\mathcal{{C}}^{{\\mathrm{{op}}}}$, Stone/Gleason/Riesz dualities into standard neighboring-field terminology). Check local `references/` AND run targeted `search_web` queries on `desugared_core` — specifically checking post-baseline `2018–2026` follow-ups!
3. Classify each claim candidly:
   - `KNOWN_RECOVERED`: Already proved in prior literature (give exact `Author Year` + theorem number).
   - `TRIVIAL_REPACKAGING`: Peeling wrappers reduces the claim directly to a known classical theorem (`Author Year`) with zero new rung, zero error fix, zero hypothesis drop, and zero proof compression.
   - `EXTENDS_PRIOR_ART`: Builds on `Author Year` with a genuine verifiable delta (hypothesis drop, published-error fix, new classical rung, or constructive lift — state candidly if classical $X$ needs no wrapper).
   - `NONTRIVIAL_BRIDGE`: Links *independently defined* structures, strictly compresses/replaces proofs via one universal property, or forces non-classical output from classical inputs.
   - `NEEDS_PRIOR_ART_CHECK`: Strongly suspected in a paywalled/unread paper (add to `requested_pdfs`!).
   - `APPARENTLY_NEW`: Genuinely new concept, classical converse, separating witness, or collapse theorem not found under neighboring-field terminology.
4. Append newly discovered relevant papers as compact 1-line (`<= 250` chars) entries in `references/LITERATURE.md` (`[VERBATIM PDF]` vs `[WEB / ABSTRACT ONLY — UNVERIFIED]`; `Requested PDFs` at TOP; portable relative links only).
"""
                try:
                    prior_art_res = await run_agent_with_retry(
                        prior_art_prompt,
                        PRIOR_ART_SCHEMA,
                        role=f"Adversarial Prior-Art Auditor ({track_label})",
                    )
                    merge_pdfs(prior_art_res.get("requested_pdfs", []))
                    pa_ok, pa_git = git_commit_track_files(
                        f"research({track_label}): prior-art audit literature cache",
                        references_only=True,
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
- Requested PDFs collected: {json.dumps(requested_pdfs)}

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
1. Inspect `{backlog_path}` (if present) and targeted slices of key notes only as needed to quote exact main theorem/spine statements accurately. Do NOT read `{results_path}` or run `git`.
2. **HARD EXPOSITION, PORTABILITY & HONESTY RULES:**
   - **Portable file-relative forward-slash links ONLY** (NEVER `file:///` or OS paths, NEVER raw `\\label{{}}` tags, NEVER call any `.tex` file "submission-ready" unless tagged `[HUMAN-VETTED]` in the Charter!).
   - **Strict Rendered LaTeX (`$...$` / `$$...$$`) & KaTeX table hygiene:** Render ALL math in LaTeX (zero backticked math spans; inside Markdown table cells use `\\vert` / `\\lVert\\cdot\\rVert`, never bare `|`; expand acronyms on first use; zero promotional labels like *"flagship"*/*"capstone"* or coined Title-Case buzzwords).
   - **Organize by *current mathematical state*, NOT cycle chronology:** Prune superseded versions, show the actual compact self-contained ("screenshottable") core definition/axiom spine/theorem statement in Section 1, and honor every Prior-Art Auditor demotion.
3. Required sections of `{brief_path}`:
   - **Header:** `{today} {session_end_hm}`, track `{track_label}`, strategy, mode, verified passes completed, Carbon escalations, `git diff {start_sha}..HEAD{git_diff_scope}`.
   - **Executive Summary (3-5 short sentences, `<= 120` words, max 2-3 clean symbols):** **Sentence 1 MUST name central prior-art precursors (`Author Year`)** and what was already known; middle sentences state our verified mathematical state and non-circular framework role; final sentence gives a candid **Substance Verdict**.
   - **1. Current Mathematical Spine & What Survives Removing the Wrapper:** Display the actual compact self-contained spine/statement/table (binding exact Charter-anchored ambient objects and inline `Author Year` provenance) + an explicit **`What Survives Removing the Wrapper?`** paragraph stating candidly what holds on classical objects without elevated machinery.
   - **2. Ranked 3-Tier Editorial Triage (What to Build Around vs. Cut):**
     - *Tier 1 — Core Paper Spine (lead with this):* Strongest non-circular theorems / unifying concepts (`[GENUINELY_NEW]` / `[NONTRIVIAL_BRIDGE]` / `[UNIFYING_CONCEPT]`).
     - *Tier 2 — Supporting Lemmas & Sharpenings:* Credible `[SHARPENS Author Year]` or constructive/low-regularity results with Scope Honesty.
     - *Tier 3 — Candidates to Cut, Demote to a 1-Paragraph Remark, or Split Out:* Decorative ports, finite-toy side-claims, retired formulations, or out-of-scope tangents.
   - **3. Open Gaps, Sore Thumbs & Necessary-Condition Conjecture Pruning:** Exact missing implication/witness for open gaps, PLUS a quick **necessary condition** ruling out naive candidate counterexamples/extensions before the next session!
   - **4. Requested PDFs (Drop into `references/`)** *(omit only if empty)*: Citation, DOI/URL, why needed.
   - **5. Next Session Options (3 Ranked Single-Tension Leads) + Quick-Queue Line:** Each option poses **ONE** sharp question/witness pruned by Section 3's necessary condition (`mode: balanced/explore/deepen/unify | strategy: tournament/adaptive/standard`), ending with e.g. `Quick queue: /mp-day Option A{track_hint}`, `/mp-overnight Option A{track_hint}`, or `/mp-unify{track_hint}`.

TASK 2 — UPDATE `{backlog_path}` (`<= ~1,200` WORDS, SINGLE-TENSION ITEMS, PORTABLE RELATIVE LINKS, NO `git`!)
- Keep ~15 concise **single-tension** `[OPEN]` items (preserving `[HUMAN]` leads and unchosen Options `B`, `C`; never 3-part conjunctions); collapse `[DONE]`/`[DROPPED]` items to 1-line archive titles.
"""

            try:
                synth_res = await run_agent_with_retry(
                    synth_prompt,
                    SYNTH_SCHEMA,
                    role=f"Session Synthesizer ({track_label})",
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
