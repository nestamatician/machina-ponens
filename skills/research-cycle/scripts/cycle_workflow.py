"""Time-boxed, fresh-context pure-mathematics research workflow for Machina Ponens (v0.4.6).

Runs via `run_workflow(ScriptPath=..., Cwd=..., Args=...)`.
Key v0.4.6 upgrades:
  - Fixes Session Synthesizer `role=` crash, wraps Meta-Strategist in jittered 2-step
    retry, and preserves prior-art + commits + auto-push even on synthesis error.
  - Compaction- & truncation-proof `.session_state.json` (`session_id`-scoped), automatic
    `cycle_offset` clamping from disk, and `last_completed_cycle` phantom-cycle fix.
  - Two-layer cross-OS portable relative links (pre-commit code-fence-safe link sanitizer
    + track/archive-brief relative depth repair + Python-generated archive briefs).
  - Pre-cycle startup commit + post-commit `uncommitted_mp_files` check + `commit_sha`.
  - Originality & concept-invention engine: Pre-Cycle Novelty Gate in `TargetPicker` &
    `StandardExplorer`, 6-way `novelty_verdict` (`TRIVIAL_REPACKAGING` vs `NONTRIVIAL_BRIDGE`
    & charitable `SHARPENS_PRIOR_ART`) + `framework_role` via Functorial Peeling,
    Lakatosian proof-generated concept invention, 2-cycle Repackaging-Drift Circuit-Breaker
    waking Meta-Strategist Unstick Mode (preventing premature overnight `STOP_EARLY`),
    and Cold Prior-Art Auditor at `>= 2` cycles.
  - Python-owned `RESULTS.tsv` ledger (LF, `YYYY-MM-DD HH:MM`, 260-char cap, dedup) +
    live `< 1` KB `LITERATURE.md` & `IDEA_BACKLOG.md` digests beating the 46 KB cliff.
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
from typing import Any, List, Optional, Tuple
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
saved_state = {}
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
# Auto-detect highest existing cycle from `RESULTS.tsv` and `notes_dir`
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
            if nf.name.startswith("_draft_cycle-"):
                continue
            m = re.search(r"(?:^|[_-])cycle[-_]?(\d+)(?:[_.-]|$)", nf.name, flags=re.IGNORECASE)
            if m:
                max_c = max(max_c, int(m.group(1)))
    return max_c


detected_max_cycle = detect_existing_max_cycle()
requested_cycle_offset = max(0, int(eff_args.get("cycle_offset") or 0))
cycle_offset = max(requested_cycle_offset, detected_max_cycle)

if eff_args.get("session_start_cycle_offset") is None:
    session_start_cycle_offset = cycle_offset
else:
    session_start_cycle_offset = min(
        cycle_offset, max(0, int(eff_args["session_start_cycle_offset"]))
    )


# ---------------------------------------------------------------------------
# Parse remaining session inputs & timing
# ---------------------------------------------------------------------------
duration_minutes = max(10.0, float(eff_args.get("duration_minutes") or 240.0))
total_session_minutes = max(
    duration_minutes,
    float(eff_args.get("total_session_minutes") or duration_minutes),
)
mode = str(eff_args.get("mode") or "balanced").strip().lower()
if mode not in ("balanced", "explore", "deepen"):
    mode = "balanced"

strategy = str(eff_args.get("strategy") or "tournament").strip().lower()
if strategy not in ("tournament", "standard", "adaptive"):
    strategy = "tournament"

direction = str(
    eff_args.get("direction")
    or "Pick the highest-leverage open frontier in RESEARCH_STATE.md / IDEA_BACKLOG.md"
).strip()
active_direction_in = str(eff_args.get("active_direction") or "").strip() or direction
active_mode_in = str(eff_args.get("active_mode") or "").strip().lower()
if active_mode_in not in ("balanced", "explore", "deepen"):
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
stop_after_one_cycle = bool(eff_args.get("stop_after_one_cycle", True))
synthesize_only = bool(eff_args.get("synthesize_only", False))

default_session_cap = max(1, min(48, int(total_session_minutes / 20) + 2))
if eff_args.get("max_session_cycles") is not None:
    max_session_cycles = max(1, int(eff_args["max_session_cycles"]))
    effective_max_cycle = session_start_cycle_offset + max_session_cycles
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
        effective_max_cycle = session_start_cycle_offset + raw_cap
    else:
        effective_max_cycle = raw_cap
        max_session_cycles = max(1, raw_cap - session_start_cycle_offset)
else:
    max_session_cycles = default_session_cap
    effective_max_cycle = session_start_cycle_offset + max_session_cycles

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
# Git, portable relative-link sanitizer, & TSV/digest helpers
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
        name.startswith("_draft_cycle-")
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

    # 1. file:// URL (Windows or Unix)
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
            # Case-insensitive fallback on Windows drive/path casing
            c_norm = str(cand).replace("\\", "/")
            r_norm = str(repo_root).replace("\\", "/")
            if c_norm.lower().startswith(r_norm.lower() + "/"):
                sub = c_norm[len(r_norm) + 1 :]
                return (repo_root / sub).resolve()
            return None

    # 2. Raw OS-absolute path (C:\..., /c:/..., /home/..., /Users/...)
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

    # 3. Relative path: fix backslashes or wrong folder depth (e.g. repo-root link inside track or briefs/)
    had_backslash = "\\" in dec
    rel_cand = (md_dir / norm)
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


def cleanup_tmp_checks(include_orphaned_drafts: bool = False) -> int:
    removed = 0
    cdir = Path(checks_dir)
    if cdir.is_dir():
        for item in list(cdir.iterdir()):
            if item.is_file() and (
                item.name.startswith("_tmp_") or item.name.startswith("tmp_")
            ):
                try:
                    item.unlink(missing_ok=True)
                    removed += 1
                except Exception:
                    pass
    if include_orphaned_drafts:
        ndir = Path(notes_dir)
        if ndir.is_dir():
            for item in list(ndir.iterdir()):
                if item.is_file() and item.name.startswith("_draft_cycle-"):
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
# Deterministic `RESULTS.tsv` ledger & `< 1` KB Literature / Backlog digests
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
    cycle_num: int,
    node_name: str,
    rigor_v: str,
    clarity_v: str,
    novelty_v: str,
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
    cid = str(cycle_num)
    # Remove any duplicate trailing row written manually for the same numeric cycle
    while len(lines) > 1:
        cols = lines[-1].split("\t")
        if len(cols) >= 2 and cols[1].strip() == cid:
            lines.pop()
        else:
            break
    clean_note = (note_rel or "-").strip().replace("\\", "/") or "-"
    row = "\t".join(
        [
            _clean_tsv_cell(stamp_hm, 24),
            cid,
            _clean_tsv_cell(node_name, 120),
            _clean_tsv_cell(rigor_v, 24),
            _clean_tsv_cell(f"{clarity_v}|{novelty_v}", 48),
            _clean_tsv_cell(clean_note, 160),
            _clean_tsv_cell(takeaway_str, 260),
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


def ensure_referee_verdict_footer(note_rel: str, ref_res: dict) -> None:
    if not note_rel:
        return
    np = Path(note_rel)
    if not np.is_file():
        return
    try:
        txt = np.read_text(encoding="utf-8", errors="replace")
        if re.search(r"^#{1,3}\s+Referee Verdict\b", txt, flags=re.IGNORECASE | re.MULTILINE):
            return
        footer = (
            f"\n\n## Referee Verdict\n\n"
            f"- **Rigor:** `{ref_res['rigor_verdict']}` | "
            f"**Clarity:** `{ref_res['clarity_verdict']}` | "
            f"**Novelty:** `{ref_res['novelty_verdict']}` | "
            f"**Framework Role:** `{ref_res['framework_role']}` | "
            f"**Winning Angle:** `{ref_res['winning_angle']}`\n"
            f"- **Takeaway:** {ref_res['takeaway'].strip()}\n"
        )
        if ref_res.get("sore_thumbs_and_hypotheses", "").strip():
            footer += f"- **Sore Thumbs / Hypotheses:** {ref_res['sore_thumbs_and_hypotheses'].strip()}\n"
        with np.open("w", encoding="utf-8", newline="\n") as f:
            f.write(txt.rstrip() + footer)
    except Exception:
        pass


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
                f"- `references/LITERATURE.md` is `{sz_kb} KB` (>35 KB): DO NOT read wholesale; use targeted line ranges/searches!"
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
        parts.append("- `references/LITERATURE.md`: not created yet (create using compact 1-line index with `Requested PDFs` at TOP).")

    if req_items:
        dedup_req = list(dict.fromkeys(req_items))[:6]
        parts.append("- Open `Requested PDFs`: " + " | ".join(dedup_req))
    return "\n".join(parts)


def build_open_backlog_digest(max_chars: int = 1500) -> str:
    bp = Path(backlog_path)
    if not bp.is_file():
        return "None logged in `IDEA_BACKLOG.md` yet."
    try:
        raw = re.sub(r"<!--[\s\S]*?-->", "", bp.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return "Unavailable."
    entries = []
    cur = None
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
                cur = [is_human, re.sub(r"^#{1,4}\s*", "", s)[:180]]
        elif cur is not None and len(cur) < 3 and s.startswith(("-", "*")):
            cur.append("  " + s[:180])
    if cur:
        entries.append(cur)
    if not entries:
        return "No `[OPEN]` items in `IDEA_BACKLOG.md`."
    # Prioritize [HUMAN] sparring leads first
    entries.sort(key=lambda x: (0 if x[0] else 1))
    out_lines = []
    used = 0
    for item in entries[:8]:
        block = "\n".join(item[1:])
        if used + len(block) > max_chars and out_lines:
            break
        out_lines.append("- " + block)
        used += len(block) + 3
    return "\n".join(out_lines)


def format_existing_reads(paths: List[str], fallback: str = "none yet") -> str:
    found = [p for p in paths if p and Path(p).exists()]
    return ", ".join(f"`{p}`" for p in found) if found else fallback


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

        # Clean orphaned drafts / _tmp_ checks from any crashed prior run, then pre-cycle commit!
        cleaned_startup = cleanup_tmp_checks(include_orphaned_drafts=True)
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
                "BALANCED MODE: Advance the highest-leverage open frontier — blending "
                "proof-generated conceptual development, rigorous proving, weakest-hypothesis "
                "sharpening, and honest functorial-peeling novelty checks."
            ),
            "explore": (
                "EXPLORE MODE: Prioritize genuine concept invention & creative breadth — hunt "
                "for proof-generated organizing concepts born from concrete obstructions, "
                "separating witnesses where our framework diverges from classical baselines, "
                "and nontrivial bridges between independent structures."
            ),
            "deepen": (
                "DEEPEN MODE: Prioritize focused mathematical hammering — close an unresolved "
                "`GAP`, eliminate sore-thumb hypotheses, construct sharp counterexamples, or "
                "recast a clunky multi-axiom characterization into one canonical object."
            ),
        }

        ROLE_SAFETY_REMINDER = (
            f"Follow `AGENTS.md` strictly: (1) Inside ALL repo Markdown files, use **portable "
            f"file-relative forward-slash links** (NEVER `file:///` or OS paths); (2) Read "
            f"`references/*.pdf` directly with `read_file` (NEVER `pypdf`/`fitz`); (3) Write "
            f"any Python checks via `write_file` inside `{checks_dir}/` using **Python stdlib "
            f"ONLY** (NO `numpy`/`scipy`/`sympy`, NO complex inline `python -c` strings; run "
            f"via `python` on Windows or `python3` on Linux/macOS with `WaitMsBeforeAsync: 10000`, "
            f"`NotificationTimeoutSeconds: 60`, and a 45s loop guard); (4) Scope notes to ONE "
            f"headline theorem/construction/obstruction (~1,500-3,500 words, short <=120-word "
            f"paragraphs, 1 proof step per line — NO 2,000-char single-line walls, NO raw "
            f"`\\label{{}}` tags, NO promotional labels like 'flagship'/'capstone'); (5) Check "
            f"pointed/structured equivalences when chosen data $(I,\\otimes,\\dagger)$ appears, "
            f"and verify transitive `[CITES: Author Year]` pillars before claiming Choice/HB-freeness."
        )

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
                    err_low = str(exc).lower()
                    is_retryable = any(
                        k in err_low
                        for k in (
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
                    )
                    if not is_retryable or attempt >= len(backoffs):
                        raise
                    wait_s = backoffs[attempt]
                    log(
                        f"Transient error on '{role_name}' (attempt {attempt + 1}: {str(exc)[:110]}); "
                        f"retrying in {wait_s:.0f}s..."
                    )
                    await asyncio.sleep(wait_s)
            raise last_exc

        # -------------------------------------------------------------------
        # JSON Schemas (Flat & Lean)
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
            "LOAD_BEARING",
            "MIXED",
            "DETACHABLE",
            "NOT_APPLICABLE",
        ]

        TARGET_SCHEMA = {
            "type": "object",
            "properties": {
                "node_name": {"type": "string"},
                "ambient_object": {"type": "string"},
                "known_baseline": {"type": "string"},
                "target_novelty_delta": {"type": "string"},
                "problem_statement": {"type": "string"},
                "relevant_files": {"type": "array", "items": {"type": "string"}},
                "stop_session": {"type": "boolean"},
                "stop_reason_note": {"type": "string"},
            },
            "required": [
                "node_name",
                "ambient_object",
                "known_baseline",
                "target_novelty_delta",
                "problem_statement",
                "relevant_files",
                "stop_session",
                "stop_reason_note",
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
                "note_path": {"type": "string"},
                "organizing_concept": {"type": "string"},
                "summary": {"type": "string"},
                "requested_pdfs": {"type": "array", "items": {"type": "string"}},
                "escalate_to_carbon": {"type": "boolean"},
                "escalation_reason": {"type": "string"},
            },
            "required": [
                "angle",
                "node_name",
                "status",
                "note_path",
                "organizing_concept",
                "summary",
                "requested_pdfs",
                "escalate_to_carbon",
                "escalation_reason",
            ],
        }

        REFEREE_SCHEMA = {
            "type": "object",
            "properties": {
                "winning_angle": {"type": "string"},
                "kept_note_path": {"type": "string"},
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
                "sore_thumbs_and_hypotheses": {"type": "string"},
                "gaps_or_counterexamples": {"type": "string"},
                "requested_pdfs": {"type": "array", "items": {"type": "string"}},
                "escalate_to_carbon": {"type": "boolean"},
                "carbon_prompt_brief": {"type": "string"},
                "ratchet_action": {
                    "type": "string",
                    "enum": [
                        "kept_and_committed",
                        "recast_needed_logged",
                        "refuted_logged",
                        "discarded_and_cleaned",
                    ],
                },
                "takeaway": {"type": "string"},
                "chat_update": {"type": "string"},
                "should_stop_session": {"type": "boolean"},
            },
            "required": [
                "winning_angle",
                "kept_note_path",
                "rigor_verdict",
                "clarity_verdict",
                "novelty_verdict",
                "framework_role",
                "sore_thumbs_and_hypotheses",
                "gaps_or_counterexamples",
                "requested_pdfs",
                "escalate_to_carbon",
                "carbon_prompt_brief",
                "ratchet_action",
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
                    "enum": ["balanced", "explore", "deepen"],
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

        TOURNAMENT_ANGLES = [
            {
                "key": "direct",
                "role": "Direct Builder",
                "draft_suffix": "angle-1_direct",
                "mission": (
                    "DIRECT BUILDER ANGLE: Construct the cleanest, most rigorous direct proof, "
                    "characterization, or construction on the exact specified ambient object "
                    "(core-first in the Charter's primary setting; avoid broad web-search "
                    "detours — leave deep prior-art sweeps to Angle 3). Count atomic axioms "
                    "honestly, name any temporary check `_tmp_cycle{cycle}_direct.py` (stdlib "
                    "only), and write unpacked 1-step-per-line proofs."
                ),
            },
            {
                "key": "skeptic",
                "role": "Skeptic & Separating-Witness Hunter",
                "draft_suffix": "angle-2_skeptic",
                "mission": (
                    "SKEPTIC / COUNTEREXAMPLE & COLLAPSE-TEST ANGLE: Actively try to BREAK the "
                    "target claim, expose subtle traps (including pointed vs. unpointed "
                    "equivalence traps or hidden `[CITES: ...]` pillars), OR test whether a "
                    "proposed elevated construction secretly collapses via functorial peeling "
                    "(spatial $\\mathcal{O}(X) \\leftrightarrow X$, $\\operatorname{Sub}(1)$, "
                    "Yoneda) to a known classical object on concrete prototypes. Name any "
                    "temporary stdlib Python probe `_tmp_cycle{cycle}_skeptic.py`."
                ),
            },
            {
                "key": "concept",
                "role": "Frontier & Proof-Generated Concept Inventor",
                "draft_suffix": "angle-3_concept",
                "mission": (
                    "FRONTIER & CONCEPT-INVENTION ANGLE (OWNING DEEP PRIOR-ART SWEEP): "
                    "(1) Peel off conservative functorial wrappers and search neighboring-field "
                    "terminology to expose any disguised prior art (`Author Year`); AND "
                    "(2) Push PAST the known baseline using Lakatosian proof-generated concept "
                    "invention: isolate the exact failed sub-lemma or blind spot where prior "
                    "work stops, propose the minimal new organizing concept or nontrivial "
                    "bridge, test it immediately on 1-2 concrete prototypes, and exhibit a "
                    "**separating witness** (or strict proof compression / hypothesis drop) "
                    "proving it is not a trivial synonym. Name any stdlib script `_tmp_cycle{cycle}_concept.py`."
                ),
            },
        ]

        log(
            f"Starting research-cycle v0.4.6 | session={session_id} | track={track_label} "
            f"| mode={active_mode_in} | strategy={strategy} (active={active_strategy}) "
            f"| rem={(session_deadline_epoch - start_time) / 60.0:.0f}m "
            f"| offset={cycle_offset} (start_off={session_start_cycle_offset}, cap={effective_max_cycle}) "
            f"| carbon={carbon_budget_remaining} | synth_only={synthesize_only}"
        )

        active_mode = active_mode_in
        active_direction = active_direction_in
        cycle_history = list(prior_recent_cycles)
        meta_history = list(prior_meta_history)
        requested_pdfs = list(prior_requested_pdfs)
        consecutive_errors = 0
        stop_reason = "synthesize_only" if synthesize_only else ""
        last_completed_cycle = cycle_offset
        pending_carbon_escalation = None
        last_chat_update = ""
        last_meta_update = ""
        last_cycle_record = None
        last_completed_at_hm = datetime.now().strftime("%H:%M")
        last_commit_sha = get_git_head()

        def merge_pdfs(new_items: List[str]) -> None:
            seen = {p.lower().strip() for p in requested_pdfs}
            for item in new_items or []:
                clean = str(item).strip()
                if clean and clean.lower() not in seen:
                    requested_pdfs.append(clean)
                    seen.add(clean.lower())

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
                c.get("novelty_verdict") in ("KNOWN_BACKGROUND", "TRIVIAL_REPACKAGING")
                or c.get("framework_role") == "DETACHABLE"
                for c in last_two
            )

        already_escalated_block = (
            "Nodes already escalated to Gemini 4 Carbon (High) earlier in this session "
            "(do NOT re-escalate the same node): "
            + ", ".join(already_escalated_nodes)
            if already_escalated_nodes
            else ""
        )

        CARBON_TRIGGER_GUIDANCE = (
            f"CARBON HIGH ESCALATION (`carbon_budget_remaining={carbon_budget_remaining}`): "
            "Set `escalate_to_carbon: true` ONLY when you hit a genuinely deep, unresolved "
            "mathematical crux or proof bottleneck on a core Charter theorem that resisted "
            "2-3 serious attempts (or persisted across 2 cycles) and was not already escalated "
            "above — never for routine calculations or minor errata."
            if carbon_budget_remaining > 0
            else "CARBON HIGH ESCALATION: Budget is 0 (`escalate_to_carbon` must be `false`; tag `[ESCALATE: CARBON]` in state if needed for human review)."
        )

        def build_drift_alert_block() -> str:
            if not detect_post_meta_repackaging_drift():
                return ""
            return (
                "\n⚠️ REPACKAGING-DRIFT CIRCUIT-BREAKER ACTIVE: The last 2 cycles only "
                "re-translated known prior art (`KNOWN_BACKGROUND` / `TRIVIAL_REPACKAGING`) or "
                "bypassed the Charter's core framework (`DETACHABLE`). DO NOT pick another "
                "dictionary/translation row! Pick a target that EITHER: (a) directly attacks the "
                "native bridge where the Charter's primitive stopped, (b) constructs a concrete "
                "**separating witness** (or sharp Collapse/No-Go Theorem) testing whether our "
                "framework diverges from the classical baseline, OR (c) pivots to an untouched "
                "`[OPEN]`/`[HUMAN]` frontier below!\n"
            )

        def build_standard_explorer_prompt(
            cycle_num: int,
            remaining_min: float,
            recent_history_block: str,
            active_chat_block: str,
            drift_block: str,
            lit_digest: str,
            backlog_digest: str,
            results_tail: str,
        ) -> str:
            state_ro = f"`{state_path}`" if Path(state_path).exists() else "(create or inspect Charter)"
            return f"""You are the **Explorer / Prover** for Cycle {cycle_num} (track: `{track_label}`, mode: `{active_mode}`).
You have a fresh context window.

SESSION CONTEXT
- Charters to read (including `Known baseline`, `Original frontier`, and `## 6. Standing User Steers & Framing`): {charter_read_desc()}
- Track state file: {state_ro} | Notes dir: `{notes_dir}/` | Checks dir: `{checks_dir}/`
- {MODE_GUIDANCE[active_mode]}
- Active direction: {active_direction}
- Original user direction: {direction}
- Remaining session time: ~{max(0.0, remaining_min):.0f}m (finish crisply once your single headline theorem, counterexample, or obstruction is settled).
{active_chat_block}{drift_block}
{already_escalated_block}
{sibling_tracks_block}

LOCAL LITERATURE DIGEST
{lit_digest}

OPEN `IDEA_BACKLOG.md` FRONTIERS (`[HUMAN]` prioritized)
{backlog_digest}

RECENT `RESULTS.tsv` TAIL (DO NOT read or edit `{results_path}`!)
```
{results_tail}
```

RECENT CYCLE SUMMARIES
{recent_history_block}

RULES & PRE-CYCLE NOVELTY GATE
1. Read {charter_read_desc()} and {state_ro} first. Do NOT read `CONCEPT_GUIDE.md`, `{results_path}`, or massive `.tex` files wholesale, NEVER edit `.tex` files, and do NOT run `git` commands.
2. **Pre-Cycle Novelty Gate:** Cap pure calibration/recovery at `<= 1` early cycle. Before proving, peel off conservative wrappers (spatial $\\mathcal{{O}}(X) \\leftrightarrow X$, $\\operatorname{{Sub}}(1)$, Yoneda) to check what prior papers already settle, and aim for a genuine delta (proof-generated concept, nontrivial bridge, separating witness, strict hypothesis drop, published-error refutation, or sharp Collapse/No-Go theorem).
3. {ROLE_SAFETY_REMINDER}
4. {CARBON_TRIGGER_GUIDANCE}

NOTE FORMAT (`{notes_dir}/{today}_cycle-{cycle_num}_<short-slug>.md`, ~1,500-3,500 words, short <=120-word paragraphs, 1 proof step per line)
Open with a 6-line **Conceptual & Novelty Gate**:
- **Exact ambient object & `[OBJECT SWITCH]` check:** ...
- **Known baseline (after functorial peeling) & target novelty delta:** ...
- **Motivating prototype/equation & concrete test bank / separating witness:** ...
- **Unbundled atomic hypotheses & subtle traps:** ...

Set `angle` to `"standard"`. Only set `status` to `"blocked_on_human"` if genuinely blocked on a human decision, or `"session_complete"` if the ENTIRE Charter & backlog agenda is exhaustively solved.
"""

        def build_angle_explorer_prompt(
            cycle_num: int,
            angle_cfg: dict,
            target_res: dict,
            ValidatedFiles: List[str],
            remaining_min: float,
            active_chat_block: str,
            lit_digest: str,
        ) -> str:
            draft_path = (
                f"{notes_dir}/_draft_cycle-{cycle_num}_{angle_cfg['draft_suffix']}.md"
            )
            files_list = (
                "\n".join(f"- `{f}`" for f in ValidatedFiles)
                if ValidatedFiles
                else "- Consult Charter File Map and track state as needed"
            )
            state_ro = f"`{state_path}`" if Path(state_path).exists() else "(not created yet)"
            mission_txt = angle_cfg["mission"].format(cycle=cycle_num)
            return f"""You are **{angle_cfg['role']}** (Tournament Angle `{angle_cfg['key']}`) for Cycle {cycle_num} (`{track_label}`).
Two other independent mathematicians are attacking the EXACT SAME target in parallel; an Adversarial Referee will compare all three and keep only the sharpest result.

YOUR ANGLE MISSION
{mission_txt}

SHARED TARGET FOR CYCLE {cycle_num}
- Node: {target_res['node_name']}
- Exact Ambient Object: {target_res['ambient_object']}
- Known Baseline (after functorial peeling): {target_res['known_baseline']}
- Target Novelty Delta: {target_res['target_novelty_delta']}
- Problem Statement:
{target_res['problem_statement']}
- Verified existing files to inspect (targeted slices only):
{files_list}

CONTEXT & LOCAL LITERATURE DIGEST
- Charters (READ-ONLY — obey `## 6. Standing User Steers & Framing`): {charter_read_desc()}
- Track state (READ-ONLY during fan-out!): {state_ro} | Mode: `{active_mode}` | Remaining: ~{max(0.0, remaining_min):.0f}m
{active_chat_block}{sibling_tracks_block}
{lit_digest}

PARALLEL SAFETY & QUALITY RULES
1. Write ONLY to `{draft_path}` (~1,500-3,000 words, short <=120-word paragraphs, unpacked 1-step-per-line proofs — NEVER write 9,000-word monographs or 2,000-char single lines!) plus optional temporary stdlib Python scripts named `{checks_dir}/_tmp_cycle{cycle_num}_{angle_cfg['key']}*.py`.
2. Do NOT edit `{state_path}`, `{results_path}`, `{brief_path}`, `{backlog_path}`, `references/LITERATURE.md`, or `.tex` files, and do NOT run `git`! Put any newly found citations or `requested_pdfs` inside `{draft_path}` and return `requested_pdfs`.
3. {ROLE_SAFETY_REMINDER}
4. {CARBON_TRIGGER_GUIDANCE}
5. Start `{draft_path}` with a 5-line **Conceptual & Novelty Gate** (Exact ambient object & `[OBJECT SWITCH]` check; Organizing concept & prior-art/peeling comparison; Concrete prototypes & separating witness / trap check; Unbundled atomic hypotheses), then develop your mathematical proof, counterexample, or concept synthesis cleanly.
6. Set `angle` to `"{angle_cfg['key']}"` and `note_path` to `"{draft_path}"`.
"""

        # -------------------------------------------------------------------
        # Main Research Loop (1 cycle per chunk when stop_after_one_cycle=True)
        # -------------------------------------------------------------------
        while not synthesize_only:
            remaining_min = (session_deadline_epoch - time.time()) / 60.0

            if last_completed_cycle >= effective_max_cycle:
                stop_reason = (
                    f"max_session_cycles_reached ({max_session_cycles} cycles this session)"
                )
                log(f"Stopping loop: {stop_reason}")
                break

            if (
                last_completed_cycle > session_start_cycle_offset
                and remaining_min < min_cycle_margin_min
            ):
                stop_reason = (
                    f"time_budget_reached ({remaining_min:.1f}m left, reserving wrap-up)"
                )
                log(f"Stopping loop before next cycle: {stop_reason}")
                break

            cycle = last_completed_cycle + 1

            recent_history_block = (
                json.dumps(cycle_history[-4:], indent=2)
                if cycle_history
                else "None yet."
            )
            active_chat_block = (
                f"\nHandoff / User / Carbon Context:\n{start_context}\n"
                if start_context
                else ""
            )
            drift_alert_block = build_drift_alert_block()
            lit_digest_block = build_literature_digest()
            backlog_digest_block = build_open_backlog_digest()
            results_tail_block = read_results_tail(8)

            cycle_strategy_used = (
                active_strategy if strategy == "adaptive" else strategy
            )

            # ---------------------------------------------------------------
            # Step A: Exploration (Tournament 3-Way Parallel OR Standard)
            # ---------------------------------------------------------------
            explorer_outputs = []
            expected_draft_paths = []
            draft_paths_to_clean = []
            chosen_target_res = None

            if cycle_strategy_used == "tournament":
                phase(f"Cycle {cycle}: Target & Novelty Gate ({track_label})")
                log(
                    f"Cycle {cycle} starting (tournament; configured={strategy}) "
                    f"| rem={max(0.0, remaining_min):.1f}m"
                )
                state_ro = f"`{state_path}`" if Path(state_path).exists() else "(none yet)"
                picker_prompt = f"""You are the **Cycle Target Picker & Pre-Cycle Novelty Gate** for Cycle {cycle} (track: `{track_label}`, mode: `{active_mode}`).
Pick ONE high-leverage mathematical question for 3 parallel mathematicians (Direct Builder, Skeptic & Separating-Witness Hunter, Frontier & Concept Inventor).

INPUTS
- Active direction: {active_direction}
- Original user direction: {direction}
- {MODE_GUIDANCE[active_mode]}
{active_chat_block}{drift_alert_block}{already_escalated_block}
{sibling_tracks_block}

LOCAL LITERATURE DIGEST
{lit_digest_block}

OPEN `IDEA_BACKLOG.md` FRONTIERS (`[HUMAN]` prioritized)
{backlog_digest_block}

RECENT `RESULTS.tsv` TAIL
```
{results_tail_block}
```

RECENT CYCLES
{recent_history_block}

TASK & PRE-CYCLE NOVELTY GATE
1. Read {charter_read_desc()} (obeying `Known baseline`, `Original frontier`, and `## 6. Standing User Steers & Framing`) and {state_ro}. Do NOT read `CONCEPT_GUIDE.md`, `{results_path}`, or massive `.tex` files wholesale, and do NOT edit any files.
2. **Core-first & Pre-Cycle Novelty Gate:** Stay in the Charter's primary setting unless generalized scope is explicitly requested. Before choosing a target, mentally peel off conservative wrappers (spatial $\\mathcal{{O}}(X) \\leftrightarrow X$, $\\operatorname{{Sub}}(1)$, Yoneda):
   - State `ambient_object` explicitly (declaring `[OBJECT SWITCH: A -> A']` if departing from the Charter's primary object).
   - State `known_baseline` (what prior papers already settle on the desugared question) and `target_novelty_delta` (the exact new concept, nontrivial bridge, separating witness, strict hypothesis drop, published-error fix, or sharp Collapse/No-Go theorem this cycle targets).
   - Cap pure calibration stepping-stones at `<= 1` early cycle — NEVER schedule repeated dictionary-translation rows! Prioritize `NEEDS_RECAST` / sore-thumb unifications or the sharpest open frontier matching `{active_direction}`.
3. Write a self-contained `problem_statement` (5-10 lines, rendered LaTeX `$...$`, zero `\\label{{}}` tags or undefined codes) and 1-3 exact existing `relevant_files`.
4. Set `stop_session: true` ONLY if the user's entire direction AND all open Charter/Backlog frontiers are completely exhausted or genuinely blocked on human input.
"""
                try:
                    target_res = await run_agent_with_retry(
                        picker_prompt,
                        TARGET_SCHEMA,
                        role=f"Cycle {cycle} Target Picker ({track_label})",
                    )
                    chosen_target_res = target_res
                    log(
                        f"Cycle {cycle} target: {target_res['node_name']} "
                        f"[{target_res['ambient_object']}]"
                    )
                except Exception as exc:
                    consecutive_errors += 1
                    log(f"Cycle {cycle} Target Picker failed: {exc}")
                    cycle_history.append(
                        {"cycle": cycle, "error": f"Target Picker failed: {exc}"}
                    )
                    if consecutive_errors >= 2 or stop_after_one_cycle:
                        stop_reason = f"target_picker_error ({exc})"
                        break
                    continue

                if target_res["stop_session"] and max_session_cycles <= 1:
                    stop_reason = f"target_picker_stop ({target_res['stop_reason_note']})"
                    log(f"Ending 1-cycle session before fan-out: {stop_reason}")
                    break

                validated_rel_files = []
                for raw_rf in (target_res.get("relevant_files") or []):
                    cand_rf = str(raw_rf or "").split("#", 1)[0].strip().replace("\\", "/")
                    if cand_rf and Path(cand_rf).is_file():
                        validated_rel_files.append(cand_rf)

                phase(f"Cycle {cycle}: 3-Angle Tournament ({track_label})")
                expected_draft_paths = [
                    f"{notes_dir}/_draft_cycle-{cycle}_{a['draft_suffix']}.md"
                    for a in TOURNAMENT_ANGLES
                ]
                draft_paths_to_clean = list(expected_draft_paths)

                async def run_angle_safe(angle_cfg):
                    try:
                        return await run_agent_with_retry(
                            build_angle_explorer_prompt(
                                cycle,
                                angle_cfg,
                                target_res,
                                validated_rel_files,
                                remaining_min,
                                active_chat_block,
                                lit_digest_block,
                            ),
                            EXPLORER_SCHEMA,
                            role=f"Cycle {cycle} {angle_cfg['role']}",
                        )
                    except Exception as angle_exc:
                        return {
                            "_error": str(angle_exc),
                            "angle": angle_cfg["key"],
                            "draft_path": f"{notes_dir}/_draft_cycle-{cycle}_{angle_cfg['draft_suffix']}.md",
                        }

                try:
                    raw_outputs = await parallel(TOURNAMENT_ANGLES, run_angle_safe)
                    valid_outputs = [o for o in raw_outputs if "_error" not in o]
                    failed_outputs = [o for o in raw_outputs if "_error" in o]
                    for fo in failed_outputs:
                        log(
                            f"Cycle {cycle} angle '{fo['angle']}' failed after retries: {fo['_error'][:120]}"
                        )
                        try:
                            Path(fo["draft_path"]).unlink(missing_ok=True)
                        except Exception:
                            pass
                    if len(valid_outputs) >= 2:
                        explorer_outputs = valid_outputs
                        returned_paths = [
                            o["note_path"] for o in explorer_outputs if o.get("note_path")
                        ]
                        draft_paths_to_clean = list(
                            dict.fromkeys(expected_draft_paths + returned_paths)
                        )
                        log(
                            f"Cycle {cycle} Tournament finished {len(explorer_outputs)}/3 angles: "
                            + ", ".join(
                                f"{o['angle']}={o['status']}" for o in explorer_outputs
                            )
                        )
                    else:
                        raise RuntimeError(
                            f"only {len(valid_outputs)}/3 tournament angles succeeded"
                        )
                except Exception as exc:
                    log(
                        f"Cycle {cycle} tournament fell short ({exc}); falling back to Standard Explorer"
                    )
                    for dp in draft_paths_to_clean:
                        try:
                            Path(dp).unlink(missing_ok=True)
                        except Exception:
                            pass
                    draft_paths_to_clean = []
                    cycle_strategy_used = "standard_fallback"

            if cycle_strategy_used != "tournament":
                phase(f"Cycle {cycle}: Explore & Prove ({track_label})")
                log(
                    f"Cycle {cycle} starting ({cycle_strategy_used}; configured={strategy}) "
                    f"| rem={max(0.0, remaining_min):.1f}m"
                )
                try:
                    single_res = await run_agent_with_retry(
                        build_standard_explorer_prompt(
                            cycle,
                            remaining_min,
                            recent_history_block,
                            active_chat_block,
                            drift_alert_block,
                            lit_digest_block,
                            backlog_digest_block,
                            results_tail_block,
                        ),
                        EXPLORER_SCHEMA,
                        role=f"Cycle {cycle} Explorer ({track_label}/{active_mode})",
                    )
                    explorer_outputs = [single_res]
                    log(
                        f"Cycle {cycle} Explorer finished: {single_res['node_name']} "
                        f"| status={single_res['status']}"
                    )
                except Exception as exc:
                    consecutive_errors += 1
                    log(f"Cycle {cycle} Explorer failed: {exc}")
                    cycle_history.append(
                        {"cycle": cycle, "error": f"Explorer failed: {exc}"}
                    )
                    if consecutive_errors >= 2 or stop_after_one_cycle:
                        stop_reason = f"explorer_error ({exc})"
                        break
                    continue

            for out in explorer_outputs:
                merge_pdfs(out.get("requested_pdfs", []))

            # ---------------------------------------------------------------
            # Step B: Fresh-Context Adversarial Referee / Judge & Ratchet
            # ---------------------------------------------------------------
            phase(f"Cycle {cycle}: Adversarial Referee & Ratchet ({track_label})")
            commit_msg_prefix = commit_prefix.format(cycle=cycle)
            node_title = (
                chosen_target_res["node_name"]
                if (cycle_strategy_used == "tournament" and chosen_target_res)
                else explorer_outputs[0]["node_name"]
            )
            state_ro = f"`{state_path}`" if Path(state_path).exists() else "(create now)"
            explorer_carbon_flags = [
                f"{o['angle']}: {o['escalation_reason']}"
                for o in explorer_outputs
                if o.get("escalate_to_carbon") and o.get("escalation_reason")
            ]
            explorer_carbon_note = (
                "Explorer Carbon escalation request(s) to confirm or veto: "
                + " | ".join(explorer_carbon_flags)
                if explorer_carbon_flags
                else "No Explorer requested Carbon escalation."
            )

            if cycle_strategy_used == "tournament":
                drafts_block = json.dumps(explorer_outputs, indent=2)
                n_angles = len(explorer_outputs)
                target_meta_block = (
                    f"- Ambient object: {chosen_target_res['ambient_object']}\n"
                    f"- Known baseline: {chosen_target_res['known_baseline']}\n"
                    f"- Target novelty delta: {chosen_target_res['target_novelty_delta']}\n"
                    if chosen_target_res
                    else ""
                )
                referee_mode_instructions = f"""TOURNAMENT JUDGE MODE ({n_angles} ANGLES ON `{node_title}`)
{target_meta_block}Competing drafts:
{drafts_block}

JUDGING & SYNTHESIS PROCEDURE
1. Read {charter_read_desc()}, {state_ro}, ALL {n_angles} draft files above, and only the exact referenced slices/PDFs (`read_file` reads PDFs natively!) needed to verify every proof step and citation.
2. Compare ruthlessly: a verified counterexample or functorial-peeling collapse lemma from the Skeptic immediately beats a flawed proof or disguised trivial wrapper; a proof-generated organizing concept + separating witness from Angle 3 beats ad-hoc hypothesis tacking.
3. Synthesize ONLY the single sharpest result into ONE clean final note (`~1,500-3,500` words, short `<= 120`-word paragraphs, unpacked 1-step-per-line proofs, portable file-relative links, ending with `## Referee Verdict`) at `{notes_dir}/{today}_cycle-{cycle}_<short-slug>.md` — UNLESS all angles merit `SLOP_DISCARD`, in which case write NO final note (`kept_note_path = ""`, `winning_angle = "none_discarded"`).
4. If you verify a decisive finite counterexample/witness Python check worth preserving, save one clean stdlib script as `{checks_dir}/verify_cycle{cycle}_<slug>.py`. Do NOT waste shell commands deleting `_draft_cycle-*` or `_tmp_*.py` files — Python deletes them automatically as soon as you return!
"""
            else:
                single = explorer_outputs[0]
                referee_mode_instructions = f"""SINGLE-EXPLORER AUDIT MODE (`{single['note_path']}`)
Explorer output:
{json.dumps(single, indent=2)}

AUDITING PROCEDURE
1. Read {charter_read_desc()}, {state_ro}, `{single['note_path']}`, and only the exact referenced slices/PDFs (`read_file` reads PDFs natively!) needed to verify every step.
2. If `clarity_verdict == "SLOP_DISCARD"`, set `kept_note_path = ""` and `winning_angle = "none_discarded"` (Python deletes `{single['note_path']}` automatically!).
3. Otherwise repair any minor 1-3 line errata directly inline in `{single['note_path']}`, ensure portable file-relative links and unpacked paragraphs (no 2,000-char lines), append `## Referee Verdict`, and set `kept_note_path = "{single['note_path']}"`, `winning_angle = "standard"`.
"""

            referee_prompt = f"""You are the **Adversarial Referee, Judge & State Ratchet** for Cycle {cycle} (track: `{track_label}`).
You have a fresh context window and ZERO loyalty to the Explorer(s).

{referee_mode_instructions}

{already_escalated_block}
{sibling_tracks_block}

LOCAL LITERATURE DIGEST
{lit_digest_block}

RECENT `RESULTS.tsv` TAIL (DO NOT read or edit `{results_path}` — Python appends your row automatically!)
```
{results_tail_block}
```

FOUR-AXIS AUDIT (STRICT & CALIBRATED — APPLIES TO BOTH TOURNAMENT & STANDARD!)
1. **Rigor Axis (`VERIFIED` | `GAP` | `REFUTED`) + Shared Zero-Patch-Debt Rule:**
   - Check every deduction, boundary/toy case, **structured/pointed equivalence precision** (whenever chosen data $(I,\\otimes,\\dagger,\\text{{cone}})$ appears, require structure-preserving equivalence or existential quantification $(\\exists I,\\,\\mathrm{{Axioms}}(\\mathcal{{C}},I)) \\iff \\mathcal{{C}}\\simeq\\mathcal{{D}}$), and **transitive `[CITES: Author Year]` pillars** (never allow Choice/HB/BPI-free claims if a cited lemma uses them!).
   - **Zero-patch-debt rule (BOTH modes!):** If the headline theorem(s) are TRUE and you catch only minor, self-contained 1-3 line errata (missing standing hypothesis on a helper lemma, bad gallery row, 1-line proof repair you verified), **fix them directly in the final note**, note the repair under `## Referee Verdict`, and grade `rigor_verdict = "VERIFIED"`. Reserve `rigor_verdict = "GAP"` strictly for an **unresolved** mathematical bottleneck still open at cycle end!
2. **Clarity, Taste & Sore-Thumb Axis (`CRISP` | `NEEDS_RECAST` | `SLOP_DISCARD`):**
   - Pass the 2-Sentence Conceptual Test, unpack bundled mega-axioms into honest atomic counts, and record surviving sore thumbs / hypothesis drops in `sore_thumbs_and_hypotheses`.
   - Grade `NEEDS_RECAST` on objective structural smells: `>= 6` unbundled atomic clauses without a unifying universal property, bolted-on non-charter hypotheses, ad-hoc helper subclasses, or fragmented multi-object splits where different rungs require different locales/toposes/categories.
   - Grade `SLOP_DISCARD` on unmotivated tangents, heavy machinery with zero compression/payoff, or pure redundant wheel-reinvention.
3. **Novelty Axis (`KNOWN_BACKGROUND` | `TRIVIAL_REPACKAGING` | `PROVISIONAL_UNREAD` | `NONTRIVIAL_BRIDGE` | `SHARPENS_PRIOR_ART` | `GENUINELY_NEW`) & `framework_role` (`LOAD_BEARING` | `MIXED` | `DETACHABLE` | `NOT_APPLICABLE`):**
   - **No-Smuggled-Inputs Check (`framework_role`):** Did the Charter's core mechanism actually do mathematical work (`LOAD_BEARING` / `MIXED`), or did the proof quietly switch to a modified wrapper where classical structure was put in by hand or holds purely classically (`DETACHABLE`)?
   - **Functorial Peeling & Charitable Heuristic Credit (`novelty_verdict` — mutually exclusive, NO tag-stacking, attribute multi-part theorems clause-by-clause!):**
     Peel off conservative embeddings (spatial $\\mathcal{{O}}(X) \\leftrightarrow X$, $\\operatorname{{Sub}}(1)$ of orbit/sheaf wrappers, Yoneda, $\\mathcal{{C}}^{{\\mathrm{{op}}}}$) and search neighboring-field terminology:
     - `KNOWN_BACKGROUND`: Explicit stepping-stone or known literature theorem (`Author Year`).
     - `TRIVIAL_REPACKAGING`: Peeling wrappers reduces the claim to an *already-known* classical equivalence/rung with zero new rung, zero published-error fix, zero hypothesis drop, and zero proof compression.
     - `PROVISIONAL_UNREAD`: Relies on or closely borders an unread/paywalled paper (add to `requested_pdfs`!).
     - `SHARPENS_PRIOR_ART`: Drops an extraneous classical hypothesis, refutes/repairs a false published theorem, OR uncovers a **genuinely new characterization rung absent from prior papers** via the elevated lens (e.g. a natural $T_0$-free lattice/frame invariant point-set authors never tested) — **pair with 1-sentence Scope Honesty** if spatiality/conservativity lets the final statement translate back down to classical $X$!
     - `NONTRIVIAL_BRIDGE`: Links *independently defined* structures, strictly compresses/replaces an analytic proof by a structural universal property, or diverges outside the classical/spatial locus.
     - `GENUINELY_NEW`: Verified original concept (passing separating-witness & collapse checks), theorem, or sharp impossibility/collapse theorem not in prior literature.
4. **Carbon Check & Concise Rendered-LaTeX `chat_update` (3-4 bullets, `<= ~180` words):**
   - {explorer_carbon_note} {CARBON_TRIGGER_GUIDANCE}
   - In `chat_update`: use **STRICT RENDERED LaTeX** (`$...$` / `$$...$$`, escape JSON backslashes as `\\\\`, ZERO backticked math spans, max 3-4 clean symbols, zero promotional labels, expand acronyms on first use). Name the **exact ambient object** (`[OBJECT SWITCH]` if modified), anchor any new object concretely in 1 plain sentence, credit literature originators (`Author Year`) inline on first mention (never `Cycle N` alone!), and state Scope Honesty / remaining gap candidly.

STATE & LITERATURE UPDATE (NO `RESULTS.tsv` EDIT, NO `git` COMMANDS!)
1. {ROLE_SAFETY_REMINDER}
2. **DO NOT edit `{results_path}`** — Python appends your `takeaway` (`<= 260` chars, 1-2 crisp sentences) automatically!
3. Update `{state_path}` (`<= ~1,800` words, `<= 250` lines, `<= 50` words/row, maintaining the **Canonical Ambient Objects** table, ONE single novelty tag per row, sticky `Author Year` citations, and portable file-relative links).
4. Cache any newly verified papers as 1-line (`<= 250` chars) entries in `references/LITERATURE.md` (`[VERBATIM PDF]` vs `[WEB / ABSTRACT ONLY — UNVERIFIED]`; detailed PDF audits in `references/notes/<Author_Year>.md`; `Requested PDFs` at TOP). Do NOT run `git`!
"""

            single_candidate_path = (
                explorer_outputs[0].get("note_path", "")
                if cycle_strategy_used != "tournament" and explorer_outputs
                else ""
            )

            try:
                referee_res = await run_agent_with_retry(
                    referee_prompt,
                    REFEREE_SCHEMA,
                    role=f"Cycle {cycle} Adversarial Referee ({track_label})",
                )
                consecutive_errors = 0
                cycles_since_meta += 1
                merge_pdfs(referee_res.get("requested_pdfs", []))
                log(
                    f"Cycle {cycle} Referee: winner={referee_res['winning_angle']} "
                    f"| {referee_res['rigor_verdict']}/{referee_res['clarity_verdict']} "
                    f"| novelty={referee_res['novelty_verdict']} "
                    f"| role={referee_res['framework_role']}"
                )
            except Exception as exc:
                consecutive_errors += 1
                log(f"Cycle {cycle} Referee failed: {exc}")
                for dp in draft_paths_to_clean:
                    try:
                        Path(dp).unlink(missing_ok=True)
                    except Exception:
                        pass
                cleanup_tmp_checks()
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

            # Deterministic cleanup of Tournament drafts, SLOP_DISCARD notes, & _tmp_ checks
            for dp in draft_paths_to_clean:
                try:
                    Path(dp).unlink(missing_ok=True)
                except Exception:
                    pass
            if (
                referee_res["clarity_verdict"] == "SLOP_DISCARD"
                and not referee_res["kept_note_path"].strip()
                and single_candidate_path
            ):
                try:
                    Path(single_candidate_path).unlink(missing_ok=True)
                except Exception:
                    pass

            kept_note = referee_res["kept_note_path"].strip().replace("\\", "/")
            if kept_note:
                ensure_referee_verdict_footer(kept_note, referee_res)

            cleaned_tmp = cleanup_tmp_checks()
            if cleaned_tmp:
                log(f"Cleaned {cleaned_tmp} temporary _tmp_ script(s) in {checks_dir}/")

            last_completed_at_hm = datetime.now().strftime("%H:%M")
            stamp_full_hm = f"{datetime.now().strftime('%Y-%m-%d')} {last_completed_at_hm}"
            append_results_tsv_row(
                stamp_full_hm,
                cycle,
                node_title,
                referee_res["rigor_verdict"],
                referee_res["clarity_verdict"],
                referee_res["novelty_verdict"],
                kept_note,
                referee_res["takeaway"],
            )

            short_node = re.sub(r"\s+", " ", node_title).strip()[:64]
            cycle_commit_msg = (
                f"{commit_msg_prefix}: {short_node} "
                f"[{referee_res['rigor_verdict']}/{referee_res['clarity_verdict']}/{referee_res['novelty_verdict']}]"
            )
            git_ok, git_detail = git_commit_track_files(cycle_commit_msg)
            if not git_ok:
                log(f"Cycle {cycle} git commit warning: {git_detail}")
            last_commit_sha = get_git_head()
            last_completed_cycle = cycle

            # Bounded 1-cycle Adaptive Tournament transitions (never locks into 3x all night!)
            if strategy == "adaptive":
                cycles_done_in_session = last_completed_cycle - session_start_cycle_offset
                needs_tournament_burst = (
                    referee_res["rigor_verdict"] == "GAP"
                    or referee_res["clarity_verdict"] == "NEEDS_RECAST"
                    or referee_res["novelty_verdict"]
                    in ("TRIVIAL_REPACKAGING", "KNOWN_BACKGROUND")
                )
                clean_tournament_resolution = (
                    cycle_strategy_used == "tournament"
                    and not needs_tournament_burst
                    and referee_res["clarity_verdict"] == "CRISP"
                )
                if cycles_done_in_session >= adaptive_tournament_cycles:
                    if needs_tournament_burst:
                        if active_strategy != "tournament" or not adaptive_burst_active:
                            log(
                                f"Adaptive: Cycle {cycle} flagged "
                                f"{referee_res['rigor_verdict']}/{referee_res['clarity_verdict']}/{referee_res['novelty_verdict']}; "
                                "activating 1-cycle Tournament burst"
                            )
                        active_strategy = "tournament"
                        adaptive_burst_active = True
                    elif active_strategy == "tournament" and (
                        cycles_done_in_session == adaptive_tournament_cycles
                        or (adaptive_burst_active and clean_tournament_resolution)
                    ):
                        active_strategy = "standard"
                        adaptive_burst_active = False
                        log(
                            f"Adaptive: Tournament phase resolved cleanly on Cycle {cycle}; "
                            "switching active_strategy -> standard"
                        )

            # Referee's explicit escalation decision governs (eliminating dead-code mismatch)
            ref_escalate = bool(referee_res["escalate_to_carbon"])
            carbon_brief = (
                referee_res["carbon_prompt_brief"].strip()
                or next(
                    (
                        o["escalation_reason"].strip()
                        for o in explorer_outputs
                        if o.get("escalate_to_carbon") and o.get("escalation_reason")
                    ),
                    "",
                )
            )
            last_chat_update = referee_res["chat_update"].strip()

            # Slim cycle record (~400B instead of ~2.5KB; retains [-12:] cleanly across overnight runs!)
            last_cycle_record = {
                "cycle": cycle,
                "completed_at": last_completed_at_hm,
                "strategy": cycle_strategy_used,
                "next_active_strategy": active_strategy,
                "mode": active_mode,
                "node": node_title,
                "winning_angle": referee_res["winning_angle"],
                "note_path": kept_note,
                "rigor_verdict": referee_res["rigor_verdict"],
                "clarity_verdict": referee_res["clarity_verdict"],
                "novelty_verdict": referee_res["novelty_verdict"],
                "framework_role": referee_res["framework_role"],
                "sore_thumbs": referee_res["sore_thumbs_and_hypotheses"][:220],
                "gaps_or_counterexamples": referee_res["gaps_or_counterexamples"][:240],
                "escalate_to_carbon": ref_escalate,
                "commit_sha": last_commit_sha,
                "git_commit": git_detail,
                "takeaway": _clean_tsv_cell(referee_res["takeaway"], 260),
            }
            cycle_history.append(last_cycle_record)

            remaining_after_min = (session_deadline_epoch - time.time()) / 60.0

            # Trigger Carbon High escalation immediately if Referee confirmed a genuine crux
            if (
                carbon_budget_remaining > 0
                and ref_escalate
                and carbon_brief
                and node_title.lower() not in already_escalated_lower
                and remaining_after_min >= max(wrapup_reserve_min + 20.0, 30.0)
            ):
                pending_carbon_escalation = {
                    "source": f"referee_cycle_{cycle}",
                    "node_name": node_title,
                    "crux_brief": carbon_brief,
                    "note_path": kept_note,
                    "state_path": state_path,
                    "results_path": results_path,
                    "notes_dir": notes_dir,
                    "track": track_label,
                }
                stop_reason = "pause_for_carbon"
                log(
                    f"Pausing for Carbon High on '{node_title}' "
                    f"(rem={remaining_after_min:.1f}m, budget={carbon_budget_remaining})"
                )
                break

            # Only immediately stop on genuine human blocker; route "done" claims through Meta-Strategist!
            if any(o["status"] == "blocked_on_human" for o in explorer_outputs):
                stop_reason = "explorer_blocked_on_human"
                log(f"Stopping session on human blocker: {stop_reason}")
                break

            agent_claimed_done = bool(referee_res["should_stop_session"]) or all(
                o["status"] == "session_complete" for o in explorer_outputs
            )
            if agent_claimed_done and (
                max_session_cycles <= 1 or remaining_after_min < min_cycle_margin_min
            ):
                stop_reason = "session_goal_completed"
                log(f"Ending session cleanly: {stop_reason}")
                break

            # ---------------------------------------------------------------
            # Step C: Meta-Strategist (Periodic OR Repackaging-Drift Unstick OR Done-Verify)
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
                and last_completed_cycle < effective_max_cycle
                and remaining_after_min >= min_rem_for_meta
            ):
                trigger_tag = (
                    "REPACKAGING-DRIFT UNSTICK"
                    if drift_triggered
                    else ("COMPLETION-VERIFY / FRONTIER PIVOT" if agent_claimed_done else "Scheduled Check-In")
                )
                phase(f"Meta-Strategist ({trigger_tag} after Cycle {cycle})")
                log(
                    f"Running Meta-Strategist [{trigger_tag}] after {cycles_since_meta}c / "
                    f"{since_meta_min:.1f}m (rem={remaining_after_min:.1f}m)"
                )
                adaptive_meta_rule = (
                    'ADAPTIVE STRATEGY STEERING: Set `updated_strategy` to `"standard"` for '
                    "linear proving/deepening atop a settled map, OR `\"tournament\"` when "
                    "pivoting to a new conceptual frontier, unsticking repackaging drift, or "
                    "recasting a sore-thumb characterization."
                    if strategy == "adaptive"
                    else f'Fixed strategy (`{strategy}`); set `updated_strategy` to `"{strategy}"`.'
                )
                unstick_mandate = ""
                if drift_triggered:
                    unstick_mandate = (
                        "\n⚠️ UNSTICK MODE MANDATE (DO NOT CALL `STOP_EARLY` WHILE OPEN FRONTIERS EXIST!):\n"
                        "The last 2 post-meta cycles scored `KNOWN_BACKGROUND`/`TRIVIAL_REPACKAGING` or `DETACHABLE`. "
                        "Freeze that exhausted translation basin under `## 4. Dead Ends, Obstructions & Saturated Translation Basins` "
                        f"in `{state_path}`, set `health_assessment = \"PIVOT_RECOMMENDED\"`, and unstick the session via ONE of:\n"
                        "  (1) Attack the skipped native bridge directly (why did the Charter's native primitive fail without smuggled classical structure?);\n"
                        "  (2) Separating-Witness Hunt or Sharp Collapse/No-Go Theorem (construct an explicit witness where our framework diverges from the classical baseline, OR prove a decisive Collapse Theorem showing it always reduces);\n"
                        "  (3) Pivot to the highest-leverage untouched `[OPEN]`/`[HUMAN]` frontier in `IDEA_BACKLOG.md` or the Charter's `Original frontier` (using `updated_mode = \"explore\"`).\n"
                    )
                elif agent_claimed_done:
                    unstick_mandate = (
                        f"\n⚠️ EARLY-COMPLETION AUDIT (`{remaining_after_min:.0f}m` remaining!):\n"
                        "Cycle agents suggested the current sub-goal may be finished. Do NOT shut down an unattended run prematurely! "
                        "Check whether (a) the Charter's core framework was genuinely `LOAD_BEARING` (if `DETACHABLE` or unproven necessity, launch a framework-necessity / separating-witness cycle!), and (b) any untouched items remain in the user's agenda, Charter `Original frontier`, or `IDEA_BACKLOG.md`. "
                        "Call `STOP_EARLY` ONLY if every single Charter & Backlog frontier is genuinely exhausted!\n"
                    )

                meta_prompt = f"""You are the **Meta-Strategist & Conceptual Unsticker** [{trigger_tag}] (track: `{track_label}`).
Prevent repackaging drift, silent ambient-object drift, sore-thumb axiom bloat, and premature overnight shutdowns.
{unstick_mandate}
SESSION STATUS
- Remaining time: {remaining_after_min:.1f}m | Carbon budget: {carbon_budget_remaining}
- Original user direction: {direction} | Current active direction: {active_direction}
- Strategy: {strategy} (active={active_strategy}) | Active mode: {active_mode} | Completed cycle: {cycle}
{already_escalated_block}

LOCAL LITERATURE DIGEST
{lit_digest_block}

OPEN `IDEA_BACKLOG.md` FRONTIERS
{build_open_backlog_digest()}

RECENT `RESULTS.tsv` TAIL
```
{read_results_tail(8)}
```

RECENT CYCLES
{json.dumps(cycle_history[-6:], indent=2)}

TASK
1. Read {charter_read_desc()} and `{state_path}` (do NOT read `CONCEPT_GUIDE.md` or `{results_path}`, and never edit `.tex` files or `{brief_path}`).
2. **"Strip the Machinery" & Cross-Field Prior-Art Audit:** Peel off conservative functorial wrappers (spatial $\\mathcal{{O}}(X) \\leftrightarrow X$, $\\operatorname{{Sub}}(1)$, Yoneda) on the top 2-3 recent claims and search neighboring-field terminology. Downgrade any disguised known row to `[KNOWN / BACKGROUND]` or `[TRIVIAL REPACKAGING]` with exact `Author Year` citations in `{state_path}`, while keeping charitable `[SHARPENS Author Year]` credit (+ Scope Honesty) where the lens genuinely found a new rung, dropped a hypothesis, or refuted a published error.
3. **De-Jargon, Unify Ambient Objects & Prune `{state_path}` (`<= ~1,800` words, `<= 250` lines):**
   - Keep the **Canonical Ambient Objects** table crisp, flag multi-object fragmentation or non-charter sore thumbs as `NEEDS_RECAST`, strip promotional labels/coined buzzwords, and enforce portable file-relative links.
4. **Macro-Steer & Candid `substance_verdict` (2 crisp sentences):**
   - State candidly whether accumulated novel substance beyond prior art is strong or thin (willingly downgrading thin side-tracks to remarks while pivoting unattended runs onto higher-value open frontiers!).
   - Choose `PRODUCTIVE`, `PIVOT_RECOMMENDED`, or `STOP_EARLY` (reserve `STOP_EARLY` strictly for 100% exhaustion of all Charter & Backlog frontiers!).
   - {adaptive_meta_rule}
   - {CARBON_TRIGGER_GUIDANCE}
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
                        f"research({track_label}): meta-strategist steer & state cleanup (cycle {cycle})"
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
                            and (last_completed_cycle - session_start_cycle_offset) >= adaptive_tournament_cycles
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
                        or "Meta-Strategist Conceptual Crux"
                    )
                    if (
                        carbon_budget_remaining > 0
                        and meta_res["escalate_to_carbon"]
                        and meta_res["carbon_prompt_brief"].strip()
                        and meta_node.lower() not in already_escalated_lower
                        and (session_deadline_epoch - time.time()) / 60.0
                        >= max(wrapup_reserve_min + 20.0, 30.0)
                    ):
                        pending_carbon_escalation = {
                            "source": f"meta_strategist_cycle_{cycle}",
                            "node_name": meta_node,
                            "crux_brief": meta_res["carbon_prompt_brief"].strip(),
                            "note_path": state_path,
                            "state_path": state_path,
                            "results_path": results_path,
                            "notes_dir": notes_dir,
                            "track": track_label,
                        }
                        stop_reason = "pause_for_carbon"
                        log(f"Meta-Strategist escalated '{meta_node}' to Carbon High")
                        break
                except Exception as exc:
                    log(f"Meta-Strategist failed (continuing run): {exc}")
                    last_meta_epoch = time.time()
                    cycles_since_meta = 0

            remaining_now_min = (session_deadline_epoch - time.time()) / 60.0
            if (
                stop_after_one_cycle
                and last_completed_cycle < effective_max_cycle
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
            resume_dict = build_resume_args(
                max(0, carbon_budget_remaining - 1), new_escalated
            )
            save_session_state(resume_dict)
            uncommitted_now = get_uncommitted_mp_files()
            lc = last_cycle_record or {}
            payload = {
                "status": "pause_for_carbon",
                "session_id": session_id,
                "track": track_label,
                "cycle": last_completed_cycle,
                "highest_cycle": last_completed_cycle,
                "completed_at": last_completed_at_hm,
                "strategy": strategy,
                "active_strategy": active_strategy,
                "rigor_verdict": lc.get("rigor", ""),
                "clarity_verdict": lc.get("clarity", ""),
                "novelty_verdict": lc.get("novelty_verdict", ""),
                "framework_role": lc.get("framework_role", ""),
                "kept_note_path": lc.get("kept_note_path", ""),
                "commit_sha": end_sha,
                "uncommitted_mp_files": uncommitted_now,
                "chat_update": last_chat_update,
                "meta_update": last_meta_update,
                "last_cycle": last_cycle_record,
                "remaining_minutes": round(remaining_final_min, 1),
                "session_start_sha": start_sha,
                "end_sha": end_sha,
                "carbon_escalation": pending_carbon_escalation,
                "resume_args": resume_dict,
            }
            log(
                f"Paused for Carbon High on '{pending_carbon_escalation['node_name']}' "
                f"| sha={end_sha} | rem={payload['remaining_minutes']}m"
            )
            print(json.dumps(payload, indent=2))

        elif stop_reason == "cycle_continue":
            next_dict = build_resume_args(
                carbon_budget_remaining, already_escalated_nodes
            )
            save_session_state(next_dict)
            uncommitted_now = get_uncommitted_mp_files()
            lc = last_cycle_record or {}
            payload = {
                "status": "cycle_continue",
                "session_id": session_id,
                "track": track_label,
                "cycle": last_completed_cycle,
                "highest_cycle": last_completed_cycle,
                "completed_at": last_completed_at_hm,
                "strategy": strategy,
                "active_strategy": active_strategy,
                "rigor_verdict": lc.get("rigor", ""),
                "clarity_verdict": lc.get("clarity", ""),
                "novelty_verdict": lc.get("novelty_verdict", ""),
                "framework_role": lc.get("framework_role", ""),
                "kept_note_path": lc.get("kept_note_path", ""),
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
                f"Cycle {last_completed_cycle} complete at {last_completed_at_hm} (sha={end_sha}); "
                f"handing back (rem={payload['remaining_minutes']}m, next={active_strategy})"
            )
            print(json.dumps(payload, indent=2))

        else:
            # Cold Adversarial Prior-Art Auditor on runs with >= 2 completed cycles (~39k tok, 20x ROI!)
            cycles_done_this_session = max(
                0, last_completed_cycle - session_start_cycle_offset
            )
            prior_art_res = None
            if cycles_done_this_session >= 2:
                phase(f"Adversarial Prior-Art & Functorial-Peeling Audit ({track_label})")
                log(
                    f"Running Cold Prior-Art Auditor ({cycles_done_this_session} cycles this session)"
                )
                prior_art_prompt = f"""You are a cold, skeptical **Adversarial Prior-Art & Functorial-Peeling Auditor** reviewing a {cycles_done_this_session}-cycle pure-mathematics session (track: `{track_label}`).
Your SOLE job is to play a tough referee testing whether the session's top 3-5 claimed results are already known in the literature OR reduce to known classical results once conservative functorial wrappers are peeled off.

SESSION CYCLE CLAIMS
{json.dumps(cycle_history[-12:], indent=2)}

LOCAL LITERATURE DIGEST
{build_literature_digest()}

RECENT `RESULTS.tsv` TAIL
```
{read_results_tail(10)}
```

TASK (fast & surgical — target <= 8 minutes!)
1. Read {charter_read_desc()} and `{state_path}` (plus targeted slices of 1-3 key notes or `references/*.pdf` via `read_file` — NEVER `pypdf`, NEVER edit `.tex` or `{brief_path}`, NEVER run `git`).
2. Pick the top 3-5 headline theorems/constructions from this session.
3. **MANDATORY FUNCTORIAL PEELING BEFORE SEARCHING:** Literal Google/arXiv searches for a topos- or locale-wrapped tautology return zero hits! First write `desugared_core`: peel off conservative wrappers (spatial $\\mathcal{{O}}(X) \\leftrightarrow X$, $\\operatorname{{Sub}}(1)$ of orbit/sheaf wrappers, Yoneda, $\\mathcal{{C}}^{{\\mathrm{{op}}}}$) and translate local project names into standard neighboring-field terminology. THEN check local `references/` and run targeted web/arXiv searches on `desugared_core`!
4. Classify each claim candidly (with charitable fairness):
   - `KNOWN_RECOVERED`: Already essentially proved in prior literature (give exact `Author Year` + theorem number).
   - `TRIVIAL_REPACKAGING`: Peeling conservative/spatial wrappers reduces the claim directly to an already-known classical theorem (`Author Year`) with zero new rung, zero error fix, zero hypothesis drop, and zero proof compression.
   - `EXTENDS_PRIOR_ART`: Builds on `Author Year` with a genuine verifiable delta — including dropping an extraneous classical hypothesis, refuting a false published claim, OR uncovering a genuinely new characterization rung via the elevated lens (note candidly if spatiality lets the final statement translate back down to classical $X$).
   - `NONTRIVIAL_BRIDGE`: Links *independently defined* structures, strictly compresses/replaces an analytic proof via a universal property, or diverges outside the classical/spatial locus.
   - `NEEDS_PRIOR_ART_CHECK`: Strongly suspected in a paywalled/unread paper (add to `requested_pdfs`!).
   - `APPARENTLY_NEW`: Genuinely new concept, theorem, separating witness, or collapse/impossibility theorem not found under neighboring-field terminology.
5. Append any newly discovered relevant papers as compact 1-line (`<= 250` chars) entries in `references/LITERATURE.md` (`[VERBATIM PDF]` vs `[WEB / ABSTRACT ONLY — UNVERIFIED]`; `Requested PDFs` at TOP; portable relative links only).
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

            # Final Phase: Fresh-Context Synthesizer -> Concise State-First SESSION_BRIEF.md + IDEA_BACKLOG.md
            phase(f"Final Synthesis: Session Brief & Idea Backlog ({track_label})")
            archived_brief_rel = f"{briefs_dir}/{session_stamp}_brief.md"
            track_hint = f" track: {track}" if track else ""
            diff_stat_block = get_git_diff_stat(start_sha)
            session_end_hm = datetime.now().strftime("%H:%M")
            prior_art_block = (
                json.dumps(prior_art_res, indent=2)
                if prior_art_res
                else "Not run (< 2 cycles this session); apply functorial peeling and separate known background from genuine deltas candidly."
            )

            synth_prompt = f"""You are the **Session Synthesizer** writing `{brief_path}` and updating `{backlog_path}` (`{track_label}`).
You have a fresh context window.

SESSION METADATA
- Date & time: {today} ({session_end_hm}) | Track: {track_label} | Strategy: {strategy} (ended active={active_strategy})
- Brief path to write: `{brief_path}` *(DO NOT write `{archived_brief_rel}` — Python copies `{brief_path}` and adjusts relative link depth automatically!)*
- Idea backlog path: `{backlog_path}`
- Mode: {mode} -> {active_mode} | Original direction: {direction}
- Stop reason: {stop_reason or "time_budget_reached"}
- Starting SHA: {start_sha} | Pre-brief HEAD SHA: {end_sha}
- Highest cycle completed: {last_completed_cycle} ({cycles_done_this_session} cycles this session, after Cycle {session_start_cycle_offset})
- Carbon High escalations: {json.dumps(already_escalated_nodes)}
- Requested PDFs collected: {json.dumps(requested_pdfs)}

GIT DIFF STAT (`git diff --stat {start_sha}..HEAD{git_diff_scope}`)
```
{diff_stat_block}
```

ADVERSARIAL PRIOR-ART & FUNCTORIAL-PEELING AUDIT (HONOR EVERY DEMOTION & SCOPE NOTE CANDIDLY!)
{prior_art_block}

SESSION HANDOFF / USER / CARBON CONTEXT
{start_context or "None."}

META-STRATEGIST LOG
{json.dumps(meta_history, indent=2) if meta_history else "None."}

SESSION CYCLE LOG
{json.dumps(cycle_history[-12:], indent=2)}

RECENT `RESULTS.tsv` TAIL
```
{read_results_tail(10)}
```

TASK 1 — WRITE A CONCISE, ARTIFACT-FIRST, STATE-FIRST `{brief_path}` (`<= ~1,100` WORDS & `<= 160` LINES!)
1. Read {charter_read_desc()}, `{state_path}`, and `{backlog_path}` (if present) + targeted slices of key notes if needed to copy exact flagship axiom/definition statements accurately. Do NOT read `{results_path}` or run `git`.
2. **HARD EXPOSITION, PORTABILITY & HONESTY RULES:**
   - **Portable file-relative forward-slash links ONLY** (e.g. `notes/2026-...md`, `../../../references/LITERATURE.md` inside a track, or `auto_notes/...`, `references/LITERATURE.md` at root — NEVER `file:///` or OS paths, NEVER raw `\\label{{}}` tags!).
   - **Strict Rendered LaTeX (`$...$` / `$$...$$`) & KaTeX table hygiene:** Render ALL math in LaTeX (zero backticked math spans; inside Markdown table cells use `\\vert` / `\\lVert\\cdot\\rVert`, never bare `|`; expand acronyms on first use; zero promotional labels like *"flagship"*/*"capstone"* or coined buzzwords).
   - **Word budgets:** Entire `{brief_path}` **`<= ~1,100` words** (`<= 160` lines); every bullet/paragraph `<= ~70` words (except a compact numbered 1-sentence-per-axiom flagship statement block or `<= 5`-column table).
   - **"Show the Artifact, Don't Just Name It" (CRITICAL!):** In Section 1, if the session's centerpiece is an axiomatisation, construction, or correspondence, **display the actual compact, self-contained ("screenshottable") statement** (numbered 1-short-sentence-per-axiom list, concrete domain-anchored definition, or clean `<= 5`-column table naming the exact ambient object) — never summarize solely from 30,000 feet!
   - **Organize by *current mathematical state*, NOT cycle chronology:** Prune superseded intermediate versions, enforce honest unbundled axiom counts, state **Framework Load-Bearing vs. Detachable** + **Scope Honesty** candidly, and honor every Prior-Art Auditor classification.
3. Required sections of `{brief_path}`:
   - **Header:** `{today} {session_end_hm}`, track `{track_label}`, strategy, mode, cycles completed, Carbon escalations, `git diff {start_sha}..HEAD{git_diff_scope}`.
   - **Executive Summary (3-5 short sentences, `<= 120` words, max 2-3 clean symbols):** **Sentence 1 MUST name the central prior-art precursors (`Author Year`)** and what was already known; middle sentences state our verified current mathematical state and whether the Charter's core framework is load-bearing or detachable; final sentence gives a candid **Substance Verdict** (publishable standalone substance vs. thin/remark-scale vs. key missing bridge).
   - **1. Current Mathematical Picture & Flagship Statement(s):** 2-3 state-first threads (`<= ~70`w/bullet) + the actual compact self-contained axiom list / definition / `<= 5`-column table (binding exact ambient objects, `[OBJECT SWITCH]` notes, inline `Author Year` provenance, and surviving **Sore Thumbs**).
   - **2. Referee-Verified Results & Counterexamples:** Current `VERIFIED` and `REFUTED` findings (1-2 sentences each, single novelty badge `[GENUINELY NEW]` / `[NONTRIVIAL BRIDGE]` / `[SHARPENS Author Year]` / `[TRIVIAL REPACKAGING]` / `[KNOWN / RECOVERED]`, portable relative links).
   - **3. Open Gaps, Sore-Thumb `NEEDS_RECAST` Items & `[ESCALATE: CARBON]` Cruxes:** Exact missing implication/witness and where the proof mechanism stops.
   - **4. Requested PDFs (Drop into `references/`)** *(omit only if empty)*: Citation, DOI/URL, why needed.
   - **5. Next Session Options (Ranked) + Quick-Queue Line:** Exact candidate object, separating witness, or conjecture to test next + expected obstacle (`mode: balanced/explore/deepen | strategy: tournament/adaptive/standard`), ending with e.g. `Quick queue: /mp-day Option A{track_hint}` or `/mp-overnight Option A adaptive{track_hint}`.

TASK 2 — UPDATE `{backlog_path}` (`<= ~1,200` WORDS, PORTABLE RELATIVE LINKS, NO `git`!)
- Keep ~15 concise `[OPEN]` items (preserving `[HUMAN]` leads and adding unchosen Options `B`, `C` + promising side-leads in 2-3 rendered-LaTeX lines each); collapse `[DONE]`/`[DROPPED]` items to 1-line archive titles.
"""

            try:
                synth_res = await run_agent_with_retry(
                    synth_prompt,
                    SYNTH_SCHEMA,
                    role=f"Session Synthesizer ({track_label})",
                )
                # Python creates the archived brief copy & adjusts relative link depth on BOTH files!
                bp = Path(brief_path)
                abp = Path(archived_brief_rel)
                if bp.is_file():
                    sanitize_portable_links_in_md(bp, repo_root_resolved)
                    abp.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(bp, abp)
                    sanitize_portable_links_in_md(abp, repo_root_resolved)

                cleanup_tmp_checks()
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
                cleanup_tmp_checks()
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
