"""Time-boxed, stateful Virtual-PI pure-mathematics research workflow for Machina Ponens (v0.5.1).

Runs via `run_workflow(ScriptPath=..., Cwd=..., Args=...)`.
Key v0.5.1 upgrades (building on v0.5.0):
  - Mathematical correctness & theory-building engines:
      (1) Wired 4-Stage `foundational_ladder` (`Stage 1: definition_and_morphism_genesis` ->
          `Stage 2: necessity_and_classical_iff_reduction` -> `Stage 3: core_bridge_or_obstruction`
          -> `Stage 4: subtractive_unification_and_stop`), Categorical-Quartet spines
          (`Objects | Morphisms | Products/Composition | Universal Property`), explicit
          `axiomatic_framework` vs. `concrete_object_program` archetypes, Two-Sided Prototype
          Calibration (Side A rank->=2 inhabitation + Side B Finite-Example Collapse Fallacy guard),
          and Lakatosian counterexample-to-concept-revision Angle 3 stance.
      (2) Zero-token Internal-Dependency & Foundation-Leakage Gate (`audit_internal_dependencies()`),
          Proof-First Cold Referee schema ordering (`cited_dependency_hypothesis_audit` +
          `hardest_nonfinite_step_attack` before verdict enums), zero pre-rebuttal `RESEARCH_STATE.md`
          pollution, routine-pass Spine-Mutation Lock + post-Referee `validate_research_state_md()`,
          and deterministic `REFEREE_AUDIT.md` `invalidated_notes` stamping.
      (3) Anti-clock-padding `STOP_EARLY` enforcement (duration = ceiling, never a clock to pad),
          Post-Peeling Identity Checkpoints + 3-pass sub-basin stagnation routed directly to the
          non-managerial Cold Senior Campaign Referee, stop-word-safe `validate_retired_formulations()`,
          and classical-track constructive-escape clamp.
  - Zero-data-loss lifecycle, living intuition & literature hygiene:
      (4) 100% human-owned Charter §6 (autonomous refutations routed to `RESEARCH_STATE.md` §4),
          non-retryable `QuotaExhaustedError` jumping straight to 0-LLM `fast_wrap_up` without
          clobbering `SESSION_BRIEF.md` or deleting unverified `_draft_carbon-*` / `_draft_cycle-*`,
          7-day `.session_state.json` TTL, and active-runtime `remaining_active_seconds` clock.
      (5) Word-primary `analyze_note_structure()` catching symbol-soup definition dumps, disguised
          omnibus lemmas, and missing `[Ambient | Foundation | Frozen-Quantifiers]` headers;
          living `CONCEPT_GUIDE.md` §1 sync + archive; executable `lint_author_style()`;
          decompiled-jargon `search_web` linting; dynamic `> 35` KB line ranges; sibling-track-safe
          `LITERATURE.md` compaction; cleaned arXiv author extraction; and `AUDIT_LEDGER.tsv` wiring.
"""

import asyncio
import ctypes
from datetime import datetime
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import random
import re
import shutil
import statistics
import subprocess
import sys
import tarfile
import textwrap
import time
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple, Union
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True

MP_VERSION = "0.5.1"
MAX_PASSES_WITHOUT_UNIFY = 5
SESSION_STATE_TTL_SEC = 7 * 86400.0  # 7 days (survives 25h weekly quota resets & weekend pauses)

if "args" not in globals():
    args: Dict[str, Any] = {}
if "log" not in globals():
    def log(*_a: Any, **_kw: Any) -> None:
        pass
if "phase" not in globals():
    def phase(*_a: Any, **_kw: Any) -> None:
        pass


# ---------------------------------------------------------------------------
# Constants, Schemas & Track-Agnostic Pure Primitives
# ---------------------------------------------------------------------------
CONTINUATION_KEYS = (
    "session_id",
    "session_deadline_epoch",
    "remaining_active_seconds",
    "total_session_minutes",
    "cycle_offset",
    "session_start_cycle_offset",
    "verified_passes_this_session",
    "attempted_passes_this_session",
    "regular_cycles_this_session",
    "notes_since_last_unify",
    "force_inprocess_unify_next",
    "working_spine_consolidated",
    "opening_spine_locked",
    "carbon_seq",
    "carbon_draft_path",
    "carbon_draft_meta",
    "pending_regular_draft_path",
    "pending_regular_draft_meta",
    "meta_interval_minutes",
    "meta_interval_cycles",
    "cycles_since_meta",
    "last_meta_epoch",
    "session_start_sha",
    "recent_cycles",
    "meta_history",
    "pass_durations_min",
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
    "queued_ladder_steps",
    "foundational_ladder",
    "active_conjecture",
    "session_search_ledger",
    "last_prior_art_audited_cycle",
    "pending_prior_art_notes",
    "last_campaign_referee_cycle",
    "drift_referee_strikes",
    "start_context",
    "max_session_cycles",
    "stop_after_one_cycle",
    "cycles_per_slice",
    "method_prior_idx",
)

VALID_MODES = ("balanced", "explore", "deepen", "unify")
GENERIC_DIRECTIONS = {
    "pick the highest-leverage open frontier in research_state.md / idea_backlog.md",
    "auto-pick highest-leverage open frontier",
    "auto-pick the highest-leverage open frontier in research_state.md / idea_backlog.md",
}

# Module-level runtime state populated by `_init_runtime_context(raw_args)`
raw_track = ""
track = ""
track_label = "root"
track_root = "."
track_charter_path = ""
state_path = "RESEARCH_STATE.md"
results_path = "RESULTS.tsv"
brief_path = "SESSION_BRIEF.md"
backlog_path = "IDEA_BACKLOG.md"
concept_guide_path = "CONCEPT_GUIDE.md"
notes_dir = "auto_notes"
briefs_dir = "auto_notes/briefs"
checks_dir = "auto_notes/checks"
audit_ledger_path = "auto_notes/AUDIT_LEDGER.tsv"
referee_audit_path = "auto_notes/REFEREE_AUDIT.md"
companion_parking_path = "auto_notes/COMPANION_PARKING.md"
workflow_log_path = Path("auto_notes/.workflow_last_cycle.log")
session_state_path = Path("auto_notes/.session_state.json")
lock_path = Path("auto_notes/.running.lock")
git_diff_scope = ""
commit_prefix = "research(cycle-{cycle})"
repo_root_resolved = Path.cwd().resolve()
repo_root_posix = str(repo_root_resolved).replace("\\", "/")
allow_init = False
cwd_guard_failed = False
track_required_list: Optional[List[str]] = None

eff_args: Dict[str, Any] = {}
saved_state: Dict[str, Any] = {}
is_continuation = False
start_time = time.time()
session_id = ""
detected_max_cycle = 0
cycle_offset = 0
session_start_cycle_offset = 0
detected_max_carbon = 0
carbon_seq = 0
duration_minutes = 240.0
total_session_minutes = 240.0
mode = "balanced"
strategy = "tournament"
direction = ""
active_direction_in = ""
active_mode_in = "balanced"
start_context = ""
meta_interval_minutes = 180.0
meta_interval_cycles = 3
carbon_budget_remaining = 0
already_escalated_nodes: List[str] = []
already_escalated_lower: Set[str] = set()
adaptive_tournament_cycles = 3
adaptive_burst_active = False
active_strategy = "tournament"
cycles_since_meta = 0
regular_cycles_this_session = 0
verified_passes_this_session = 0
attempted_passes_this_session = 0
notes_since_last_unify = 0
force_inprocess_unify_next = False
working_spine_consolidated = False
opening_spine_locked = False
incoming_carbon_draft_path = ""
incoming_carbon_draft_meta: Dict[str, Any] = {}
incoming_regular_draft_path = ""
incoming_regular_draft_meta: Dict[str, Any] = {}
next_cycle_focal_tension_in = ""
last_macro_direction_in = ""
prior_search_ledger: List[str] = []
stop_after_one_cycle = True
cycles_per_slice = 1
synthesize_only = False
fast_wrap_up = False
standalone_critique = False
request_carbon_next = "none"
requested_carbon_brief = ""
max_session_cycles = 14
session_deadline_epoch = 0.0
remaining_active_seconds_in: Optional[float] = None
last_meta_epoch = 0.0
wrapup_reserve_min = 12.0
min_cycle_margin_min = 38.0
prior_recent_cycles: List[dict] = []
prior_meta_history: List[dict] = []
prior_requested_pdfs: List[str] = []
pass_durations_min_in: List[float] = []
queued_ladder_steps_in: List[str] = []
foundational_ladder_in: List[dict] = []
active_conjecture_in: Dict[str, Any] = {}
last_prior_art_audited_cycle_in = 0
pending_prior_art_notes_in: List[str] = []
last_campaign_referee_cycle_in = 0
drift_referee_strikes_in = 0
method_prior_idx_in = 0
today = datetime.now().strftime("%Y-%m-%d")
session_stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
start_sha = "untracked"
primary_foundation = "classical"
spine_archetype = "axiomatic_framework"
low_quota_policy = "wrap_up"
_workflow_log_lines: List[str] = []


def wlog(msg: str) -> None:
    """Record verbose workflow telemetry into `.workflow_last_cycle.log` and call `log()` cleanly."""
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    _workflow_log_lines.append(line)
    try:
        workflow_log_path.parent.mkdir(parents=True, exist_ok=True)
        with workflow_log_path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(line + "\n")
    except Exception:
        pass
    try:
        log(msg)
    except Exception:
        pass


def check_track_required(raw_track_str: str, repo_root: Optional[Path] = None) -> Optional[List[str]]:
    """Reject empty `track=""` before lock creation whenever `auto_notes/tracks/*` has named tracks (including hybrid root+tracks repos)."""
    cleaned = str(raw_track_str or "").strip().lower()
    if cleaned in ("root", "default", "main"):
        return None
    if cleaned:
        return None
    root = (repo_root or Path.cwd()).resolve()
    tracks_dir = root / "auto_notes" / "tracks"
    if not tracks_dir.is_dir():
        return None
    found = sorted(d.name for d in tracks_dir.iterdir() if d.is_dir() and not d.name.startswith("."))
    if not found:
        return None
    if (root / "RESEARCH_STATE.md").is_file():
        return ["root"] + found
    return found


def compute_dynamic_margin(
    pass_durations_min: Iterable[float],
    curr_strategy: str,
    total_sess_min: float,
    unaudited_delta_passes: int = 0,
) -> float:
    """Rolling dynamic cycle margin: `median(last_4_passes) + est_wrapup_min` (`W4-3`)."""
    valid = [float(x) for x in (pass_durations_min or []) if isinstance(x, (int, float)) and 2.0 <= float(x) <= 180.0]
    if valid:
        est_next = float(statistics.median(valid[-4:]))
    else:
        est_next = 38.0 if str(curr_strategy or "tournament").lower() == "tournament" else 22.0
    est_wrapup = 11.0 if int(unaudited_delta_passes or 0) >= 2 else 5.0
    raw_margin = est_next + est_wrapup
    if total_sess_min < 45.0:
        return round(min(raw_margin, max(10.0, total_sess_min * 0.25)), 1)
    return round(min(max(raw_margin, 18.0), 85.0), 1)


def enforce_active_direction_atomicity(raw_dir: str, max_words: int = 120) -> Tuple[str, List[str]]:
    """Scope multi-clause `(1)... (2)...` task lists or `> 120`-word `active_direction` strings to 1 atomic question without shredding inline `(1)`/`(2)` math refs."""
    txt = re.sub(r"\s+", " ", str(raw_dir or "")).strip()
    if not txt:
        return txt, []
    # Split ONLY genuine list-initiating `(1) ... (2) ...` task items, never inline "condition (1) implies condition (2)"!
    m_list = re.search(
        r"(?:^|[:;\n]\s*)\(1\)\s+.+?(?:[.?!;\n]\s+)\(2\)\s+",
        txt,
    )
    if m_list:
        m_start = re.search(r"(?:^|(?<=[:;\n]\s))\(1\)\s+", txt)
        if m_start:
            prefix = txt[: m_start.start()].strip(" :;-—")
            body = txt[m_start.start() :]
            raw_items = re.split(r"(?:^|(?<=[.?!;\n]\s))\(\d+\)\s+", body)
            tasks = [p.strip(" ;.") for p in raw_items if p.strip()]
            if len(tasks) >= 2:
                first_task = f"{prefix}: {tasks[0]}" if (prefix and len(prefix.split()) <= 25) else tasks[0]
                first_words = first_task.split()
                if len(first_words) > max_words:
                    first_task = " ".join(first_words[:max_words]).rstrip(" ,;:") + "..."
                return first_task, tasks[1:]
    words = txt.split()
    if len(words) <= max_words:
        return txt, []
    sents = re.split(r"(?<=[.?!])\s+", txt)
    head_parts: List[str] = []
    tail_parts: List[str] = []
    used = 0
    for s in sents:
        sw = len(s.split())
        if head_parts and used + sw > max_words:
            tail_parts.append(s)
        else:
            head_parts.append(s)
            used += sw
    head = " ".join(head_parts).strip()
    if len(head.split()) > max_words:
        head = " ".join(head.split()[:max_words]).rstrip(" ,;:") + "..."
    queued = [" ".join(tail_parts).strip()] if tail_parts else []
    return head, queued


def build_thin_return_payload(
    base_payload: Dict[str, Any],
    max_bytes: int = 1200,
    include_carbon_block: bool = False,
) -> Dict[str, Any]:
    """Build a compact `<= 1,200`-byte `run_workflow` return payload with `< 80` B `thin_next_args` while NEVER dropping `note_path`."""
    out = dict(base_payload)
    if include_carbon_block:
        return out
    encoded = json.dumps(out, ensure_ascii=False).encode("utf-8")
    if len(encoded) <= max_bytes:
        return out
    for field_name in ("meta_update", "charter_refutation_alert", "chat_update"):
        if field_name in out and isinstance(out[field_name], str) and out[field_name]:
            while len(json.dumps(out, ensure_ascii=False).encode("utf-8")) > max_bytes and len(out[field_name]) > 24:
                cut = max(20, int(len(out[field_name]) * 0.72))
                out[field_name] = out[field_name][:cut].rstrip() + "..."
            if len(json.dumps(out, ensure_ascii=False).encode("utf-8")) <= max_bytes:
                return out
    # Drop only optional non-essential keys (NEVER drop `note_path` or `thin_next_args`!)
    for opt_k in ("uncommitted_mp_files", "meta_update", "charter_refutation_alert"):
        if opt_k in out and len(json.dumps(out, ensure_ascii=False).encode("utf-8")) > max_bytes:
            out.pop(opt_k, None)
    if "chat_update" in out and isinstance(out["chat_update"], str) and len(json.dumps(out, ensure_ascii=False).encode("utf-8")) > max_bytes:
        out["chat_update"] = ""
    return out


def hydrate_session_args(
    raw_args: Dict[str, Any],
    saved: Dict[str, Any],
) -> Tuple[Dict[str, Any], bool]:
    """Hydrate `.session_state.json` authoritatively on disk while honoring explicit delta overrides (`U1`, `U27.2`)."""
    eff = dict(raw_args or {})
    req_sid = str(eff.get("session_id") or "").strip()
    saved_sid = str(saved.get("session_id") or "").strip()
    resume_flag = bool(eff.get("resume_session", False))
    is_cont = False
    if saved:
        if resume_flag:
            is_cont = True
        elif req_sid and req_sid == saved_sid:
            is_cont = True
        elif not req_sid and (
            eff.get("session_deadline_epoch") is not None
            or bool(eff.get("synthesize_only", False))
            or bool(eff.get("fast_wrap_up", False))
            or bool(eff.get("carbon_draft_path"))
        ):
            is_cont = True

    if is_cont:
        for k in CONTINUATION_KEYS:
            if eff.get(k) is None and saved.get(k) is not None:
                eff[k] = saved[k]
        # Backward-compat alias between `working_spine_consolidated` and `opening_spine_locked`
        if eff.get("working_spine_consolidated") is None and saved.get("opening_spine_locked") is not None:
            eff["working_spine_consolidated"] = bool(saved["opening_spine_locked"])
        if eff.get("opening_spine_locked") is None and eff.get("working_spine_consolidated") is not None:
            eff["opening_spine_locked"] = bool(eff["working_spine_consolidated"])
        # Active-runtime clock hydration (`B3` v0.5.1): never expire deadline during 5h/25h quota pauses!
        now_h = time.time()
        saved_rem_sec = eff.get("remaining_active_seconds")
        if saved_rem_sec is not None:
            try:
                rem_s = max(60.0, float(saved_rem_sec))
                eff["session_deadline_epoch"] = now_h + rem_s
            except Exception:
                pass
        # Delta time / Carbon extensions on thin resume calls (`U27.2`)
        add_min = float(eff.get("add_minutes") or 0.0)
        if add_min > 0.0:
            base_dl = float(eff.get("session_deadline_epoch") or now_h)
            eff["session_deadline_epoch"] = max(base_dl, now_h) + add_min * 60.0
            if eff.get("remaining_active_seconds") is not None:
                eff["remaining_active_seconds"] = max(60.0, float(eff["remaining_active_seconds"])) + add_min * 60.0
            base_total = float(eff.get("total_session_minutes") or eff.get("duration_minutes") or 240.0)
            eff["total_session_minutes"] = base_total + add_min
            eff["duration_minutes"] = base_total + add_min
        add_cb = int(eff.get("add_carbon_budget") or 0)
        if add_cb > 0:
            eff["carbon_budget_remaining"] = max(0, int(eff.get("carbon_budget_remaining") or 0)) + add_cb
    # Override U32 normalization: 1-cycle thin-pointer slicing is default unless explicitly opted out
    raw_cps = eff.get("cycles_per_slice")
    explicit_multi = (
        (raw_cps is not None and int(raw_cps) > 1)
        or (eff.get("single_cycle") is False)
        or (eff.get("stop_after_one_cycle") is False)
    )
    if explicit_multi:
        eff["stop_after_one_cycle"] = False
        eff["cycles_per_slice"] = (
            max(2, int(raw_cps))
            if (raw_cps is not None and int(raw_cps) > 1)
            else 999
        )
    else:
        eff["stop_after_one_cycle"] = True
        eff["cycles_per_slice"] = 1
    return eff, is_cont


def save_session_state(state_dict: dict) -> None:
    try:
        payload = {"saved_at": time.time(), **state_dict}
        session_state_path.parent.mkdir(parents=True, exist_ok=True)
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


def _init_runtime_context(raw_args: Optional[Dict[str, Any]] = None) -> None:
    """Resolve all track paths, hydrate `.session_state.json`, and configure timing/settings cleanly."""
    global raw_track, track, track_label, track_root, track_charter_path
    global state_path, results_path, brief_path, backlog_path, concept_guide_path
    global notes_dir, briefs_dir, checks_dir, audit_ledger_path, referee_audit_path
    global companion_parking_path, workflow_log_path, session_state_path, lock_path
    global git_diff_scope, commit_prefix, repo_root_resolved, repo_root_posix
    global allow_init, cwd_guard_failed, track_required_list
    global eff_args, saved_state, is_continuation, start_time, session_id
    global detected_max_cycle, cycle_offset, session_start_cycle_offset
    global detected_max_carbon, carbon_seq, duration_minutes, total_session_minutes
    global mode, strategy, direction, active_direction_in, active_mode_in
    global start_context, meta_interval_minutes, meta_interval_cycles
    global carbon_budget_remaining, already_escalated_nodes, already_escalated_lower
    global adaptive_tournament_cycles, adaptive_burst_active, active_strategy
    global cycles_since_meta, regular_cycles_this_session, verified_passes_this_session
    global attempted_passes_this_session, notes_since_last_unify, force_inprocess_unify_next
    global working_spine_consolidated, opening_spine_locked
    global incoming_carbon_draft_path, incoming_carbon_draft_meta
    global incoming_regular_draft_path, incoming_regular_draft_meta
    global next_cycle_focal_tension_in, last_macro_direction_in, prior_search_ledger
    global stop_after_one_cycle, cycles_per_slice, synthesize_only, fast_wrap_up
    global standalone_critique, request_carbon_next, requested_carbon_brief
    global max_session_cycles, session_deadline_epoch, remaining_active_seconds_in, last_meta_epoch
    global wrapup_reserve_min, min_cycle_margin_min, prior_recent_cycles
    global prior_meta_history, prior_requested_pdfs, pass_durations_min_in
    global queued_ladder_steps_in, foundational_ladder_in, active_conjecture_in
    global last_prior_art_audited_cycle_in, pending_prior_art_notes_in
    global last_campaign_referee_cycle_in, drift_referee_strikes_in, method_prior_idx_in
    global today, session_stamp, start_sha, primary_foundation, spine_archetype, low_quota_policy

    in_args = dict(raw_args if raw_args is not None else args)
    repo_root_resolved = Path.cwd().resolve()
    repo_root_posix = str(repo_root_resolved).replace("\\", "/")

    raw_track = str(in_args.get("track", "")).strip().lower()
    track_required_list = check_track_required(raw_track, repo_root_resolved)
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
        concept_guide_path = f"{track_root}/CONCEPT_GUIDE.md"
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
        concept_guide_path = "CONCEPT_GUIDE.md"
        notes_dir = "auto_notes"
        briefs_dir = "auto_notes/briefs"
        git_diff_scope = (
            " -- . ':(exclude)auto_notes/tracks'"
            if Path("auto_notes/tracks").exists()
            else ""
        )
        commit_prefix = "research(cycle-{cycle})"

    checks_dir = f"{notes_dir}/checks"
    meta_artifact_base = track_root if track else notes_dir
    audit_ledger_path = f"{meta_artifact_base}/AUDIT_LEDGER.tsv"
    referee_audit_path = f"{meta_artifact_base}/REFEREE_AUDIT.md"
    companion_parking_path = f"{meta_artifact_base}/COMPANION_PARKING.md"
    workflow_log_path = Path(notes_dir) / ".workflow_last_cycle.log"
    session_state_path = Path(notes_dir) / ".session_state.json"
    lock_path = Path(notes_dir) / ".running.lock"

    allow_init = bool(in_args.get("allow_init", False))
    looks_like_project_repo = any(
        (repo_root_resolved / marker).exists()
        for marker in (".git", "PROJECT_CHARTER.md", "auto_notes", "references", "RESEARCH_STATE.md")
    )
    cwd_guard_failed = not (looks_like_project_repo or allow_init)
    if not cwd_guard_failed and track_required_list is None:
        Path(notes_dir).mkdir(parents=True, exist_ok=True)
        Path(briefs_dir).mkdir(parents=True, exist_ok=True)
        Path(checks_dir).mkdir(parents=True, exist_ok=True)
        Path("references").mkdir(parents=True, exist_ok=True)

    saved_state = {}
    if session_state_path.is_file() and not bool(in_args.get("fresh_session", False)):
        try:
            cand = json.loads(session_state_path.read_text(encoding="utf-8"))
            if isinstance(cand, dict):
                age_sec = time.time() - float(cand.get("saved_at", 0.0))
                has_live_draft = bool(
                    (cand.get("carbon_draft_path") and Path(str(cand["carbon_draft_path"])).is_file())
                    or (cand.get("pending_regular_draft_path") and Path(str(cand["pending_regular_draft_path"])).is_file())
                )
                if age_sec < SESSION_STATE_TTL_SEC or has_live_draft:
                    saved_state = cand
                else:
                    # Even past 7-day TTL, carry over persistent audit/ladder state cleanly (`B3`)
                    carry: Dict[str, Any] = {}
                    for persist_k in ("pending_prior_art_notes", "foundational_ladder", "active_conjecture"):
                        if cand.get(persist_k):
                            carry[persist_k] = cand[persist_k]
                    if carry:
                        saved_state = carry
        except Exception:
            saved_state = {}

    eff_args, is_continuation = hydrate_session_args(in_args, saved_state)
    start_time = time.time()
    session_id = (
        str(eff_args.get("session_id") or "").strip()
        or f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.getpid()}"
    )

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

    direction = str(
        eff_args.get("direction")
        or "Pick the highest-leverage open frontier in RESEARCH_STATE.md / IDEA_BACKLOG.md"
    ).strip()
    raw_active_dir = str(eff_args.get("active_direction") or "").strip() or direction
    queued_ladder_steps_in = [
        str(x).strip()
        for x in (eff_args.get("queued_ladder_steps") or [])
        if str(x).strip()
    ]
    atomic_dir, extra_queued = enforce_active_direction_atomicity(raw_active_dir, max_words=120)
    active_direction_in = atomic_dir or raw_active_dir
    if extra_queued:
        existing_q_low = {q.lower() for q in queued_ladder_steps_in}
        for q_step in extra_queued:
            if q_step.lower() not in existing_q_low:
                queued_ladder_steps_in.append(q_step)
                existing_q_low.add(q_step.lower())

    active_mode_in = str(eff_args.get("active_mode") or "").strip().lower()
    if active_mode_in not in VALID_MODES:
        active_mode_in = mode

    start_context = str(eff_args.get("start_context") or "").strip()[:2000]
    meta_interval_minutes = max(60.0, float(eff_args.get("meta_interval_minutes") or 180.0))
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
        0,
        int(raw_regular_in) if raw_regular_in is not None else max(0, cycle_offset - session_start_cycle_offset),
    )
    verified_passes_this_session = max(
        0,
        int(eff_args.get("verified_passes_this_session") or 0),
    )
    attempted_passes_this_session = max(
        verified_passes_this_session,
        int(eff_args.get("attempted_passes_this_session") or verified_passes_this_session),
    )
    notes_since_last_unify = max(0, int(eff_args.get("notes_since_last_unify") or 0))
    force_inprocess_unify_next = bool(eff_args.get("force_inprocess_unify_next", False))
    working_spine_consolidated = bool(
        eff_args.get(
            "working_spine_consolidated",
            eff_args.get("opening_spine_locked", False),
        )
    )
    opening_spine_locked = working_spine_consolidated
    incoming_carbon_draft_path = (
        str(eff_args.get("carbon_draft_path") or "").strip().replace("\\", "/")
    )
    incoming_carbon_draft_meta = (
        eff_args.get("carbon_draft_meta")
        if isinstance(eff_args.get("carbon_draft_meta"), dict)
        else {}
    )
    incoming_regular_draft_path = (
        str(eff_args.get("pending_regular_draft_path") or "").strip().replace("\\", "/")
    )
    incoming_regular_draft_meta = (
        eff_args.get("pending_regular_draft_meta")
        if isinstance(eff_args.get("pending_regular_draft_meta"), dict)
        else {}
    )

    # Preserve `next_cycle_focal_tension` unless caller explicitly passed a NEW `active_direction` steer (`L343`)
    explicit_dir_passed = bool(str(in_args.get("active_direction") or "").strip())
    saved_last_macro_dir = str(eff_args.get("last_macro_direction") or "").strip()
    raw_next_focal_in = str(eff_args.get("next_cycle_focal_tension") or "").strip()
    if explicit_dir_passed and saved_last_macro_dir and saved_last_macro_dir != active_direction_in:
        next_cycle_focal_tension_in = ""
    else:
        next_cycle_focal_tension_in = raw_next_focal_in
    last_macro_direction_in = active_direction_in

    prior_search_ledger = [
        str(x).strip()
        for x in (eff_args.get("session_search_ledger") or [])
        if str(x).strip()
    ]

    # Override on U32: keep 1-cycle thin-pointer slicing as DEFAULT (`cycles_per_slice=1`, `stop_after_one_cycle=True`),
    # supporting multi-cycle in-process slices only as explicit opt-in (`cycles_per_slice > 1` or `single_cycle=False` / `stop_after_one_cycle=False`)
    raw_cps = eff_args.get("cycles_per_slice")
    if raw_cps is not None:
        cycles_per_slice = max(1, int(raw_cps))
        stop_after_one_cycle = cycles_per_slice == 1
    elif "single_cycle" in eff_args and eff_args["single_cycle"] is not None:
        stop_after_one_cycle = bool(eff_args["single_cycle"])
        cycles_per_slice = 1 if stop_after_one_cycle else 999
    else:
        stop_after_one_cycle = bool(eff_args.get("stop_after_one_cycle", True))
        cycles_per_slice = 1 if stop_after_one_cycle else 999

    synthesize_only = bool(eff_args.get("synthesize_only", False))
    fast_wrap_up = bool(eff_args.get("fast_wrap_up", False))
    if fast_wrap_up:
        synthesize_only = True
    standalone_critique = bool(eff_args.get("standalone_critique", False))
    raw_rcn = in_args.get("request_carbon_next")
    if raw_rcn is True:
        request_carbon_next = "proof_crux"
    else:
        request_carbon_next = str(raw_rcn or "none").strip().lower()
        if request_carbon_next == "true":
            request_carbon_next = "proof_crux"
        elif request_carbon_next not in ("none", "proof_crux", "concept_unify"):
            request_carbon_next = "none"
    requested_carbon_brief = str(in_args.get("carbon_brief") or "").strip()

    default_session_cap = max(1, min(48, int(total_session_minutes / 20) + 2))
    if eff_args.get("max_session_cycles") is not None:
        max_session_cycles = max(1, int(eff_args["max_session_cycles"]))
    elif eff_args.get("max_total_cycles") is not None or eff_args.get("max_cycles") is not None:
        requested_cap = max(
            1,
            int(
                eff_args.get("max_total_cycles")
                if eff_args.get("max_total_cycles") is not None
                else eff_args.get("max_cycles")
            ),
        )
        if requested_cap <= session_start_cycle_offset:
            max_session_cycles = requested_cap
        else:
            max_session_cycles = max(1, requested_cap - session_start_cycle_offset)
    else:
        max_session_cycles = default_session_cap

    raw_rem_active = eff_args.get("remaining_active_seconds")
    remaining_active_seconds_in = (
        max(60.0, float(raw_rem_active))
        if (raw_rem_active is not None and is_continuation)
        else None
    )
    if remaining_active_seconds_in is not None:
        session_deadline_epoch = start_time + remaining_active_seconds_in
    else:
        session_deadline_epoch = float(
            eff_args.get("session_deadline_epoch") or (start_time + duration_minutes * 60.0)
        )
    last_meta_epoch = float(eff_args.get("last_meta_epoch") or start_time)

    prior_recent_cycles = list(eff_args.get("recent_cycles") or [])
    prior_meta_history = list(eff_args.get("meta_history") or [])
    prior_requested_pdfs = list(eff_args.get("requested_pdfs") or [])
    pass_durations_min_in = [
        float(x) for x in (eff_args.get("pass_durations_min") or [])
        if isinstance(x, (int, float))
    ]
    foundational_ladder_in = list(eff_args.get("foundational_ladder") or [])
    active_conjecture_in = (
        dict(eff_args.get("active_conjecture"))
        if isinstance(eff_args.get("active_conjecture"), dict)
        else {}
    )
    last_prior_art_audited_cycle_in = max(
        0, int(eff_args.get("last_prior_art_audited_cycle") or 0)
    )
    pending_prior_art_notes_in = [
        str(x).strip()
        for x in (eff_args.get("pending_prior_art_notes") or [])
        if str(x).strip()
    ]
    raw_last_cr = eff_args.get("last_campaign_referee_cycle")
    last_campaign_referee_cycle_in = (
        max(0, int(raw_last_cr))
        if raw_last_cr is not None
        else session_start_cycle_offset
    )
    drift_referee_strikes_in = max(0, int(eff_args.get("drift_referee_strikes") or 0))
    method_prior_idx_in = max(0, int(eff_args.get("method_prior_idx") or 0))

    unaudited_now = max(0, verified_passes_this_session - max(0, last_prior_art_audited_cycle_in - session_start_cycle_offset))
    wrapup_reserve_min = 11.0 if unaudited_now >= 2 else 5.0
    min_cycle_margin_min = compute_dynamic_margin(
        pass_durations_min_in, active_strategy, total_session_minutes, unaudited_now
    )

    today = datetime.now().strftime("%Y-%m-%d")
    session_stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    start_sha = str(eff_args.get("session_start_sha") or "").strip() or get_git_head()
    primary_foundation = resolve_primary_foundation()
    spine_archetype = resolve_spine_archetype()
    low_quota_policy = resolve_low_quota_policy()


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


# `start_sha` initialized inside `_init_runtime_context()`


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
    """Explicit MP track-artifact git staging allowlist (`W4-21c`)."""
    p = rel_posix.strip().replace("\\", "/").lstrip("./")
    if not p or p.startswith("../") or "/../" in p:
        return False
    parts = p.split("/")
    name = parts[-1]
    low = p.lower()
    if (
        name.startswith("_draft_")
        or name in (".running.lock", ".session_state.json", ".workflow_last_cycle.log")
        or name.startswith("_tmp_")
        or name.startswith("tmp_")
        or name.startswith(".carbon_brief_")
    ):
        return False
    if "__pycache__" in parts:
        return False
    if low.startswith("references/arxiv_tex/"):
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
        # Strict allowlist for named track artifacts
        track_top_allowed = {
            f"{track_root}/TRACK_CHARTER.md",
            f"{track_root}/RESEARCH_STATE.md",
            f"{track_root}/RESULTS.tsv",
            f"{track_root}/AUDIT_LEDGER.tsv",
            f"{track_root}/REFEREE_AUDIT.md",
            f"{track_root}/COMPANION_PARKING.md",
            f"{track_root}/SESSION_BRIEF.md",
            f"{track_root}/IDEA_BACKLOG.md",
            f"{track_root}/CONCEPT_GUIDE.md",
            f"{track_root}/CONCEPT_GUIDE_ARCHIVE.md",
        }
        notes_prefix = f"{notes_dir}/"
        briefs_prefix = f"{briefs_dir}/"
        checks_prefix = f"{checks_dir}/"
        legacy_checks_prefix = f"{track_root}/checks/"
        if p in track_top_allowed:
            allowed = True
        elif (
            (p.startswith(checks_prefix) and "/" not in p[len(checks_prefix) :])
            or (p.startswith(legacy_checks_prefix) and "/" not in p[len(legacy_checks_prefix) :])
        ):
            allowed = name == "testbed.py" or (name.startswith("verify_") and ext == ".py")
        elif p.startswith(briefs_prefix) and "/" not in p[len(briefs_prefix) :] and ext == ".md":
            allowed = True
        elif p.startswith(notes_prefix) and "/" not in p[len(notes_prefix) :]:
            allowed = ext == ".md" or name == "AUDIT_LEDGER.tsv"
    else:
        root_top_allowed = {
            "RESEARCH_STATE.md",
            "RESULTS.tsv",
            "AUDIT_LEDGER.tsv",
            "REFEREE_AUDIT.md",
            "COMPANION_PARKING.md",
            "SESSION_BRIEF.md",
            "IDEA_BACKLOG.md",
            "CONCEPT_GUIDE.md",
            "CONCEPT_GUIDE_ARCHIVE.md",
        }
        if p in root_top_allowed:
            allowed = True
        elif p.startswith("auto_notes/tracks/"):
            allowed = False
        elif p.startswith("auto_notes/checks/") and "/" not in p[len("auto_notes/checks/") :]:
            allowed = name == "testbed.py" or (name.startswith("verify_") and ext == ".py")
        elif p.startswith("auto_notes/briefs/") and "/" not in p[len("auto_notes/briefs/") :] and ext == ".md":
            allowed = True
        elif p.startswith("auto_notes/") and "/" not in p[len("auto_notes/") :]:
            allowed = ext == ".md" or name == "AUDIT_LEDGER.tsv"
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
        expects_dir = raw_path_part.strip().endswith("/")
        for base in (md_dir.parent, md_dir.parent.parent, repo_root):
            alt = base / clean_rel
            if (alt.is_dir() if expects_dir else alt.is_file()):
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


def ensure_arxiv_tex_gitignored(repo_root: Optional[Path] = None) -> None:
    """Keep persistent `references/arxiv_tex/` untracked without modifying user `.gitignore` (`W4-5.4`)."""
    root = (repo_root or repo_root_resolved).resolve()
    entry = "references/arxiv_tex/"
    git_info_dir = root / ".git" / "info"
    target = git_info_dir / "exclude" if git_info_dir.is_dir() else (root / ".gitignore")
    try:
        existing = target.read_text(encoding="utf-8", errors="replace") if target.is_file() else ""
        if entry in existing.splitlines():
            return
        prefix = existing.rstrip() + ("\n" if existing.strip() else "")
        with target.open("w", encoding="utf-8", newline="\n") as f:
            f.write(prefix + entry + "\n")
    except Exception:
        pass


def cleanup_tmp_checks(
    include_orphaned_drafts: bool = False,
    preserve_paths: Optional[Set[Path]] = None,
    clean_pycache_tmp: bool = True,
) -> int:
    removed = 0
    preserved = {p.resolve() for p in (preserve_paths or set())}
    for scan_dir in (Path(checks_dir), Path(notes_dir)):
        if not scan_dir.is_dir():
            continue
        for item in list(scan_dir.iterdir()):
            if item.name in ("testbed.py", "manuscript_staging"):
                continue
            if "manuscript_staging" in item.parts:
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
    if clean_pycache_tmp:
        for pyc_dir in (Path(checks_dir) / "__pycache__", Path(notes_dir) / "__pycache__"):
            if not pyc_dir.is_dir():
                continue
            for item in list(pyc_dir.iterdir()):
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
                if item.is_file() and (
                    item.name.startswith("_draft_")
                    or item.name.startswith(".carbon_brief_")
                ):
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
        wlog(f"Sanitized {rewritten_total} non-portable Markdown link(s) before commit")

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
            wlog(f"Committed ({sha}): {commit_msg} [{len(files)} file(s)]")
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


# `primary_foundation` initialized inside `_init_runtime_context()`


def parse_spine_archetype_file(charter_file: Path) -> Optional[str]:
    """Parse optional `Spine archetype: axiomatic_framework | concrete_object_program` from Charter §2 (`B6`)."""
    if not charter_file.is_file():
        return None
    try:
        txt = charter_file.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    m = re.search(
        r"spine\s+archetype\s*[:\*`\s]+(axiomatic[_ -]?framework|concrete[_ -]?object[_ -]?program|inherit)\b",
        txt,
        flags=re.IGNORECASE,
    )
    if not m:
        return None
    val = re.sub(r"[\s-]+", "_", m.group(1).strip().lower())
    if val in ("axiomatic_framework", "concrete_object_program", "inherit"):
        return val
    return None


def resolve_spine_archetype() -> str:
    """Resolve `axiomatic_framework` vs. `concrete_object_program` from Charter §2 (or infer cleanly from Charter §1)."""
    arg_arch = re.sub(r"[\s-]+", "_", str(eff_args.get("spine_archetype") or "").strip().lower())
    if arg_arch in ("axiomatic_framework", "concrete_object_program"):
        return arg_arch
    for c_path in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
        parsed = parse_spine_archetype_file(c_path)
        if parsed in ("axiomatic_framework", "concrete_object_program"):
            return parsed
    # Heuristic fallback from Charter §1 when omitted
    for c_path in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
        if not c_path.is_file():
            continue
        try:
            low = c_path.read_text(encoding="utf-8", errors="replace")[:3500].lower()
            if re.search(r"\b(?:axiomatis|axiomatiz|axiom\s+list|characteris\w+\s+the\s+class|reconstruct\w+\s+axiom)\b", low):
                return "axiomatic_framework"
            if re.search(r"\b(?:klein[- ]?gordon|weyl\s+net|concrete\s+model|specific\s+monad|fixed\s+classical\s+input|spacetime\s+net|process\s+matrix|valuation\s+monad)\b", low):
                return "concrete_object_program"
        except Exception:
            pass
    return "axiomatic_framework"


def init_default_foundational_ladder(archetype: str = "axiomatic_framework") -> List[Dict[str, str]]:
    """Build the 4-stage `foundational_ladder` wiring Stage-1 Definition & Morphism Genesis through Stage-4 Stop (`B4`)."""
    s1_goal = (
        "Calibrate BOTH objects AND morphisms/products on the Same-Input Classical Baseline: compare 2-3 candidate "
        "definitions against Two-Sided Prototypes (Side A rank->=2 inhabitant + Side B morphisms/products/scaling) in "
        "checks/testbed.py, and prove 1 Collapse/Separation theorem eliminating naive variants before theorem-hunting."
        if archetype == "axiomatic_framework"
        else "Pin down the Fixed Classical Input, Canonical Construction/Functor, and Naturality/Morphisms on Two-Sided "
        "Prototypes in checks/testbed.py (ZERO post-hoc axiom wrappers!), proving 1 initial Collapse or Separation boundary."
    )
    return [
        {"stage": "Stage 1: definition_and_morphism_genesis", "status": "open", "goal": s1_goal},
        {
            "stage": "Stage 2: necessity_and_classical_iff_reduction",
            "status": "open",
            "goal": "Prove operational/domain necessity from framework-free desiderata and an exact all-cardinality iff classical-reduction boundary.",
        },
        {
            "stage": "Stage 3: core_bridge_or_obstruction",
            "status": "open",
            "goal": "Prove the main classical-in -> classical-out theorem or forced-nonclassical obstruction plus binary/monoidal product behavior.",
        },
        {
            "stage": "Stage 4: subtractive_unification_and_stop",
            "status": "open",
            "goal": "Factor repeated proofs into ONE engine lemma, sync CONCEPT_GUIDE.md §1, retire superseded rows to §5, and call STOP_EARLY.",
        },
    ]


def extract_active_working_spine(state_md: str) -> str:
    """Extract normalized text of `RESEARCH_STATE.md` §1 `Active Working Spine` for Spine-Mutation Lock checks."""
    cleaned = re.sub(r"<!--[\s\S]*?-->", "", str(state_md or ""))
    sec1 = re.split(r"^##\s+2\.", cleaned, maxsplit=1, flags=re.MULTILINE)[0]
    m_spine = re.search(
        r"^###\s+(?:Active\s+Working\s+Spine|Canonical\s+Paper\s+Definition\s+Spine)\b[^\r\n]*\r?\n([\s\S]*?)(?=^#{2,3}\s+|^\|[^\r\n]*\||\Z)",
        sec1,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    if not m_spine:
        return ""
    return re.sub(r"\s+", " ", m_spine.group(1)).strip()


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


# `low_quota_policy` initialized inside `_init_runtime_context()`


def _extract_charter_sec6_text(charter_file: Path) -> str:
    if not charter_file.is_file():
        return ""
    try:
        raw = re.sub(r"<!--[\s\S]*?-->", "", charter_file.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""
    in_sec6 = False
    out: List[str] = []
    for ln in raw.splitlines():
        s = ln.strip()
        if s.startswith("## "):
            in_sec6 = bool(re.match(r"^##\s+6\.", s)) or ("standing user steers" in s.lower())
            continue
        if in_sec6:
            out.append(ln)
    return "\n".join(out).strip()


def detect_stale_spine_vs_charter() -> Tuple[bool, str]:
    """Detect whether Charter §6 or `CONCEPT_GUIDE.md` was modified after `RESEARCH_STATE.md` (`U19.2`)."""
    sp = Path(state_path)
    if not sp.is_file():
        return False, ""
    try:
        st_mtime = sp.stat().st_mtime
    except Exception:
        return False, ""
    stale_sources: List[str] = []
    for p_str in ([track_charter_path] if track_charter_path else []) + [
        "PROJECT_CHARTER.md",
        concept_guide_path,
    ]:
        cand = Path(p_str)
        if not cand.is_file():
            continue
        try:
            if cand.stat().st_mtime > st_mtime + 60.0:
                if cand.name.endswith("CHARTER.md"):
                    sec6 = _extract_charter_sec6_text(cand)
                    if sec6 and not re.match(r"^[-*\s]*\*\(Mid-run user", sec6):
                        stale_sources.append(p_str)
                else:
                    stale_sources.append(p_str)
        except Exception:
            pass
    if stale_sources:
        return True, (
            f"Stale working spine warning: {', '.join(stale_sources)} modified after `{state_path}` — "
            "align Cycle 1 with the latest Charter §6 directive and sync §1!"
        )
    return False, ""


_RETIREMENT_STOPWORDS = {
    "the", "and", "for", "with", "from", "into", "over", "via", "under", "that", "this",
    "all", "any", "non", "one", "two", "three", "old", "new", "bare", "pure", "full",
    "open", "closed", "finite", "infinite", "classical", "local", "global", "general",
    "theorem", "lemma", "proposition", "corollary", "definition", "spine", "model", "models",
    "axiom", "axioms", "clause", "clauses", "pass", "cycle", "note", "notes", "paper",
    "space", "spaces", "map", "maps", "set", "sets", "net", "nets", "box", "sub", "order",
    "orders", "cone", "cones", "frame", "frames", "locale", "locales", "localic", "causal",
    "point", "points", "proof", "result", "results", "wrapper", "list", "formulation",
    "structure", "category", "functor", "monad", "poset", "lattice", "algebra", "dual",
    "duality", "obstruction", "collapse", "reduction", "bridge", "boundary", "witness",
    "verified", "provisional", "active", "working", "core", "layer", "tier", "stage",
}


def extract_state_active_identifiers(state_md: str) -> Set[str]:
    """Snapshot pre-cycle `RESEARCH_STATE.md` §1–§2 specific identifiers (stop-word filtered) to validate genuine retirements (`W4-1`, v0.5.1)."""
    cleaned = re.sub(r"<!--[\s\S]*?-->", "", str(state_md or ""))
    sec12 = re.split(r"^##\s+3\.", cleaned, maxsplit=1, flags=re.MULTILINE)[0]
    ids: Set[str] = set()
    # Grab cycle/carbon IDs (`C12`, `Cycle 12`, `carbon-3`), backticked/math symbols, and non-stopword table tokens
    for m in re.finditer(r"\b(?:cycle[-_\s]?\d+|carbon[-_\s]?\d+|c\d+)\b", sec12, flags=re.IGNORECASE):
        ids.add(re.sub(r"[\s_-]+", "", m.group(0).lower()))
    for m in re.finditer(r"`([^`\r\n]{2,60})`", sec12):
        tok = re.sub(r"[^a-z0-9_]+", "", m.group(1).lower())
        if len(tok) >= 2 and tok not in _RETIREMENT_STOPWORDS:
            ids.add(tok)
    for m in re.finditer(r"\$([^$\r\n]{1,40})\$", sec12):
        tok = re.sub(r"[^a-z0-9]+", "", m.group(1).lower())
        if len(tok) >= 2 and tok not in _RETIREMENT_STOPWORDS:
            ids.add(tok)
    for ln in sec12.splitlines():
        s = ln.strip()
        if s.startswith("|") and not re.match(r"^\|[\s:-]+\|", s):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if cells and cells[0].lower() not in ("symbol", "node", "clause"):
                for w in re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", cells[0]):
                    wl = w.lower()
                    if wl not in _RETIREMENT_STOPWORDS:
                        ids.add(wl)
    return ids


def validate_retired_formulations(
    raw_retired: Any, pre_cycle_identifiers: Optional[Set[str]] = None
) -> Tuple[List[str], List[str]]:
    """Separate genuine pre-existing retirements from newly proved negative/obstruction sub-claims (`W4-1`, stop-word safe v0.5.1)."""
    cleaned = clean_retired_formulations_list(raw_retired)
    if not pre_cycle_identifiers:
        return cleaned, []
    genuine: List[str] = []
    obstructions: List[str] = []
    for item in cleaned:
        low = item.lower()
        toks = {
            w for w in re.findall(r"[a-z][a-z0-9_]{2,}", low)
            if w not in _RETIREMENT_STOPWORDS
        }
        code_math_toks = {
            re.sub(r"[^a-z0-9_]+", "", m.group(1).lower())
            for m in re.finditer(r"[`$]([^`$\r\n]{1,40})[`$]", item)
            if len(re.sub(r"[^a-z0-9_]+", "", m.group(1).lower())) >= 2
        } - _RETIREMENT_STOPWORDS
        cycle_toks = {
            re.sub(r"[\s_-]+", "", m.group(0).lower())
            for m in re.finditer(r"\b(?:cycle[-_\s]?\d+|carbon[-_\s]?\d+|c\d+)\b", low)
        }
        matched = bool((toks | code_math_toks | cycle_toks) & pre_cycle_identifiers)
        if matched:
            genuine.append(item)
        else:
            obstructions.append(item)
    return genuine, obstructions


def update_unify_state_after_pass(
    curr_notes_since_unify: int,
    curr_spine_consolidated: bool,
    is_unify_pass: bool,
    rigor_verdict: str,
    clarity_verdict: str,
    kept_note: str,
    genuine_retired_count: int = 0,
) -> Tuple[int, bool]:
    """Deterministic `W4-1` / `B8` unification counter: resets on `VERIFIED` dedicated unify pass with `CRISP` OR `>= 1` genuine retirement."""
    if not str(kept_note or "").strip():
        return curr_notes_since_unify, curr_spine_consolidated
    if is_unify_pass and rigor_verdict == "VERIFIED" and (
        clarity_verdict == "CRISP" or int(genuine_retired_count or 0) >= 1
    ):
        return 0, (curr_spine_consolidated or clarity_verdict == "CRISP")
    return curr_notes_since_unify + 1, curr_spine_consolidated


def should_trigger_late_campaign_carbon_unify(
    carbon_budget_rem: int,
    verified_passes: int,
    remaining_min: float,
    notes_since_unify: int,
) -> bool:
    """Late-Campaign Carbon Unification Harvest (`U30.2`)."""
    return (
        carbon_budget_rem > 0
        and verified_passes >= 4
        and 30.0 <= remaining_min <= 95.0
        and notes_since_unify >= 2
    )


def detect_unsettled_foundations(curr_dir: str) -> bool:
    """Detect whether direction, Charter §6 `[SUPERSEDES]`, or `RESEARCH_STATE.md` §1 flags unsettled foundations (`U4.2`)."""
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
        r"parallel\s+formalisms|"
        r"reopen(?:ed)?\s+(?:working\s+)?spine",
        flags=re.IGNORECASE,
    )
    if UNSETTLED_RE.search(dir_str):
        return True
    # Check Charter §6 for `UNSETTLED_RE` or a newer `[YYYY-MM-DD — SUPERSEDES]` directive BEFORE short-circuiting on §1!
    sp = Path(state_path)
    state_mtime = sp.stat().st_mtime if sp.is_file() else 0.0
    for c_file in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
        if not c_file.is_file():
            continue
        sec6_txt = _extract_charter_sec6_text(c_file)
        if not sec6_txt:
            continue
        if UNSETTLED_RE.search(sec6_txt):
            return True
        if re.search(r"\[(?:\d{4}-\d{2}-\d{2}\s*[—–-]\s*)?SUPERSEDES\b", sec6_txt, flags=re.IGNORECASE):
            if not sp.is_file() or c_file.stat().st_mtime > state_mtime:
                return True
    if sp.is_file():
        try:
            raw_s = re.sub(r"<!--[\s\S]*?-->", "", sp.read_text(encoding="utf-8", errors="replace"))
            sec1 = re.split(r"^##\s+2\.", raw_s, maxsplit=1, flags=re.MULTILINE)[0]
            if "[REOPENED BY CAMPAIGN REFEREE" in sec1.upper():
                return True
            aux_cnt = len(re.findall(r"\[CYCLE-AUXILIARY", sec1, flags=re.IGNORECASE))
            if aux_cnt >= 2:
                return True
            m_spine = re.search(
                r"^###\s+(?:Active\s+Working\s+Spine|Canonical\s+Paper\s+Definition\s+Spine)\b[^\r\n]*\r?\n([\s\S]*?)(?=^#{2,3}\s+|^\|[^\r\n]*\||\Z)",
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
    """Return unvetted working `.tex` paths listed in Charter §3 (including `references/*.tex`, excluding `references/arxiv_tex/` and `[HUMAN-VETTED]`, `U7.2`)."""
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
            raw_cands: List[str] = []
            # 1. Extract explicit Markdown link targets `[label](target.tex)` (supporting `%20` URL encoding)
            for ml in re.finditer(r"\[[^\]]*\]\(([^()\r\n]+\.tex(?:#[^()\r\n]*)?)\)", s, flags=re.IGNORECASE):
                t_raw = urllib.parse.unquote(ml.group(1).split("#", 1)[0].strip()).strip("<>\"'")
                if t_raw:
                    raw_cands.append(t_raw)
            # 2. Strip Markdown `[label](...)` links before scanning plain/backticked `.tex` paths so `[foo.tex](dir/foo.tex)` never adds bogus root `foo.tex`
            s_no_md = re.sub(r"\[[^\]]*\]\([^()\r\n]*\)", " ", s)
            for m in re.finditer(r"`?([A-Za-z0-9_./%' -]+\.tex)`?", s_no_md, flags=re.IGNORECASE):
                t_raw = urllib.parse.unquote(m.group(1).strip())
                if t_raw:
                    raw_cands.append(t_raw)
            for raw_t in raw_cands:
                norm_t = raw_t.replace("\\", "/")
                if not norm_t or norm_t.startswith("<"):
                    continue
                cand = ""
                try:
                    res_p = (c_file.parent / norm_t).resolve()
                    cand = str(res_p.relative_to(repo_root_resolved)).replace("\\", "/")
                except Exception:
                    cand = re.sub(r"^(?:\.\./)+", "", norm_t).lstrip("./")
                if not cand or cand.startswith("<") or "references/arxiv_tex/" in cand.lower():
                    continue
                if cand.lower() not in seen:
                    seen.add(cand.lower())
                    found.append(cand)
    return found[:4]


def has_open_charter_frontiers() -> bool:
    """Honor `[CLOSED]`/`[RESOLVED]`/`[DONE]`/`- [x]` markers in `RESEARCH_STATE.md` §3; fall back to Charter ONLY if `RESEARCH_STATE.md` does not exist (`W4-19a`)."""
    sp = Path(state_path)
    if sp.is_file():
        try:
            raw_s = re.sub(r"<!--[\s\S]*?-->", "", sp.read_text(encoding="utf-8", errors="replace"))
            in_open = False
            saw_open_sec = False
            for ln in raw_s.splitlines():
                s = ln.strip()
                if s.startswith("## "):
                    in_open = bool(re.search(r"^##\s+3\.|open\s+frontiers", s, flags=re.IGNORECASE))
                    if in_open:
                        saw_open_sec = True
                    continue
                if not in_open or not s or s.startswith(">"):
                    continue
                if re.match(r"^[-*]\s*\[[xX]\]\s*", s):
                    continue
                is_bullet = bool(re.match(r"^(?:[-*]|\d+\.)\s+", s))
                body = re.sub(r"^(?:[-*]|\d+\.)\s+", "", s).strip()
                if not body or body.startswith("<"):
                    continue
                if re.search(r"\[(?:CLOSED|RESOLVED|DONE)\b", body, flags=re.IGNORECASE):
                    continue
                norm_low = re.sub(r"^[\*_`\[\(\s]+", "", body).strip().lower()
                if not norm_low or norm_low in ("...", "…"):
                    continue
                if norm_low.startswith(("none", "all closed", "closed", "resolved")):
                    continue
                if is_bullet:
                    return True
            if saw_open_sec:
                return any(is_h for is_h, _ in _parse_open_backlog_entries())
        except Exception:
            pass
        return False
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
            wlog(f"Auto-pushed cleanly to remote ({branch})")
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
                wlog(f"Auto-pushed cleanly to origin/{branch}")
                return True, f"pushed:origin/{branch}"
            err = (proc2.stderr.strip() or proc2.stdout.strip()).replace("\n", " ")
        classified = _classify_push_error(err)
        wlog(f"Auto-push warning (local commits preserved): {classified}")
        return False, classified
    except Exception as exc:
        wlog(f"Auto-push exception (local commits preserved): {exc}")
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


def parse_charter_max_note_bytes(default_bytes: int = 32_000) -> int:
    """Parse optional Charter §6 `<= N KB` working-note cap (`floor=18_000`, `default=32_000`, `B8`)."""
    for c_file in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
        sec6 = _extract_charter_sec6_text(c_file)
        if not sec6:
            continue
        m = re.search(
            r"(?:notes?|working\s+notes?|drafts?)\s*(?:cap|budget|limit|<=|≤|under|below)\s*(?:<=|≤|:)?\s*(\d{2})\s*kb\b",
            sec6,
            flags=re.IGNORECASE,
        )
        if not m:
            m = re.search(r"(?:<=|≤)\s*(\d{2})\s*kb\b", sec6, flags=re.IGNORECASE)
        if m:
            kb = int(m.group(1))
            if 14 <= kb <= 48:
                return max(18_000, kb * 1000)
    return int(default_bytes)


def wrap_overlong_prose_lines(
    md_text: str, max_line_bytes: int = 500, wrap_width: int = 110
) -> Tuple[str, int]:
    """Auto-wrap plain prose lines `> 500` bytes without touching tables, code fences, math blocks, or headings (`W4-2`)."""
    lines = str(md_text or "").splitlines()
    out: List[str] = []
    in_fence = False
    in_math = False
    wrapped_count = 0
    for ln in lines:
        s = ln.strip()
        if s.startswith(("```", "~~~")):
            in_fence = not in_fence
            out.append(ln)
            continue
        if not in_fence and s.startswith("$$"):
            if s == "$$" or s.count("$$") == 1:
                in_math = not in_math
            out.append(ln)
            continue
        if (
            in_fence
            or in_math
            or not s
            or s.startswith(("#", "|", ">", "<!--"))
            or len(ln.encode("utf-8")) <= max_line_bytes
        ):
            out.append(ln)
            continue
        # Preserve list bullet indent if present
        m_bul = re.match(r"^(\s*(?:[-*]|\d+\.)\s+)", ln)
        if m_bul:
            prefix = m_bul.group(1)
            body = ln[len(prefix) :]
            sub_indent = " " * len(prefix)
            chunks = textwrap.wrap(
                body,
                width=wrap_width,
                break_long_words=False,
                break_on_hyphens=False,
            )
            if len(chunks) > 1:
                wrapped_count += 1
                out.append(prefix + chunks[0])
                for ch in chunks[1:]:
                    out.append(sub_indent + ch)
            else:
                out.append(ln)
        else:
            chunks = textwrap.wrap(
                ln,
                width=wrap_width,
                break_long_words=False,
                break_on_hyphens=False,
            )
            if len(chunks) > 1:
                wrapped_count += 1
                out.extend(chunks)
            else:
                out.append(ln)
    return "\n".join(out) + ("\n" if md_text.endswith("\n") else ""), wrapped_count


def analyze_note_structure(
    md_text: str,
    charter_max_bytes: Optional[int] = None,
    is_unify: bool = False,
    is_stage1: bool = False,
) -> Dict[str, Any]:
    """Word-primary, Recall/Universal-Property-aware structure gate (v0.5.1)."""
    full_txt = str(md_text or "")
    full_bytes = len(full_txt.encode("utf-8"))
    # Strip existing footer (`## Referee Verdict` / `## Audit & Verification Footer`) for body accounting
    footer_m = re.search(
        r"^#{1,3}\s+(?:(?:section\s+)?[0-9IVXLC]+(?:\.\d+)*[.):\s-]+)?(?:Referee\s+Verdict|Audit\s*&\s*Verification\s+Footer)\b",
        full_txt,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    body_txt = full_txt[: footer_m.start()].rstrip() if footer_m else full_txt
    body_bytes = len(body_txt.encode("utf-8"))
    body_words = len(body_txt.split())

    default_cap = 38_000 if is_unify else 34_000
    effective_max_bytes = max(
        18_000,
        int(charter_max_bytes) if charter_max_bytes is not None else parse_charter_max_note_bytes(default_bytes=default_cap),
    )
    if is_unify and charter_max_bytes is None and effective_max_bytes == 34_000:
        effective_max_bytes = 38_000
    pre_referee_max_bytes = effective_max_bytes - 2_500
    max_body_words = 3000 if is_unify else 2600
    max_new_defs = 4 if (is_unify or is_stage1) else 3

    # Measure max paragraph words, max prose line bytes, and advisory symbol-soup paragraphs
    max_para_words = 0
    max_prose_line_bytes = 0
    symbol_soup_paragraphs = 0
    in_fence = False
    cur_para_words = 0
    cur_para_lines: List[str] = []

    def _flush_para() -> None:
        nonlocal max_para_words, symbol_soup_paragraphs, cur_para_words, cur_para_lines
        if cur_para_words > max_para_words:
            max_para_words = cur_para_words
        if cur_para_lines:
            joined_p = " ".join(cur_para_lines)
            if len(re.findall(r":=", joined_p)) >= 6:
                symbol_soup_paragraphs += 1
        cur_para_words = 0
        cur_para_lines = []

    for ln in body_txt.splitlines():
        s = ln.strip()
        if s.startswith(("```", "~~~")):
            in_fence = not in_fence
            _flush_para()
            continue
        if in_fence:
            continue
        if not s or s.startswith(("#", "|", "$$")):
            _flush_para()
            continue
        lb = len(ln.encode("utf-8"))
        if not s.startswith(("|", ">", "<!--")) and lb > max_prose_line_bytes:
            max_prose_line_bytes = lb
        cur_para_words += len(s.split())
        cur_para_lines.append(s)
    _flush_para()

    # Count explicit Definition headers (`<= 4` on Stage-1/Unify Categorical Quartet, `<= 3` on routine passes)
    def_headers = list(
        re.finditer(
            r"^\s*(?:\*\*|#{2,4}\s*)\s*Definition(?:\s+\d+|\s*\(|\s*:|\b)",
            body_txt,
            flags=re.IGNORECASE | re.MULTILINE,
        )
    )
    new_definition_count = len(def_headers)
    for m_def in def_headers:
        next_sec = re.search(
            r"^\s*(?:#{2,4}\s+|\*\*(?:Definition|Theorem|Main\s+Theorem|Proposition|Lemma|Corollary|Remark|Proof)\b)",
            body_txt[m_def.end() :],
            flags=re.IGNORECASE | re.MULTILINE,
        )
        def_chunk = body_txt[m_def.start() : m_def.end() + (next_sec.start() if next_sec else 3500)]
        if len(re.findall(r":=", def_chunk)) >= 7 and symbol_soup_paragraphs == 0:
            symbol_soup_paragraphs += 1

    # Count distinct NEW top-level Theorem / Main Theorem / Proposition headers (ignore Recall / Background / (Author Year)!)
    all_thm_headers = list(
        re.finditer(
            r"^\s*(?:\*\*|#{2,4}\s*)\s*(?:Main\s+)?(?:Theorem|Proposition)\b[^\r\n]*",
            body_txt,
            flags=re.IGNORECASE | re.MULTILINE,
        )
    )
    thm_headers = []
    for m_hdr in all_thm_headers:
        hdr_line = m_hdr.group(0)
        is_recall = bool(
            re.search(r"\b(?:recall|background|known|classical\s+recall|recalled)\b", hdr_line, flags=re.IGNORECASE)
            or (
                re.search(r"\([A-Z][A-Za-z\-]+(?:\s*(?:--|-|&|and)\s*[A-Z][A-Za-z\-]+)?(?:\s+et\s+al\.?)?,?\s*(?:19|20)\d{2}\b", hdr_line)
                and not re.search(r"\b(?:main|our|new|sharp|refin|extend)\b", hdr_line, flags=re.IGNORECASE)
            )
        )
        if not is_recall:
            thm_headers.append(m_hdr)
    detected_theorem_headers = len(thm_headers)

    # Detect multi-setup omnibus blocks (excluding TFAE AND 3-part Existence/Uniqueness/Naturality universal properties!)
    omnibus_parts = 0
    for idx_m, m_hdr in enumerate(thm_headers):
        start_pos = m_hdr.start()
        end_pos = (
            thm_headers[idx_m + 1].start()
            if idx_m + 1 < len(thm_headers)
            else min(len(body_txt), start_pos + 3500)
        )
        chunk = body_txt[start_pos:end_pos]
        proof_m = re.search(r"^\s*(?:\*\*|#{2,4}\s*)\s*Proof\b", chunk, flags=re.IGNORECASE | re.MULTILINE)
        stmt_chunk = chunk[: proof_m.start()] if proof_m else chunk[:1800]
        is_tfae = bool(
            re.search(
                r"\bfollowing\s+are\s+equivalent\b|\bare\s+equivalent\b|\btfae\b|\biff\b",
                stmt_chunk[:400],
                flags=re.IGNORECASE,
            )
        )
        is_univ_prop = bool(
            re.search(
                r"\b(?:universal\s+propert|unique(?:ness)?|naturalit|functorialit|adjunction|left\s+adjoint|right\s+adjoint)\b",
                stmt_chunk[:500],
                flags=re.IGNORECASE,
            )
            and re.search(r"\b(?:existence|exists|unique)\b", stmt_chunk, flags=re.IGNORECASE)
        )
        if not is_tfae:
            numbered_items = re.findall(
                r"^\s*(?:[-*]\s*)?(?:\(\d+\)|\d+\.|\([a-z]\))\s+\S",
                stmt_chunk,
                flags=re.MULTILINE,
            )
            n_it = len(numbered_items)
            if is_univ_prop and n_it <= 3:
                continue
            if n_it > omnibus_parts:
                omnibus_parts = n_it

    # Detect disguised omnibus Lemmas (`>= 4` numbered parts stuffed into one Lemma)
    lem_headers = list(
        re.finditer(
            r"^\s*(?:\*\*|#{2,4}\s*)\s*(?:Supporting\s+|Helper\s+)?Lemma\b[^\r\n]*",
            body_txt,
            flags=re.IGNORECASE | re.MULTILINE,
        )
    )
    disguised_omnibus_lemma_parts = 0
    for idx_l, m_lem in enumerate(lem_headers):
        start_pos = m_lem.start()
        end_pos = (
            lem_headers[idx_l + 1].start()
            if idx_l + 1 < len(lem_headers)
            else min(len(body_txt), start_pos + 3000)
        )
        chunk = body_txt[start_pos:end_pos]
        proof_m = re.search(r"^\s*(?:\*\*|#{2,4}\s*)\s*Proof\b", chunk, flags=re.IGNORECASE | re.MULTILINE)
        stmt_chunk = chunk[: proof_m.start()] if proof_m else chunk[:1600]
        is_tfae = bool(re.search(r"\bfollowing\s+are\s+equivalent\b|\btfae\b", stmt_chunk[:300], flags=re.IGNORECASE))
        if not is_tfae:
            l_items = re.findall(r"^\s*(?:[-*]\s*)?(?:\(\d+\)|\d+\.|\([a-z]\))\s+\S", stmt_chunk, flags=re.MULTILINE)
            if len(l_items) > disguised_omnibus_lemma_parts:
                disguised_omnibus_lemma_parts = len(l_items)

    # Check `[Ambient: ... | Foundation: ...]` metadata headers on NEW Theorems/Propositions/Lemmas
    missing_metadata_headers = 0
    body_lines = body_txt.splitlines()
    for m_any in list(thm_headers) + list(lem_headers):
        ln_no = body_txt[: m_any.start()].count("\n")
        window = "\n".join(body_lines[max(0, ln_no - 1) : min(len(body_lines), ln_no + 4)])
        if "[ambient:" not in window.lower():
            missing_metadata_headers += 1

    foundation_headers = re.findall(r"Foundation:\s*([^|\]]+)", body_txt, flags=re.IGNORECASE)
    has_constructive_only_foundation = bool(foundation_headers) and all(
        re.search(r"\b(?:elementary\s+topos|topos\s+with\s+nno|izf|intuitionistic|constructive\s+topos)\b", fh, flags=re.IGNORECASE)
        and not re.search(r"\b(?:zfc|classical)\b", fh, flags=re.IGNORECASE)
        for fh in foundation_headers
    )

    structural_theorem_count = max(
        1 if detected_theorem_headers == 0 else detected_theorem_headers,
        (omnibus_parts - 1) if omnibus_parts >= 4 else (2 if omnibus_parts == 3 else 1),
    )
    # `symbol_soup_paragraphs` stays ADVISORY to Cold Referee (prevents Goodharting concrete counterexample setups!)
    definition_bloat = (
        new_definition_count > max_new_defs
        or disguised_omnibus_lemma_parts >= 4
    )
    advisory_notes: List[str] = []
    if symbol_soup_paragraphs > 0:
        advisory_notes.append(f"{symbol_soup_paragraphs} dense symbol-definition block(s) (>=6 `:=`) — check notation clarity")
    if missing_metadata_headers > 0:
        advisory_notes.append(f"{missing_metadata_headers} theorem/lemma header(s) missing `[Ambient | Foundation | Frozen-Quantifiers]`")
    needs_split = (
        body_words > max_body_words
        or body_bytes > pre_referee_max_bytes
        or (not is_unify and (structural_theorem_count >= 2 or disguised_omnibus_lemma_parts >= 4))
    )
    return {
        "full_bytes": full_bytes,
        "body_bytes": body_bytes,
        "body_words": body_words,
        "max_body_words": max_body_words,
        "max_new_defs": max_new_defs,
        "effective_max_bytes": effective_max_bytes,
        "pre_referee_max_bytes": pre_referee_max_bytes,
        "max_paragraph_words": max_para_words,
        "max_prose_line_bytes": max_prose_line_bytes,
        "new_definition_count": new_definition_count,
        "symbol_soup_paragraphs": symbol_soup_paragraphs,
        "disguised_omnibus_lemma_parts": disguised_omnibus_lemma_parts,
        "missing_metadata_headers": missing_metadata_headers,
        "has_constructive_only_foundation": has_constructive_only_foundation,
        "definition_bloat": definition_bloat,
        "advisory_notes": advisory_notes,
        "detected_theorem_headers": detected_theorem_headers,
        "omnibus_theorem_parts": omnibus_parts,
        "structural_theorem_count": structural_theorem_count,
        "needs_split": needs_split,
    }


def cap_text_words(text: str, max_words: int, max_chars: int = 0) -> Tuple[str, str]:
    """Return `(capped_text, overflow_text)` cleanly at sentence/word boundaries."""
    cleaned = re.sub(r"\s+", " ", str(text or "")).strip()
    words = cleaned.split()
    if len(words) <= max_words and (not max_chars or len(cleaned) <= max_chars):
        return cleaned, ""
    head = " ".join(words[:max_words]).strip()
    tail = " ".join(words[max_words:]).strip()
    if max_chars and len(head) > max_chars:
        cut_head = head[: max_chars - 3].rsplit(" ", 1)[0].rstrip(" ,;:")
        extra = head[len(cut_head) :].strip()
        head = cut_head + "..."
        tail = (extra + " " + tail).strip()
    return head, tail


def enforce_pi_critic_contract_diet(pi_res: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """Enforce `W4-15` / `U37` PI Critic contract diet: `<= 120` w (`<= 850` chars) contract & `<= 2` pushbacks (`<= 45` w each)."""
    out = dict(pi_res or {})
    overflow_leads: List[str] = []

    raw_contract = str(out.get("single_theorem_contract") or "").strip()
    # Split off extra numbered deliverable clauses `(2)... (3)...` or `Theorem 2` into `deferred_leads`
    m_extra_thm = re.search(
        r"(?:\bTheorem\s+2\b|\bProposition\s+2\b|\bPart\s*\(2\)|\bClause\s*\(2\)|\n\s*\(2\)\s+)",
        raw_contract,
        flags=re.IGNORECASE,
    )
    if m_extra_thm and m_extra_thm.start() > 40:
        overflow_part = raw_contract[m_extra_thm.start() :].strip()
        raw_contract = raw_contract[: m_extra_thm.start()].strip()
        if overflow_part:
            overflow_leads.append(f"Deferred secondary contract clause: {overflow_part[:220]}")

    capped_c, tail_c = cap_text_words(raw_contract, max_words=120, max_chars=850)
    out["single_theorem_contract"] = capped_c
    if tail_c:
        overflow_leads.append(f"Deferred overflow from PI contract: {tail_c[:220]}")

    raw_pbs = [str(x).strip() for x in (out.get("pi_pushbacks") or []) if str(x).strip()]
    kept_pbs: List[str] = []
    for idx_pb, pb in enumerate(raw_pbs):
        if idx_pb < 2:
            c_pb, _ = cap_text_words(pb, max_words=45, max_chars=320)
            kept_pbs.append(c_pb)
        else:
            overflow_leads.append(f"Deferred extra PI hazard: {pb[:220]}")
    out["pi_pushbacks"] = kept_pbs

    existing_def = [str(x).strip() for x in (out.get("deferred_leads") or []) if str(x).strip()]
    out["deferred_leads"] = list(dict.fromkeys(existing_def + overflow_leads))[:6]
    return out, overflow_leads


def ensure_referee_verdict_footer(
    note_rel: str,
    ref_res: dict,
    foundation: str = "classical",
    prover_meta: Optional[dict] = None,
) -> None:
    """Unconditionally write/overwrite `## Audit & Verification Footer` so `apply_verdict_clamp()` is NEVER dropped (`W4-17`, `U35.2`)."""
    if not note_rel:
        return
    np = Path(note_rel)
    if not np.is_file():
        return
    try:
        txt = np.read_text(encoding="utf-8", errors="replace")
        _OPT_SEC_NUM = r"(?:(?:section\s+)?[0-9IVXLC]+(?:\.\d+)*[.):\s-]+)?"
        omit_wrapper_sec = (
            foundation == "classical"
            and str(ref_res.get("framework_role") or "").strip() == "NOT_APPLICABLE"
        )
        surv = str(ref_res.get("what_survives_removing_wrapper") or "").strip()
        rig_display = (
            "VERIFIED_WITH_ERRATA_NOTE"
            if ref_res.get("_verified_with_errata_note")
            else str(ref_res.get("rigor_verdict") or "GAP").strip()
        )
        amb_kind = str(ref_res.get("ambient_change_kind") or "CHARTER_NATIVE").strip()
        scope_cav = str(ref_res.get("scope_boundary_caveat") or "").strip()
        used_hyp = str((prover_meta or {}).get("used_hypotheses_audit") or "").strip()
        ver_scope = str((prover_meta or {}).get("verifier_scope") or "").strip()
        sore_th = str(ref_res.get("sore_thumbs_and_hypotheses") or "").strip()

        footer_lines = [
            "## Audit & Verification Footer",
            "",
            (
                f"- **Rigor:** `{rig_display}` | "
                f"**Clarity:** `{ref_res.get('clarity_verdict', 'CRISP')}` | "
                f"**Novelty:** `{ref_res.get('novelty_verdict', 'SHARPENS_PRIOR_ART')}` | "
                f"**Framework Role:** `{ref_res.get('framework_role', 'NOT_APPLICABLE')}` | "
                f"**Winning Angle:** `{ref_res.get('winning_angle', 'direct')}` | "
                f"**Ambient Change:** `{amb_kind}`"
            ),
            f"- **Takeaway:** {str(ref_res.get('takeaway') or '').strip()}",
        ]
        if surv and not omit_wrapper_sec:
            footer_lines.append(f"- **What Survives Removing the Wrapper:** {surv}")
        if scope_cav:
            footer_lines.append(f"- **Scope Boundary Caveat:** {scope_cav}")
        if used_hyp:
            footer_lines.append(f"- **Used-Hypotheses Audit:** {used_hyp}")
        if sore_th:
            footer_lines.append(f"- **Sore Thumbs / Sharpness:** {sore_th}")
        if ver_scope:
            footer_lines.append(f"- **Verifier Scope:** {ver_scope}")
        footer_block = "\n".join(footer_lines) + "\n"

        verdict_re = rf"^#{{1,3}}\s+{_OPT_SEC_NUM}(?:Referee\s+Verdict|Audit\s*&\s*Verification\s+Footer)\b[^\r\n]*$"
        updated = txt
        m_verdict = re.search(verdict_re, updated, flags=re.IGNORECASE | re.MULTILINE)
        if m_verdict is None:
            updated = updated.rstrip() + "\n\n" + footer_block
        else:
            # UNCONDITIONAL overwrite (`W4-17`): never skip when `Rigor:` already exists!
            after_hdr = updated[m_verdict.end() :]
            next_h2 = re.search(r"^#{1,2}\s+\S", after_hdr, flags=re.MULTILINE)
            sec_rest = after_hdr[next_h2.start() :] if next_h2 else ""
            prefix = updated[: m_verdict.start()].rstrip()
            suffix = ("\n" + sec_rest.lstrip()) if sec_rest.strip() else ""
            updated = prefix + "\n\n" + footer_block + suffix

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
    ref_res: dict,
    foundation: str,
    is_unify_pass: bool = False,
    note_metrics: Optional[Dict[str, Any]] = None,
) -> Tuple[List[str], bool]:
    """Deterministic v0.5.1 anti-inflation, extra-axiom, additive-unify, theorem-count, tautology & byte-overrun clamp."""
    clamps: List[str] = []
    clause_debt = False
    rig = str(ref_res.get("rigor_verdict") or "GAP").strip()
    f_role = str(ref_res.get("framework_role") or "NOT_APPLICABLE").strip()
    nov = str(ref_res.get("novelty_verdict") or "KNOWN_BACKGROUND").strip()
    clar = str(ref_res.get("clarity_verdict") or "CRISP").strip()
    clauses = max(0, int(ref_res.get("unbundled_clause_count") or 0))
    reported_thm_cnt = max(1, int(ref_res.get("top_level_theorem_count") or 1))
    struct_thm_cnt = max(1, int((note_metrics or {}).get("structural_theorem_count") or 1))
    thm_cnt = max(reported_thm_cnt, struct_thm_cnt)
    num_cert = bool(ref_res.get("relies_on_unconceptualized_numerical_certificate", False))
    extra_axioms = bool(ref_res.get("uses_extra_set_axioms_beyond_charter", False))
    tautology_flag = bool(ref_res.get("tautology_clause_detected", False))
    retired = clean_retired_formulations_list(ref_res.get("retired_formulations"))

    # Additive pass with 0 genuine retirements cannot claim UNIFYING_CONCEPT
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
        and note_metrics
        and note_metrics.get("has_constructive_only_foundation")
        and f_role == "UNIFYING_CONCEPT"
        and nov in ("GENUINELY_NEW", "NONTRIVIAL_BRIDGE")
    ):
        ref_res["framework_role"] = "CONSTRUCTIVE_ONLY"
        f_role = "CONSTRUCTIVE_ONLY"
        clamps.append(
            "clamped framework_role UNIFYING_CONCEPT -> CONSTRUCTIVE_ONLY (topos/IZF-only foundation on classical track)"
        )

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
            ref_res["sore_thumbs_and_hypotheses"] = f"{cert_tag} {cur_st}".strip()

    # Multi-theorem bundle clamp (`W4-2`, `W4-10`): `>= 2` on non-unify pass -> `NEEDS_RECAST`
    if thm_cnt >= 2 and not is_unify_pass:
        clause_debt = True
        if clar == "CRISP":
            ref_res["clarity_verdict"] = "NEEDS_RECAST"
            clar = "NEEDS_RECAST"
            clamps.append(
                f"clamped clarity CRISP -> NEEDS_RECAST ({thm_cnt} bundled top-level/omnibus theorems on non-unify pass)"
            )

    # Post-footer byte overrun & definition/omnibus-lemma bloat clamp (symbol-soup stays advisory to Cold Referee)
    if note_metrics:
        eff_cap = int(note_metrics.get("effective_max_bytes") or (38_000 if is_unify_pass else 34_000))
        full_b = int(note_metrics.get("full_bytes") or 0)
        if full_b > eff_cap and clar == "CRISP":
            ref_res["clarity_verdict"] = "NEEDS_RECAST"
            clar = "NEEDS_RECAST"
            clause_debt = True
            clamps.append(
                f"clamped clarity CRISP -> NEEDS_RECAST (note size {full_b} B exceeds {eff_cap} B cap)"
            )
        if note_metrics.get("definition_bloat") and clar == "CRISP":
            ref_res["clarity_verdict"] = "NEEDS_RECAST"
            clar = "NEEDS_RECAST"
            clause_debt = True
            max_defs_lbl = int(note_metrics.get("max_new_defs") or (4 if is_unify_pass else 3))
            reasons = []
            if int(note_metrics.get("new_definition_count") or 0) > max_defs_lbl:
                reasons.append(f"{note_metrics['new_definition_count']} definitions > {max_defs_lbl}")
            if int(note_metrics.get("disguised_omnibus_lemma_parts") or 0) >= 4:
                reasons.append(f"omnibus Lemma ({note_metrics['disguised_omnibus_lemma_parts']} parts)")
            clamps.append(f"clamped clarity CRISP -> NEEDS_RECAST ({', '.join(reasons) or 'definition bloat'})")

    # 3-line tautology clause demotion (`U33.2`)
    if tautology_flag and clar == "CRISP":
        ref_res["clarity_verdict"] = "NEEDS_RECAST"
        clar = "NEEDS_RECAST"
        clamps.append("clamped clarity CRISP -> NEEDS_RECAST (3-line tautology clause co-billed in Main Theorem)")

    if clauses >= 7 and not retired and f_role != "UNIFYING_CONCEPT":
        clause_debt = True
        if clauses >= 8 and clar == "CRISP":
            ref_res["clarity_verdict"] = "NEEDS_RECAST"
            clamps.append(
                f"clamped clarity CRISP -> NEEDS_RECAST ({clauses} unbundled clauses with 0 retired lists)"
            )

    return clamps, clause_debt


def validate_research_state_md(md_text: str) -> Dict[str, Any]:
    """Anti-gaming `RESEARCH_STATE.md` validator (`W4-4`, `U25.1`)."""
    raw_full = str(md_text or "")
    raw_no_machine = re.sub(r"<!--\s*MP_LADDER_JSON:\s*\[[^\r\n]+\]\s*-->\r?\n?", "", raw_full)
    cleaned = re.sub(r"<!--[\s\S]*?-->", "", raw_full).strip()
    utf8_bytes = len(raw_no_machine.encode("utf-8"))
    word_count = len(cleaned.split())
    violations: List[str] = []

    if utf8_bytes > 14_000:
        violations.append(f"UTF-8 bytes {utf8_bytes} > 14,000 cap")
    if word_count > 1_800:
        violations.append(f"word count {word_count} > 1,800 cap")

    sec1 = re.split(r"^##\s+2\.", cleaned, maxsplit=1, flags=re.MULTILINE)[0]
    spine_words = 0
    m_spine = re.search(
        r"^###\s+(?:Active\s+Working\s+Spine|Canonical\s+Paper\s+Definition\s+Spine)\b[^\r\n]*\r?\n([\s\S]*?)(?=^#{2,3}\s+|^\|[^\r\n]*\||\Z)",
        sec1,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    if m_spine:
        spine_words = len(m_spine.group(1).strip().split())
        if spine_words > 220:
            violations.append(f"Active Working Spine {spine_words} words > 220 cap")

    # Parse individual comma/semicolon-separated symbols inside any row/bullet tagged `[CYCLE-AUXILIARY`
    aux_symbol_count = 0
    for ln in sec1.splitlines():
        if "[cycle-auxiliary" not in ln.lower():
            continue
        s = ln.strip()
        row_syms = 0
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            first_col = cells[0] if cells else ""
            parts = [p.strip() for p in re.split(r"[,;/]", first_col) if p.strip()]
            row_syms = max(1, len(parts))
        else:
            # Count distinct math/code tokens before the colon or dash
            head_part = re.split(r":|—|–", s, maxsplit=1)[0]
            parts = [p.strip() for p in re.split(r"[,;]", head_part) if p.strip()]
            row_syms = max(1, len(parts))
        aux_symbol_count += row_syms
        if row_syms > 2:
            violations.append(f"Single [CYCLE-AUXILIARY] row bundles {row_syms} symbols (> 2 max per row)")
    if aux_symbol_count > 5:
        violations.append(f"Total [CYCLE-AUXILIARY] symbols {aux_symbol_count} > 5 cap")

    # Section 2: `<= 8` active rows and `<= 2` note links / cycle refs per row
    sec2_match = re.search(
        r"^##\s+2\.[^\r\n]*\r?\n([\s\S]*?)(?=^##\s+3\.|^###\s+2b\.|\Z)",
        cleaned,
        flags=re.IGNORECASE | re.MULTILINE,
    )
    sec2_rows = 0
    max_links_per_row = 0
    if sec2_match:
        for ln in sec2_match.group(1).splitlines():
            s = ln.strip()
            if not s.startswith("|") or re.match(r"^\|[\s:-]+\|", s):
                continue
            low_s = s.lower()
            if "| node" in low_s and "status" in low_s:
                continue
            sec2_rows += 1
            md_links = len(re.findall(r"\([^()\s]+\.md(?:#[^()\s]*)?\)", s))
            # Exclude parenthesized axiom labels like `(C1)-(C4)` so only actual Cycle/Carbon references count!
            cyc_refs = len(
                set(
                    re.sub(r"[\s_-]+", "", (m.group(1) or m.group(2)).lower())
                    for m in re.finditer(
                        r"(?:(?<!\()\b(cycle[-_\s]?\d+|carbon[-_\s]?\d+)\b|(?:\[|\b(?:by|from|in|see)\s+)(c\d+)\b)",
                        s,
                        flags=re.IGNORECASE,
                    )
                    if (m.group(1) or m.group(2))
                )
            )
            row_links = max(md_links, cyc_refs)
            if row_links > max_links_per_row:
                max_links_per_row = row_links
    if sec2_rows > 8:
        violations.append(f"§2 has {sec2_rows} active rows (> 8 cap)")
    if max_links_per_row > 2:
        violations.append(f"§2 bundles {max_links_per_row} note links/cycles in one row (> 2 max per row)")

    return {
        "ok": len(violations) == 0,
        "violations": violations,
        "utf8_bytes": utf8_bytes,
        "word_count": word_count,
        "spine_words": spine_words,
        "auxiliary_symbol_count": aux_symbol_count,
        "sec2_row_count": sec2_rows,
        "max_links_per_sec2_row": max_links_per_row,
    }


def run_testbed_regression_gate(timeout_sec: int = 15) -> Tuple[bool, str]:
    """Deterministically execute `{checks_dir}/testbed.py` with plugin `resources/` on `PYTHONPATH` (`U2.2`, `B12`)."""
    candidates = [Path(checks_dir) / "testbed.py"]
    if track and track_root != ".":
        candidates.append(Path(track_root) / "checks" / "testbed.py")
    tb = next((c for c in candidates if c.is_file()), None)
    if tb is None:
        return True, "no_testbed_present"
    try:
        tb_lines = len(tb.read_text(encoding="utf-8", errors="replace").splitlines())
    except Exception:
        tb_lines = 0
    env = dict(os.environ)
    try:
        res_candidates: List[Path] = []
        wf_file = globals().get("__file__")
        if wf_file:
            res_candidates.append(Path(str(wf_file)).resolve().parent.parent / "resources")
        res_candidates.append(
            Path.home()
            / ".gemini"
            / "config"
            / "plugins"
            / "machina-ponens"
            / "skills"
            / "research-cycle"
            / "resources"
        )
        res_dir = next((p for p in res_candidates if p.is_dir()), None)
        if res_dir is not None:
            prev_pp = env.get("PYTHONPATH", "")
            env["PYTHONPATH"] = f"{res_dir}{os.pathsep}{prev_pp}" if prev_pp else str(res_dir)
    except Exception:
        pass
    try:
        proc = subprocess.run(
            [sys.executable, str(tb)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
            env=env,
        )
        out = (proc.stdout.strip() + "\n" + proc.stderr.strip()).strip()
        summary_line = next(
            (ln.strip() for ln in out.splitlines() if "TESTBED_SUMMARY" in ln),
            "",
        )
        size_note = f" [advisory: {tb_lines}L > 350L cap]" if tb_lines > 350 else ""
        if proc.returncode == 0:
            msg = (summary_line or (out[-240:] if out else "ok")) + size_note
            return True, msg
        return False, f"exit={proc.returncode}: {out[-360:]}"
    except subprocess.TimeoutExpired:
        return False, f"testbed.py timed out after {timeout_sec}s"
    except Exception as exc:
        return False, f"testbed.py error: {exc}"


_FOUNDATION_TIER_NAMES = {
    0: "constructive (IZF/topos)",
    1: "ZF (choice-free classical)",
    2: "ZF + DC/BPI/Hahn-Banach",
    3: "classical (ZFC)",
    4: "ZFC + extra axioms (CH/MA)",
}


def classify_foundation_tier(foundation_str: str) -> Optional[int]:
    """Classify a Foundation metadata string onto the 5-tier lattice: 0=IZF/topos < 1=ZF < 2=ZF+DC/BPI < 3=ZFC < 4=ZFC+CH/MA."""
    s = str(foundation_str or "").strip().lower()
    if not s:
        return None
    if re.search(r"\b(?:continuum\s+hypothesis|martin'?s\s+axiom|\bg?ch\b|\bma\b|cardinal\s+invariant|diamond\s+principle)\b", s):
        return 4
    if re.search(r"\b(?:zfc|axiom\s+of\s+choice|zorn|\bac\b)\b", s) and not re.search(r"\b(?:choice[- ]?free|zero[- ]?choice|without\s+(?:the\s+axiom\s+of\s+)?choice|no\s+choice)\b", s):
        return 3
    if re.search(r"\b(?:dependent\s+choice|\bdc\b|countable\s+choice|ac_?\\?omega|\bbpi\b|ultrafilter|hahn[- ]?banach|pit)\b", s):
        return 2
    if re.search(r"\b(?:constructive|intuitionistic|izf|elementary\s+topos|topos\s+with\s+nno|geometric\s+logic|martin[- ]?l[oö]f)\b", s):
        if re.search(r"\b(?:lem|excluded\s+middle|classical)\b", s) and not re.search(r"\b(?:without\s+lem|no\s+lem)\b", s):
            return 1
        return 0
    if re.search(r"\b(?:pure\s+zf|bare\s+zf|choice[- ]?free|zero[- ]?choice|zf\s*\+\s*lem|\bzf\b|classical\s+without\s+choice)\b", s):
        return 1
    if re.search(r"\bclassical\b", s):
        return 3
    return None


def _extract_theorem_and_lemma_foundations(text: str) -> Tuple[List[Tuple[str, int, str]], List[Tuple[str, int, str]]]:
    """Return (theorem_foundations, lemma_foundations) as lists of (heading, tier, raw_str)."""
    thm_f: List[Tuple[str, int, str]] = []
    lem_f: List[Tuple[str, int, str]] = []
    lines = text.splitlines()
    for idx, ln in enumerate(lines):
        m_t = re.match(r"^\s*(?:\*\*|#{2,4}\s*)\s*(?:Main\s+)?(?:Theorem|Proposition)\b[^\r\n]*", ln, flags=re.IGNORECASE)
        m_l = re.match(r"^\s*(?:\*\*|#{2,4}\s*)\s*(?:Supporting\s+|Helper\s+)?Lemma\b[^\r\n]*", ln, flags=re.IGNORECASE)
        if not (m_t or m_l):
            continue
        window = "\n".join(lines[max(0, idx - 1) : min(len(lines), idx + 5)])
        mf = re.search(r"Foundation:\s*([^|\]]+)", window, flags=re.IGNORECASE)
        if mf:
            raw_f = mf.group(1).strip()
            tier = classify_foundation_tier(raw_f)
            if tier is not None:
                entry = (ln.strip()[:70], tier, raw_f)
                if m_t:
                    thm_f.append(entry)
                else:
                    lem_f.append(entry)
    return thm_f, lem_f


def audit_internal_dependencies(note_text: str, current_cycle_id: str = "") -> Dict[str, Any]:
    """Zero-token dependency-graph & 5-tier Foundation-Leakage audit for internal citations (v0.5.1)."""
    txt = str(note_text or "")
    cur_norm = re.sub(r"^(?:cycle|c)[-_\s]*", "", str(current_cycle_id or "").strip().lower())

    hard_cited_ids: List[str] = []
    seen_hard: Set[str] = set()
    soft_mentioned_ids: List[str] = []
    seen_soft: Set[str] = set()

    def _add_hard(raw_id: str) -> None:
        cid = raw_id.strip().lower()
        if not cid or cid == cur_norm or cid in seen_hard:
            return
        seen_hard.add(cid)
        hard_cited_ids.append(cid)

    def _add_soft(raw_id: str) -> None:
        cid = raw_id.strip().lower()
        if not cid or cid == cur_norm or cid in seen_hard or cid in seen_soft:
            return
        seen_soft.add(cid)
        soft_mentioned_ids.append(cid)

    # 1. Explicit `[VERIFIED-INTERNAL: ...]` deductive dependency tags (HARD)
    for raw in re.findall(r"\[VERIFIED-INTERNAL:\s*([^\]]{2,90})\]", txt, flags=re.IGNORECASE):
        for m in re.finditer(r"\b(?:(carbon[-_\s]?\d+)|(?:cycle[-_\s]?|c)(\d+))\b", raw, flags=re.IGNORECASE):
            _add_hard(re.sub(r"[\s_]+", "-", m.group(1).lower()) if m.group(1) else m.group(2))

    # 2. Explicit deductive invocations of specific results or note paths (`by/using/via/applying ...`) (HARD)
    for m in re.finditer(
        r"\b(?:by|using|via|applying)\s+(?:(carbon[-_\s]?\d+)|cycle[-_\s]?(\d+))\s*[,:\-–]?\s*"
        r"(?:lemma|theorem|proposition|corollary|claim|def(?:inition)?)\b|"
        r"\b(?:lemma|theorem|proposition|corollary|claim|def(?:inition)?)\s+[A-Za-z0-9.]+\s+"
        r"(?:of|from|in)\s+(?:(carbon[-_\s]?\d+)|cycle[-_\s]?(\d+))\b",
        txt,
        flags=re.IGNORECASE,
    ):
        g = m.group(1) or m.group(2) or m.group(3) or m.group(4)
        if g:
            _add_hard(re.sub(r"[\s_]+", "-", g.lower()))

    for m_line in re.finditer(
        r"\b(?:by|using|via|applying)\s+(?:(?![.;]\s)[^\r\n]){0,220}_(?:carbon-\d+|cycle-\d+)_[^\s`\"'()]*\.md",
        txt,
        flags=re.IGNORECASE,
    ):
        for m_p in re.finditer(
            r"(?:notes/|[\(`\"'])[^\s`\"'()]*_(?:(carbon-\d+)|cycle-(\d+))_[^\s`\"'()]*\.md",
            m_line.group(0),
            flags=re.IGNORECASE,
        ):
            g = m_p.group(1) or m_p.group(2)
            if g:
                _add_hard(re.sub(r"[\s_]+", "-", g.lower()))

    # 3. Casual / historical prose mentions & non-deductive links (`in Cycle 1, there was a gap...`) (SOFT advisory only!)
    for m in re.finditer(
        r"(?:notes/|[\(`\"'])[^\s`\"'()]*_(?:(carbon-\d+)|cycle-(\d+))_[^\s`\"'()]*\.md|"
        r"\b(?:by|from|using|via|in|see|per)\s+(?:(carbon[-_\s]?\d+)|cycle[-_\s]?(\d+))\b",
        txt,
        flags=re.IGNORECASE,
    ):
        g = m.group(1) or m.group(2) or m.group(3) or m.group(4)
        if g:
            _add_soft(re.sub(r"[\s_]+", "-", g.lower()))

    # Load latest status & note_file per cycle ID from RESULTS.tsv
    results_map: Dict[str, Tuple[str, str, str]] = {}
    rpath = Path(results_path)
    if rpath.is_file():
        try:
            for ln in rpath.read_text(encoding="utf-8", errors="replace").splitlines()[1:]:
                cols = ln.split("\t")
                if len(cols) >= 6:
                    rcid = cols[1].strip().lower()
                    results_map[rcid] = (cols[3].strip().upper(), cols[4].strip().upper(), cols[5].strip())
        except Exception:
            pass

    # Collect invalidated/reopened notes from BOTH REFEREE_AUDIT.md AND persistent RESEARCH_STATE.md §2 `[REOPENED BY REFEREE_AUDIT]`!
    invalidated_chunks: List[str] = []
    rap = Path(referee_audit_path)
    if rap.is_file():
        try:
            m_inv = re.search(
                r"Invalidated\s*/\s*Reopened\s+Notes:\*\*([^\r\n]+)",
                rap.read_text(encoding="utf-8", errors="replace"),
                flags=re.IGNORECASE,
            )
            if m_inv:
                invalidated_chunks.append(m_inv.group(1).lower())
        except Exception:
            pass
    sp = Path(state_path)
    if sp.is_file():
        try:
            for ln in sp.read_text(encoding="utf-8", errors="replace").splitlines():
                if "[reopened by referee_audit]" in ln.lower():
                    invalidated_chunks.append(ln.lower())
        except Exception:
            pass
    invalidated_low = "\n".join(invalidated_chunks)

    # Extract per-theorem and per-lemma foundations in this draft (eliminating mixed-foundation `all(...)` bypass!)
    thm_f, lem_f = _extract_theorem_and_lemma_foundations(txt)
    if not thm_f:
        for raw_f in re.findall(r"Foundation:\s*([^|\]]+)", txt, flags=re.IGNORECASE):
            t_val = classify_foundation_tier(raw_f)
            if t_val is not None:
                thm_f.append(("Draft", t_val, raw_f.strip()))

    weakest_thm: Optional[Tuple[str, int, str]] = min(thm_f, key=lambda x: x[1]) if thm_f else None

    broken_deps: List[str] = []
    foundation_leakage: List[str] = []
    dep_headers: List[str] = []
    soft_advisories: List[str] = []

    # Check intra-draft leakage (e.g., ZFC Lemma supporting an IZF Main Theorem)
    if weakest_thm is not None:
        for l_hdr, l_tier, l_raw in lem_f:
            if l_tier > weakest_thm[1]:
                foundation_leakage.append(
                    f"Intra-draft leakage: `{weakest_thm[0]}` claims `{weakest_thm[2]}` (tier {weakest_thm[1]}), "
                    f"while `{l_hdr}` declares stronger `{l_raw}` (tier {l_tier})"
                )

    for cid in hard_cited_ids:
        rec = results_map.get(cid)
        cid_rx = rf"(?<![a-z0-9])(?:cycle[-_\s]?|c)?{re.escape(cid)}(?![a-z0-9])"
        if invalidated_low and re.search(cid_rx, invalidated_low):
            broken_deps.append(f"`{cid}` is marked Invalidated/Reopened (`REFEREE_AUDIT` / `RESEARCH_STATE.md` §2)")
            continue
        if rec is None:
            broken_deps.append(f"`{cid}` not found in `{results_path}`")
            continue
        rig, clar_nov, note_p = rec
        note_stem_low = Path(note_p).name.lower() if note_p and note_p != "-" else ""
        if note_stem_low and invalidated_low and note_stem_low in invalidated_low:
            broken_deps.append(f"`{cid}` (`{note_stem_low}`) is marked `[REOPENED BY REFEREE_AUDIT]` in `RESEARCH_STATE.md` §2")
            continue
        if rig in ("GAP", "REFUTED") or "SLOP_DISCARD" in clar_nov or not note_p or note_p == "-":
            broken_deps.append(f"`{cid}` has status `{rig} / {clar_nov}` in `{results_path}` (cannot cite as verified dependency)")
            continue
        cands = [Path(note_p), Path(notes_dir) / Path(note_p).name]
        if track_root and track_root != ".":
            cands.append(Path(track_root) / note_p)
        np = next((c for c in cands if c.is_file()), None)
        if np is None:
            dep_headers.append(f"- `{cid}` (`{rig}`): note file `{note_p}` not found locally.")
            continue
        try:
            ntxt = np.read_text(encoding="utf-8", errors="replace")
            hdrs = re.findall(r"\[Ambient:[^\r\n\]]{6,260}\]", ntxt, flags=re.IGNORECASE)
            if hdrs:
                uniq_hdrs = list(dict.fromkeys(h.strip() for h in hdrs))[:2]
                dep_headers.append(f"- `{cid}` (`{rig}`): " + " ; ".join(uniq_hdrs))
                if weakest_thm is not None:
                    for h in uniq_hdrs:
                        mf = re.search(r"Foundation:\s*([^|\]]+)", h, flags=re.IGNORECASE)
                        if mf:
                            cited_raw_f = mf.group(1).strip()
                            cited_tier = classify_foundation_tier(cited_raw_f)
                            if cited_tier is not None and cited_tier > weakest_thm[1]:
                                foundation_leakage.append(
                                    f"Draft theorem `{weakest_thm[0]}` claims `{weakest_thm[2]}` (tier {weakest_thm[1]}: "
                                    f"{_FOUNDATION_TIER_NAMES[weakest_thm[1]]}), but cited `{cid}` declares `{cited_raw_f}` "
                                    f"(tier {cited_tier}: {_FOUNDATION_TIER_NAMES[cited_tier]})"
                                )
                                break
            else:
                dep_headers.append(f"- `{cid}` (`{rig}`): *(legacy note without `[Ambient | Foundation]` header — verify regime manually)*")
        except Exception:
            pass

    for scid in soft_mentioned_ids:
        rec = results_map.get(scid)
        cid_rx = rf"(?<![a-z0-9])(?:cycle[-_\s]?|c)?{re.escape(scid)}(?![a-z0-9])"
        if invalidated_low and re.search(cid_rx, invalidated_low):
            soft_advisories.append(f"`{scid}` (Invalidated/Reopened — verify mentioned as historical context only, NOT relied on as proved)")
        elif rec is not None:
            rig, clar_nov, note_p = rec
            note_stem_low = Path(note_p).name.lower() if note_p and note_p != "-" else ""
            if note_stem_low and invalidated_low and note_stem_low in invalidated_low:
                soft_advisories.append(f"`{scid}` (`[REOPENED BY REFEREE_AUDIT]` — verify historical context only)")
            elif rig in ("GAP", "REFUTED") or "SLOP_DISCARD" in clar_nov:
                soft_advisories.append(f"`{scid}` (`{rig}` — verify mentioned only as context/gap being repaired, NOT cited as proved)")

    block_lines: List[str] = []
    if dep_headers:
        block_lines.append("CITED INTERNAL DEPENDENCY HEADERS (VERIFY REGIME / REGULARITY / CHOICE MATCH!):")
        block_lines.extend(dep_headers[:10])
    if broken_deps:
        block_lines.append("⚠️ BROKEN INTERNAL DEPENDENCIES (BLOCKS `VERIFIED` -> `GAP`): " + "; ".join(broken_deps))
    if foundation_leakage:
        block_lines.append("⚠️ FOUNDATION LEAKAGE DETECTED (BLOCKS `VERIFIED` -> `MINOR_ERRATA`/`GAP`): " + "; ".join(foundation_leakage))
    if soft_advisories:
        block_lines.append(
            "CONTEXTUAL PRIOR-CYCLE MENTIONS (NON-BLOCKING — CONFIRM HISTORICAL CONTEXT ONLY, NOT DEDUCTIVE DEPENDENCIES): "
            + "; ".join(soft_advisories[:6])
        )

    return {
        "ok": len(broken_deps) == 0,
        "cited_ids": hard_cited_ids,
        "soft_mentioned_ids": soft_mentioned_ids,
        "broken_deps": broken_deps,
        "foundation_leakage": foundation_leakage,
        "soft_advisories": soft_advisories,
        "dependency_headers": dep_headers,
        "prompt_block": "\n".join(block_lines),
    }


def _plugin_resources_env() -> Dict[str, str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        res_candidates: List[Path] = []
        wf_file = globals().get("__file__")
        if wf_file:
            res_candidates.append(Path(str(wf_file)).resolve().parent.parent / "resources")
        res_candidates.append(
            Path.home() / ".gemini" / "config" / "plugins" / "machina-ponens" / "skills" / "research-cycle" / "resources"
        )
        res_dir = next((p for p in res_candidates if p.is_dir()), None)
        if res_dir is not None:
            prev_pp = env.get("PYTHONPATH", "")
            env["PYTHONPATH"] = f"{res_dir}{os.pathsep}{prev_pp}" if prev_pp else str(res_dir)
    except Exception:
        pass
    return env


def run_cited_prover_scripts(
    draft_text: str, timeout_sec: int = 15, current_cycle_id: str = ""
) -> Dict[str, Any]:
    """Zero-token deterministic execution of every `checks/*.py` script cited inside a draft before Cold Referee."""
    txt = str(draft_text or "")
    cur_norm = re.sub(r"^(?:cycle|c)[-_\s]*", "", str(current_cycle_id or "").strip().lower())
    raw_names = list(
        dict.fromkeys(
            re.findall(r"\b((?:verify_|_?tmp_)[A-Za-z0-9_.-]+\.py|testbed\.py)\b", txt)
        )
    )
    if not raw_names:
        return {"ok": True, "ran": [], "failures": [], "advisories": [], "prompt_block": ""}
    env = _plugin_resources_env()
    ran: List[str] = []
    failures: List[str] = []
    advisories: List[str] = []
    lines: List[str] = ["EXECUTED PROVER-CITED PYTHON VERIFICATION SCRIPTS (DETERMINISTIC ZERO-TOKEN CHECK):"]

    def _is_placeholder_or_prior_script(script_name: str) -> bool:
        low = script_name.lower()
        if any(tok in low for tok in ("slug", "example", "placeholder", "template")):
            return True
        if cur_norm:
            m_sc = re.search(r"(?:carbon[-_]?(\d+)|(?:cycle|c)(\d+))", low)
            if m_sc:
                found_id = f"carbon-{m_sc.group(1)}" if m_sc.group(1) else m_sc.group(2)
                if found_id != cur_norm:
                    return True
        return False

    for nm in raw_names[:5]:
        cands = [Path(checks_dir) / nm]
        if track and track_root != ".":
            cands.append(Path(track_root) / "checks" / nm)
        sp = next((c for c in cands if c.is_file()), None)
        if sp is None:
            if nm.lower() == "testbed.py":
                advisories.append("`testbed.py` mentioned in prose but no `checks/testbed.py` exists on this track")
                lines.append("- `testbed.py`: NOT PRESENT ON DISK (non-blocking — verify draft does not claim testbed execution)")
            elif _is_placeholder_or_prior_script(nm):
                advisories.append(f"`{nm}` not present on disk (prior-pass or placeholder script name)")
                lines.append(f"- `{nm}`: NOT PRESENT ON DISK (non-blocking prior/placeholder reference)")
            else:
                failures.append(f"`{nm}` cited in draft but missing on disk")
                lines.append(f"- `{nm}`: MISSING ON DISK (prover cited nonexistent verification script!)")
            continue
        try:
            proc = subprocess.run(
                [sys.executable, str(sp)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec,
                env=env,
            )
            out = (proc.stdout.strip() + "\n" + proc.stderr.strip()).strip()
            snippet = re.sub(r"\s+", " ", out)[-220:] if out else "(no output)"
            ran.append(nm)
            if proc.returncode == 0:
                lines.append(f"- `{nm}`: PASS (`exit=0`) — `{snippet}`")
            else:
                failures.append(f"`{nm}` failed (`exit={proc.returncode}`): {snippet}")
                lines.append(f"- `{nm}`: FAIL (`exit={proc.returncode}`) — `{snippet}`")
        except subprocess.TimeoutExpired:
            failures.append(f"`{nm}` timed out after {timeout_sec}s")
            lines.append(f"- `{nm}`: TIMEOUT (>{timeout_sec}s)")
        except Exception as exc:
            failures.append(f"`{nm}` execution error: {exc}")
            lines.append(f"- `{nm}`: ERROR ({exc})")
    return {
        "ok": len(failures) == 0,
        "ran": ran,
        "failures": failures,
        "advisories": advisories,
        "prompt_block": "\n".join(lines),
    }


def select_nonfinite_pathology_checklist() -> str:
    """Return the single concise domain-matched non-finite pathology checklist based on active Charter keywords."""
    ord_re = re.compile(
        r"\b(?:locale|localic|frame|topos|sheaf|sheaves|esakia|priestley|co-heyting|heyting|"
        r"pospace|sublocale|nucleus|dcpo|stone\s+duality|sober|poset|lattice)\b"
    )
    ana_re = re.compile(
        r"\b(?:hilbert|banach|von\s+neumann|c\*-algebra|operator\s+algebra|sobolev|pde|"
        r"wightman|aqft|fock|measure|radon|martingale)\b"
    )
    for cp in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
        if not cp.is_file():
            continue
        try:
            corpus = cp.read_text(encoding="utf-8", errors="replace")[:4000].lower()
        except Exception:
            continue
        if ord_re.search(corpus):
            return (
                "NON-FINITE PATHOLOGY CHECKLIST (Order / Locale / Topos): check localic vs. spatial products, "
                "sheafification on colimits/images, non-sober $T_1$ spaces, nucleus vs. mere closure operator, "
                "and local vs. global existence ($\\exists$) in internal logic."
            )
        if ana_re.search(corpus):
            return (
                "NON-FINITE PATHOLOGY CHECKLIST (Analysis / PDE / Operator Algebras): check unbounded operator domains and closures, "
                "boundary/corner regularity, weak vs. weak* vs. strong vs. norm convergence, separability/Baire assumptions, and non-nuclearity."
            )
    return (
        "NON-FINITE PATHOLOGY CHECKLIST (Algebra / Category Theory): check well-definedness on quotients, "
        "size/smallness conditions in adjoint functor theorems, left vs. right exactness, coherence diagrams, and hidden Axiom of Choice."
    )


def restore_spine_section_only(current_state_text: str, original_state_text: str) -> Tuple[str, bool]:
    """Mechanically restore ONLY `### Active Working Spine ...` in `current_state_text` from `original_state_text` while keeping §1 tables, subheadings & §2-§5 updates."""
    pat = re.compile(
        r"(^###\s+(?:Active\s+Working\s+Spine|Canonical\s+Paper\s+Definition\s+Spine)[^\r\n]*\r?\n[\s\S]*?)(?=^#{2,3}\s+|^\|[^\r\n]*\||\Z)",
        flags=re.IGNORECASE | re.MULTILINE,
    )
    m_orig = pat.search(original_state_text)
    m_curr = pat.search(current_state_text)
    if not m_orig or not m_curr:
        return current_state_text, False
    if m_orig.group(1).strip() == m_curr.group(1).strip():
        return current_state_text, False
    rebuilt = current_state_text[: m_curr.start(1)] + m_orig.group(1).rstrip() + "\n\n" + current_state_text[m_curr.end(1) :].lstrip("\r\n")
    return rebuilt, True


def parse_ladder_from_research_state() -> List[Dict[str, str]]:
    """Read durable `foundational_ladder` state from `RESEARCH_STATE.md` and re-hydrate static goals cleanly."""
    sp = Path(state_path)
    if not sp.is_file():
        return []
    try:
        txt = sp.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []
    m = re.search(r"<!--\s*MP_LADDER_JSON:\s*(\[[^\r\n]+\])\s*-->", txt)
    if not m:
        return []
    try:
        parsed = json.loads(m.group(1))
        if isinstance(parsed, list) and all(isinstance(x, dict) and "stage" in x for x in parsed):
            defaults_map = {
                str(d.get("stage", "")).lower(): str(d.get("goal", ""))
                for d in init_default_foundational_ladder(resolve_spine_archetype())
            }
            hydrated: List[Dict[str, str]] = []
            for item in parsed:
                st_name = str(item.get("stage") or "").strip()
                hydrated.append(
                    {
                        "stage": st_name,
                        "status": str(item.get("status") or "open").strip(),
                        "goal": str(item.get("goal") or defaults_map.get(st_name.lower(), "")).strip(),
                    }
                )
            return hydrated
    except Exception:
        pass
    return []


def sync_ladder_in_research_state(ladder: List[Dict[str, str]]) -> bool:
    """Persist ultra-compact `[{"stage":..., "status":...}]` (~200 B) inside `RESEARCH_STATE.md` §3."""
    if not ladder:
        return False
    sp = Path(state_path)
    if not sp.is_file():
        return False
    try:
        txt = sp.read_text(encoding="utf-8", errors="replace")
        slim_ladder = [
            {"stage": str(x.get("stage") or "").strip(), "status": str(x.get("status") or "open").strip()}
            for x in ladder
            if isinstance(x, dict) and x.get("stage")
        ]
        if not slim_ladder:
            return False
        compact_json = json.dumps(slim_ladder, ensure_ascii=False, separators=(",", ":"))
        marker = f"<!-- MP_LADDER_JSON: {compact_json} -->"
        if re.search(r"<!--\s*MP_LADDER_JSON:\s*\[[^\r\n]+\]\s*-->", txt):
            upd = re.sub(r"<!--\s*MP_LADDER_JSON:\s*\[[^\r\n]+\]\s*-->", lambda _m: marker, txt, count=1)
        else:
            m_s3 = re.search(r"^##\s+3\.[^\r\n]*$", txt, flags=re.MULTILINE)
            if m_s3:
                upd = txt[: m_s3.end()] + "\n" + marker + txt[m_s3.end() :]
            else:
                upd = txt.rstrip() + "\n\n" + marker + "\n"
        if upd != txt:
            with sp.open("w", encoding="utf-8", newline="\n") as f:
                f.write(upd)
            return True
    except Exception:
        pass
    return False


def check_verbatim_tex_quote_gate(note_text: str) -> Tuple[bool, str]:
    """Verify any note claiming to refute/correct a `.tex` manuscript line includes a verbatim quote (`U3.3`)."""
    txt = str(note_text or "")
    m_claim = re.search(
        r"(?:refut(?:es?|ed|ing)|disprov(?:es?|ed)|false\s+claim|errat(?:um|a)\s+in|fixes?\s+(?:an?\s+)?bug\s+in)[^\r\n]{0,120}\.tex\b",
        txt,
        flags=re.IGNORECASE,
    )
    if not m_claim:
        return True, ""
    has_quote = bool(re.search(r'"[^"\r\n]{20,}"|“[^”\r\n]{20,}”|^>\s*[^\r\n]{20,}', txt, flags=re.MULTILINE))
    if not has_quote:
        return False, (
            "Verbatim `.tex` Quote Gate failed: note claims to refute/correct a `.tex` file "
            "without quoting the exact 1-2 sentence `.tex` text verbatim (`>= 20` chars)!"
        )
    return True, ""


def apply_backlog_closures(closed_items: Iterable[str], cycle_label: str) -> int:
    """Auto-flip matched `[OPEN]` / `- [ ]` entries in `IDEA_BACKLOG.md` safely without short-substring collisions (`W4-11`, v0.5.1)."""
    items = [str(x).strip() for x in (closed_items or []) if len(str(x).strip()) >= 10]
    bp = Path(backlog_path)
    if not items or not bp.is_file():
        return 0
    try:
        lines = bp.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return 0
    flipped = 0
    out_lines: List[str] = []
    for ln in lines:
        s = ln.strip()
        is_open_hdr = bool(
            re.search(r"\[(?:OPEN|IN-PROGRESS)\]", s, flags=re.IGNORECASE)
            or re.match(r"^[-*]\s*\[\s*\]\s+", s)
        )
        if not is_open_hdr:
            out_lines.append(ln)
            continue
        low_ln = s.lower()
        ln_toks = {w for w in re.findall(r"[a-z0-9]{3,}", low_ln) if w not in _RETIREMENT_STOPWORDS}
        matched = False
        for it in items:
            it_low = it.lower()
            if len(it_low) >= 14 and it_low[:40] in low_ln:
                matched = True
                break
            it_toks = {w for w in re.findall(r"[a-z0-9]{3,}", it_low) if w not in _RETIREMENT_STOPWORDS}
            if len(it_toks) >= 2 and len(it_toks & ln_toks) >= min(3, len(it_toks)):
                matched = True
                break
        if matched:
            if re.search(r"\[(?:OPEN|IN-PROGRESS)\]", ln, flags=re.IGNORECASE):
                ln = re.sub(
                    r"\[(?:OPEN|IN-PROGRESS)\]",
                    f"[DONE — {cycle_label}]",
                    ln,
                    count=1,
                    flags=re.IGNORECASE,
                )
                flipped += 1
            elif re.match(r"^\s*[-*]\s*\[\s*\]\s+", ln):
                ln = re.sub(r"^(\s*[-*]\s*)\[\s*\](\s+)", rf"\1[x]\2({cycle_label}) ", ln, count=1)
                flipped += 1
        out_lines.append(ln)
    if flipped > 0:
        try:
            with bp.open("w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(out_lines) + "\n")
        except Exception:
            return 0
    return flipped


AUDIT_LEDGER_HEADER = "section_id\tclaim_label\tline_range\tstatus\tnote_path"
VALID_AUDIT_STATUSES = {
    "UNVETTED",
    "VERIFIED_INTACT",
    "PROSE_SCOPE_TIGHTENED",
    "PROOF_GAP_REPAIRED",
    "REFUTED",
}


def init_or_update_audit_ledger(
    updates: Optional[List[Dict[str, str]]] = None,
    local_tex_outlines: Optional[List[Tuple[str, str]]] = None,
) -> int:
    """Auto-maintain `{notes_dir}/AUDIT_LEDGER.tsv` for `[UNVETTED]` Charter §3 drafts (`U24`, `W4-12`)."""
    lp = Path(audit_ledger_path)
    rows: Dict[Tuple[str, str], List[str]] = {}
    order: List[Tuple[str, str]] = []
    if lp.is_file():
        try:
            for ln in lp.read_text(encoding="utf-8", errors="replace").splitlines()[1:]:
                cols = ln.split("\t")
                if len(cols) >= 5:
                    key = (cols[0].strip(), cols[1].strip())
                    rows[key] = [c.strip() for c in cols[:5]]
                    order.append(key)
        except Exception:
            pass

    changed = 0
    for tex_stem, outline_md in (local_tex_outlines or []):
        for ln in outline_md.splitlines():
            m = re.match(
                r"^-\s+\*\*(Theorem|Lemma|Proposition|Corollary|Definition|Conjecture|Claim|Axiom)\*\*[^\r\n]*?`?(L\d+-L\d+)`?",
                ln.strip(),
                flags=re.IGNORECASE,
            )
            if not m:
                continue
            lbl_m = re.search(r"\(`([^`]+)`\)", ln)
            claim_lbl = lbl_m.group(1) if lbl_m else f"{m.group(1)}_{m.group(2)}"
            key = (tex_stem, claim_lbl)
            if key not in rows:
                rows[key] = [tex_stem, claim_lbl, m.group(2), "UNVETTED", "-"]
                order.append(key)
                changed += 1

    for upd in (updates or []):
        sec_id = _clean_tsv_cell(str(upd.get("section_id") or "manuscript"), 48)
        claim_lbl = _clean_tsv_cell(str(upd.get("claim_label") or ""), 64)
        if not claim_lbl:
            continue
        l_range = _clean_tsv_cell(str(upd.get("line_range") or "-"), 32)
        st = str(upd.get("status") or "VERIFIED_INTACT").strip().upper()
        if st not in VALID_AUDIT_STATUSES:
            st = "VERIFIED_INTACT"
        n_path = _clean_tsv_cell(str(upd.get("note_path") or "-"), 140)
        key = (sec_id, claim_lbl)
        if key not in rows:
            order.append(key)
        rows[key] = [sec_id, claim_lbl, l_range, st, n_path]
        changed += 1

    if changed > 0 and order:
        lp.parent.mkdir(parents=True, exist_ok=True)
        out_lines = [AUDIT_LEDGER_HEADER] + ["\t".join(rows[k]) for k in order]
        try:
            with lp.open("w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(out_lines) + "\n")
        except Exception:
            return 0
    return changed


def build_unvetted_ledger_digest(
    max_lines: int = 8, focal_hint: str = "", cycle_num: int = 0
) -> str:
    """Return unvetted manuscript ledger rows, prioritizing `focal_hint` matches and rotating across rows by `cycle_num`."""
    lp = Path(audit_ledger_path)
    if not lp.is_file():
        return ""
    unvetted: List[Tuple[str, str]] = []
    try:
        for ln in lp.read_text(encoding="utf-8", errors="replace").splitlines()[1:]:
            cols = ln.split("\t")
            if len(cols) >= 4 and cols[3].strip().upper() == "UNVETTED":
                formatted = f"- `{cols[0]}` `{cols[1]}` (`{cols[2]}`) — `UNVETTED`"
                unvetted.append((f"{cols[0]} {cols[1]}".lower(), formatted))
    except Exception:
        return ""
    if not unvetted:
        return ""
    hint_toks = {w for w in re.findall(r"[a-z0-9_]{4,}", str(focal_hint or "").lower())}
    matched = [fmt for raw, fmt in unvetted if hint_toks and any(t in raw for t in hint_toks)]
    rest = [fmt for raw, fmt in unvetted if not (hint_toks and any(t in raw for t in hint_toks))]
    if rest and cycle_num > 0 and len(rest) > max_lines:
        shift = ((int(cycle_num) - 1) * max(1, max_lines // 2)) % len(rest)
        rest = rest[shift:] + rest[:shift]
    head = (matched + rest)[:max_lines]
    tail_note = f"\n- *(+{len(unvetted) - max_lines} more in `{audit_ledger_path}`)*" if len(unvetted) > max_lines else ""
    return f"REMAINING `[UNVETTED]` MANUSCRIPT ITEMS (`{audit_ledger_path}`):\n" + "\n".join(head) + tail_note


def reconcile_charter_hypothesis_refutation(
    cycle_label: str, refutation_text: str, note_rel: str
) -> bool:
    """Log autonomous Charter-hypothesis refutations cleanly under `RESEARCH_STATE.md` §4 (keeping Charter §6 100% human-owned, `B1`)."""
    ref_clean = re.sub(r"\s+", " ", str(refutation_text or "")).strip()
    if not ref_clean or ref_clean.lower() in ("none", "n/a", "no", "false"):
        return False
    sp = Path(state_path)
    if not sp.is_file():
        return False
    try:
        orig = sp.read_text(encoding="utf-8", errors="replace")
        capped_ref, _ = cap_text_words(ref_clean, max_words=45, max_chars=260)
        ref_line = (
            f"- **[CHARTER HYPOTHESIS REFUTED — Pass {cycle_label} ({today})]**: "
            f"{capped_ref} (see `{note_rel}`)"
        )
        if capped_ref[:80] in orig:
            return False
        m_s4 = re.search(r"^##\s+4\.[^\r\n]*$", orig, flags=re.MULTILINE)
        if m_s4:
            updated = orig[: m_s4.end()] + "\n" + ref_line + orig[m_s4.end() :]
        else:
            updated = orig.rstrip() + "\n\n## 4. Dead Ends, Obstructions & Refuted Charter Hypotheses\n" + ref_line + "\n"
        with sp.open("w", encoding="utf-8", newline="\n") as f:
            f.write(updated)
        return True
    except Exception:
        return False


def stamp_invalidated_notes_in_state(invalidated_notes: Iterable[str]) -> int:
    """Deterministically stamp `Senior Campaign Referee` `invalidated_notes` as `[REOPENED BY REFEREE_AUDIT]` in `RESEARCH_STATE.md` §2 (`B10`)."""
    items = [str(x).strip() for x in (invalidated_notes or []) if str(x).strip()]
    sp = Path(state_path)
    if not items or not sp.is_file():
        return 0
    try:
        lines = sp.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return 0
    stamped = 0
    in_sec2 = False
    for idx, ln in enumerate(lines):
        if ln.strip().startswith("## "):
            in_sec2 = bool(re.match(r"^##\s+2\.", ln.strip()))
            continue
        if not in_sec2 or not ln.strip().startswith("|") or "[REOPENED BY REFEREE_AUDIT]" in ln:
            continue
        low_ln = ln.lower()
        for item in items:
            it_low = item.lower()
            stem = Path(item).name.lower()
            m_cid = re.search(r"\b(?:carbon[-_\s]?\d+|cycle[-_\s]?\d+|c\d+)\b", it_low)
            cid_match = False
            if m_cid:
                tok = re.sub(r"[\s_-]+", "", m_cid.group(0))
                if tok.startswith("carbon"):
                    cid_match = bool(re.search(rf"\bcarbon[-_\s]?{re.escape(tok[6:])}\b", low_ln))
                else:
                    num = re.sub(r"^[a-z]+", "", tok)
                    cid_match = bool(re.search(rf"(?<![a-z0-9])(?:c|cycle[-_\s]?){re.escape(num)}(?![a-z0-9])", low_ln))
            if (stem and len(stem) >= 6 and stem in low_ln) or cid_match:
                if "`[VERIFIED]`" in ln:
                    lines[idx] = ln.replace("`[VERIFIED]`", "`[REOPENED BY REFEREE_AUDIT]`", 1)
                elif "[VERIFIED]" in ln:
                    lines[idx] = ln.replace("[VERIFIED]", "[REOPENED BY REFEREE_AUDIT]", 1)
                else:
                    cols = ln.split("|")
                    if len(cols) >= 4:
                        cols[2] = cols[2].rstrip() + " `[REOPENED BY REFEREE_AUDIT]` "
                        lines[idx] = "|".join(cols)
                stamped += 1
                break
    if stamped > 0:
        try:
            with sp.open("w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines) + "\n")
        except Exception:
            return 0
    return stamped


_STYLE_LEAKED_TAG_RE = re.compile(
    r"\[(?:PROVED\s+HERE|VERIFIED-INTERNAL\b|CYCLE-AUXILIARY\b|CHARTER-NATIVE\b|"
    r"OBJECT\s+SWITCH\b|CONDITIONAL\s+ON\s+VERBATIM\s+CHECK\b|COORDINATE-DEPENDENT\b|"
    r"UNVETTED\b|LOCKED\b|CITES:)\b",
    flags=re.IGNORECASE,
)
_STYLE_PROMO_RE = re.compile(
    r"\b(?:flagship|capstone|breakthrough|crown\s+jewel|essentially\s+finished|on\s+solid\s+ground|paper-ready)\b",
    flags=re.IGNORECASE,
)
_STYLE_US_SPELLING_RE = re.compile(
    r"\b(?:analyz(?:e[ds]?|ing)|characteriz(?:e[ds]?|ing|ation)|generaliz(?:e[ds]?|ing|ation)|"
    r"factoriz(?:e[ds]?|ing|ation|able)|normaliz(?:e[ds]?|ing|ation)|"
    r"metriz(?:e[ds]?|ing|able|ability)|axiomatiz(?:e[ds]?|ing|ation)|"
    r"formaliz(?:e[ds]?|ing|ation)|realiz(?:e[ds]?|ing|ation|able)|"
    r"dualiz(?:e[ds]?|ing|ation)|categoriz(?:e[ds]?|ing|ation)|"
    r"stabiliz(?:e[ds]?|ing|ation)|specializ(?:e[ds]?|ing|ation)|"
    r"behavior(?:s|al)?|neighbor(?:s|ing|hoods?)?)\b",
    flags=re.IGNORECASE,
)


def detect_repo_british_style() -> bool:
    """Auto-detect whether this repository requests British `-ise`/`-our` style (defaults False on US-English repos)."""
    cands = [Path("PROJECT_CHARTER.md")]
    if track_charter_path:
        cands.insert(0, Path(track_charter_path))
    sr = Path("style-references")
    if sr.is_dir():
        cands.extend(sorted(sr.glob("*.md"))[:3])
    for cp in cands:
        if not cp.is_file():
            continue
        try:
            low = cp.read_text(encoding="utf-8", errors="replace")[:5000].lower()
            if re.search(r"\b(?:american\s+english|us\s+english|us\s+spelling)\b", low):
                return False
            if re.search(r"\b(?:british\s+english|uk\s+english|-ise\s*/\s*-our|behaviour|characterise|generalise|axiomatisation)\b", low):
                return True
        except Exception:
            pass
    return False
_STYLE_MD_TEX_RE = re.compile(
    r"\\(?:label|ref|eqref|cite|citet|citep|begin|end)\s*\{|"
    r"\\(?:Opens|Sl|Leq|Clop|Down|Up|Vone|Subloc)\b"
)
_STYLE_TEX_ABBREVS = {
    "e.g", "i.e", "cf", "vs", "eq", "thm", "prop", "lem",
    "cor", "def", "sec", "rem", "ex", "app", "fig", "al",
}
_STYLE_TEX_SENT_CAND_RE = re.compile(r"([A-Za-z][A-Za-z.]*)\.\s+[A-Z][a-z]")


def _has_multi_sentence_tex_line(no_math_tex: str) -> bool:
    for m in _STYLE_TEX_SENT_CAND_RE.finditer(no_math_tex):
        tok = m.group(1).lower()
        if tok not in _STYLE_TEX_ABBREVS and len(tok) > 1:
            return True
    return False


def lint_author_style(
    text: str, is_tex: bool = False, check_british: bool = True
) -> Dict[str, Any]:
    """Deterministic author-voice & anti-slop style linter for `.tex` snippets, `SESSION_BRIEF.md`, and `CONCEPT_GUIDE.md` (`B16`)."""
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
            prose = re.sub(r"(?<!\\)%.*$", "", raw_ln)
        else:
            if s.startswith("<!--") or re.match(r"^[-*_]{3,}$", s):
                continue
            prose = re.sub(r"`[^`]*`", " ", raw_ln)
        if "\u2014" in prose or (re.search(r"(?<!-)(---)(?!-)", prose) and not re.match(r"^\|[\s:-]+\|$", s)):
            issues.append({"line": idx, "code": "EM_DASH", "detail": "Em-dash found."})
        m_tag = _STYLE_LEAKED_TAG_RE.search(raw_ln)
        if m_tag:
            issues.append({"line": idx, "code": "LEAKED_TAG", "detail": m_tag.group(0)})
        m_promo = _STYLE_PROMO_RE.search(prose)
        if m_promo:
            issues.append({"line": idx, "code": "PROMO_HYPE", "detail": m_promo.group(0)})
        if not is_tex:
            m_tex = _STYLE_MD_TEX_RE.search(prose)
            if m_tex:
                issues.append({"line": idx, "code": "RAW_TEX_IN_MD", "detail": m_tex.group(0)})
        if check_british:
            no_math = re.sub(r"\$\$[\s\S]*?\$\$|\$[^$]*\$|\\[A-Za-z]+", " ", prose)
            m_us = _STYLE_US_SPELLING_RE.search(no_math)
            if m_us:
                issues.append({"line": idx, "code": "US_SPELLING", "detail": m_us.group(0)})
        if is_tex and not s.startswith("\\") and len(s) > 40:
            no_math_tex = re.sub(r"\$[^$]*\$", " X ", prose)
            if _has_multi_sentence_tex_line(no_math_tex):
                issues.append({"line": idx, "code": "MULTI_SENTENCE_TEX_LINE", "detail": "Multiple sentences on one .tex line."})
    return {"ok": len(issues) == 0, "issue_count": len(issues), "issues": issues[:40], "line_count": len(lines)}


def lint_search_query(query_entry: str) -> List[str]:
    """Deterministically flag banned `Yes/No` math truth questions & Boolean `OR`/`AND` chains (`B13`)."""
    q = re.sub(r"^\[[^\]]+\]\s*", "", str(query_entry or "")).strip()
    q_head = re.split(r"\s*(?:->|=>|::|\|)\s*", q, maxsplit=1)[0].strip().strip("\"'")
    flags: List[str] = []
    if re.match(r"^(?:does|is|are|can|do|has|have|was|were|will|would|could)\b", q_head, flags=re.IGNORECASE):
        flags.append("YES_NO_MATH_QUESTION")
    if re.search(r"(?:\s|\")(?:\bOR\b|\bAND\b)(?:\s|\")", q_head):
        flags.append("BOOLEAN_CHAIN")
    return flags


def sync_and_archive_concept_guide(max_bytes: int = 28_000) -> Optional[str]:
    """Keep `CONCEPT_GUIDE.md` <= `28` KB by rolling older `## ` Q&A entries beyond §1 into `CONCEPT_GUIDE_ARCHIVE.md` (`B7`)."""
    cg_p = Path(concept_guide_path)
    if not cg_p.is_file():
        return None
    try:
        raw = cg_p.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    if len(raw.encode("utf-8")) <= max_bytes:
        return None
    parts = re.split(r"(?=^##\s+)", raw, flags=re.MULTILINE)
    to_archive: List[str] = []
    if len(parts) > 3 and len(parts[2:]) > 4:
        # Legacy flat `## <Q&A>` layout: keep preamble, §1, and 4 newest `## ` entries
        head = parts[:2]
        to_archive = parts[2:-4]
        kept_tail = parts[-4:]
        new_cg = "\n\n".join(p.strip() for p in (head + kept_tail) if p.strip()) + "\n"
    elif len(parts) >= 3:
        # Structured `## 1.` + `## 2.` with `### ` Q&A entries inside §2
        sec2 = parts[2]
        sub_parts = re.split(r"(?=^###\s+)", sec2, flags=re.MULTILINE)
        if len(sub_parts) <= 5:
            return None
        sec2_head = sub_parts[0]
        qa_subs = sub_parts[1:]
        to_archive = qa_subs[:-4]
        kept_subs = qa_subs[-4:]
        rebuilt_sec2 = sec2_head.rstrip() + "\n\n" + "\n\n".join(s.strip() for s in kept_subs)
        new_cg = "\n\n".join(p.strip() for p in (parts[:2] + [rebuilt_sec2] + parts[3:]) if p.strip()) + "\n"
    else:
        return None
    arch_p = cg_p.parent / "CONCEPT_GUIDE_ARCHIVE.md"
    arch_chunk = "\n\n".join(p.strip() for p in to_archive if p.strip()) + "\n"
    if arch_p.is_file():
        prev_arch = arch_p.read_text(encoding="utf-8", errors="replace").rstrip()
        new_arch = f"{prev_arch}\n\n<!-- Archived {today} -->\n\n{arch_chunk}"
    else:
        new_arch = (
            "# Archived Concept Guide Q&A (`CONCEPT_GUIDE_ARCHIVE.md`)\n\n"
            "> Older Q&A entries rolled over from `CONCEPT_GUIDE.md` while keeping §1 active.\n\n"
            + arch_chunk
        )
    with arch_p.open("w", encoding="utf-8", newline="\n") as f:
        f.write(new_arch)
    with cg_p.open("w", encoding="utf-8", newline="\n") as f:
        f.write(new_cg)
    return (
        f"Archived {len(to_archive)} older CONCEPT_GUIDE.md entry/entries to `{arch_p.name}` "
        f"({len(raw.encode('utf-8')) // 1024} KB -> {len(new_cg.encode('utf-8')) // 1024} KB)"
    )


def sync_prior_art_demotions(audited_claims: List[Dict[str, Any]]) -> int:
    """Deterministically propagate `Prior-Art Auditor` novelty demotions across `RESEARCH_STATE.md` §2, `RESULTS.tsv`, AND kept note footers (`W4-13`, `U6.4`)."""
    if not audited_claims:
        return 0
    STATUS_TO_NOVELTY = {
        "KNOWN_RECOVERED": "KNOWN_BACKGROUND",
        "TRIVIAL_REPACKAGING": "TRIVIAL_REPACKAGING",
        "EXTENDS_PRIOR_ART": "SHARPENS_PRIOR_ART",
    }
    NOVELTY_RANK = {
        "KNOWN_BACKGROUND": 0,
        "TRIVIAL_REPACKAGING": 1,
        "PROVISIONAL_UNREAD": 2,
        "SHARPENS_PRIOR_ART": 3,
        "NONTRIVIAL_BRIDGE": 4,
        "GENUINELY_NEW": 5,
    }
    demotions: List[Tuple[str, str, str]] = []
    for item in audited_claims:
        cid = str(item.get("cycle_id") or "").strip()
        st = str(item.get("status") or "").strip().upper()
        rec_nov = str(item.get("recommended_novelty_verdict") or "").strip().upper()
        target_nov = rec_nov if rec_nov in NOVELTY_RANK else STATUS_TO_NOVELTY.get(st, "")
        cit = str(item.get("citation_and_delta") or "").strip()
        if cid and target_nov and NOVELTY_RANK.get(target_nov, 5) <= 4:
            demotions.append((cid, target_nov, cit))
    if not demotions:
        return 0

    synced = 0
    role_fallback = "DECORATIVE_PORT" if primary_foundation == "classical" else "NOT_APPLICABLE"
    # 1. Update `RESULTS.tsv` and collect linked note paths
    rpath = Path(results_path)
    note_targets: List[Tuple[str, str]] = []
    if rpath.is_file():
        try:
            rlines = rpath.read_text(encoding="utf-8", errors="replace").splitlines()
            r_changed = False
            for idx in range(1, len(rlines)):
                cols = rlines[idx].split("\t")
                if len(cols) < 6:
                    continue
                row_cid = cols[1].strip().lower()
                for cid, target_nov, _ in demotions:
                    norm_cid = re.sub(r"^(?:cycle|c)[-_\s]*", "", cid.lower())
                    norm_row = re.sub(r"^(?:cycle|c)[-_\s]*", "", row_cid)
                    if row_cid == cid.lower() or (norm_cid and norm_cid == norm_row):
                        clar_part, _, old_nov = cols[4].partition("|")
                        if NOVELTY_RANK.get(target_nov, 5) < NOVELTY_RANK.get(old_nov.strip().upper(), 5):
                            cols[4] = f"{clar_part.strip()}|{target_nov}"
                            if target_nov in ("KNOWN_BACKGROUND", "TRIVIAL_REPACKAGING") and len(cols) >= 7:
                                cols[6] = re.sub(
                                    r"\[(LOAD_BEARING_CLASSICAL|UNIFYING_CONCEPT)\]",
                                    f"[{role_fallback}]",
                                    cols[6],
                                )
                            rlines[idx] = "\t".join(cols)
                            r_changed = True
                            synced += 1
                        note_p = cols[5].strip()
                        if note_p and note_p != "-":
                            note_targets.append((note_p, target_nov))
            if r_changed:
                with rpath.open("w", encoding="utf-8", newline="\n") as f:
                    f.write("\n".join(rlines) + "\n")
        except Exception:
            pass

    # 2. Update kept note footers (`**Novelty:**` and contradictory `**Framework Role:**` / `**Role:**`)
    for note_rel, target_nov in note_targets:
        cands = [Path(note_rel)]
        if track_root:
            cands.append(Path(track_root) / note_rel)
        cands.append(Path(notes_dir) / Path(note_rel).name)
        np = next((c for c in cands if c.is_file()), None)
        if np is None:
            continue
        try:
            ntxt = np.read_text(encoding="utf-8", errors="replace")
            def _downgrade_nov(m: Any) -> str:
                cur = m.group(1).strip().upper()
                if NOVELTY_RANK.get(target_nov, 5) < NOVELTY_RANK.get(cur, 5):
                    return f"**Novelty:** `{target_nov}`"
                return m.group(0)
            n_upd = re.sub(r"\*\*Novelty:\*\*\s*`([A-Z_]+)`", _downgrade_nov, ntxt)
            if target_nov in ("KNOWN_BACKGROUND", "TRIVIAL_REPACKAGING"):
                n_upd = re.sub(
                    r"(\*\*(?:Framework\s+)?Role:\*\*\s*`)(?:LOAD_BEARING_CLASSICAL|UNIFYING_CONCEPT)(`)",
                    rf"\g<1>{role_fallback}\g<2>",
                    n_upd,
                )
            if n_upd != ntxt:
                with np.open("w", encoding="utf-8", newline="\n") as f:
                    f.write(n_upd)
                synced += 1
        except Exception:
            pass

    # 3. Update `RESEARCH_STATE.md` §2 badges for matching cycle IDs or linked note filenames
    sp = Path(state_path)
    if sp.is_file():
        try:
            slines = sp.read_text(encoding="utf-8", errors="replace").splitlines()
            s_changed = False
            in_sec2 = False
            note_stems_by_nov = [(Path(nr).name.lower(), tn) for nr, tn in note_targets]
            for idx, ln in enumerate(slines):
                if ln.strip().startswith("## "):
                    in_sec2 = bool(re.match(r"^##\s+2\.", ln.strip()))
                    continue
                if not in_sec2 or not ln.strip().startswith("|"):
                    continue
                low_ln = ln.lower()
                for cid, target_nov, _ in demotions:
                    norm_num = re.sub(r"^(?:cycle|c)[-_\s]*", "", cid.lower())
                    match_pat = (
                        rf"(?<![a-z0-9])(?:c{re.escape(norm_num)}|cycle[-_\s]?{re.escape(norm_num)})(?![a-z0-9])"
                        if norm_num.isdigit()
                        else re.escape(cid.lower())
                    )
                    matched_note = any(stem in low_ln and tn == target_nov for stem, tn in note_stems_by_nov)
                    if matched_note or re.search(match_pat, low_ln):
                        def _downgrade_badge(m: Any) -> str:
                            cur = m.group(1).strip().upper()
                            if NOVELTY_RANK.get(target_nov, 5) < NOVELTY_RANK.get(cur, 5):
                                return f"[{target_nov}]"
                            return m.group(0)
                        new_ln = re.sub(
                            r"\[(GENUINELY_NEW|NONTRIVIAL_BRIDGE|SHARPENS_PRIOR_ART|PROVISIONAL_UNREAD)\]",
                            _downgrade_badge,
                            ln,
                        )
                        if target_nov in ("KNOWN_BACKGROUND", "TRIVIAL_REPACKAGING"):
                            new_ln = re.sub(
                                r"\[(LOAD_BEARING_CLASSICAL|UNIFYING_CONCEPT)\]",
                                f"[{role_fallback}]",
                                new_ln,
                            )
                        if new_ln != ln:
                            slines[idx] = new_ln
                            ln = new_ln
                            s_changed = True
                            synced += 1
            if s_changed:
                with sp.open("w", encoding="utf-8", newline="\n") as f:
                    f.write("\n".join(slines) + "\n")
        except Exception:
            pass
    return synced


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


def _collapse_superseded_charter_sec6(sec6_lines: List[str]) -> List[str]:
    """Collapse older §6 bullets preceding the latest human `[SUPERSEDES]` marker (never `[AUTO-AMENDED]`, `B1`)."""
    if len(sec6_lines) <= 2:
        return sec6_lines
    hdr = sec6_lines[0]
    body = sec6_lines[1:]
    sup_idx = -1
    for idx, ln in enumerate(body):
        if re.search(
            r"\[(?:\d{4}-\d{2}-\d{2}\s*[—–-]\s*)?SUPERSEDES\b",
            ln,
            flags=re.IGNORECASE,
        ):
            sup_idx = idx
    if sup_idx <= 0:
        return sec6_lines
    older = [ln for ln in body[:sup_idx] if ln.strip()]
    newer = body[sup_idx:]
    if not older:
        return sec6_lines
    collapsed = [hdr] + newer + ["", "#### (Historical / Superseded — Do Not Target)"]
    for ol in older[:6]:
        collapsed.append(f"- *(superseded)* {ol.strip()[:120]}")
    return collapsed


def _extract_charter_core_sections(
    md_text: str,
    include_sec3_map: bool = True,
    max_sec3_bytes: int = 1800,
    skip_sections: Optional[Set[int]] = None,
) -> str:
    """Keep §6 (`[SUPERSEDES]`-parsed), §1, §3 (`<= 1,800` B File Map), §4, §2 (`U4.3`, `U7.1`)."""
    cleaned = re.sub(r"<!--[\s\S]*?-->", "", md_text)
    skipped = set(skip_sections or set()) | {5}
    if not include_sec3_map:
        skipped.add(3)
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
        if cur_sec in skipped:
            continue
        sections[cur_sec].append(ln)

    if 6 in sections and sections[6]:
        sections[6] = _collapse_superseded_charter_sec6(sections[6])
    if 3 in sections and sections[3]:
        s3_txt, _ = _utf8_line_truncate("\n".join(sections[3]).strip(), max_sec3_bytes)
        sections[3] = s3_txt.splitlines()
    if 4 in sections and sections[4] and (skip_sections and 1 in skip_sections):
        # Keep root §4 (global forbidden primitives & spatiality ceilings) compact (`<= 1,000` B) on named tracks!
        s4_txt, _ = _utf8_line_truncate("\n".join(sections[4]).strip(), 1000)
        sections[4] = s4_txt.splitlines()

    priority_order = [0, 6, 1, 3, 4, 2]
    ordered_keys = [k for k in priority_order if k in sections] + [
        k for k in order_seen if k not in priority_order and k not in skipped
    ]
    out_blocks: List[str] = []
    for k in ordered_keys:
        blk = "\n".join(sections[k]).strip()
        if blk:
            out_blocks.append(blk)
    return "\n\n".join(out_blocks).strip()


def build_charter_and_state_bundle(max_bytes: int = 44000) -> Tuple[str, bool]:
    """0-second Python Charter + `RESEARCH_STATE.md` bundle with guaranteed `>= 16,000` B floor for `RESEARCH_STATE.md`."""
    state_floor_bytes = min(16_000, max(8_000, max_bytes // 2))
    charter_budget = min(22_000, max(8_000, max_bytes - state_floor_bytes - 500))
    charter_parts: List[str] = []
    included_charters: List[str] = []
    truncated_charters: List[str] = []
    used_charter_bytes = 0

    has_track_charter = bool(track_charter_path and Path(track_charter_path).is_file())
    charter_sources: List[Tuple[str, str, Optional[Set[int]]]] = []
    if has_track_charter:
        charter_sources.append((track_charter_path, "Track (§6->§1->§3->§4->§2)", None))
    if Path("PROJECT_CHARTER.md").is_file():
        # Preserve root §6, §3, AND compact root §4 (global forbidden primitives) on named tracks!
        root_skip = {1, 2} if has_track_charter else None
        root_desc = "Root (§6, §3 map & §4 global boundaries; §1/§2 specialized in Track)" if has_track_charter else "Root (§6->§1->§3->§4->§2)"
        charter_sources.append(("PROJECT_CHARTER.md", root_desc, root_skip))

    for c_path_str, c_desc, skip_secs in charter_sources:
        try:
            raw_core = _extract_charter_core_sections(
                Path(c_path_str).read_text(encoding="utf-8", errors="replace"),
                include_sec3_map=True,
                max_sec3_bytes=1800,
                skip_sections=skip_secs,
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

    rem_for_state = max(state_floor_bytes, max_bytes - charter_bytes - 460)
    sp = Path(state_path)
    state_oversized = False
    state_words = 0
    state_lines = 0
    state_val_banner = ""
    if sp.is_file():
        try:
            s_full = sp.read_text(encoding="utf-8", errors="replace")
            s_raw = re.sub(r"<!--[\s\S]*?-->", "", s_full).strip()
            s_val = validate_research_state_md(s_full)
            state_words = s_val["word_count"]
            state_lines = len(s_full.splitlines())
            if not s_val["ok"]:
                state_val_banner = " | ⚠️ VALIDATOR VIOLATIONS: " + "; ".join(s_val["violations"][:3])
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
            f"INLINED CHARTER CONSTRAINTS ({', '.join(included_charters)} §6, §1, §3 Map, §4, §2; "
            f"`Primary foundation: {primary_foundation}`)"
        )
    else:
        charter_hdr = f"INLINED CHARTER CONSTRAINTS (`Primary foundation: {primary_foundation}`)"

    state_budget_hdr = (
        f"INLINED `{state_path}` (currently {state_words}w / {state_lines}L — "
        f"cap <= 14 KB / 1,800w / 220w spine / <= 5 aux symbols / <= 2 links per §2 row{state_val_banner}; "
        f"DO NOT run shell wc / Measure-Object!)"
    )
    bundle = (
        f"{charter_hdr}\n"
        f"{charter_block}\n\n"
        f"{state_budget_hdr}\n"
        f"{state_capped}"
    )
    final_bundle, extra_trunc = _utf8_line_truncate(bundle, max_bytes)
    return final_bundle, (state_oversized or extra_trunc)


def _resolve_kept_note_path(cand: str) -> Optional[Path]:
    c_str = str(cand or "").strip().replace("\\", "/")
    if not c_str or c_str == "-":
        return None
    cands = [Path(c_str)]
    if track_root and track_root != ".":
        cands.append(Path(track_root) / c_str)
    cands.append(Path(notes_dir) / Path(c_str).name)
    for cp in cands:
        if cp.is_file() and not cp.name.startswith("_draft_"):
            return cp
    return None


def discover_recent_kept_notes(limit: int = 4) -> List[Tuple[str, int]]:
    """Return oldest-to-newest `[(rel_posix_path, size_bytes), ...]` prioritizing VERIFIED notes + §1 Spine-linked notes."""
    verified_rev: List[Tuple[str, int]] = []
    fallback_rev: List[Tuple[str, int]] = []
    seen: Set[str] = set()

    def _norm_rel(cp: Path) -> str:
        try:
            return os.path.relpath(cp.resolve(), repo_root_resolved).replace("\\", "/")
        except Exception:
            return str(cp).replace("\\", "/")

    # 1. Prioritize any note linked directly from `RESEARCH_STATE.md` §1 (`Active Working Spine`)
    spine_notes: List[Tuple[str, int]] = []
    sp = Path(state_path)
    if sp.is_file():
        try:
            spine_blk = extract_active_working_spine(sp.read_text(encoding="utf-8", errors="replace"))
            for link_m in re.findall(r"(?:notes/[A-Za-z0-9_./-]+\.md)", spine_blk):
                cp = _resolve_kept_note_path(link_m)
                if cp is not None:
                    rel = _norm_rel(cp)
                    if rel not in seen:
                        seen.add(rel)
                        spine_notes.append((rel, cp.stat().st_size))
        except Exception:
            pass

    # 2. Scan `RESULTS.tsv`, preferring VERIFIED / VERIFIED_WITH_ERRATA_NOTE over GAP/REFUTED notes!
    rpath = Path(results_path)
    if rpath.is_file():
        try:
            rows = rpath.read_text(encoding="utf-8", errors="replace").splitlines()[1:]
            for ln in reversed(rows):
                cols = ln.split("\t")
                if len(cols) >= 6:
                    rig = cols[3].strip().upper()
                    clar = cols[4].strip().upper()
                    if "SLOP_DISCARD" in clar:
                        continue
                    cp = _resolve_kept_note_path(cols[5])
                    if cp is None:
                        continue
                    rel = _norm_rel(cp)
                    if rel in seen:
                        continue
                    seen.add(rel)
                    if rig in ("VERIFIED", "VERIFIED_WITH_ERRATA_NOTE", "MINOR_ERRATA"):
                        verified_rev.append((rel, cp.stat().st_size))
                    else:
                        fallback_rev.append((rel, cp.stat().st_size))
        except Exception:
            pass

    rem_slots = max(0, limit - len(spine_notes))
    picked_rev = verified_rev[:rem_slots]
    if len(picked_rev) < rem_slots:
        picked_rev.extend(fallback_rev[: rem_slots - len(picked_rev)])
    picked_rev.reverse()
    found: List[Tuple[str, int]] = spine_notes[:limit] + picked_rev

    # 3. Fallback to filesystem scan if RESULTS.tsv had fewer than `limit` notes
    if len(found) < limit:
        non_cycle_meta_mds = {
            "referee_audit.md",
            "companion_parking.md",
            "research_state.md",
            "session_brief.md",
            "idea_backlog.md",
            "concept_guide.md",
            "concept_guide_archive.md",
            "track_charter.md",
            "project_charter.md",
        }
        ndir = Path(notes_dir)
        if ndir.is_dir():
            md_files = sorted(
                (
                    p
                    for p in ndir.glob("*.md")
                    if p.is_file()
                    and not p.name.startswith("_draft_")
                    and not p.name.startswith("_tmp_")
                    and p.name.lower() not in non_cycle_meta_mds
                ),
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            fs_add: List[Tuple[str, int]] = []
            for p in md_files:
                rel = _norm_rel(p)
                if rel not in seen:
                    seen.add(rel)
                    fs_add.append((rel, p.stat().st_size))
                    if len(found) + len(fs_add) >= limit:
                        break
            fs_add.reverse()
            found.extend(fs_add)
    return found[:limit]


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
            try:
                n_lines = max(2, len(Path(rel_p).read_text(encoding="utf-8", errors="replace").splitlines()))
            except Exception:
                n_lines = max(320, int(sz // 65))
            mid_l = max(1, n_lines // 2)
            lines.append(
                f"- `{rel_p}` (`{sz_kb} KB`, `{n_lines}` lines >35 KB — read in TWO exact `read_file` chunks: "
                f"`StartLine=1, EndLine={mid_l}` and `StartLine={mid_l + 1}, EndLine={n_lines}` so bottom theorems are NOT truncated!)"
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
    r"^\s*\\(?:input|include|subfile)\s*(?:\{\s*([^}\s]+)\s*\}|([^\s%{}]+))",
    flags=re.MULTILINE,
)
_LATEX_IMPORT_RE = re.compile(
    r"^\s*\\(?:sub)?import\*?\s*\{\s*([^}]*)\s*\}\s*\{\s*([^}\s]+)\s*\}",
    flags=re.MULTILINE,
)
_MACRO_HEAD_RE = re.compile(
    r"\\(?:newcommand|renewcommand|providecommand|DeclareMathOperator|DeclareRobustCommand)\*?|\\def\b"
)


def _extract_balanced_braces(text: str, open_idx: int) -> Tuple[str, int]:
    """Return `(inner_text, close_idx)` for `{...}` starting at `open_idx`, respecting nested braces & `\\{`/`\\}` (`W4-9`)."""
    n = len(text)
    if open_idx < 0 or open_idx >= n or text[open_idx] != "{":
        return "", open_idx
    depth = 0
    i = open_idx
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[open_idx + 1 : i], i
        i += 1
    return text[open_idx + 1 :], n - 1


def _extract_multiline_latex_macros(src: str, max_macros: int = 180) -> List[str]:
    """Extract balanced multi-line LaTeX macro definitions from `.sty` or preamble `.tex` (`W4-21a`)."""
    # Strip full-line comments and unescaped inline comments first
    clean_lines = [
        re.sub(r"(?<!\\)%.*$", "", ln)
        for ln in str(src or "").splitlines()
        if not re.match(r"^\s*%", ln)
    ]
    cleaned = "\n".join(clean_lines)
    macros: List[str] = []
    seen: Set[str] = set()
    n = len(cleaned)
    pos = 0
    while pos < n and len(macros) < max_macros:
        m = _MACRO_HEAD_RE.search(cleaned, pos)
        if not m:
            break
        start = m.start()
        cur = m.end()
        # Scan arguments: optional `{cmd}` / `\cmd`, optional `[n][default]`, and mandatory `{body}`
        while cur < n and cleaned[cur] in " \t\r\n":
            cur += 1
        if m.group(0).startswith("\\def"):
            # Skip `\cmd` and parameter text up to first `{`
            brace_pos = cleaned.find("{", cur)
            if brace_pos == -1 or brace_pos - start > 120:
                pos = m.end()
                continue
            _, end_idx = _extract_balanced_braces(cleaned, brace_pos)
            snippet = cleaned[start : end_idx + 1]
            pos = end_idx + 1
        else:
            # 1st arg: `{ \cmd }` or `\cmd`
            if cur < n and cleaned[cur] == "{":
                _, cur = _extract_balanced_braces(cleaned, cur)
                cur += 1
            elif cur < n and cleaned[cur] == "\\":
                cur += 1
                while cur < n and (cleaned[cur].isalpha() or cleaned[cur] == "@"):
                    cur += 1
            # Optional bracket args `[2][default]`
            for _ in range(2):
                while cur < n and cleaned[cur] in " \t\r\n":
                    cur += 1
                if cur < n and cleaned[cur] == "[":
                    close_br = cleaned.find("]", cur + 1)
                    if close_br != -1 and close_br - cur < 80:
                        cur = close_br + 1
            while cur < n and cleaned[cur] in " \t\r\n":
                cur += 1
            if cur >= n or cleaned[cur] != "{":
                pos = m.end()
                continue
            _, end_idx = _extract_balanced_braces(cleaned, cur)
            snippet = cleaned[start : end_idx + 1]
            pos = end_idx + 1
        norm = re.sub(r"\s+", " ", snippet).strip()
        if norm and len(norm) <= 420 and norm not in seen:
            seen.add(norm)
            macros.append(norm)
    return macros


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
    r"""Inline balanced multi-line `.sty` macros and `\input`/`\include`/`\subfile`/`\import` `.tex` files (`W4-21a`)."""
    if not files_map:
        return ""
    norm_map = {k.replace("\\", "/").lstrip("./"): v for k, v in files_map.items()}
    lower_lookup = {k.lower(): k for k in norm_map}

    macro_lines: List[str] = []
    seen_macros: Set[str] = set()
    for fname, content in sorted(norm_map.items()):
        if fname.lower().endswith(".sty"):
            for m_str in _extract_multiline_latex_macros(content, max_macros=180):
                if m_str not in seen_macros:
                    seen_macros.add(m_str)
                    macro_lines.append(m_str)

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

        def _sub_imp(m: Any) -> str:
            imp_dir = (m.group(1) or "").strip().strip("\"'").replace("\\", "/").strip("/")
            imp_file = (m.group(2) or "").strip()
            combined = f"{imp_dir}/{imp_file}" if imp_dir else imp_file
            resolved = _resolve_include(combined, cur_dir)
            if resolved is None:
                return m.group(0)
            return f"\n% --- begin imported {resolved} ---\n" + _expand(
                resolved, stack + (key,), depth + 1
            ) + f"\n% --- end imported {resolved} ---\n"

        def _sub(m: Any) -> str:
            tok = (m.group(1) or m.group(2) or "").strip()
            resolved = _resolve_include(tok, cur_dir)
            if resolved is None:
                return m.group(0)
            return f"\n% --- begin inlined {resolved} ---\n" + _expand(
                resolved, stack + (key,), depth + 1
            ) + f"\n% --- end inlined {resolved} ---\n"

        step1 = _LATEX_IMPORT_RE.sub(_sub_imp, src)
        return _LATEX_INPUT_RE.sub(_sub, step1)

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
    "observation",
    "claim",
    "fact",
    "criterion",
    "postulate",
    "axiom",
)
_ENV_NAMES_SECONDARY = ("remark", "rem", "example", "ex")
_ALL_OUTLINE_ENVS = _ENV_NAMES_PRIMARY + _ENV_NAMES_SECONDARY
_ENV_BEGIN_RE = re.compile(
    r"\\begin\{(" + "|".join(_ALL_OUTLINE_ENVS) + r")\*?\}(?:\[([^\]]*)\])?",
    flags=re.IGNORECASE,
)
_SEC_CMD_RE = re.compile(
    r"^\s*\\(section|subsection|paragraph)\*?(?:\[[^\]]*\])?\s*\{",
    flags=re.IGNORECASE,
)
_REVTEX_INLINE_HEADING_RE = re.compile(
    r"^\s*(?:\{\\em\s+|\\(?:emph|textit|textbf)\s*\{)([^}\r\n]{2,110}?)(?:\.---|\.---|---|\.)\s*\}",
    flags=re.IGNORECASE,
)


def _extract_command_arg_balanced(text: str, cmd_name: str, max_len: int = 240) -> str:
    """Extract balanced `{...}` content of `\\<cmd_name>[opt]{...}` (`W4-9`)."""
    m = re.search(rf"\\{re.escape(cmd_name)}\*?(?:\[[^\]]*\])?\s*\{{", text)
    if not m:
        return ""
    inner, _ = _extract_balanced_braces(text, m.end() - 1)
    cleaned = re.sub(r"\\(?:thanks|footnote|affiliation|email)\s*\{[^{}]*\}", "", inner)
    cleaned = re.sub(r"\\and\b", ", ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_len]


def _extract_all_authors_balanced(head_chunk: str, max_len: int = 220) -> str:
    """Extract clean author names from LaTeX `\\author{...}` blocks, stripping affiliations, emails & letterspaced `\\ls` (`B14`)."""
    authors: List[str] = []
    pos = 0
    while pos < len(head_chunk) and len(authors) < 8:
        m = re.search(r"\\author\*?(?:\[[^\]]*\])?\s*\{", head_chunk[pos:])
        if not m:
            break
        open_idx = pos + m.end() - 1
        inner, close_idx = _extract_balanced_braces(head_chunk, open_idx)
        pos = max(open_idx + 1, close_idx + 1)
        cleaned = re.sub(
            r"\\(?:thanks|footnote|orcidlink|inst|email|texttt|url|href|affil|affiliation|address)\s*\{[^{}]*\}",
            "",
            inner,
        )
        # Drop affiliation/address lines after `\\` inside a single `\author{Name \\ University ...}` block
        chunks_and = re.split(r"\\and\b", cleaned)
        name_parts: List[str] = []
        for ch in chunks_and:
            first_line = re.split(r"\\\\|\n\s*\n", ch, maxsplit=1)[0]
            # Collapse letterspaced `\ls` macros like `{J\ls E\ls A\ls N}` -> skip if pure uppercase letterspaced duplicate
            if "\\ls" in first_line:
                first_line = re.sub(r"\\ls\s*", "", first_line)
            first_line = re.sub(r"\\(?:sc|textsc|textbf|emph|rm|it|bf|small|large)\b", "", first_line)
            first_line = re.sub(r"[{}]", "", first_line)
            first_line = re.sub(r"\s+", " ", first_line).strip(" ,;:")
            if first_line and first_line.lower() not in {x.lower() for x in name_parts}:
                name_parts.append(first_line)
        joined = ", ".join(name_parts)
        if joined and joined.lower() not in {a.lower() for a in authors}:
            authors.append(joined)
    return ", ".join(authors)[:max_len]


def extract_latex_outline_markdown(
    flat_tex: str,
    arxiv_id: str,
    flat_rel_path: str = "",
    max_bytes: int = 24_000,
) -> str:
    """0-token balanced-brace & `revtex4`/`PRL` LaTeX outline (`<= 24` KB default, `W4-9`, `U6.1`)."""
    lines = flat_tex.splitlines()
    head_chunk = "\n".join(lines[:220])
    title_clean = _extract_command_arg_balanced(head_chunk, "title", max_len=220) or f"arXiv:{arxiv_id}"
    author_clean = _extract_all_authors_balanced(head_chunk, max_len=200)

    ptr_hint = (
        f"Read targeted 40-80 line slices from `{flat_rel_path}` via `read_file(StartLine=..., EndLine=...)`!"
        if flat_rel_path
        else "Verbatim theorem/definition index extracted from LaTeX source."
    )
    hdr = [
        f"# Verbatim LaTeX Outline — `{arxiv_id}` ({title_clean})",
    ]
    if author_clean:
        hdr.append(f"**Authors:** {author_clean}")
    hdr.extend([f"> {ptr_hint}", ""])

    entries: List[Tuple[bool, int, str]] = []
    n_lines = len(lines)
    i = 0
    while i < n_lines:
        ln = lines[i]
        m_sec = _SEC_CMD_RE.match(ln)
        if m_sec:
            cmd_low = m_sec.group(1).lower()
            lvl = "##" if cmd_low == "section" else ("###" if cmd_low == "subsection" else "####")
            # Support balanced braces spanning 1-3 lines without truncating at nested `{...}` or `$`!
            window = "\n".join(lines[i : min(n_lines, i + 4)])
            brace_start = m_sec.end() - 1
            raw_sec_title, _ = _extract_balanced_braces(window, brace_start)
            sec_title = re.sub(r"\s+", " ", raw_sec_title).strip()[:160]
            if sec_title:
                entries.append((True, i + 1, f"{lvl} {sec_title} (`L{i + 1}`)"))
            i += 1
            continue

        m_rev = _REVTEX_INLINE_HEADING_RE.match(ln)
        if m_rev:
            rev_title = re.sub(r"\s+", " ", m_rev.group(1)).strip()[:140]
            if rev_title and len(rev_title) >= 3:
                entries.append((True, i + 1, f"### {rev_title} (`L{i + 1}`)"))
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
            # Close any dangling odd `$` in preview so Markdown math rendering never breaks
            if preview.count("$") % 2 == 1:
                preview = preview.rsplit("$", 1)[0].rstrip() + "..."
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

    selected_lines = [txt for _, _, txt in entries]
    body_txt = "\n".join(hdr + selected_lines) + "\n"
    if len(body_txt.encode("utf-8")) > max_bytes:
        prim_lines = [txt for is_p, _, txt in entries if is_p]
        body_txt = "\n".join(hdr + prim_lines) + "\n"
    capped, _ = _utf8_line_truncate(body_txt, max_bytes)
    return capped


def parse_arxiv_fetch_spec(raw_spec: str) -> Tuple[str, str, str]:
    """Parse `"<arxiv_id_or_empty> | <first_author_surname> | <title_keywords>"` (`W4-16`)."""
    s = str(raw_spec or "").strip()
    if "|" in s:
        parts = [p.strip() for p in s.split("|")]
        raw_id = parts[0] if len(parts) >= 1 else ""
        author = parts[1] if len(parts) >= 2 else ""
        title_kw = parts[2] if len(parts) >= 3 else ""
        ids = extract_arxiv_ids([raw_id])
        return (ids[0] if ids else ""), author, title_kw
    ids = extract_arxiv_ids([s])
    return (ids[0] if ids else ""), "", ""


def verify_tex_matches_author(flat_tex: str, expected_surname: str) -> bool:
    """Confirm unpacked `.tex` header contains `<expected_surname>` (`W4-16`)."""
    surname = re.sub(r"[^a-z]+", "", str(expected_surname or "").strip().lower())
    if len(surname) < 3:
        return True
    head = "\n".join(str(flat_tex or "").splitlines()[:260]).lower()
    return surname in head


def resolve_arxiv_via_export_api(
    author_surname: str, title_keywords: str, timeout: int = 8
) -> Optional[Tuple[str, str, str]]:
    """Query `https://export.arxiv.org/api/query` via stdlib XML (`0` LLM tokens, `W4-16`)."""
    q_parts: List[str] = []
    au_clean = re.sub(r"[^A-Za-z0-9 -]+", "", str(author_surname or "")).strip()
    ti_words = [
        re.sub(r"[^A-Za-z0-9]+", "", w)
        for w in str(title_keywords or "").split()
        if len(re.sub(r"[^A-Za-z0-9]+", "", w)) >= 3
    ][:5]
    if au_clean:
        q_parts.append(f'au:"{au_clean}"')
    for tw in ti_words:
        q_parts.append(f"all:{tw}")
    if not q_parts:
        return None
    query_str = " AND ".join(q_parts)
    url = (
        "https://export.arxiv.org/api/query?"
        + urllib.parse.urlencode({"search_query": query_str, "max_results": 3})
    )
    req = urllib.request.Request(
        url,
        headers={"User-Agent": f"MachinaPonens/{MP_VERSION} (academic theorem outline indexer)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            xml_bytes = resp.read(500_000)
        root = ET.fromstring(xml_bytes)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("atom:entry", ns):
            id_el = entry.find("atom:id", ns)
            title_el = entry.find("atom:title", ns)
            authors_el = entry.findall("atom:author/atom:name", ns)
            raw_id_url = id_el.text.strip() if (id_el is not None and id_el.text) else ""
            ids = extract_arxiv_ids([raw_id_url])
            if not ids:
                continue
            aid = ids[0]
            first_au = authors_el[0].text.strip() if authors_el and authors_el[0].text else au_clean
            title_txt = re.sub(r"\s+", " ", (title_el.text or "")).strip() if title_el is not None else ""
            if au_clean and authors_el:
                all_au = " ".join((a.text or "").lower() for a in authors_el)
                if au_clean.lower() not in all_au:
                    continue
            return aid, first_au, title_txt
    except Exception:
        return None
    return None


def fetch_and_index_arxiv_preprints(
    arxiv_specs: List[str],
    permanent_notes_map: Optional[Dict[str, str]] = None,
    max_fetch: int = 4,
) -> Tuple[List[str], Set[Path]]:
    """Fetch `arxiv.org` `/e-print/<id>` -> persistent gitignored `references/arxiv_tex/` + permanent `24` KB `references/notes/*_outline.md` (`U6`, `W4-16`)."""
    perm_map = permanent_notes_map or {}
    summaries: List[str] = []
    preserved: Set[Path] = set()
    ref_notes_dir = Path("references/notes")
    arxiv_tex_dir = Path("references/arxiv_tex")
    seen_ids: Set[str] = set()

    fetched_count = 0
    for raw_spec in (arxiv_specs or []):
        if fetched_count >= max_fetch:
            break
        aid, exp_author, exp_title = parse_arxiv_fetch_spec(raw_spec)
        if not aid and (exp_author or exp_title):
            resolved = resolve_arxiv_via_export_api(exp_author, exp_title)
            if resolved:
                aid, res_author, _ = resolved
                if not exp_author:
                    exp_author = res_author.split()[-1] if res_author else ""
                wlog(f"Resolved arXiv ID via export.arxiv.org API: {exp_author} -> arXiv:{aid}")
        if not aid:
            continue
        base_key = re.sub(r"v\d+$", "", aid.lower())
        if base_key in seen_ids:
            continue
        seen_ids.add(base_key)

        safe_id = _safe_arxiv_slug(aid)
        flat_rel = f"references/arxiv_tex/{safe_id}_flat.tex"
        if aid in perm_map:
            perm_outline_rel = perm_map[aid]
        else:
            au_tag = re.sub(r"[^A-Za-z0-9]+", "", exp_author.capitalize())[:18] if exp_author else ""
            stem_tag = f"{au_tag}_arXiv_{safe_id}" if au_tag else f"arXiv_{safe_id}"
            perm_outline_rel = f"references/notes/{stem_tag}_outline.md"

        if Path(perm_outline_rel).is_file() and Path(flat_rel).is_file():
            summaries.append(
                f"- `arXiv:{aid}`: permanent outline `{perm_outline_rel}` + persistent `.tex` `{flat_rel}` already cached."
            )
            fetched_count += 1
            continue

        def _download_eprint(target_aid: str) -> Tuple[str, bytes, Dict[str, str]]:
            eprint_url = f"https://arxiv.org/e-print/{target_aid}"
            req = urllib.request.Request(
                eprint_url,
                headers={"User-Agent": f"MachinaPonens/{MP_VERSION} (academic theorem outline indexer)"},
            )
            try:
                with urllib.request.urlopen(req, timeout=12) as resp:
                    raw_d = resp.read(15_000_001)
            except Exception as exc:
                wlog(f"arXiv e-print fetch skipped for {target_aid}: {str(exc)[:100]}")
                return "error", b"", {}
            if len(raw_d) > 15_000_000:
                wlog(f"arXiv e-print {target_aid} > 15 MB; skipping auto-unpack")
                return "too_large", b"", {}
            return unpack_arxiv_eprint_bytes(raw_d)

        kind, pdf_bytes, files_map = _download_eprint(aid)
        flat_tex = flatten_arxiv_latex_bundle(files_map) if (kind == "latex" and files_map) else ""

        # Verify unpacked author surname against requested metadata; re-resolve via export.arxiv.org API on mismatch (`W4-16`)
        if exp_author and (not flat_tex.strip() or not verify_tex_matches_author(flat_tex, exp_author)):
            resolved = resolve_arxiv_via_export_api(exp_author, exp_title)
            if resolved and resolved[0].lower() != aid.lower():
                wlog(
                    f"arXiv:{aid} did not match author '{exp_author}'; corrected via export.arxiv.org -> arXiv:{resolved[0]}"
                )
                aid = resolved[0]
                safe_id = _safe_arxiv_slug(aid)
                flat_rel = f"references/arxiv_tex/{safe_id}_flat.tex"
                au_tag = re.sub(r"[^A-Za-z0-9]+", "", exp_author.capitalize())[:18]
                perm_outline_rel = perm_map.get(aid) or f"references/notes/{au_tag}_arXiv_{safe_id}_outline.md"
                kind, pdf_bytes, files_map = _download_eprint(aid)
                flat_tex = flatten_arxiv_latex_bundle(files_map) if (kind == "latex" and files_map) else ""

        if kind == "latex" and flat_tex.strip():
            arxiv_tex_dir.mkdir(parents=True, exist_ok=True)
            ensure_arxiv_tex_gitignored()
            fp = Path(flat_rel)
            with fp.open("w", encoding="utf-8", newline="\n") as f:
                f.write(flat_tex)

            ref_notes_dir.mkdir(parents=True, exist_ok=True)
            outline_md = extract_latex_outline_markdown(
                flat_tex, f"arXiv:{aid}", flat_rel_path=flat_rel, max_bytes=24_000
            )
            with Path(perm_outline_rel).open("w", encoding="utf-8", newline="\n") as f:
                f.write(outline_md)
            summaries.append(
                f"- `arXiv:{aid}`: permanent 24 KB theorem outline `{perm_outline_rel}` + persistent flat `.tex` `{flat_rel}` "
                "(read outline FIRST, then targeted 40-80L `StartLine`-`EndLine` slices of the `.tex`!)."
            )
            fetched_count += 1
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
                    f"- `arXiv:{aid}`: PDF-only submission (`{sz_mb:.1f} MB`, `<= 2.5 MB`) saved to `{tmp_pdf_rel}` "
                    "(if read via `read_file`, cache a 15-line digest in `references/notes/` immediately)."
                )
            else:
                summaries.append(
                    f"- `arXiv:{aid}`: PDF-only submission (`{sz_mb:.1f} MB > 2.5 MB`); skipped raw PDF caching."
                )
            fetched_count += 1

    return summaries, preserved


def index_local_charter_tex_manuscripts_on_startup() -> List[Tuple[str, str]]:
    """Auto-generate `24` KB local `.tex` outlines for Charter §3 manuscripts (`U7.2`, `U24`)."""
    outlines_created: List[Tuple[str, str]] = []
    tex_rels = detect_unvetted_tex_in_charter()
    if not tex_rels:
        return outlines_created
    ref_notes_dir = Path("references/notes")
    for rel_t in tex_rels:
        tp = Path(rel_t)
        if not tp.is_file():
            continue
        try:
            raw_tex = tp.read_text(encoding="utf-8", errors="replace")
            stem_clean = re.sub(r"[^A-Za-z0-9_-]+", "_", tp.stem)[:48].strip("_") or "manuscript"
            out_rel = f"references/notes/{stem_clean}_local_outline.md"
            out_path = Path(out_rel)
            # Refresh if missing or source `.tex` is newer than cached outline
            if not out_path.is_file() or tp.stat().st_mtime > out_path.stat().st_mtime:
                flat = _strip_latex_comments_and_blobs(raw_tex)
                md = extract_latex_outline_markdown(
                    flat, f"Local:{rel_t}", flat_rel_path=rel_t, max_bytes=24_000
                )
                ref_notes_dir.mkdir(parents=True, exist_ok=True)
                with out_path.open("w", encoding="utf-8", newline="\n") as f:
                    f.write(md)
                outlines_created.append((stem_clean, md))
            else:
                outlines_created.append((stem_clean, out_path.read_text(encoding="utf-8", errors="replace")))
        except Exception:
            pass
    if outlines_created:
        init_or_update_audit_ledger(local_tex_outlines=outlines_created)
    return outlines_created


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

    # Gather protected tokens from Root + ALL sibling track Charters & `RESEARCH_STATE.md` (`B14`), local PDFs, and `references/notes/`
    ref_texts: List[str] = []
    cand_files: List[Path] = [Path("PROJECT_CHARTER.md"), Path("RESEARCH_STATE.md"), Path(state_path)]
    if track_charter_path:
        cand_files.append(Path(track_charter_path))
    tracks_root_p = Path("auto_notes/tracks")
    if tracks_root_p.is_dir():
        for tdir in sorted(tracks_root_p.iterdir()):
            if tdir.is_dir():
                cand_files.append(tdir / "TRACK_CHARTER.md")
                cand_files.append(tdir / "RESEARCH_STATE.md")
    seen_p: Set[str] = set()
    for p_cand in cand_files:
        if p_cand is not None and p_cand.is_file():
            key_p = str(p_cand.resolve())
            if key_p in seen_p:
                continue
            seen_p.add(key_p)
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
        s_low = s.lower()
        if idx < 15 and s.startswith(">") and (
            "read local pdfs natively via `read_file`" in s_low
            or ("read_file" in s_low and ".pdf" in s_low and "2.5" not in s_low and "outline" not in s_low)
        ):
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
            # Sweep BOTH checked `- [x]` and unchecked `- [ ]` / numbered free `arXiv:` bullets out of §1 (`W4-5.1`)
            is_bullet = bool(
                re.match(r"^[-*]\s*(?:\[[xX\s]\]\s*)?", s)
                or re.match(r"^\d+\.\s+", s)
            )
            aids = extract_arxiv_ids([s]) if is_bullet else []
            if aids:
                aid = aids[0]
                author, yr, title_tok, _ = _extract_citation_dedup_key(s)
                stem_parts = [p for p in (author.capitalize() if author else "", yr, title_tok[:18]) if p]
                stem = "_".join(stem_parts) if len(stem_parts) >= 2 else f"arxiv_{_safe_arxiv_slug(aid)}"
                clean_stem = re.sub(r"[^A-Za-z0-9_-]+", "_", stem)[:48].strip("_")
                perm_rel = f"references/notes/{clean_stem}_outline.md"
                swept_arxiv_targets[aid] = perm_rel
                cleaned_item = re.sub(r"^([-*])\s*\[[xX\s]\]\s+", r"\1 ", s)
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


def sync_session_brief_pdfs_to_literature(
    brief_rel: str, extra_pdfs: Iterable[str] = ()
) -> int:
    """Parse `SESSION_BRIEF.md` §4 paywalled PDFs + `SYNTH_SCHEMA["requested_pdfs"]` -> dedup into `LITERATURE.md` §1 (`W4-5.2`)."""
    collected: List[str] = [str(x).strip() for x in (extra_pdfs or []) if str(x).strip()]
    bp = Path(brief_rel)
    if bp.is_file():
        try:
            in_sec4 = False
            for ln in bp.read_text(encoding="utf-8", errors="replace").splitlines():
                s = ln.strip()
                if s.startswith("## "):
                    in_sec4 = bool(
                        re.search(r"paywalled|requested\s+pdfs?|##\s+4\.", s, flags=re.IGNORECASE)
                    )
                    continue
                if in_sec4 and re.match(r"^(?:[-*]|\d+\.)\s+", s):
                    item = re.sub(r"^(?:[-*]|\d+\.)\s*(?:\[\s*\]\s*)?", "", s).strip()
                    if item and not item.lower().startswith(("none", "no paywalled")):
                        collected.append(item)
        except Exception:
            pass
    if not collected:
        return 0
    lit_path = Path("references/LITERATURE.md")
    lit_path.parent.mkdir(parents=True, exist_ok=True)
    if not lit_path.is_file():
        lit_path.write_text(
            "# Cached Literature Index (`references/LITERATURE.md`)\n\n"
            "## 1. Paywalled / Institutional-Access PDFs Only (Free arXiv Preprints Are Fetched Automatically)\n\n"
            "## 2. Compact Cached Papers Index (1 Line `<= 250` Chars per Paper)\n",
            encoding="utf-8",
        )
    try:
        lines = lit_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception:
        return 0
    sec1_idx = None
    sec2_idx = None
    for idx, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("## "):
            if sec1_idx is None and re.search(r"requested\s+pdfs?|paywalled|missing\s+pdfs?", s, flags=re.IGNORECASE):
                sec1_idx = idx
            elif sec1_idx is not None and sec2_idx is None:
                sec2_idx = idx
    if sec1_idx is None:
        return 0
    end1 = sec2_idx if sec2_idx is not None else len(lines)
    existing_sec1 = [
        re.sub(r"^[-*]\s*(?:\[[xX\s]\]\s*)?", "", ln.strip())
        for ln in lines[sec1_idx + 1 : end1]
        if re.match(r"^\s*(?:[-*]|\d+\.)\s+", ln)
    ]
    merged = normalize_requested_pdf_list(existing_sec1, collected)
    # Find strictly newly added entries relative to `existing_sec1`
    existing_norm = normalize_requested_pdf_list(existing_sec1, [])
    existing_keys = {_extract_citation_dedup_key(x)[:3] for x in existing_norm}
    new_lines: List[str] = []
    for item in merged:
        k3 = _extract_citation_dedup_key(item)[:3]
        if item not in existing_norm and (not (k3[0] and k3[1]) or k3 not in existing_keys):
            new_lines.append(f"- [ ] {item}")
            existing_keys.add(k3)
    if not new_lines:
        return 0
    updated_lines = lines[:end1] + new_lines + [""] + lines[end1:]
    try:
        with lit_path.open("w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(updated_lines).rstrip() + "\n")
        return len(new_lines)
    except Exception:
        return 0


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
    if not tb.is_file() and track and track_root != ".":
        leg = Path(track_root) / "checks" / "testbed.py"
        if leg.is_file():
            tb = leg
    if tb.is_file():
        try:
            lc = len(tb.read_text(encoding="utf-8", errors="replace").splitlines())
        except Exception:
            lc = 0
        tb_rel = str(tb).replace("\\", "/")
        return f"`{tb_rel}` (`{lc}L <= 350L` executable invariant & helper testbed — import and run in discovery/verifier scripts!)"
    return f"`{checks_dir}/testbed.py` (`<= 350L` reusable stdlib invariant & helper module — create when Charter §2 defines baseline prototypes)"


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
                    if re.match(r"^[-*]\s*\[[xX]\]", s):
                        continue
                    if re.search(r"`?\[(?:CLOSED|RESOLVED|DONE|DROPPED|PARKED)\b", s, flags=re.IGNORECASE):
                        continue
                    cand = re.sub(r"^(?:[-*]|\d+\.)\s*(?:\[\s*\]\s*)?", "", s).strip()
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


# ---------------------------------------------------------------------------
# Top-Level JSON Schemas & Shared Cognitive Rules (v0.5.1 — directly testable)
# ---------------------------------------------------------------------------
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

TWO_SIDED_SEARCH_WEB_RULE = (
    "TWO-SIDED BIBLIOGRAPHIC `search_web` PROTOCOL (MANDATORY!): "
    "(1) **FORBIDDEN:** Boolean `OR`/`AND` keyword chains (`\"A\" OR \"B\"`) AND `Yes/No` mathematical truth questions "
    "(`\"Does every...\"`, `\"Is it true that...\"`, which cause grounded search LLMs to improvise false proofs!). "
    "(2) **REQUIRED:** Concise natural-language **paper-retrieval requests** naming complementary neighboring-field "
    "vocabularies separately (*\"Which papers and authors in [neighboring field] characterize or construct [object / "
    "inequality / threshold], including 2018-2026 follow-ups?\"*) plus targeted author/title lookup. "
    "(3) **EPISTEMIC GUARD:** Use `search_web` summaries STRICTLY to identify titles, authors, years, and `arXiv:` IDs "
    "(then fetch the `.tex` outline via `arxiv_ids_to_fetch`!). NEVER trust or cite a proof, disproof, or formula "
    "improvised inside the `search_web` summary text itself."
)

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
        "community_native_search_terms": {"type": "array", "items": {"type": "string"}},
        "desugared_queries_and_hits": {"type": "array", "items": {"type": "string"}},
        "arxiv_ids_to_fetch": {"type": "array", "items": {"type": "string"}},
        "definition_decompilation_and_smell_check": {"type": "string"},
        "gate_audit_summary": {"type": "string"},
        "selected_angle": {"type": "string"},
        "headline_question": {"type": "string"},
        "target_core_pillar": {"type": "string"},
        "ambient_change_kind": {"type": "string", "enum": AMBIENT_CHANGE_ENUM},
        "single_theorem_contract": {"type": "string"},
        "pi_pushbacks": {"type": "array", "items": {"type": "string"}},
        "deferred_leads": {"type": "array", "items": {"type": "string"}},
        "requested_pdfs": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "community_native_search_terms",
        "desugared_queries_and_hits",
        "arxiv_ids_to_fetch",
        "definition_decompilation_and_smell_check",
        "gate_audit_summary",
        "selected_angle",
        "headline_question",
        "target_core_pillar",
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
                "peeled_or_trivial_abort",
                "blocked_on_human",
                "session_complete",
            ],
        },
        "draft_path": {"type": "string"},
        "top_level_theorem_count": {"type": "integer"},
        "used_hypotheses_audit": {"type": "string"},
        "delicate_step_to_check": {"type": "string"},
        "verifier_scope": {"type": "string"},
        "closed_backlog_items": {"type": "array", "items": {"type": "string"}},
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
        "verifier_scope",
        "closed_backlog_items",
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
        "proof_skeleton_steps": {"type": "array", "items": {"type": "string"}},
        "cited_dependency_hypothesis_audit": {"type": "string"},
        "hardest_nonfinite_step_attack": {"type": "string"},
        "hostile_rejection_case": {"type": "string"},
        "definition_and_unification_quality_audit": {"type": "string"},
        "what_survives_removing_wrapper": {"type": "string"},
        "scope_boundary_caveat": {"type": "string"},
        "top_level_theorem_count": {"type": "integer"},
        "unbundled_clause_count": {"type": "integer"},
        "ambient_change_kind": {"type": "string", "enum": AMBIENT_CHANGE_ENUM},
        "uses_extra_set_axioms_beyond_charter": {"type": "boolean"},
        "relies_on_unconceptualized_numerical_certificate": {"type": "boolean"},
        "tautology_clause_detected": {"type": "boolean"},
        "micro_typo_only_after_rebuttal": {"type": "boolean"},
        "clean_slug": {"type": "string"},
        "rigor_verdict": {
            "type": "string",
            "enum": ["VERIFIED", "MINOR_ERRATA", "GAP", "REFUTED"],
        },
        "clarity_verdict": {
            "type": "string",
            "enum": ["CRISP", "NEEDS_RECAST", "SLOP_DISCARD"],
        },
        "novelty_verdict": {"type": "string", "enum": NOVELTY_ENUM},
        "framework_role": {"type": "string", "enum": FRAMEWORK_ROLE_ENUM},
        "retired_formulations": {"type": "array", "items": {"type": "string"}},
        "closed_backlog_items": {"type": "array", "items": {"type": "string"}},
        "completed_ladder_stage": {"type": "string"},
        "next_active_conjecture": {"type": "string"},
        "audit_ledger_updates": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "section_id": {"type": "string"},
                    "claim_label": {"type": "string"},
                    "line_range": {"type": "string"},
                    "status": {
                        "type": "string",
                        "enum": [
                            "UNVETTED",
                            "VERIFIED_INTACT",
                            "PROSE_SCOPE_TIGHTENED",
                            "PROOF_GAP_REPAIRED",
                            "REFUTED",
                        ],
                    },
                },
                "required": ["section_id", "claim_label", "line_range", "status"],
            },
        },
        "reconcile_charter_hypothesis_refutation": {"type": "string"},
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
        "proof_skeleton_steps",
        "cited_dependency_hypothesis_audit",
        "hardest_nonfinite_step_attack",
        "hostile_rejection_case",
        "definition_and_unification_quality_audit",
        "what_survives_removing_wrapper",
        "scope_boundary_caveat",
        "top_level_theorem_count",
        "unbundled_clause_count",
        "ambient_change_kind",
        "uses_extra_set_axioms_beyond_charter",
        "relies_on_unconceptualized_numerical_certificate",
        "tautology_clause_detected",
        "micro_typo_only_after_rebuttal",
        "clean_slug",
        "rigor_verdict",
        "clarity_verdict",
        "novelty_verdict",
        "framework_role",
        "retired_formulations",
        "closed_backlog_items",
        "completed_ladder_stage",
        "next_active_conjecture",
        "audit_ledger_updates",
        "reconcile_charter_hypothesis_refutation",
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

STATE_SCRIBE_SCHEMA = {
    "type": "object",
    "properties": {
        "updated_state": {"type": "boolean"},
        "updated_literature": {"type": "boolean"},
        "updated_concept_guide": {"type": "boolean"},
        "summary": {"type": "string"},
    },
    "required": [
        "updated_state",
        "updated_literature",
        "updated_concept_guide",
        "summary",
    ],
}

META_SCHEMA = {
    "type": "object",
    "properties": {
        "desugared_prior_art_and_peeling_checks": {"type": "array", "items": {"type": "string"}},
        "health_assessment": {
            "type": "string",
            "enum": ["PRODUCTIVE", "PIVOT_RECOMMENDED", "STOP_EARLY"],
        },
        "updated_mode": {"type": "string", "enum": ["balanced", "explore", "deepen", "unify"]},
        "updated_strategy": {"type": "string", "enum": ["standard", "tournament"]},
        "updated_direction": {"type": "string"},
        "completed_ladder_stage": {"type": "string"},
        "next_active_conjecture": {"type": "string"},
        "substance_verdict": {"type": "string"},
        "plain_english_summary": {"type": "string"},
        "requested_pdfs": {"type": "array", "items": {"type": "string"}},
        "escalate_to_carbon": {"type": "boolean"},
        "carbon_escalation_kind": {"type": "string", "enum": ["proof_crux", "concept_unify"]},
        "carbon_node_name": {"type": "string"},
        "carbon_prompt_brief": {"type": "string"},
    },
    "required": [
        "desugared_prior_art_and_peeling_checks",
        "health_assessment",
        "updated_mode",
        "updated_strategy",
        "updated_direction",
        "completed_ladder_stage",
        "next_active_conjecture",
        "substance_verdict",
        "plain_english_summary",
        "requested_pdfs",
        "escalate_to_carbon",
        "carbon_escalation_kind",
        "carbon_node_name",
        "carbon_prompt_brief",
    ],
}

CAMPAIGN_REFEREE_SCHEMA = {
    "type": "object",
    "properties": {
        "jargon_free_textbook_decompilation": {"type": "string"},
        "campaign_verdict": {
            "type": "string",
            "enum": [
                "GENUINE_CONCEPTUAL_ADVANCE",
                "SOLID_TECHNICAL_PROGRESS",
                "COMBINATORIAL_DRIFT",
                "SPINE_REGRESSION_DETECTED",
                "DECORATIVE_REPACKAGING",
            ],
        },
        "manuscript_section_broken": {"type": "string"},
        "invalidated_notes": {"type": "array", "items": {"type": "string"}},
        "axiom_independence_and_demotions": {"type": "string"},
        "machinery_necessity_verdict": {"type": "string"},
        "fragile_seams_and_human_checklist": {"type": "string"},
        "freeze_drift_basin": {"type": "string"},
        "reconcile_charter_hypothesis_refutation": {"type": "string"},
        "preempt_next_direction": {"type": "string"},
        "request_carbon_kind": {
            "type": "string",
            "enum": ["none", "proof_crux", "concept_unify"],
        },
        "carbon_brief": {"type": "string"},
        "stop_early": {"type": "boolean"},
        "independent_referee_critique": {"type": "string"},
    },
    "required": [
        "jargon_free_textbook_decompilation",
        "campaign_verdict",
        "manuscript_section_broken",
        "invalidated_notes",
        "axiom_independence_and_demotions",
        "machinery_necessity_verdict",
        "fragile_seams_and_human_checklist",
        "freeze_drift_basin",
        "reconcile_charter_hypothesis_refutation",
        "preempt_next_direction",
        "request_carbon_kind",
        "carbon_brief",
        "stop_early",
        "independent_referee_critique",
    ],
}

PRIOR_ART_SCHEMA = {
    "type": "object",
    "properties": {
        "community_native_search_terms": {"type": "array", "items": {"type": "string"}},
        "audited_claims": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "cycle_id": {"type": "string"},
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
                    "recommended_novelty_verdict": {"type": "string", "enum": NOVELTY_ENUM},
                    "citation_and_delta": {"type": "string"},
                },
                "required": [
                    "cycle_id",
                    "claim",
                    "desugared_core",
                    "status",
                    "recommended_novelty_verdict",
                    "citation_and_delta",
                ],
            },
        },
        "requested_pdfs": {"type": "array", "items": {"type": "string"}},
        "summary_note": {"type": "string"},
    },
    "required": ["community_native_search_terms", "audited_claims", "requested_pdfs", "summary_note"],
}

SYNTH_SCHEMA = {
    "type": "object",
    "properties": {
        "brief_path": {"type": "string"},
        "backlog_updated": {"type": "boolean"},
        "headline": {"type": "string"},
        "substance_verdict": {"type": "string"},
        "carbon_escalations_count": {"type": "integer"},
        "requested_pdfs": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "brief_path",
        "backlog_updated",
        "headline",
        "substance_verdict",
        "carbon_escalations_count",
        "requested_pdfs",
    ],
}

TOURNAMENT_PITCH_ROLES = [
    {"key": "direct", "role": "Direct Classical-First Prover"},
    {"key": "skeptic", "role": "Hostile Skeptic & Classical Reducer"},
    {"key": "unifier", "role": "Unchained Proof-Reading Unifier"},
]

ROTATING_METHOD_PRIORS = [
    (
        "Algebraic / Spectral / Character Invariant",
        "Attack via an explicit algebraic character, polynomial/spectrum invariant, quotient homomorphism, or exact finite-field/quadratic witness rather than a generic closure wrapper.",
    ),
    (
        "Variational / Minimax / Dual Certificate",
        "Attack via an exact Farkas/LP dual certificate, symmetry-averaged orbit quotient (`n=2,3,4` scaling tower), or extremal point / minimax obstruction.",
    ),
    (
        "Explicit Separating Prototype Construction",
        "Construct a minimal concrete counterexample or separating finite/topological prototype directly via `< 5s` Python probing to pinpoint the exact sharpest boundary.",
    ),
]


async def _run_workflow_main() -> None:
    """Main Machina Ponens v0.5.1 workflow entrypoint executed by Antigravity `run_workflow`."""
    global start_sha, fast_wrap_up
    _init_runtime_context(args)

    if cwd_guard_failed:
        cwd_err = (
            f"Refusing to start Machina Ponens in '{repo_root_posix}': directory does not contain "
            ".git, PROJECT_CHARTER.md, RESEARCH_STATE.md, auto_notes/, or references/. Always pass "
            "explicit Cwd='<abs_repo_root>' to run_workflow (or pass allow_init=True on a fresh folder)."
        )
        wlog(cwd_err)
        print(json.dumps({"status": "error", "track": track_label, "error": cwd_err}, indent=2))
        return

    if track_required_list is not None:
        tr_msg = (
            f"Multi-track repository detected (`auto_notes/tracks/`: {', '.join(track_required_list)}) "
            "with no root `RESEARCH_STATE.md`. Ask the user which track to run (`ask_question`) and pass "
            "explicit `track: '<name>'` (or `track: 'root'` to force root)."
        )
        wlog(tr_msg)
        print(
            json.dumps(
                {
                    "status": "track_required",
                    "available_tracks": track_required_list,
                    "message": tr_msg,
                },
                indent=2,
            )
        )
        return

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
                cleanup_tmp_checks(include_orphaned_drafts=False, clean_pycache_tmp=True)
        except Exception:
            try:
                lock_path.unlink(missing_ok=True)
                cleanup_tmp_checks(include_orphaned_drafts=False, clean_pycache_tmp=True)
            except Exception:
                pass

    if lock_conflict_pid is not None:
        msg = (
            f"Another Machina Ponens process (pid={lock_conflict_pid}) is already "
            f"active for track '{track_label}'; exiting to prevent duplicate runs."
        )
        wlog(msg)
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
        return

    try:
        # Reset per-invocation verbose log file header
        try:
            workflow_log_path.parent.mkdir(parents=True, exist_ok=True)
            workflow_log_path.write_text(
                f"=== Machina Ponens v{MP_VERSION} | session={session_id} | track={track_label} ===\n",
                encoding="utf-8",
            )
        except Exception:
            pass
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

        # Preserve incoming `_draft_carbon-<k>.md` AND `_draft_cycle-<k>.md` across startup cleanup (`B2`, v0.5.1)!
        startup_preserve: Set[Path] = set()
        if incoming_carbon_draft_path and Path(incoming_carbon_draft_path).exists():
            startup_preserve.add(Path(incoming_carbon_draft_path))
        if incoming_regular_draft_path and Path(incoming_regular_draft_path).exists():
            startup_preserve.add(Path(incoming_regular_draft_path))

        cleaned_startup = cleanup_tmp_checks(
            include_orphaned_drafts=True,
            preserve_paths=startup_preserve,
            clean_pycache_tmp=True,
        )
        if cleaned_startup:
            wlog(f"Cleaned {cleaned_startup} leftover draft/_tmp_/__pycache__ file(s) on startup")
        ensure_arxiv_tex_gitignored()
        swept_cnt, swept_targets = sanitize_legacy_literature_md()
        if swept_cnt:
            wlog(f"Swept {swept_cnt} free arXiv item(s) out of LITERATURE.md §1 into §2")
            if not synthesize_only and swept_targets:
                s_sums, s_tmp = fetch_and_index_arxiv_preprints(
                    list(swept_targets.keys()),
                    permanent_notes_map=swept_targets,
                    max_fetch=4,
                )
                for tp in s_tmp:
                    try:
                        tp.unlink(missing_ok=True)
                    except Exception:
                        pass
                if s_sums:
                    wlog(f"Auto-indexed {len(s_sums)} swept arXiv outline(s) into references/notes/")
        lit_compaction_note = compact_oversized_literature_md(42_000)
        if lit_compaction_note:
            wlog(lit_compaction_note)
        if not synthesize_only and not fast_wrap_up:
            indexed_startup = index_unindexed_local_arxiv_pdfs_on_startup(4)
            if indexed_startup:
                wlog(f"Indexed {indexed_startup} local arXiv PDF outline(s) into references/notes/")
            local_tex_indexed = index_local_charter_tex_manuscripts_on_startup()
            if local_tex_indexed:
                wlog(f"Indexed {len(local_tex_indexed)} Charter §3 local `.tex` outline(s) & synced `{audit_ledger_path}`")
        stale_spine_flag, stale_spine_note = detect_stale_spine_vs_charter()
        if stale_spine_flag:
            wlog(stale_spine_note)
        pre_ok, pre_git_detail = git_commit_track_files(
            f"research({track_label}): pre-cycle sync (charter, literature index & backlog)"
        )
        if not pre_ok:
            wlog(f"Pre-cycle git sync warning: {pre_git_detail}")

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
                "necessity/explanatory-inheritance theorems, subtractive organizing notions, and downward drops."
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
                "UNIFY (ENGINE-LEMMA & DEFINITION FACTORIZATION — NO SURVEY TABLES, NO HORIZONTAL PORTS!): "
                "Read recent full proofs, peel wrappers, audit the Active Working Spine for morphism factorization "
                "and axiom-independence demotions (`C_{-i} |- C_i`), and prove ONE common engine lemma or downward "
                "drop retiring pre-existing older formulations to §5."
            ),
        }

        WORKSPACE_TOOL_PATH_RULE = (
            f"WORKSPACE BOUNDARY: Repo root is `{repo_root_posix}`. Every file tool `Path` MUST resolve "
            f"inside `{repo_root_posix}/` (never touch sibling repos, never swap `{track_label}` for repo root, "
            f"never emit dummy `edit_file` calls)."
        )

        ROLE_SAFETY_REMINDER = (
            f"{WORKSPACE_TOOL_PATH_RULE} Follow `AGENTS.md` (v{MP_VERSION}): (1) Portable file-relative forward-slash links ONLY "
            f"in repo `.md` files; (2) Read `references/notes/*_outline.md` & `references/arxiv_tex/*_flat.tex` FIRST "
            f"(never `pypdf`; raw `references/*.pdf` only if `<= 2.5 MB` & unindexed); (3) Stdlib-only Python in `{checks_dir}/` "
            f"(reuse `{checks_dir}/testbed.py` `<= 350L` and `stdlib_discovery_primitives.py`; `WaitMsBeforeAsync: 10000`, "
            f"`NotificationTimeoutSeconds: 60`, 45s loop guard); (4) ONE atomic question & ONE theorem (`<= 2,600`w regular / "
            f"`<= 3,000`w unify, `<= 3` new defs or `<= 4` on Stage-1/Unify, `[Ambient | Foundation | Frozen-Quantifiers]` "
            f"headers on every Lemma/Theorem, `[PROVED HERE]`/`[VERIFIED-INTERNAL: ...]`/`[CITES: Author Year]` tags, 1 step/line; "
            f"omit `## Audit & Verification Footer`; zero shell `wc`/`Get-Item` checks); (5) Audit transitive `[CITES]` & "
            f"`[VERIFIED-INTERNAL]` regimes (never conflate ZF+LEM with constructive topos proofs; zero abstract-only theorems; "
            f"zero custom `.tex` macros in Markdown); (6) After `finish`, reply `Done.`"
        )

        STAGE_TIMEOUT_PITCH_SEC = 18 * 60.0
        STAGE_TIMEOUT_PI_CRITIC_SEC = 16 * 60.0
        STAGE_TIMEOUT_PROVER_SEC = 65 * 60.0
        STAGE_TIMEOUT_TRIM_SEC = 18 * 60.0
        STAGE_TIMEOUT_REBUTTAL_SEC = 15 * 60.0
        STAGE_TIMEOUT_MINOR_REBUTTAL_SEC = 8 * 60.0
        STAGE_TIMEOUT_REFEREE_SEC = 32 * 60.0
        STAGE_TIMEOUT_SCRIBE_SEC = 10 * 60.0
        STAGE_TIMEOUT_META_SEC = 28 * 60.0
        STAGE_TIMEOUT_CAMPAIGN_REF_SEC = 14 * 60.0
        STAGE_TIMEOUT_PRIOR_ART_SEC = 25 * 60.0
        STAGE_TIMEOUT_SYNTH_SEC = 28 * 60.0

        class StageWallTimeoutError(Exception):
            """Non-retryable catastrophe wall-clock ceiling for a single subagent turn."""
            pass

        class QuotaExhaustedError(Exception):
            """Non-retryable multi-hour quota wall (`HTTP 429` individual/weekly/5h reset -> 0-LLM fast_wrap_up, `B2`)."""
            pass

        def _is_quota_exhausted_exc(exc: Exception) -> bool:
            if isinstance(exc, QuotaExhaustedError):
                return True
            err_low = str(exc).lower()
            if any(
                k in err_low
                for k in (
                    "individual quota reached",
                    "quota exhausted",
                    "weekly limit",
                    "5-hour limit",
                    "five hour limit",
                )
            ):
                return True
            if "429" in err_low and re.search(r"resets?\s+in\s+\d+\s*(?:h|hr|hour|d|day)", err_low):
                return True
            return False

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
            "no capacity available",
            "reset",
            "eof",
            "deadline",
            "output token limit",
            "without calling finish",
            "no summary",
        )

        def _is_retryable_exc(exc: Exception) -> bool:
            if isinstance(exc, (StageWallTimeoutError, QuotaExhaustedError)) or _is_quota_exhausted_exc(exc):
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
            """Stateful-handle retry (`retries=3`, `(15, 45, 90)` backoff on `HTTP 503`/capacity on the SAME pinned model tier, `U19.3`)."""
            role_name = role or "Workflow Agent"
            backoffs = [
                15.0 + random.uniform(0.0, 5.0),
                45.0 + random.uniform(0.0, 10.0),
                90.0 + random.uniform(0.0, 15.0),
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
                        if _is_quota_exhausted_exc(exc):
                            pop_and_free_handle(one_box, "_h")
                            raise QuotaExhaustedError(str(exc)) from exc
                        if not _is_retryable_exc(exc) or attempt >= len(backoffs):
                            raise
                        wait_s = backoffs[attempt]
                        wlog(
                            f"Transient/capacity error on '{role_name}' (attempt {attempt + 1}/{len(backoffs)}: "
                            f"{str(exc)[:110]}); retrying same model tier in {wait_s:.0f}s..."
                        )
                        await asyncio.sleep(wait_s)
                        if nudged_once and attempt >= 1:
                            pop_and_free_handle(one_box, "_h")
                            one_box["_h"] = agent(role=f"{role_name} (Fresh Retry)")
                            nudged_once = False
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
            """Duplicate-safe retry (`retries=3`, `(15, 45, 90)` backoff on same pinned tier, `U19.3`)."""
            backoffs = [
                15.0 + random.uniform(0.0, 5.0),
                45.0 + random.uniform(0.0, 10.0),
                90.0 + random.uniform(0.0, 15.0),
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
                    if _is_quota_exhausted_exc(exc):
                        pop_and_free_handle(handles_dict, key)
                        raise QuotaExhaustedError(str(exc)) from exc
                    if not _is_retryable_exc(exc):
                        raise
                    if attempt < len(backoffs):
                        wait_s = backoffs[attempt]
                        wlog(
                            f"Transient/capacity error on stateful '{role_name}' (attempt {attempt + 1}/{len(backoffs)}: "
                            f"{str(exc)[:100]}); retrying same model tier in {wait_s:.0f}s..."
                        )
                        await asyncio.sleep(wait_s)
                        if attempt >= 2 and cold_fallback_prompt is None:
                            pop_and_free_handle(handles_dict, key)
                            handles_dict[key] = agent(role=role_name)
                        continue
                    if cold_fallback_prompt is not None:
                        wlog(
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

        # Local mutable session state (nested async helpers use `nonlocal`)
        cur_verified_passes = verified_passes_this_session
        cur_attempted_passes = attempted_passes_this_session
        cur_regular_cycles = regular_cycles_this_session
        cur_notes_since_unify = notes_since_last_unify
        cur_force_inprocess_unify_next = force_inprocess_unify_next
        cur_working_spine_consolidated = working_spine_consolidated
        cur_carbon_seq = carbon_seq
        cur_carbon_budget = carbon_budget_remaining
        cur_already_escalated = list(already_escalated_nodes)
        cur_already_escalated_lower = set(already_escalated_lower)
        cur_cycles_since_meta = cycles_since_meta
        cur_last_meta_epoch = last_meta_epoch
        cur_active_strategy = active_strategy
        cur_adaptive_burst = adaptive_burst_active
        cur_wrapup_reserve = wrapup_reserve_min
        cur_min_cycle_margin = min_cycle_margin_min
        cur_pass_durations = list(pass_durations_min_in)
        cur_queued_ladder_steps = list(queued_ladder_steps_in)
        cur_foundational_ladder = list(foundational_ladder_in)
        if not cur_foundational_ladder:
            cur_foundational_ladder = parse_ladder_from_research_state()
        if not cur_foundational_ladder and (cycle_offset == 0 or detect_unsettled_foundations(active_direction_in)):
            cur_foundational_ladder = init_default_foundational_ladder(spine_archetype)
            sync_ladder_in_research_state(cur_foundational_ladder)
        cur_active_conjecture = dict(active_conjecture_in)
        cur_last_prior_art_cycle = last_prior_art_audited_cycle_in
        cur_pending_prior_art_notes = list(pending_prior_art_notes_in)
        cur_last_campaign_ref_cycle = last_campaign_referee_cycle_in
        cur_drift_referee_strikes = drift_referee_strikes_in
        cur_method_prior_idx = method_prior_idx_in
        cur_charter_refutation_alert = ""
        cur_req_carbon_next = request_carbon_next
        cur_req_carbon_brief = requested_carbon_brief

        wlog(
            f"Starting research-cycle v{MP_VERSION} | session={session_id} | track={track_label} "
            f"| foundation={primary_foundation} | archetype={spine_archetype} | quota_policy={low_quota_policy} "
            f"| mode={active_mode_in} | strategy={strategy} (active={cur_active_strategy}) | slice={cycles_per_slice} "
            f"| rem={(session_deadline_epoch - start_time) / 60.0:.0f}m | margin={cur_min_cycle_margin:.1f}m "
            f"| offset={cycle_offset} (passes={cur_verified_passes}/{max_session_cycles}, reg={cur_regular_cycles}) "
            f"| notes_since_unify={cur_notes_since_unify} | carbon={cur_carbon_budget} "
            f"| carbon_draft={bool(incoming_carbon_draft_path)} | reg_draft={bool(incoming_regular_draft_path)} "
            f"| synth_only={synthesize_only} | fast_wrap={fast_wrap_up} | standalone_critique={standalone_critique}"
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
        active_regular_draft_path = incoming_regular_draft_path
        active_regular_draft_meta = dict(incoming_regular_draft_meta)

        def _live_draft_preserve_set(exclude: str = "") -> Set[Path]:
            ex_res = Path(exclude).resolve() if exclude else None
            out_set: Set[Path] = set()
            for cand in (active_carbon_draft_path, active_regular_draft_path):
                if cand and Path(cand).is_file():
                    cp = Path(cand).resolve()
                    if ex_res is None or cp != ex_res:
                        out_set.add(cp)
            return out_set
        last_chat_update = ""
        last_meta_update = ""
        last_cycle_record: Optional[Dict[str, Any]] = None
        last_completed_at_hm = datetime.now().strftime("%H:%M")
        last_commit_sha = get_git_head()
        cycles_executed_in_slice = 0

        def merge_pdfs(new_items: List[str]) -> None:
            merged = normalize_requested_pdf_list(requested_pdfs, new_items or [])
            requested_pdfs[:] = merged

        def append_to_search_ledger(cycle_tag: str, queries_hits: Iterable[str]) -> None:
            existing_low = {x.lower() for x in session_search_ledger}
            for qh in queries_hits or ():
                s = re.sub(r"\s+", " ", str(qh or "")).strip()[:220]
                if not s:
                    continue
                q_flags = lint_search_query(s)
                if q_flags:
                    wlog(f"Search query lint [{cycle_tag}] flagged {q_flags}: '{s[:90]}'")
                entry = f"[{cycle_tag}] {s}"
                if entry.lower() not in existing_low:
                    session_search_ledger.append(entry)
                    existing_low.add(entry.lower())
            if len(session_search_ledger) > 28:
                del session_search_ledger[:-28]

        def _charter_uses_elevated_machinery() -> bool:
            for cp in ([Path(track_charter_path)] if track_charter_path else []) + [Path("PROJECT_CHARTER.md")]:
                if not cp.is_file():
                    continue
                try:
                    head_low = cp.read_text(encoding="utf-8", errors="replace")[:3500].lower()
                    if re.search(
                        r"\b(?:locale|localic|point-free|pointfree|sublocale|conic\s+frame|bohrification|"
                        r"topos|powerlocale|esakia|sheaf|sheaves|stack|derived\s+categor|"
                        r"infinity-categor|infty-categor|operad|quantale|c\*-algebra|von\s+neumann|"
                        r"spectral\s+triple|monad|grothendieck|site)\b",
                        head_low,
                    ):
                        return True
                except Exception:
                    pass
            return False

        def detect_post_peeling_identity_trigger() -> Tuple[bool, str]:
            """Trigger immediate Cold Senior Campaign Referee check when a track's core elevated gadget peels away (`B11`)."""
            valid_recent = [c for c in cycle_history if "error" not in c]
            if not valid_recent or not _charter_uses_elevated_machinery():
                return False, ""
            if valid_recent[-1].get("framework_role") == "DECORATIVE_PORT":
                return True, "POST_PEELING_IDENTITY_CHECK (latest pass peeled to DECORATIVE_PORT)"
            if len(valid_recent) >= 2 and all(
                c.get("framework_role") == "NOT_APPLICABLE" for c in valid_recent[-2:]
            ):
                return True, "POST_PEELING_IDENTITY_CHECK (2 consecutive NOT_APPLICABLE passes on elevated-machinery Charter)"
            return False, ""

        def detect_subbasin_stagnation() -> Tuple[bool, str]:
            """Trigger 3-pass sub-basin stagnation check when 3 consecutive passes score SHARPENS_PRIOR_ART with 0 closures & 0 retirements (`B11`)."""
            valid_recent = [c for c in cycle_history if "error" not in c]
            if len(valid_recent) < 3:
                return False, ""
            last_three = valid_recent[-3:]
            if all(
                c.get("novelty_verdict") == "SHARPENS_PRIOR_ART"
                and int(c.get("retired_count") or 0) == 0
                and int(c.get("closed_backlog_count") or 0) == 0
                for c in last_three
            ):
                return True, "3_PASS_SUBBASIN_STAGNATION (3 consecutive SHARPENS_PRIOR_ART passes without retirement or frontier closure)"
            return False, ""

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
            stag_flag, _ = detect_subbasin_stagnation()
            if stag_flag:
                return True
            if cur_cycles_since_meta < 2 or len(valid_recent) < 2:
                return False
            recent_post_meta = [
                c for c in cycle_history[-cur_cycles_since_meta:] if "error" not in c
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
            capped_b, _ = cap_text_words(raw_brief, max_words=160)
            return (
                f"{capped_b}\n\n"
                "SINGLE-THEOREM CARBON SCOPE, PEELING & MINUTE-15 CHECKPOINT GUARD:\n"
                "1. Scope STRICTLY to 1 headline theorem (`<= 2` parts) — route sibling sub-questions to `deferred_leads`.\n"
                "2. Peel every input BEFORE proving: confirm 100% Charter-native/spatial inputs (zero smuggled pointless "
                "meets, zero unrequested `CH`/`MA` axioms beyond Charter ZFC; prove ZFC impossibility/obstruction instead!).\n"
                "3. Turn-1 tool-first (`<= 30s` before first `read_file`/Python call), work 1 lemma/turn, create "
                "`{DRAFT_PATH}` incrementally by minute 15, and wrap up within `<= 40` tool steps / `45m`."
            )

        def build_unify_brief(
            recent_notes_list: List[Tuple[str, int]], focus_hint: str = ""
        ) -> str:
            notes_fmt = format_recent_notes_for_proof_reading(recent_notes_list)
            capped_hint, _ = cap_text_words(focus_hint, max_words=95) if focus_hint.strip() else ("", "")
            focus_blk = f"\n6. Focal Unification Tension: {capped_hint}" if capped_hint else ""
            if spine_archetype == "concrete_object_program":
                arch_line = (
                    "3. **Concrete-Object Program Discipline:** Do NOT wrap proved properties of one concrete "
                    "object into a fabricated post-hoc axiom list or `0/1` / $\\mathbf{2}^2$ toy independence table! Structure "
                    "`RESEARCH_STATE.md` §1 around *Fixed Classical Input -> Canonical Construction/Functor & Naturality "
                    "-> Sharp Theorem / Forced Obstruction + Same-Space Control & Collapse Boundaries*."
                )
            else:
                arch_line = (
                    "3. **Categorical Quartet & Non-Degenerate Independence Audit:** Frame `RESEARCH_STATE.md` §1 around "
                    "*(i) Intrinsic Objects (zero 'Clause 4' existential embeddings), (ii) Morphisms/Naturality, "
                    "(iii) Binary Products/Composition, (iv) Universal Property or Collapse Boundary*. Demote any clause "
                    "$C_i$ implied by $C_{-i}$ into a Representation Theorem; ban `0/1` constant functors & $\\mathbf{2}^2$ toys "
                    "as independence witnesses (put $k \\times k$ matrices in `checks/testbed.py`, NOT prose walls!)."
                )
            return (
                f"ENGINE-LEMMA SUBTRACTIVE UNIFICATION (`archetype={spine_archetype}`, NO SURVEY TABLES, NO HORIZONTAL PORTS!):\n"
                "1. Read the ACTUAL FULL PROOFS of the recent kept notes below end-to-end:\n"
                f"{notes_fmt}\n"
                "2. Prove ONE unifying engine lemma, morphism factorization, or 1-2 level downward ambient drop "
                "(`<= 3,000` body words, `<= 4` new defs) retiring `>= 2` PRE-EXISTING §1-§2 formulations into `RESEARCH_STATE.md` §5.\n"
                f"{arch_line}\n"
                "4. **3-Line Compression & Generative Surplus Test (Anti-'Trenchcoat Unification'):** Your unifying engine MUST satisfy: "
                "(a) every retired result follows in `<= 5` lines without re-importing the old proof; "
                "(b) ZERO disjunctive case-split hypotheses pasting two old setups together; and "
                "(c) genuine generative surplus (strictly weaker ambient, deleted auxiliary definition, or a free boundary/morphism consequence).\n"
                f"5. Sync `{concept_guide_path}` §1 (`<= 12` KB pure tag-free journal prose: ground-up motivation, prototypes, morphisms & clause intuition)."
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
            method_prior_idx_val: int = 0,
            has_active_closure_in_state: bool = False,
        ) -> str:
            notes_fmt = format_recent_notes_for_proof_reading(recent_notes_2)
            unvetted_tex = detect_unvetted_tex_in_charter()
            is_audit_agenda = "audit" in macro_agenda.lower()
            tex_list_fmt = ", ".join(f"`{t}`" for t in unvetted_tex)
            tex_audit_line = (
                f" On opening/audit passes, stress-test read-only Charter §3 draft(s) {tex_list_fmt} claims against small separating prototypes!"
                if (unvetted_tex and (cur_regular_cycles == 0 or is_audit_agenda))
                else ""
            )
            unvetted_ledger_blk = build_unvetted_ledger_digest(
                8, focal_hint=focal_target, cycle_num=cycle_num
            )
            unvetted_section = f"\n{unvetted_ledger_blk}\n" if unvetted_ledger_blk else ""
            siege_section = ""
            if cur_active_conjecture and cur_active_conjecture.get("statement"):
                siege_section = (
                    f"\nACTIVE CONJECTURE TARGET (remaining={cur_active_conjecture.get('siege_cycles_remaining', 1)}): "
                    f"{cur_active_conjecture.get('statement')} | Bottlenecks: {cur_active_conjecture.get('bottleneck_lemmas', [])}\n"
                )
            open_stage = next(
                (st for st in cur_foundational_ladder if str(st.get("status", "open")).lower() != "done"),
                None,
            )
            is_stage1_genesis = bool(
                open_stage and "stage 1" in str(open_stage.get("stage", "")).lower() and not is_audit_agenda and eff_mode != "unify"
            )
            ladder_section = (
                f"\nACTIVE FOUNDATIONAL LADDER STAGE (`archetype={spine_archetype}`): "
                f"{open_stage.get('stage', '')} — {open_stage.get('goal', '')}\n"
                if open_stage
                else ""
            )
            # Trigger Lakatosian Concept-Revision on REFUTED/GAP, verified skeptic collapse/counterexample,
            # Charter-hypothesis refutation, OR reopened spine (in BOTH tournament AND standard mode!)
            valid_hist = [c for c in cycle_history if "error" not in c]
            prev_rec = valid_hist[-1] if valid_hist else {}
            prev_broke = bool(prev_rec.get("rigor_verdict") in ("REFUTED", "GAP"))
            prev_skeptic_hit = bool(
                prev_rec.get("winning_angle") == "skeptic"
                or any(
                    kw in f"{prev_rec.get('node', '')} {prev_rec.get('takeaway', '')}".lower()
                    for kw in ("collapse", "counterexample", "obstruction", "refut")
                )
            )
            charter_refuted_recent = bool(
                cur_charter_refutation_alert
                or "[CHARTER HYPOTHESIS REFUTED" in bundle_txt.upper()
            )
            spine_reopened = "[REOPENED BY CAMPAIGN REFEREE" in bundle_txt.upper()
            lakatos_active = (
                prev_broke or prev_skeptic_hit or charter_refuted_recent or spine_reopened
            ) and eff_mode != "unify"

            if is_stage1_genesis and angle_key in ("direct", "skeptic", "unifier", "standard"):
                if angle_key == "skeptic":
                    stance_block = f"""STANCE — STAGE-1 GENESIS ANGLE 2 (`COLLAPSE & COUNTEREXAMPLE CALIBRATOR`):
- Test naive candidate definitions of BOTH objects AND morphisms/products on `{checks_dir}/_tmp_pitch_c{cycle_num}_skeptic.py` (`< 5s`): prove ONE sharp Collapse/Separation theorem eliminating a flawed candidate.
- **Side-B Collapse-Fallacy Guard:** NEVER claim a topological/order/co-Heyting/duality structure collapses on finite object toys without testing (i) morphisms ($p$-morphisms), (ii) binary/monoidal products (height jumps), and (iii) infinite scaling!"""
                elif angle_key == "unifier":
                    stance_block = f"""STANCE — STAGE-1 GENESIS ANGLE 3 (`UNIVERSAL-PROPERTY & DUAL-VIEWPOINT ARCHITECT`, `archetype={spine_archetype}`):
- DO NOT just tweak direct object-level clauses! Invert the problem via **morphisms, functors, adjunctions, or a dual/quotient characterization**: compare how binary products, quotients, and naturality behave across competing presentations on the Same-Input Baseline, and pitch ONE candidate spine anchored by a universal property or exact comparison functor."""
                elif angle_key == "direct":
                    stance_block = f"""STANCE — STAGE-1 GENESIS ANGLE 1 (`MINIMAL INTRINSIC CANDIDATE`, `archetype={spine_archetype}`):
- DO NOT rush into downstream theorems! Formulate the tightest concrete/intrinsic candidate definition of **(i) Objects / Fixed Classical Input** and **(ii) Morphisms/Naturality** on the Same-Input Baseline (zero existential external embeddings), calibrate it against Two-Sided Prototypes (`checks/testbed.py`), and pitch ONE clean existence/separation theorem."""
                else:
                    stance_block = f"""STANCE — STAGE-1 DEFINITION & MORPHISM GENESIS (`STANDARD`, `archetype={spine_archetype}`):
- DO NOT rush into downstream theorems! Compare 2-3 competing candidate definitions of **(i) Objects / Fixed Input, (ii) Morphisms/Naturality, (iii) Binary Products/Composition** on the Same-Input Baseline against Two-Sided Prototypes (`checks/testbed.py`), eliminate broken variants with explicit witnesses, and pitch ONE minimal intrinsic candidate spine + its first sharp collapse/separation theorem."""
            elif eff_mode == "unify" and angle_key in ("direct", "skeptic", "unifier"):
                if angle_key == "direct":
                    if spine_archetype == "concrete_object_program":
                        stance_block = f"""STANCE — UNIFY ANGLE 1 (`CANONICAL CONSTRUCTION & ENGINE FACTORIZER`, `concrete_object_program`):
- Read full proofs first:\n{notes_fmt}
- Extract ONE common engine lemma factoring repeated constructions/proofs on the fixed classical input, retiring pre-existing §1-§2 rows to §5 (passing the 3-Line Compression & Generative Surplus Test; FORBIDDEN: fabricated post-hoc axiom wrappers, `0/1` toy independence tables, Master Survey Tables!)."""
                    else:
                        stance_block = f"""STANCE — UNIFY ANGLE 1 (`ENGINE-LEMMA & MORPHISM FACTORIZER`, `axiomatic_framework`):
- Read full proofs first:\n{notes_fmt}
- Extract ONE repeated proof engine OR factor the Active Working Spine's Categorical Quartet (`Objects | Morphisms | Products | Universal Property`) via ONE morphism `ι: F(I) -> A`, checking non-degenerate axiom independence (`C_{{-i}} |- C_i`; ZERO `0/1` or $\\mathbf{{2}}^2$ junk toys!) to demote redundant axioms into derived theorems and retire pre-existing §1-§2 rows to §5."""
                elif angle_key == "skeptic":
                    stance_block = f"""STANCE — UNIFY ANGLE 2 (`WRAPPER-PEELING & COLLAPSE REDUCER`):
- Read full proofs first:\n{notes_fmt}
- Expose which wrapper, subobject restriction, or helper class collapses classically or erases to hulls in 5-10 lines (after testing morphisms, products & scaling — zero Finite-Example Collapse Fallacy!), retiring duplicate rows to §5."""
                else:
                    stance_block = f"""STANCE — UNIFY ANGLE 3 (`2-LEVEL AMBIENT DROPPER`):
- Read full proofs first:\n{notes_fmt}
- Drop ambient structure 1-2 levels downward (sober locale -> join-semilattice/poset; monad -> bare functor), proving ONE minimal-ambient lemma retiring older rows."""
            elif lakatos_active and angle_key in ("unifier", "standard"):
                stance_hdr = (
                    "ANGLE 3 (`LAKATOSIAN COUNTEREXAMPLE-TO-CONCEPT REVISION`)"
                    if angle_key == "unifier"
                    else "STANDARD (`LAKATOSIAN COUNTEREXAMPLE-TO-CONCEPT REVISION`)"
                )
                stance_block = f"""STANCE — {stance_hdr}:
- A recent pass hit a refutation, verified collapse/counterexample, Charter-hypothesis refutation, or spine regression! Read the exact minimal witness $W$ from recent notes & §4:\n{notes_fmt}
- Do NOT patch around $W$ with monster-barring clauses! Classify $W$ as EITHER (a) a genuine impossibility (-> prove exact Collapse/No-Go Theorem) OR (b) a **proof-generated concept** exposing the single intrinsic universal property or morphism/product condition that repairs the theory across classical baselines and rank-$\\ge 2$ prototypes."""
            elif angle_key == "unifier":
                if has_active_closure_in_state and recent_notes_2:
                    prior_name, prior_desc = ROTATING_METHOD_PRIORS[method_prior_idx_val % len(ROTATING_METHOD_PRIORS)]
                    stance_block = f"""STANCE — ANGLE 3 (`ROTATING METHOD PRIOR: {prior_name}` — GALOIS-WRAPPER COOLDOWN):
- `RESEARCH_STATE.md` already holds an active closure/adjunction — DO NOT pitch another routine Galois connection or Moore closure!
- {prior_desc}
- Read full proofs of recent notes if factoring/comparing:\n{notes_fmt}"""
                elif recent_notes_2:
                    stance_block = f"""STANCE — ANGLE 3 (`UNCHAINED PROOF-READING UNIFIER`):
- Free to ignore Focal Target and simplify downward (`DOWNWARD_DROP`). Read full proofs first:\n{notes_fmt}
- Pick ONE natural move: 2-level ambient drop, morphism factorization, functorial hull-erasure collapse, or comparing `[CYCLE-AUXILIARY]` twins to retire one (NO Survey Tables or parallel lists!)."""
                else:
                    stance_block = f"""STANCE — ANGLE 3 (`MINIMAL-AMBIENT FRAMER` — Cycle 1):
- Test the weakest ambient structure (`DOWNWARD_DROP`: poset, join-semilattice, plain category, or classical prototype) where `{focal_target}` already lives, and pitch ONE crisp theorem."""
            elif angle_key == "skeptic":
                stance_block = f"""STANCE — ANGLE 2 (`HOSTILE SKEPTIC, ZFC OBSTRUCTION & 6-LINE REDUCER` — CAN WIN!):
- Collide HEAD-ON with Angle 1 on `FOCAL TARGET` (dismiss degenerate $d=1$/disconnected noise in 1 line).{tex_audit_line}
- EITHER: (a) run a `< 5s` discovery probe (`{checks_dir}/_tmp_pitch_c{cycle_num}_skeptic.py`) to REFUTE the conjecture, (b) prove a 4-8 line classical collapse (**ONLY after checking Side B: morphisms/$p$-morphisms, binary/monoidal products & infinite scaling — zero Finite-Example Collapse Fallacy!**), OR (c) pitch the **ZFC impossibility/independence obstruction** (never smuggle pointless meets or `CH`/`MA`!)."""
            else:
                direct_audit_extra = tex_audit_line if is_audit_agenda else ""
                stance_block = f"""STANCE — `{angle_key.upper()}` (`CLASSICAL-FIRST DISCOVERY PROVER`, `archetype={spine_archetype}`):
- Attack `FOCAL TARGET` on a concrete classical prototype FIRST (`CHARTER_NATIVE` or `CHARTER_PROTOTYPE`), isolate the toy obstacle, and pitch ONE atomic theorem (park extras in `bonus_side_leads`; ZERO `"X, Y, and Z"` bundles!).{direct_audit_extra}"""

            return f"""Round-1 pitch (GEAR 1: CONJECTURE & FALSIFICATION ONLY) for **Cycle {cycle_num}** (`{track_label}`, mode `{eff_mode}`, `{primary_foundation}`, `{spine_archetype}`).
Write ZERO `.md` files and run ZERO `search_web` calls! **DO NOT derive full proofs in Round 1!** Run at most `<= 3` tool turns (`<= 4` min) and return a concise `<= 180`-word falsifiable single-theorem conjecture + 3-step strategy via `finish` (reply `Done.`).

{stance_block}

SESSION MACRO-AGENDA
{macro_agenda}

IMMEDIATE FOCAL TARGET (ANGLES 1 & 2)
{focal_target}
{anti_port_block}{active_chat_block}{siege_section}{ladder_section}{unvetted_section}{MODE_GUIDANCE[eff_mode]}

{bundle_txt}

OPEN `IDEA_BACKLOG.md` LEADS
{backlog_digest}

TESTBED & LITERATURE / `RESULTS.tsv`
- Reusable testbed: {build_testbed_hint()}
{lit_digest}
```
{results_tail}
```

ROUND-1 RULES (`<= 4` MIN, `<= 3` TOOL TURNS, `<= 180` WORDS)
1. Charter & `{state_path}` are inlined above — do NOT re-read them! Only `read_file` recent notes, `references/notes/*_outline.md`, or 1 Charter §3 slice (`.tex` is 100% read-only).
2. **Two-Sided Prototype Calibration & Discovery Probe:** Side A: trivial empty/$\\mathbf{{2}}$/Boolean/rank-1/height-2 toys NEVER count as inhabitants. Side B: NEVER dismiss topological/order/co-Heyting/duality structure on finite objects without testing **morphisms ($p$-morphisms), binary/monoidal products (height jumps), and infinite scaling**! Run ONE `< 5s` stdlib probe `{checks_dir}/_tmp_pitch_c{cycle_num}_{angle_key}.py` (importing `testbed.py` or `stdlib_discovery_primitives.py` when finite-testable; preserved for Round 2 & Referee if you win!).
3. Pose ONE `headline_question` (`<= 220` chars ending in `?`). Set `ambient_change_kind` against Charter §1-§2 (`HORIZONTAL_EXTENSION` is FORBIDDEN while Charter frontiers remain open). Check `AGENTS.md` §1 peeling walls in `minimal_ambient_drop_check`.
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
            recent_winning_angles: List[str],
            preserved_pitch_probes: List[str],
        ) -> str:
            valid_angles = [p["angle"] for p in pitches]
            open_frontiers_flag = has_open_charter_frontiers()
            skeptic_rut = sum(1 for a in recent_winning_angles[-3:] if a == "skeptic") >= 2
            unvetted_tex = detect_unvetted_tex_in_charter()
            skeptic_balance_blk = (
                "\n⚠️ ANTI-SKEPTIC-RUT BALANCING: `skeptic` won `>= 2` of the last `3` cycles "
                f"({recent_winning_angles[-3:]})! Prioritize a **positive structural bridge, necessity theorem, "
                "or Lakatosian concept repair** (`direct` or `unifier`) passing a `< 5s` prototype check!\n"
                if skeptic_rut
                else ""
            )
            probes_blk = (
                "- Live Round-1 probe scripts preserved on disk: "
                + ", ".join(f"`{p}`" for p in preserved_pitch_probes)
                if preserved_pitch_probes
                else "- No Round-1 Python probe scripts written."
            )
            tex_hint = (
                f" (Charter §3 manuscripts: {', '.join(f'`{t}`' for t in unvetted_tex)})"
                if unvetted_tex
                else ""
            )
            ledger_blk = build_unvetted_ledger_digest(
                10, focal_hint=focal_target, cycle_num=cycle_num
            )
            ledger_sec = f"\n{ledger_blk}\n" if ledger_blk else ""
            open_stage = next(
                (st for st in cur_foundational_ladder if str(st.get("status", "open")).lower() != "done"),
                None,
            )
            stage_note = (
                f"\nACTIVE LADDER STAGE (`archetype={spine_archetype}`): {open_stage.get('stage', '')} — {open_stage.get('goal', '')}\n"
                if open_stage
                else f"\nSPINE ARCHETYPE: `{spine_archetype}`\n"
            )
            return f"""You are the **Virtual PI Critic & Single-Finalist Prior-Art Falsifier** for Cycle {cycle_num} (track: `{track_label}`, mode: `{eff_mode}`, foundation: `{primary_foundation}`, archetype: `{spine_archetype}`).
**TURN-1 TOOL-FIRST RULE:** Spend `<= 30`s selecting your FIRST `search_web` / `read_file` / `< 5s` Python call — never mentally prove theorems before calling tools!
Eliminate weaker/off-Charter pitches FIRST (you may **cross-pollinate** a sharp counterexample, ambient drop, or morphism insight from another pitch into your chosen finalist's `single_theorem_contract`!), run an early **Definition Decompilation & Smell Check** if a definition is added or edited, populate `community_native_search_terms` (ZERO project-coined jargon!), run **3-5 live bibliographic `search_web` queries** falsifying novelty of your single finalist's core lemma, run 1 `< 5s` stdlib Python check (`{checks_dir}/_tmp_pi_c{cycle_num}.py`) whenever the finalist makes an unprobed finite/algebraic claim, and hand **ONE razor-sharp atomic contract** to Round 2. Write ZERO `.md` files!

{TWO_SIDED_SEARCH_WEB_RULE}
{skeptic_balance_blk}{stage_note}{ledger_sec}
SESSION MACRO-AGENDA
{macro_agenda}

THIS CYCLE'S IMMEDIATE FOCAL TARGET{tex_hint}
{focal_target}

ROUND-1 PITCH(ES) TO INTERROGATE (`recent_winning_angles={recent_winning_angles[-3:]}`)
{probes_blk}
```json
{json.dumps(pitches, indent=2)}
```

{bundle_txt}

LOCAL LITERATURE DIGEST
{lit_digest}

FOUR ORTHOGONAL PI GATES (MANDATORY!)
1. **Gate 1 — Charter Alignment, Archetype Honesty & No-Smuggled-Inputs (`open_charter_frontiers={open_frontiers_flag}`):**
   - Measure `ambient_change_kind` against Charter §1-§2 & §6: **`HORIZONTAL_EXTENSION` is FORBIDDEN** while Charter frontiers remain open!
   - Reject smuggled pointless meets, extra `CH`/`MA` axioms on ZFC problems, subcategory cheating, monster-barring clauses, and degenerate rank-1/height-2 witnesses. On `concrete_object_program`, REJECT fabricated post-hoc axiom wrappers & `0/1`/`\\mathbf{{2}}^2` toy independence tables!
   - Name the exact Core Theory Pillar or open frontier in `{state_path}` §3 that this pass advances in `target_core_pillar`.
2. **Gate 2 — Early Definition Decompilation, Subtractive Simplicity & Cross-Pollination (`ASYMMETRIC TASTE RULE`):**
   - **Definition Decompilation (`definition_decompilation_and_smell_check`):** If the finalist introduces or edits a definition, rewrite it in `<= 2` plain textbook sentences with ZERO coined nouns, name the closest standard textbook notion it might collapse to, name 1 flagship classical example it must not exclude, and name 1 product/quotient/morphism test that could break it (otherwise write `"No new/edited definition"`).
   - Reject additive bloat, existential external-embedding axioms ("Clause 4"), composite `"X-package"` definitions welding background fullness to domain axioms to inflate multi-category no-go headlines, post-peeling terminological camouflage, Master Survey Tables, and multi-theorem bundles.
   - Protect subtractive engines (passing the 3-Line Compression & Generative Surplus Test), Stage-1 Definition/Morphism Genesis, Lakatosian counterexample-to-concept repairs, operational-necessity & `iff` classical-reduction theorems, and `skeptic` collapses (only when Side B morphisms/products/scaling were checked!).
3. **Gate 3 — Peeling Walls & Classical Payoff (`AGENTS.md` §1):**
   - Check Hofmann-Lawson/quasi-Polish/Raney-Lawson zero-DC spatiality, Boolean static flows ($L^{{\\mathbb{{R}}}} \\cong L$), Stone/Priestley/Esakia/Gelfand/Riesz/Kantorovich/Gleason peeling, full-and-faithful $F \\colon \\mathcal{{C}} \\hookrightarrow \\mathcal{{D}}$ traps, and the formalism-blind classical competitor. On `classical` tracks, reject `DECORATIVE_PORT` and unrequested `CONSTRUCTIVE_ONLY` (`topos + NNO`) lifts!
4. **Gate 4 — Jargon-Decompiled Bibliographic `search_web` (`3-5` Queries) & `export.arxiv.org` Fetch:**
   - Fill `community_native_search_terms` FIRST using ONLY established classical/algebraic/topological terms (NEVER search project-coined terms!). Run concise natural-language paper-retrieval queries (ZERO `Yes/No` truth questions, ZERO Boolean `OR`/`AND` chains!).
   - Populate `arxiv_ids_to_fetch` (up to `4`) as `"<arxiv_id_or_empty> | <first_author_surname> | <title_keywords>"`; leave ID blank rather than guessing digits. Paywalled non-arXiv only in `requested_pdfs`.

STRICT ATOMIC CONTRACT DIET (PYTHON ENFORCES HARD CAPS!)
- `headline_question`: ONE crisp question (`<= 220` chars ending in `?`).
- `single_theorem_contract`: **`<= 120` words (`<= 850` chars) — STRICTLY ONE atomic theorem, engine lemma, counterexample, or Stage-1 genesis separation!** Park all secondary theorems in `deferred_leads`.
- `pi_pushbacks`: **`<= 2` items of `<= 45` words (`<= 320` chars) each — STRICTLY falsification hazards, NEVER extra sub-theorems!**
- {WORKSPACE_TOOL_PATH_RULE} After `finish`, reply `Done.`
"""

        def build_round2_turn_prompt(
            cycle_num: int,
            draft_rel_path: str,
            pi_res: dict,
            remaining_min: float,
            fetched_arxiv_summaries: List[str],
            is_unify_cycle_flag: bool,
            preserved_probes: List[str],
            is_stage1_flag: bool = False,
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
                    "UNPACKED ARXIV `.tex` OUTLINES (READ PERMANENT OUTLINE FIRST, THEN 40-80L `references/arxiv_tex/` SLICES — ZERO `search_web`!)\n"
                    + "\n".join(fetched_arxiv_summaries)
                )
            if hits_list:
                lit_blocks.append(
                    "PI BIBLIOGRAPHIC HITS (DO NOT TRUST PROOFS IMPROVISED BY SEARCH SUMMARIES — VERIFY FROM `.tex` OR FIRST PRINCIPLES!)\n"
                    + "\n".join(f"- {h}" for h in hits_list[:6])
                )
            if preserved_probes:
                lit_blocks.append(
                    "PRESERVED ROUND-1 / PI PYTHON PROBES (REUSE OR EXTEND INSTEAD OF REWRITING FROM SCRATCH!)\n"
                    + "\n".join(f"- `{p}`" for p in preserved_probes)
                )
            quiet_lit_section = "\n\n" + "\n\n".join(lit_blocks) + "\n" if lit_blocks else ""
            hq_line = (
                f"HEADLINE QUESTION: {pi_res.get('headline_question', '').strip()}\n"
                if str(pi_res.get("headline_question") or "").strip()
                else ""
            )
            pillar_line = (
                f"TARGET CORE PILLAR: {pi_res.get('target_core_pillar', '').strip()}\n"
                if str(pi_res.get("target_core_pillar") or "").strip()
                else ""
            )
            def_smell = str(pi_res.get("definition_decompilation_and_smell_check") or "").strip()
            def_smell_line = (
                f"PI DEFINITION DECOMPILATION & SMELL CHECK: {def_smell}\n"
                if def_smell and def_smell.lower() not in ("none", "n/a", "no new/edited definition")
                else ""
            )
            eff_cap_bytes = parse_charter_max_note_bytes(default_bytes=38_000 if is_unify_cycle_flag else 34_000)
            body_cap_kb = (eff_cap_bytes - 2500) // 1000
            word_cap = 3000 if is_unify_cycle_flag else 2600
            max_defs_allowed = 4 if (is_unify_cycle_flag or is_stage1_flag) else 3
            unify_extra = (
                (
                    "\n- **Unification (`concrete_object_program`):** Prove ONE common engine lemma retiring `>= 2` PRE-EXISTING "
                    "§1-§2 formulations to §5 (passing the 3-Line Compression & Generative Surplus Test: <= 5-line deductions of retired "
                    "results, zero disjunctive case-split hypotheses pasting old setups together, genuine generative surplus; NO fabricated "
                    "post-hoc axiom wrappers, NO `0/1` toy independence tables, NO Survey Tables!)."
                    if spine_archetype == "concrete_object_program"
                    else "\n- **Unification (`axiomatic_framework`):** Prove ONE common engine lemma / morphism factorization / "
                    "downward drop retiring `>= 2` PRE-EXISTING §1-§2 formulations to §5 (passing the 3-Line Compression & Generative "
                    "Surplus Test: <= 5-line deductions of retired results, zero disjunctive case-split hypotheses, genuine generative "
                    "surplus); check non-degenerate axiom independence (put $k \\times k$ tables in `checks/testbed.py`, ban `0/1` & "
                    "$\\mathbf{2}^2$ toys, NO Survey Tables!)."
                )
                if is_unify_cycle_flag
                else ""
            )
            return f"""Round 2 (**Full Proof & Gemini-First Working Note**) of Cycle {cycle_num} (`~{max(0.0, remaining_min):.0f}m` left, `archetype={spine_archetype}`). Run ZERO `search_web` calls!

{hq_line}{pillar_line}{def_smell_line}SINGLE-THEOREM CONTRACT (`top_level_theorem_count = 1`, `<= 120` w — PARK ALL SECONDARY THEOREMS IN `deferred_leads`!)
{pi_res['single_theorem_contract']}{quiet_lit_section}
PI FALSIFICATION HAZARDS TO CHECK (`<= 2` ITEMS)
{pushbacks_fmt}

CREATIVE SHARPENING, ONE-WAY DOWNWARD REFACTORING & CHEAP ABORT VALVE
- **Sharpen or Invert:** If proving reveals $A \\Rightarrow B$ is an exact `iff`, exposes a cleaner universal property / weaker ambient engine lemma, or turns a false guess into a sharp impossibility theorem, refactor `{draft_rel_path}` downward before `finish` (prove the minimal-ambient engine FIRST and deduce the target as a short corollary!).
- **Cheap Early Abort (`peeled_or_trivial_abort`):** If within the first `<= 15` minutes the contract peels to a 5-line textbook consequence with zero non-trivial structural content, DO NOT pad a full note! Delete any partial draft, call `finish` with `status: "peeled_or_trivial_abort"` and a crisp 2-sentence explanation in `summary` so Python logs 1 dead-end line in `{state_path}` §4 and moves on cheaply.
- **STRICT BAN ON UPWARD HYPOTHESIS DRIFT:** NEVER silently bolt on extra monster-barring hypotheses, bake existential external embeddings into definitions, or weaken conclusions mid-proof to dodge a crux; disclose any genuine restriction upfront!

GEMINI-FIRST WORKING-NOTE FORMAT (`{draft_rel_path}`, WORD-PRIMARY CAP `<= {word_cap}` WORDS / `<= {body_cap_kb}` KB BODY!)
1. Write ONLY to `{draft_rel_path}` (plus stdlib `{checks_dir}/verify_cycle{cycle_num}_<slug>.py` or `{checks_dir}/testbed.py <= 350L`). Never edit `{state_path}`, `{results_path}`, `{backlog_path}`, `LITERATURE.md`, or `.tex` files; never run `git` or shell byte/word-count loops.
2. **Clarity & Anti-Proof-Golf Structure (PYTHON ENFORCES DETERMINISTICALLY!):**
   - Open (`# <Single-Question Title>`) with **two concise plain-math paragraphs (`<= 140` words, inline `Author Year`)**.
   - **Definition Hygiene:** At most **`<= {max_defs_allowed}` new definitions** (introduce each active object/morphism cleanly rather than burying 6+ new `:=` symbols in one dense paragraph), and follow each new definition with `1-2` prototype-anchored motivation sentences explaining *what breaks without it* (ban 1-line symbol-parroting stubs!).
   - **MANDATORY HEADER ON EVERY LEMMA AND THEOREM:** Prefix EVERY Lemma, Proposition, and Main Theorem with:
     `[Ambient: <exact object/category> | Foundation: <ZF / ZFC / ZF+BPI / ...> | Frozen-Quantifiers: <fixed vs. universal>]`
   - **No Proof Golf & No Disguised Omnibus Lemmas:** Use `<= 3` clean single-purpose helper lemmas (never cram 4+ unrelated parts into `Lemma 1`!) -> `1` Main Theorem (`<= 2` non-equivalence parts unless TFAE or a 3-part Universal Property!) -> concise `## Sharpness & Separating Examples` (`<= 220` w). Derive 1 justified step per line (NEVER skip regularity, differentiability, or Choice justifications!), tagging steps `[PROVED HERE]`, `[VERIFIED-INTERNAL: Cycle N, Lem X]`, `[CITES: Author Year Thm X]`, or `[CONDITIONAL ON VERBATIM CHECK: ...]`.
   - Omit `## Audit & Verification Footer` & `## Referee Verdict` (Python writes one authoritative footer unconditionally!).{unify_extra}
3. **Living `testbed.py`, Scaling Towers & Verbatim `.tex` Quotes:**
   - Reuse/update `{checks_dir}/testbed.py` (printing a 1-line `TESTBED_SUMMARY: ...` listing Two-Sided Prototypes; `stdlib_discovery_primitives.py` is auto-available on `PYTHONPATH`!). Every `checks/*.py` script you cite in `{draft_rel_path}` will be **re-executed deterministically by Python before Referee**!
   - Tag non-canonical coordinate/basis proofs `[COORDINATE-DEPENDENT EXISTENCE]`. Quote 1-2 `.tex` sentences verbatim (`>= 20` chars) and check $\\pm 40$ surrounding lines before refuting any Charter §3 `.tex` claim.
4. Fill `closed_backlog_items`, `used_hypotheses_audit`, `verifier_scope` (1 sentence separating finite Python from infinitary proof), and `delicate_step_to_check` in `EXPLORER_SCHEMA`.
5. {ROLE_SAFETY_REMINDER}
"""

        def build_cold_referee_prompt(
            cycle_id_label: str,
            draft_rel_path: str,
            node_title_hint: str,
            winning_angle_hint: str,
            bundle_txt: str,
            macro_agenda: str,
            explorer_carbon_note: str,
            prover_audit_notes: str,
            pi_search_notes: str,
            lit_digest: str,
            results_tail: str,
            is_unify_pass: bool,
            rebuttal_context: str = "",
            testbed_status_note: str = "",
            dep_audit_block: str = "",
            prover_scripts_block: str = "",
            advisory_notes_block: str = "",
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
                    f"Read `{draft_rel_path}` (`{d_bytes // 1024} KB`, `{d_lines}` lines `> 34 KB`) "
                    f"in **TWO exact `read_file` calls** — `(1) StartLine=1, EndLine={mid_l}` and "
                    f"`(2) StartLine={mid_l + 1}, EndLine={end_l}`"
                )
            else:
                draft_read_instr = f"Read `{draft_rel_path}` in full (`1` `read_file` call)"
            cyc_num_hint = int(cycle_id_label) if str(cycle_id_label).isdigit() else 0
            ledger_blk = build_unvetted_ledger_digest(
                10, focal_hint=node_title_hint, cycle_num=cyc_num_hint
            )
            ledger_sec = f"\n{ledger_blk}\n" if ledger_blk else ""
            dep_sec = f"\n{dep_audit_block}\n" if dep_audit_block else ""
            scripts_sec = f"\n{prover_scripts_block}\n" if prover_scripts_block else ""
            adv_sec = f"\n{advisory_notes_block}\n" if advisory_notes_block else ""
            nonfinite_checklist = select_nonfinite_pathology_checklist()
            open_stage = next(
                (st for st in cur_foundational_ladder if str(st.get("status", "open")).lower() != "done"),
                None,
            )
            stage_line = (
                f"ACTIVE LADDER STAGE: `{open_stage.get('stage', '')}` — set `completed_ladder_stage` to this exact stage name ONLY if this verified pass genuinely completes its goal (else `\"\"`). Set `next_active_conjecture` to the sharpest falsifiable next conjecture if applicable."
                if open_stage
                else "Set `completed_ladder_stage: \"\"` and `next_active_conjecture: \"\"` unless proposing a sharp next conjecture."
            )
            if is_unify_pass:
                unify_check = (
                    f"\n- **UNIFICATION PASS AUDIT (`archetype={spine_archetype}`, fill `definition_and_unification_quality_audit`):** "
                    "Verify ONE unifying engine lemma / morphism factorization / downward drop (NO Master Survey Tables, NO horizontal ports!). "
                    "Enforce the **3-Line Compression & Generative Surplus Test (Anti-'Trenchcoat Unification')**: "
                    "(a) every retired result follows in `<= 5` lines without re-importing the old proof; "
                    "(b) ZERO disjunctive case-split hypotheses pasting two old setups together; and "
                    "(c) genuine generative surplus (weaker ambient, deleted auxiliary definition, or free boundary/morphism consequence). "
                    + (
                        "On `concrete_object_program`, REJECT fabricated post-hoc axiom wrappers & `0/1`/`\\mathbf{2}^2` toy independence tables!"
                        if spine_archetype == "concrete_object_program"
                        else "On `axiomatic_framework`, verify Categorical Quartet (`Objects | Morphisms | Products | Universal Property`), non-degenerate axiom independence (zero `0/1` or $\\mathbf{2}^2$ toys!), and demotion of redundant axioms."
                    )
                )
            else:
                unify_check = ""
            carbon_guidance = (
                f"CARBON HIGH ESCALATION (`carbon_budget_remaining={cur_carbon_budget}`): "
                "Set `escalate_to_carbon: true` ONLY for a deep unresolved `GAP` crux on a core Charter theorem (`<= 160`w brief, 1 theorem, 100% Charter-native inputs, zero `CH`/`MA`)."
                if (cur_carbon_budget > 0 and not str(cycle_id_label).startswith("carbon-"))
                else "CARBON HIGH ESCALATION: Set `escalate_to_carbon: false`."
            )
            rebuttal_hdr = (
                f"\nPOST-REBUTTAL RE-VERIFICATION CONTEXT (CHECK WHETHER THE EXACT GAP/ERRATA WAS CLOSED! "
                f"If all original errata were fixed yet a tiny <= 2-line typo was introduced, set `micro_typo_only_after_rebuttal: true`):\n{rebuttal_context}\n"
                if rebuttal_context
                else ""
            )
            tb_hdr = f"\nTESTBED REGRESSION STATUS: {testbed_status_note}\n" if testbed_status_note else ""
            return f"""You are the **100% Read-Only Cold Hostile Mathematical Referee** for `{cycle_id_label}` (track: `{track_label}`, foundation: `{primary_foundation}`, archetype: `{spine_archetype}`).
You have a fresh context window, ZERO authorship loyalty to `{draft_rel_path}` (candidate: `{node_title_hint}`, angle: `{winning_angle_hint}`), and **ZERO Markdown bookkeeping duties** — spend 100% of your energy testing mathematical truth, definitions, and proofs!{rebuttal_hdr}{tb_hdr}

STRICT READ-ONLY LOCK (PYTHON ENFORCES `sha256` RESTORE ON BOTH DRAFT & STATE!)
- {draft_read_instr}, plus any cited `references/notes/*_outline.md`, `references/arxiv_tex/*_flat.tex`, or `{checks_dir}/testbed.py`.
- **DO NOT edit `{draft_rel_path}`, `{state_path}`, `{backlog_path}`, `{concept_guide_path}`, `LITERATURE.md`, `{results_path}`, or `.tex` files!** Python runs a dedicated lightweight State Scribe after your mathematical verdict is finalized.
- Your sole job on `{draft_rel_path}` is **hostile mathematical falsification**: grade localized `<= 5`-line slips as `MINOR_ERRATA`, and real deductive gaps, regime mismatches, failing scripts, or counterexamples as `GAP` or `REFUTED`.
{prover_audit_notes}{scripts_sec}{dep_sec}{adv_sec}{ledger_sec}
{TWO_SIDED_SEARCH_WEB_RULE}

SESSION MACRO-AGENDA
{macro_agenda}

{bundle_txt}
{sibling_tracks_block}

PRIOR-ART SEARCH LEDGER FROM PI CRITIC (CAP `search_web` TO `0-3` NATURAL-LANGUAGE SUB-LEMMA CHECKS!)
{pi_search_notes}

LOCAL LITERATURE DIGEST & `RESULTS.tsv` TAIL
{lit_digest}
```
{results_tail}
```

PROOF-FIRST HOSTILE MATHEMATICAL AUDIT (COMPLETE STEPS 1-2 BEFORE ANY VERDICT ENUM!)
1. **STEP 1 — PROOF SKELETON & DEDUCTIVE TRUTH FIRST (`proof_skeleton_steps`, `cited_dependency_hypothesis_audit`, `hardest_nonfinite_step_attack`, `hostile_rejection_case`):**
   - `proof_skeleton_steps`: list the **4-8 load-bearing deductive steps** $S_1 \\to \\dots \\to S_m$ of the main proof in order, explicitly flagging any hidden leap, swapped quantifier, unverified hypothesis, or unproved claim!
   - `cited_dependency_hypothesis_audit`: verify EVERY `[VERIFIED-INTERNAL]` dependency (using the inlined headers above!) and every `[CITES: Author Year]` pillar for exact domain, regularity/corner-smoothness, boundary, compactness, and Choice/ZF match (zero regime grafting, zero citation widening!).
   - `hardest_nonfinite_step_attack`: quote the single hardest non-finite / analytic / Choice / limit / sobriety step NOT covered by Python and try to break it line-by-line using this domain checklist:
{nonfinite_checklist}
   - `hostile_rejection_case`: run a `< 10s` stdlib probe `{checks_dir}/verify_{str(cycle_id_label).replace('-', '')}_referee.py` attacking `delicate_step_to_check` or cross-section invariants when finite-testable!
2. **STEP 2 — DEFINITION QUALITY, META-CLASSIFICATION & HONESTY GATES:**
   - `definition_and_unification_quality_audit`: inspect every new or modified definition for intrinsicness (zero existential external embeddings), morphism/product behavior, and Two-Sided Prototype calibration (Side A rank-$\\ge 2$ non-degenerate witnesses; Side B zero Finite-Example Collapse Fallacy without checking morphisms/products/scaling).{unify_check}
   - Fill `what_survives_removing_wrapper`, `scope_boundary_caveat`, `top_level_theorem_count`, `unbundled_clause_count`, `ambient_change_kind`, `uses_extra_set_axioms_beyond_charter`, `relies_on_unconceptualized_numerical_certificate`, `tautology_clause_detected`, and `micro_typo_only_after_rebuttal` (`false` unless post-rebuttal `MINOR_ERRATA` is strictly a `<= 2`-line typo!).
   - Enforce **Anti-`"X-Package"` unbundling**, **No Post-Peeling Camouflage**, **Verbatim `.tex` Quote Gate** (`>= 20` chars + $\\pm 40$ lines check), and **Cross-Cycle Significance Composition**!
   - Return ONLY genuinely pre-existing §1-§2 formulations superseded by this pass in `retired_formulations` (newly proved obstructions belong in §4, NOT `retired_formulations`), matched backlog titles in `closed_backlog_items`, and verified/repaired/refuted manuscript claims in `audit_ledger_updates`.
   - If this verified pass refutes a working hypothesis in Charter §1/§4, record 1 clean sentence in `reconcile_charter_hypothesis_refutation` (Python logs it under `{state_path}` §4 — Charter §6 stays 100% human-owned!).
   - {stage_line}
3. **STEP 3 — 4-TIER NOVELTY TABLE, CARBON & TAG-FREE `chat_update` (`<= 140`w):**
   - Tier 1 (`TRIVIAL_REPACKAGING` + `DECORATIVE_PORT`), Tier 2 (`SHARPENS_PRIOR_ART` + `DECORATIVE_PORT`/`CONSTRUCTIVE_ONLY`), Tier 3 (`SHARPENS_PRIOR_ART` + `LOAD_BEARING_CLASSICAL`/`UNIFYING_CONCEPT`/`NOT_APPLICABLE`), Tier 4 (`NONTRIVIAL_BRIDGE`/`GENUINELY_NEW` strictly for non-trivial equivalence/obstruction in Charter foundations OR unifying engine retiring `>= 2` pre-existing §1-§2 rows to §5).
   - Prefix `next_cycle_focal_tension` with `[Charter §1] ...`. {explorer_carbon_note} {carbon_guidance}
   - `chat_update` (`3-4` bullets, `<= 140`w, pure tag-free journal prose, rendered `$...$`, zero backticked math, zero internal tags, zero em-dashes).
4. {ROLE_SAFETY_REMINDER}
"""

        async def run_state_scribe(
            cycle_id_label: str,
            kept_note_rel: str,
            node_title_val: str,
            ref_res: dict,
            allow_spine_mutation: bool,
            is_unify_pass: bool,
            deferred_leads_list: List[str],
            state_val_violations: List[str],
            state_oversized: bool,
            bundle_txt: str,
            lit_digest: str,
        ) -> Optional[dict]:
            """Lightweight post-verdict State Scribe updating RESEARCH_STATE.md, IDEA_BACKLOG.md, LITERATURE.md & (when allowed) CONCEPT_GUIDE.md §1."""
            bl_w, bl_l = get_backlog_word_line_counts()
            prune_reasons = list(state_val_violations or [])
            if state_oversized:
                prune_reasons.append("exceeded inlined UTF-8 bundle cap")
            prune_alert = (
                f"\n⚠️ MANDATORY `{state_path}` ANTI-GAMING PRUNING: Violations detected: "
                f"{'; '.join(prune_reasons)}. Compact `{state_path}` strictly below `14,000` B / `1,800` w / "
                f"`220`-w spine / `<= 5` aux symbols (`<= 2`/row) / `<= 8` §2 rows (`1` theorem & `<= 2` links/row)!\n"
                if prune_reasons
                else ""
            )
            deferred_block = (
                f"Park top 1-3 single-tension side-leads selectively in `{backlog_path}` "
                f"(currently {bl_w}w / {bl_l}L — cap `<= 1,200`w):\n"
                + "\n".join(f"- {dl}" for dl in deferred_leads_list[:4])
                if deferred_leads_list
                else f"No new `deferred_leads` to add to `{backlog_path}` (currently {bl_w}w / {bl_l}L)."
            )
            if allow_spine_mutation:
                spine_rule = (
                    "**SPINE-MUTATION ALLOWED (Stage-1 / Unify / Reopened Pass):** You MAY update "
                    "`### Active Working Spine (Provisional — Open to Falsification)` in §1 (`<= 220` w; Python runs "
                    "`testbed.py` automatically and reverts §1 if it fails!). ALSO sync `## 1. Core Definitions, Prototypes & Intuition` "
                    f"in `{concept_guide_path}` (`<= 12` KB pure tag-free journal prose; preserve any `## 2.` Q&A below)."
                )
            else:
                spine_rule = (
                    "**MECHANICAL SPINE-MUTATION LOCK (ROUTINE PASS):** DO NOT edit `### Active Working Spine` in §1! "
                    "(Python mechanically restores §1 if altered.) Update §2, §2b, §3, §4, and §5 only, and leave "
                    f"`{concept_guide_path}` untouched (`updated_concept_guide: false`)."
                )
            retired_fmt = ", ".join(ref_res.get("retired_formulations") or []) or "(none)"
            scribe_prompt = f"""You are the **Lightweight Post-Verdict State Scribe** for `{cycle_id_label}` (track: `{track_label}`).
The Cold Hostile Referee has ALREADY verified and finalized the mathematical verdict — do NOT re-prove or re-audit the theorem, and do NOT edit `{kept_note_rel}`, `{results_path}`, `{audit_ledger_path}`, or any `.tex` file! Complete clean mechanical bookkeeping in `<= 4` tool turns (`<= 5` min).

FINALIZED PASS SUMMARY (DO NOT ALTER!)
- Kept note: `{kept_note_rel}` | Node: `{node_title_val}`
- Verdict: `{ref_res['rigor_verdict']}` / `{ref_res['clarity_verdict']}` / `{ref_res['novelty_verdict']}` / `{ref_res['framework_role']}`
- Takeaway: {ref_res.get('takeaway', '')}
- Genuine pre-existing formulations retired to §5: {retired_fmt}
- Gaps / obstructions (route newly proved obstructions to §4, NOT §5!): {ref_res.get('gaps_or_counterexamples', '')}
- Sore thumbs / sharpness: {ref_res.get('sore_thumbs_and_hypotheses', '')}
- Next focal tension: {ref_res.get('next_cycle_focal_tension', '')}
{prune_alert}
CURRENT CHARTER & `{state_path}`
{bundle_txt}

LOCAL LITERATURE DIGEST
{lit_digest}

BOOKKEEPING TASKS (PORTABLE FILE-RELATIVE FORWARD-SLASH LINKS ONLY — NEVER `git`!)
1. Update `{state_path}` cleanly within hard caps (`<= 14,000` B, `<= 1,800` w, `<= 220`-w spine, `<= 5` aux symbols total / `<= 2`/row, `<= 8` §2 rows with `1` theorem & `<= 2` links/row; park helper lemmas in `§2b` and companion threads in `{companion_parking_path}`).
   - {spine_rule}
   - Add/update the kept result concisely in §2 (or §4 if `REFUTED` / obstruction), move ONLY listed `retired_formulations` into §5, and mark any closed Charter §3 frontier `[CLOSED BY {cycle_id_label}]`.
   - Preserve any `<!-- MP_LADDER_JSON: ... -->` comment in §3 verbatim.
2. {deferred_block}
3. Cache any newly verified papers from this pass as 1-line entries in `references/LITERATURE.md` (paywalled non-arXiv only under §1; zero free `arXiv:` under §1!).
4. {WORKSPACE_TOOL_PATH_RULE} Call `finish` matching `STATE_SCRIBE_SCHEMA` and reply `Done.`
"""
            try:
                return await run_agent_with_retry(
                    scribe_prompt,
                    STATE_SCRIBE_SCHEMA,
                    role=f"State Scribe ({track_label}/{cycle_id_label})",
                    stage_timeout_sec=STAGE_TIMEOUT_SCRIBE_SEC,
                )
            except QuotaExhaustedError:
                raise
            except Exception as sc_exc:
                wlog(f"Post-verdict State Scribe warning ({cycle_id_label}, keeping promoted note): {sc_exc}")
                return None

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
            prover_meta: Optional[Dict[str, Any]] = None,
            pass_start_epoch: Optional[float] = None,
        ) -> dict:
            """Step B Pure Read-Only Cold Hostile Referee + Deterministic Prover-Script/Dep/Quote Gates + Rebuttal + Post-Verdict State Scribe & Spine Lock."""
            nonlocal consecutive_errors, cur_cycles_since_meta, last_completed_at_hm
            nonlocal last_commit_sha, last_chat_update, last_cycle_record
            nonlocal cur_verified_passes, cur_attempted_passes, cur_regular_cycles
            nonlocal cur_notes_since_unify, cur_working_spine_consolidated
            nonlocal next_cycle_focal_tension, last_macro_direction
            nonlocal cur_pass_durations, cur_min_cycle_margin, cur_wrapup_reserve
            nonlocal cur_charter_refutation_alert, stop_reason
            nonlocal cur_foundational_ladder, cur_active_conjecture

            # Snapshot pre-cycle `RESEARCH_STATE.md` identifiers, bytes & §1 Active Working Spine
            sp_pre = Path(state_path)
            pre_state_bytes = sp_pre.read_bytes() if sp_pre.is_file() else None
            pre_state_text = (
                pre_state_bytes.decode("utf-8", errors="replace")
                if pre_state_bytes is not None
                else ""
            )
            pre_cycle_state_ids = extract_state_active_identifiers(pre_state_text)
            pre_spine_text = extract_active_working_spine(pre_state_text)
            pre_state_val = validate_research_state_md(pre_state_text) if pre_state_text else {"violations": []}

            open_stage_pre = next(
                (st for st in cur_foundational_ladder if str(st.get("status", "open")).lower() != "done"),
                None,
            )
            is_stage1_now = bool(open_stage_pre and "stage 1" in str(open_stage_pre.get("stage", "")).lower())
            spine_reopened_pre = "[REOPENED BY CAMPAIGN REFEREE" in pre_state_text.upper()
            allow_spine_mutation = is_unify_pass or is_stage1_now or spine_reopened_pre

            # Auto-wrap any overlong plain prose lines (> 500 B) BEFORE Referee & byte analysis
            dp_pre = Path(draft_rel_path)
            if dp_pre.is_file():
                try:
                    raw_pre = dp_pre.read_text(encoding="utf-8", errors="replace")
                    wrapped_pre, w_cnt = wrap_overlong_prose_lines(raw_pre, max_line_bytes=500)
                    if w_cnt > 0 and wrapped_pre != raw_pre:
                        with dp_pre.open("w", encoding="utf-8", newline="\n") as f:
                            f.write(wrapped_pre)
                        wlog(f"Auto-wrapped {w_cnt} overlong prose line(s) in '{draft_rel_path}'")
                except Exception:
                    pass

            # Snapshot helpers for 100% read-only Pure Mathematical Referee enforcement
            def _snapshot_draft(p: Path) -> Tuple[Optional[bytes], str]:
                if not p.is_file():
                    return None, ""
                b = p.read_bytes()
                return b, hashlib.sha256(b).hexdigest()

            def _restore_draft_if_modified(p: Path, orig_bytes: Optional[bytes], orig_sha: str) -> bool:
                if orig_bytes is None:
                    return False
                if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != orig_sha:
                    p.write_bytes(orig_bytes)
                    return True
                return False

            def _restore_state_snapshot(reason: str = "read-only Pure Referee guard") -> None:
                if pre_state_bytes is not None:
                    try:
                        if not sp_pre.is_file() or sp_pre.read_bytes() != pre_state_bytes:
                            sp_pre.write_bytes(pre_state_bytes)
                            wlog(f"{reason}: restored RESEARCH_STATE.md")
                    except Exception:
                        pass

            def _format_advisory_notes(struct_m: Dict[str, Any]) -> str:
                adv_list = struct_m.get("advisory_notes") or []
                if not adv_list:
                    return ""
                return "STRUCTURAL / EXPOSITION ADVISORIES (NON-FATAL — INSPECT CLARITY):\n" + "\n".join(
                    f"- {a}" for a in adv_list
                )

            def _apply_deterministic_pre_referee_gates(
                target_res: dict,
                script_rep: Dict[str, Any],
                dep_rep: Dict[str, Any],
                draft_text_now: str,
                tb_ok_flag: Optional[bool] = None,
                tb_msg_txt: str = "",
                enforce_tb: bool = False,
            ) -> None:
                if not script_rep.get("ok", True) and target_res["rigor_verdict"] == "VERIFIED":
                    target_res["rigor_verdict"] = "GAP"
                    target_res["gaps_or_counterexamples"] = (
                        f"[CITED PROVER SCRIPT FAILURE]: {'; '.join(script_rep.get('failures') or [])}. "
                        f"{target_res.get('gaps_or_counterexamples', '')}"
                    ).strip()
                if not dep_rep.get("ok", True) and target_res["rigor_verdict"] == "VERIFIED":
                    target_res["rigor_verdict"] = "GAP"
                    target_res["gaps_or_counterexamples"] = (
                        f"[BROKEN INTERNAL DEPENDENCY]: {'; '.join(dep_rep.get('broken_deps') or [])}. "
                        f"{target_res.get('gaps_or_counterexamples', '')}"
                    ).strip()
                elif dep_rep.get("foundation_leakage") and target_res["rigor_verdict"] == "VERIFIED":
                    target_res["rigor_verdict"] = "MINOR_ERRATA"
                    target_res["gaps_or_counterexamples"] = (
                        f"[FOUNDATION LEAKAGE]: {'; '.join(dep_rep.get('foundation_leakage') or [])}. "
                        f"{target_res.get('gaps_or_counterexamples', '')}"
                    ).strip()
                if draft_text_now:
                    vq_ok_l, vq_err_l = check_verbatim_tex_quote_gate(draft_text_now)
                    if not vq_ok_l and target_res["rigor_verdict"] == "VERIFIED":
                        target_res["rigor_verdict"] = "MINOR_ERRATA"
                        target_res["gaps_or_counterexamples"] = (
                            f"{vq_err_l} {target_res.get('gaps_or_counterexamples', '')}".strip()
                        )
                        wlog(f"Verbatim .tex Quote Gate flagged '{draft_rel_path}' as MINOR_ERRATA")
                if enforce_tb and tb_ok_flag is False:
                    target_res["rigor_verdict"] = "GAP"
                    target_res["gaps_or_counterexamples"] = (
                        f"[TESTBED.PY REGRESSION FAILURE]: {tb_msg_txt}. "
                        f"{target_res.get('gaps_or_counterexamples', '')}"
                    ).strip()

            # Zero-token Cited-Prover-Script Gate + Internal-Dependency & Foundation-Leakage Gate
            draft_txt_pre = dp_pre.read_text(encoding="utf-8", errors="replace") if dp_pre.is_file() else ""
            dep_audit = audit_internal_dependencies(draft_txt_pre, current_cycle_id=str(cycle_id_val))
            script_audit = run_cited_prover_scripts(
                draft_txt_pre, timeout_sec=15, current_cycle_id=str(cycle_id_val)
            )
            pre_struct_m = (
                analyze_note_structure(draft_txt_pre, is_unify=is_unify_pass, is_stage1=is_stage1_now)
                if draft_txt_pre
                else {"advisory_notes": []}
            )
            if dep_audit["broken_deps"]:
                wlog(f"Internal dependency audit FAILED ({cycle_id_val}): {dep_audit['broken_deps']}")
            if dep_audit["foundation_leakage"]:
                wlog(f"Foundation leakage warning ({cycle_id_val}): {dep_audit['foundation_leakage']}")
            if not script_audit["ok"]:
                wlog(f"Cited prover script gate FAILED ({cycle_id_val}): {script_audit['failures']}")

            bundle_now, state_oversized_now = build_charter_and_state_bundle(44000)
            lit_now = build_literature_digest()
            tail_now = read_results_tail(8)

            orig_b, orig_sha = _snapshot_draft(Path(draft_rel_path))
            ref_prompt = build_cold_referee_prompt(
                str(cycle_id_val),
                draft_rel_path,
                node_title_val,
                winning_angle_val,
                bundle_now,
                active_direction,
                explorer_carbon_note,
                prover_audit_notes,
                pi_search_notes,
                lit_now,
                tail_now,
                is_unify_pass=is_unify_pass,
                rebuttal_context=rebuttal_context,
                dep_audit_block=dep_audit["prompt_block"],
                prover_scripts_block=script_audit["prompt_block"],
                advisory_notes_block=_format_advisory_notes(pre_struct_m),
            )
            ref_res = await run_agent_with_retry(
                ref_prompt,
                REFEREE_SCHEMA,
                role=f"Cold Hostile Referee ({track_label}/{cycle_id_val})",
                stage_timeout_sec=STAGE_TIMEOUT_REFEREE_SEC,
            )
            if _restore_draft_if_modified(Path(draft_rel_path), orig_b, orig_sha):
                wlog(
                    f"Read-only Referee guard: restored '{draft_rel_path}' modified inline by Cold Referee!"
                )
            _restore_state_snapshot("Read-only Pure Referee guard")
            merge_pdfs(ref_res.get("requested_pdfs", []))

            # Deterministic Prover-Script, Dependency, Quote & Testbed Gates
            genuine_ret_pre, _ = validate_retired_formulations(
                ref_res.get("retired_formulations"), pre_cycle_state_ids
            )
            tb_ok_pre, tb_msg_pre = (True, "")
            need_tb_pre = is_unify_pass or len(genuine_ret_pre) >= 1
            if need_tb_pre:
                tb_ok_pre, tb_msg_pre = run_testbed_regression_gate(timeout_sec=15)
                if not tb_ok_pre:
                    wlog(f"Executable testbed.py REGRESSION FAILURE ({cycle_id_val}): {tb_msg_pre}")
                    cur_working_spine_consolidated = False
            draft_txt_chk1 = Path(draft_rel_path).read_text(encoding="utf-8", errors="replace") if Path(draft_rel_path).is_file() else ""
            _apply_deterministic_pre_referee_gates(
                ref_res,
                script_audit,
                dep_audit,
                draft_txt_chk1,
                tb_ok_flag=tb_ok_pre,
                tb_msg_txt=tb_msg_pre,
                enforce_tb=need_tb_pre,
            )

            # Branch 1: Deadline-Safe Hot-Cache In-Workflow Prover Repair (`MINOR_ERRATA >= 10m`, `GAP/REFUTED >= 20m`)
            rem_for_rebuttal = (session_deadline_epoch - time.time()) / 60.0
            rig_now = str(ref_res.get("rigor_verdict") or "GAP")
            min_rem_needed = 10.0 if rig_now == "MINOR_ERRATA" else 20.0
            reb_timeout_sec = (
                STAGE_TIMEOUT_MINOR_REBUTTAL_SEC
                if rig_now == "MINOR_ERRATA"
                else STAGE_TIMEOUT_REBUTTAL_SEC
            )
            if (
                not is_carbon_pass
                and hot_prover_handles is not None
                and hot_prover_key in hot_prover_handles
                and rig_now in ("MINOR_ERRATA", "GAP", "REFUTED")
                and ref_res["clarity_verdict"] != "SLOP_DISCARD"
                and Path(draft_rel_path).is_file()
                and rem_for_rebuttal >= min_rem_needed
            ):
                phase(f"Cycle {cycle_id_val} Round 2c: Hot-Cache {rig_now} Repair ({hot_prover_key}, {track_label})")
                wlog(
                    f"Cycle {cycle_id_val} hit {rig_now}; running 1 surgical hot-cache Prover turn "
                    f"(rem={rem_for_rebuttal:.1f}m, cap={reb_timeout_sec / 60.0:.0f}m)"
                )
                skel_fmt = "\n".join(
                    f"  - {s}" for s in (ref_res.get("proof_skeleton_steps") or [])[:8]
                )
                skel_line = f"- Referee proof skeleton audit:\n{skel_fmt}\n" if skel_fmt else ""
                rebuttal_prompt = f"""The Read-Only Cold Hostile Referee audited `{draft_rel_path}` and graded it **`{rig_now}`** (`{ref_res['clarity_verdict']}`).

HOSTILE REFEREE OBJECTION & EXACT GAP / ERRATA / COUNTEREXAMPLE
{skel_line}- Dependency/citation audit: {ref_res.get('cited_dependency_hypothesis_audit', '')}
- Hardest non-finite step attack: {ref_res.get('hardest_nonfinite_step_attack', '')}
- Hostile rejection case: {ref_res['hostile_rejection_case']}
- Definition / unification audit: {ref_res.get('definition_and_unification_quality_audit', '')}
- Exact gaps / errata / counterexamples: {ref_res['gaps_or_counterexamples']}
- Sore thumbs / hypotheses: {ref_res['sore_thumbs_and_hypotheses']}

ONE-TURN SURGICAL REPAIR OR DOMAIN RESTRICTION (`<= {int(reb_timeout_sec // 60)}` MINUTES — ZERO HAND-WAVING!)
1. Update `{draft_rel_path}` in place: EITHER (a) close the exact missing step / localized erratum / failing cited script / dependency-foundation match / verbatim `.tex` quote cleanly (confirming `testbed.py` passes!), OR (b) restrict your theorem's quantifiers/hypotheses honestly to the exact verified domain.
2. Keep Gemini-first `[Ambient | Foundation | Frozen-Quantifiers]` headers and do NOT bloat `{draft_rel_path}`; never touch `{state_path}`, `{results_path}`, or `git`.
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
                        f"Cycle {cycle_id_val} Prover Repair ({hot_prover_key})",
                        f"Finish updating `{draft_rel_path}`, call `finish` matching `EXPLORER_SCHEMA`, and reply `Done.`",
                        stage_timeout_sec=reb_timeout_sec,
                    )
                    reb_ok = True
                    if prover_meta is not None:
                        prover_meta["used_hypotheses_audit"] = reb_res.get("used_hypotheses_audit") or prover_meta.get("used_hypotheses_audit", "")
                        prover_meta["verifier_scope"] = reb_res.get("verifier_scope") or prover_meta.get("verifier_scope", "")
                    reb_summary = (
                        f"Prover repair summary: {reb_res.get('summary', '')}\n"
                        f"Updated used-hypotheses audit: {reb_res.get('used_hypotheses_audit', '')}\n"
                        f"Delicate step: {reb_res.get('delicate_step_to_check', '')}"
                    )
                    merge_pdfs(reb_res.get("requested_pdfs", []))
                except QuotaExhaustedError:
                    free_all_handles(hot_prover_handles)
                    raise
                except Exception as reb_exc:
                    wlog(f"Hot-cache repair warning ({cycle_id_val}, keeping initial verdict): {reb_exc}")

                if reb_ok and Path(draft_rel_path).is_file():
                    phase(f"Cycle {cycle_id_val}: Cold Referee Post-Repair Re-Verify ({track_label})")
                    reb_txt_now = Path(draft_rel_path).read_text(encoding="utf-8", errors="replace")
                    dep_audit_r = audit_internal_dependencies(reb_txt_now, current_cycle_id=str(cycle_id_val))
                    script_audit_r = run_cited_prover_scripts(
                        reb_txt_now, timeout_sec=15, current_cycle_id=str(cycle_id_val)
                    )
                    reb_struct_m = analyze_note_structure(
                        reb_txt_now, is_unify=is_unify_pass, is_stage1=is_stage1_now
                    )
                    tb_ok_r, tb_msg_r = run_testbed_regression_gate(timeout_sec=15)
                    tb_note_r = f"PASS ({tb_msg_r})" if tb_ok_r else f"FAIL ({tb_msg_r})"
                    bundle_reb, _ = build_charter_and_state_bundle(44000)
                    recheck_ctx = (
                        f"Initial Referee `{rig_now}` objection: {ref_res['gaps_or_counterexamples']}\n"
                        f"{reb_summary}"
                    )
                    orig_b2, orig_sha2 = _snapshot_draft(Path(draft_rel_path))
                    recheck_prompt = build_cold_referee_prompt(
                        str(cycle_id_val),
                        draft_rel_path,
                        node_title_val,
                        winning_angle_val,
                        bundle_reb,
                        active_direction,
                        explorer_carbon_note,
                        prover_audit_notes,
                        pi_search_notes,
                        build_literature_digest(),
                        read_results_tail(8),
                        is_unify_pass=is_unify_pass,
                        rebuttal_context=recheck_ctx,
                        testbed_status_note=tb_note_r,
                        dep_audit_block=dep_audit_r["prompt_block"],
                        prover_scripts_block=script_audit_r["prompt_block"],
                        advisory_notes_block=_format_advisory_notes(reb_struct_m),
                    )
                    try:
                        ref_res = await run_agent_with_retry(
                            recheck_prompt,
                            REFEREE_SCHEMA,
                            role=f"Cold Referee Re-Verify ({track_label}/{cycle_id_val})",
                            stage_timeout_sec=22 * 60.0,
                        )
                        if _restore_draft_if_modified(Path(draft_rel_path), orig_b2, orig_sha2):
                            wlog(f"Read-only Referee guard: restored '{draft_rel_path}' on post-repair audit!")
                        _restore_state_snapshot("Read-only Pure Referee post-repair guard")
                        _apply_deterministic_pre_referee_gates(
                            ref_res,
                            script_audit_r,
                            dep_audit_r,
                            reb_txt_now,
                            tb_ok_flag=tb_ok_r,
                            tb_msg_txt=tb_msg_r,
                            enforce_tb=(is_unify_pass or len(genuine_ret_pre) >= 1),
                        )
                        merge_pdfs(ref_res.get("requested_pdfs", []))
                    except QuotaExhaustedError:
                        free_all_handles(hot_prover_handles)
                        raise
                    except Exception as rev_exc:
                        wlog(f"Post-repair Referee re-verify failed ({cycle_id_val}, keeping initial verdict): {rev_exc}")

                    # Optional 3-minute micro-repair rescue: if rebuttal fixed original errata yet introduced a <=2-line typo!
                    if (
                        ref_res.get("rigor_verdict") == "MINOR_ERRATA"
                        and bool(ref_res.get("micro_typo_only_after_rebuttal"))
                        and hot_prover_key in hot_prover_handles
                        and (session_deadline_epoch - time.time()) / 60.0 >= 8.0
                    ):
                        wlog(f"Cycle {cycle_id_val}: running 3-minute micro-typo rescue")
                        try:
                            micro_p = (
                                f"Cold Referee confirmed your rebuttal fixed the original objection, but flagged a tiny <= 2-line typo in `{draft_rel_path}`: "
                                f"{ref_res.get('gaps_or_counterexamples', '')}. Fix ONLY those 1-2 lines in place (<= 3 min), call `finish`, reply `Done.`"
                            )
                            await call_stateful_turn_with_retry(
                                hot_prover_handles,
                                hot_prover_key,
                                micro_p,
                                EXPLORER_SCHEMA,
                                f"Cycle {cycle_id_val} Micro-Typo Rescue",
                                f"Finish the 1-2 line fix in `{draft_rel_path}`, call `finish`, reply `Done.`",
                                stage_timeout_sec=180.0,
                            )
                            micro_txt = (
                                Path(draft_rel_path).read_text(encoding="utf-8", errors="replace")
                                if Path(draft_rel_path).is_file()
                                else ""
                            )
                            dep_audit_m = (
                                audit_internal_dependencies(micro_txt, current_cycle_id=str(cycle_id_val))
                                if micro_txt
                                else {"ok": True, "foundation_leakage": [], "prompt_block": ""}
                            )
                            script_audit_m = (
                                run_cited_prover_scripts(
                                    micro_txt, timeout_sec=15, current_cycle_id=str(cycle_id_val)
                                )
                                if micro_txt
                                else {"ok": True, "ran": [], "failures": [], "advisories": [], "prompt_block": ""}
                            )
                            orig_b3, orig_sha3 = _snapshot_draft(Path(draft_rel_path))
                            ref_res = await run_agent_with_retry(
                                build_cold_referee_prompt(
                                    str(cycle_id_val), draft_rel_path, node_title_val, winning_angle_val,
                                    build_charter_and_state_bundle(44000)[0], active_direction,
                                    explorer_carbon_note, prover_audit_notes, pi_search_notes,
                                    build_literature_digest(), read_results_tail(8), is_unify_pass=is_unify_pass,
                                    rebuttal_context=f"Micro-typo check on: {ref_res.get('gaps_or_counterexamples', '')}",
                                    dep_audit_block=dep_audit_m["prompt_block"],
                                    prover_scripts_block=script_audit_m["prompt_block"],
                                ),
                                REFEREE_SCHEMA,
                                role=f"Cold Referee Micro-Verify ({track_label}/{cycle_id_val})",
                                stage_timeout_sec=8 * 60.0,
                            )
                            _restore_draft_if_modified(Path(draft_rel_path), orig_b3, orig_sha3)
                            _restore_state_snapshot("Read-only Pure Referee micro-verify guard")
                            _apply_deterministic_pre_referee_gates(
                                ref_res,
                                script_audit_m,
                                dep_audit_m,
                                micro_txt,
                            )
                        except QuotaExhaustedError:
                            free_all_handles(hot_prover_handles)
                            raise
                        except Exception as m_exc:
                            wlog(f"Micro-typo rescue skipped: {m_exc}")
                free_all_handles(hot_prover_handles)
            else:
                if hot_prover_handles is not None:
                    free_all_handles(hot_prover_handles)
                if not is_carbon_pass and rig_now == "MINOR_ERRATA" and rem_for_rebuttal < 10.0:
                    ref_res["_verified_with_errata_note"] = True
                    wlog(f"Cycle {cycle_id_val} hit MINOR_ERRATA with <10m left; promoting as VERIFIED_WITH_ERRATA_NOTE")

            # Branch 2: Carbon High `swarm` `MINOR_ERRATA` (`>= 15m`) / `GAP` (`>= 25m`) Deferral (`0` extra Carbon budget!)
            rem_carbon_reb = (session_deadline_epoch - time.time()) / 60.0
            c_min_rem = 15.0 if ref_res["rigor_verdict"] == "MINOR_ERRATA" else 25.0
            if (
                is_carbon_pass
                and defer_commit_on_first_carbon_gap
                and ref_res["rigor_verdict"] in ("MINOR_ERRATA", "GAP")
                and ref_res["clarity_verdict"] != "SLOP_DISCARD"
                and Path(draft_rel_path).is_file()
                and rem_carbon_reb >= c_min_rem
            ):
                _restore_state_snapshot("Pre-Carbon-rebuttal state guard")
                wlog(
                    f"Carbon draft '{draft_rel_path}' ({cycle_id_val}) hit {ref_res['rigor_verdict']} on first audit; "
                    f"deferring promotion for 1 targeted Carbon swarm repair (rem={rem_carbon_reb:.1f}m)"
                )
                cleanup_tmp_checks(
                    include_orphaned_drafts=False,
                    preserve_paths={Path(draft_rel_path)} | (cycle_temp_preserve or set()),
                )
                git_commit_track_files(
                    f"research({track_label}/{cycle_id_val}): pre-rebuttal referee literature sync",
                    references_only=True,
                )
                last_commit_sha = get_git_head()
                ref_res["_carbon_rebuttal_deferred"] = True
                return ref_res
            if is_carbon_pass and ref_res["rigor_verdict"] == "MINOR_ERRATA" and rem_carbon_reb < 15.0:
                ref_res["_verified_with_errata_note"] = True

            consecutive_errors = 0
            cur_cycles_since_meta += 1

            # Validate genuine pre-cycle retirements before clamping
            genuine_retired, non_retired_obstructions = validate_retired_formulations(
                ref_res.get("retired_formulations"), pre_cycle_state_ids
            )
            if non_retired_obstructions:
                wlog(
                    f"Filtered {len(non_retired_obstructions)} non-pre-existing item(s) out of `retired_formulations` "
                    f"(belong in §4 Obstructions): {non_retired_obstructions[:2]}"
                )
            ref_res["retired_formulations"] = genuine_retired

            # Measure final structure metrics & apply deterministic clamps
            draft_metrics = (
                analyze_note_structure(
                    Path(draft_rel_path).read_text(encoding="utf-8", errors="replace"),
                    is_unify=is_unify_pass,
                    is_stage1=is_stage1_now,
                )
                if Path(draft_rel_path).is_file()
                else None
            )
            clamps, clause_debt = apply_verdict_clamp(
                ref_res, primary_foundation, is_unify_pass=is_unify_pass, note_metrics=draft_metrics
            )
            if clamps:
                wlog(f"Referee verdict clamp ({cycle_id_val}): " + "; ".join(clamps))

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
                        wlog(f"Auto-promoted {promoted_cnt} cited _tmp_*.py check script(s) to verify_*.py")
                    ensure_referee_verdict_footer(
                        kept_note, ref_res, primary_foundation, prover_meta=prover_meta
                    )
                    # Post-footer byte overrun safety check
                    post_m = analyze_note_structure(
                        Path(kept_note).read_text(encoding="utf-8", errors="replace"),
                        is_unify=is_unify_pass,
                        is_stage1=is_stage1_now,
                    )
                    if post_m["full_bytes"] > post_m["effective_max_bytes"] and ref_res["clarity_verdict"] == "CRISP":
                        ref_res["clarity_verdict"] = "NEEDS_RECAST"
                        clause_debt = True
                        wlog(
                            f"Post-footer overrun ({post_m['full_bytes']} B > {post_m['effective_max_bytes']} B): "
                            "clamped CRISP -> NEEDS_RECAST and refreshed footer"
                        )
                        ensure_referee_verdict_footer(
                            kept_note, ref_res, primary_foundation, prover_meta=prover_meta
                        )

            # Lightweight Post-Verdict State Scribe + Mechanical Spine-Mutation Lock (ONLY on kept notes!)
            # Gate §1 spine mutation on finalized verified rigor so failed Stage-1 / unify passes (GAP/REFUTED) NEVER overwrite the working spine!
            allow_spine_mutation_now = bool(
                allow_spine_mutation and ref_res["rigor_verdict"] in ("VERIFIED", "MINOR_ERRATA")
            )
            if kept_note:
                phase(f"Cycle {cycle_id_val}: Post-Verdict State Scribe ({track_label})")
                scribe_bundle, scribe_oversized = build_charter_and_state_bundle(44000)
                await run_state_scribe(
                    str(cycle_id_val),
                    kept_note,
                    node_title_val,
                    ref_res,
                    allow_spine_mutation=allow_spine_mutation_now,
                    is_unify_pass=is_unify_pass,
                    deferred_leads_list=deferred_leads_list,
                    state_val_violations=pre_state_val.get("violations", []),
                    state_oversized=scribe_oversized,
                    bundle_txt=scribe_bundle,
                    lit_digest=build_literature_digest(),
                )
                if sp_pre.is_file():
                    post_state_txt = sp_pre.read_text(encoding="utf-8", errors="replace")
                    post_spine_now = extract_active_working_spine(post_state_txt)
                    if post_spine_now != pre_spine_text:
                        if pre_spine_text and not allow_spine_mutation_now:
                            restored_txt, did_rest = restore_spine_section_only(post_state_txt, pre_state_text)
                            if did_rest:
                                with sp_pre.open("w", encoding="utf-8", newline="\n") as f:
                                    f.write(restored_txt)
                                post_state_txt = restored_txt
                                wlog(
                                    f"Mechanical Spine-Mutation Lock ({cycle_id_val}): restored §1 Active Working Spine "
                                    f"(rigor={ref_res['rigor_verdict']}) while preserving §1 tables & §2-§5 updates"
                                )
                        else:
                            tb_ok_post, tb_msg_post = run_testbed_regression_gate(timeout_sec=15)
                            if not tb_ok_post:
                                wlog(
                                    f"Post-Scribe Spine-Mutation testbed.py FAILURE ({cycle_id_val}); "
                                    f"reverting §1 spine only: {tb_msg_post}"
                                )
                                restored_txt, did_rest = restore_spine_section_only(post_state_txt, pre_state_text)
                                if did_rest:
                                    with sp_pre.open("w", encoding="utf-8", newline="\n") as f:
                                        f.write(restored_txt)
                                    post_state_txt = restored_txt
                                elif pre_state_bytes is not None:
                                    sp_pre.write_bytes(pre_state_bytes)
                                    post_state_txt = pre_state_text
                                ref_res["rigor_verdict"] = "GAP"
                                ref_res["gaps_or_counterexamples"] = (
                                    f"[POST-EDIT SPINE TESTBED FAILURE]: {tb_msg_post}. "
                                    f"{ref_res.get('gaps_or_counterexamples', '')}"
                                ).strip()
                                cur_working_spine_consolidated = False
                                ensure_referee_verdict_footer(
                                    kept_note, ref_res, primary_foundation, prover_meta=prover_meta
                                )
                    post_val = validate_research_state_md(post_state_txt)
                    if not post_val["ok"]:
                        wlog(f"Post-Scribe RESEARCH_STATE.md validator violations ({cycle_id_val}): {post_val['violations']}")
                        if (session_deadline_epoch - time.time()) / 60.0 >= 8.0:
                            try:
                                compact_prompt = (
                                    f"`{state_path}` currently violates hard anti-gaming budgets: {'; '.join(post_val['violations'])}. "
                                    f"In ONE clean `write_file(Overwrite=True)` edit, compact `{state_path}` strictly below `14,000` B / "
                                    f"`1,800` words / `220`-w spine / `<= 5` aux symbols (`<= 2`/row) / `<= 8` §2 rows (`<= 2` links/row), "
                                    f"parking older lemmas in `§2b` and companion threads in `{companion_parking_path}` without deleting verified core theorems "
                                    f"or any `<!-- MP_LADDER_JSON: ... -->` comment. "
                                    f"{WORKSPACE_TOOL_PATH_RULE} Call `finish` returning `'ok'` and reply `Done.`"
                                )
                                await run_agent_with_retry(
                                    compact_prompt,
                                    {"type": "string"},
                                    role=f"State Compactor ({track_label}/{cycle_id_val})",
                                    stage_timeout_sec=6 * 60.0,
                                )
                                if pre_spine_text and not allow_spine_mutation_now and sp_pre.is_file():
                                    cmp_txt = sp_pre.read_text(encoding="utf-8", errors="replace")
                                    if extract_active_working_spine(cmp_txt) != pre_spine_text:
                                        r_cmp, did_rc = restore_spine_section_only(cmp_txt, pre_state_text)
                                        if did_rc:
                                            with sp_pre.open("w", encoding="utf-8", newline="\n") as f:
                                                f.write(r_cmp)
                            except QuotaExhaustedError:
                                raise
                            except Exception as cmp_exc:
                                wlog(f"Post-Scribe state compaction skipped: {cmp_exc}")

            # Archive oversized `CONCEPT_GUIDE.md` cleanly on verified spine-updating passes
            if allow_spine_mutation_now:
                cg_arch_note = sync_and_archive_concept_guide(28_000)
                if cg_arch_note:
                    wlog(cg_arch_note)

            # Zero-token sync of `IDEA_BACKLOG.md` closures, `AUDIT_LEDGER.tsv` & Charter refutations
            closed_items_all = list(ref_res.get("closed_backlog_items") or []) + list(
                (prover_meta or {}).get("closed_backlog_items") or []
            )
            flipped_bl = apply_backlog_closures(closed_items_all, str(cycle_id_val))
            if flipped_bl:
                wlog(f"Auto-closed {flipped_bl} item(s) in `{backlog_path}`")
            ledger_upds = list(ref_res.get("audit_ledger_updates") or [])
            for lu in ledger_upds:
                if kept_note and not lu.get("note_path"):
                    lu["note_path"] = kept_note
            if ledger_upds:
                init_or_update_audit_ledger(updates=ledger_upds)
            charter_ref_txt = str(ref_res.get("reconcile_charter_hypothesis_refutation") or "").strip()
            if (
                charter_ref_txt
                and kept_note
                and ref_res["rigor_verdict"] in ("VERIFIED", "MINOR_ERRATA")
            ):
                if reconcile_charter_hypothesis_refutation(str(cycle_id_val), charter_ref_txt, kept_note):
                    cur_charter_refutation_alert = (
                        f"⚠️ CHARTER HYPOTHESIS REFUTED BY PASS {cycle_id_val}: {charter_ref_txt[:180]}"
                    )
                    wlog(cur_charter_refutation_alert)

            # Advance durable 4-Stage `foundational_ladder` & `active_conjecture` BEFORE git commit!
            if kept_note and ref_res["rigor_verdict"] in ("VERIFIED", "MINOR_ERRATA"):
                comp_stage = str(ref_res.get("completed_ladder_stage") or "").strip().lower()
                if comp_stage and cur_foundational_ladder:
                    for st_item in cur_foundational_ladder:
                        st_name = str(st_item.get("stage", "")).lower()
                        if st_item.get("status") != "done" and (comp_stage in st_name or st_name in comp_stage):
                            st_item["status"] = "done"
                            wlog(f"Completed foundational ladder stage: {st_item.get('stage')}")
                            break
                    sync_ladder_in_research_state(cur_foundational_ladder)
                    if all(str(st.get("status", "")).lower() == "done" for st in cur_foundational_ladder):
                        stop_reason = "foundational_ladder_complete (Stage 4 consolidated -> STOP_EARLY)"
                        wlog(f"All 4 foundational ladder stages completed; triggering {stop_reason}")
                next_conj = str(ref_res.get("next_active_conjecture") or "").strip()
                if next_conj and next_conj.lower() not in ("none", "n/a"):
                    cur_active_conjecture = {
                        "statement": next_conj[:320],
                        "bottleneck_lemmas": [],
                        "siege_cycles_remaining": 2,
                    }
                elif cur_active_conjecture.get("statement"):
                    rem_sc = int(cur_active_conjecture.get("siege_cycles_remaining") or 1) - 1
                    if rem_sc <= 0:
                        cur_active_conjecture = {}
                    else:
                        cur_active_conjecture["siege_cycles_remaining"] = rem_sc

            # Clean leftover `_draft_*`, unpromoted `_tmp_*`, and `__pycache__/_tmp_*.pyc`
            cleaned_tmp = cleanup_tmp_checks(
                include_orphaned_drafts=True,
                preserve_paths=_live_draft_preserve_set(exclude=draft_rel_path),
                clean_pycache_tmp=True,
            )
            if cleaned_tmp:
                wlog(f"Cleaned {cleaned_tmp} temporary _tmp_/_draft_/__pycache__ file(s)")

            last_completed_at_hm = datetime.now().strftime("%H:%M")
            stamp_full_hm = f"{datetime.now().strftime('%Y-%m-%d')} {last_completed_at_hm}"
            append_results_tsv_row(
                stamp_full_hm,
                cycle_id_val,
                node_title_val,
                "VERIFIED_WITH_ERRATA_NOTE" if ref_res.get("_verified_with_errata_note") else ref_res["rigor_verdict"],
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
                c_prefix = f"research({track}/{cycle_id_val})" if track else f"research({cycle_id_val})"
            cycle_commit_msg = (
                f"{c_prefix}: {short_node} "
                f"[{ref_res['rigor_verdict']}/{ref_res['clarity_verdict']}/{ref_res['novelty_verdict']}/{ref_res['framework_role']}]"
            )
            git_ok, git_detail = git_commit_track_files(cycle_commit_msg)
            if not git_ok:
                wlog(f"Git commit warning ({cycle_id_val}): {git_detail}")
            last_commit_sha = get_git_head()

            # Increment `verified_passes` ONLY on kept `VERIFIED` / `MINOR_ERRATA` notes (never `SLOP_DISCARD`!)
            cur_attempted_passes += 1
            if kept_note and ref_res["rigor_verdict"] in ("VERIFIED", "MINOR_ERRATA"):
                cur_verified_passes += 1
            if not is_carbon_pass:
                cur_regular_cycles += 1

            # Reset `notes_since_last_unify` on verified dedicated unify pass with CRISP OR >=1 genuine retirement!
            cur_notes_since_unify, cur_working_spine_consolidated = update_unify_state_after_pass(
                cur_notes_since_unify,
                cur_working_spine_consolidated,
                is_unify_pass=is_unify_pass,
                rigor_verdict=ref_res["rigor_verdict"],
                clarity_verdict=ref_res["clarity_verdict"],
                kept_note=kept_note,
                genuine_retired_count=len(genuine_retired),
            )

            # Update rolling dynamic pass duration & cycle margin (`W4-3`)
            if pass_start_epoch is not None:
                elapsed_min = max(1.0, (time.time() - pass_start_epoch) / 60.0)
                cur_pass_durations.append(round(elapsed_min, 1))
                if len(cur_pass_durations) > 8:
                    cur_pass_durations = cur_pass_durations[-8:]
                unaudited_now = max(
                    0,
                    cur_verified_passes - max(0, cur_last_prior_art_cycle - session_start_cycle_offset),
                )
                cur_wrapup_reserve = 11.0 if unaudited_now >= 2 else 5.0
                cur_min_cycle_margin = compute_dynamic_margin(
                    cur_pass_durations, cur_active_strategy, total_session_minutes, unaudited_now
                )

            amb_kind = str(ref_res.get("ambient_change_kind") or "CHARTER_NATIVE").strip()
            new_focal = str(ref_res.get("next_cycle_focal_tension") or "").strip()
            if amb_kind == "HORIZONTAL_EXTENSION" and has_open_charter_frontiers():
                if new_focal and re.match(r"^\[charter\b", new_focal, flags=re.IGNORECASE):
                    next_cycle_focal_tension = new_focal[:420]
                    last_macro_direction = active_direction
                else:
                    wlog(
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
                "next_active_strategy": cur_active_strategy,
                "mode": mode_label,
                "node": node_title_val,
                "winning_angle": ref_res["winning_angle"],
                "ambient_change_kind": amb_kind,
                "top_level_theorem_count": max(1, int(ref_res.get("top_level_theorem_count") or 1)),
                "uses_extra_set_axioms": bool(ref_res.get("uses_extra_set_axioms_beyond_charter", False)),
                "retired_count": len(genuine_retired),
                "closed_backlog_count": flipped_bl,
                "note_path": kept_note,
                "rigor_verdict": ref_res["rigor_verdict"],
                "clarity_verdict": ref_res["clarity_verdict"],
                "novelty_verdict": ref_res["novelty_verdict"],
                "framework_role": ref_res["framework_role"],
                "unbundled_clause_count": int(ref_res.get("unbundled_clause_count") or 0),
                "clause_debt": clause_debt,
                "scope_boundary_caveat": str(ref_res.get("scope_boundary_caveat") or "")[:200],
                "what_survives": ref_res["what_survives_removing_wrapper"][:240],
                "sore_thumbs": ref_res["sore_thumbs_and_hypotheses"][:200],
                "gaps_or_counterexamples": ref_res["gaps_or_counterexamples"][:220],
                "escalate_to_carbon": bool(ref_res["escalate_to_carbon"]),
                "commit_sha": last_commit_sha,
                "git_commit": git_detail,
                "takeaway": _clean_tsv_cell(ref_res["takeaway"], 260),
            }
            cycle_history.append(last_cycle_record)
            wlog(
                f"Referee ({cycle_id_val}): {ref_res['rigor_verdict']}/{ref_res['clarity_verdict']} "
                f"| novelty={ref_res['novelty_verdict']} | role={ref_res['framework_role']} "
                f"| notes_since_unify={cur_notes_since_unify} | margin={cur_min_cycle_margin:.1f}m | sha={last_commit_sha}"
            )
            return ref_res

        async def run_senior_campaign_referee(
            at_cycle_label: Union[int, str],
            standalone: bool = False,
            trigger_reason: str = "",
        ) -> Optional[Dict[str, Any]]:
            """Cold, Non-Managerial Senior Campaign Referee (`U11`, `U18`, `B10`, `B11`, `/mp-critique`)."""
            nonlocal cur_working_spine_consolidated, cur_last_campaign_ref_cycle, cur_drift_referee_strikes
            nonlocal active_direction, last_macro_direction, next_cycle_focal_tension
            nonlocal stop_reason, last_meta_update, last_commit_sha
            nonlocal cur_carbon_seq, pending_carbon_escalation, cur_charter_refutation_alert

            rem_cr_min = (session_deadline_epoch - time.time()) / 60.0
            if not standalone and rem_cr_min < max(cur_wrapup_reserve + 14.0, 22.0):
                return None

            kept_for_cr = discover_recent_kept_notes(4)
            if not kept_for_cr and not standalone:
                return None

            trig_suffix = f" [{trigger_reason}]" if trigger_reason else ""
            phase(f"Cold Senior Campaign Referee ({at_cycle_label}, {track_label}){trig_suffix}")
            wlog(f"Running Cold Senior Campaign Referee (standalone={standalone}, at={at_cycle_label}{trig_suffix})")
            cr_bundle, _ = build_charter_and_state_bundle(42000)
            notes_fmt = format_recent_notes_for_proof_reading(kept_for_cr)
            unvetted_tex = detect_unvetted_tex_in_charter()
            tex_targets = ", ".join(f"`{t}`" for t in unvetted_tex) if unvetted_tex else "(check Charter §3 File Map)"
            trigger_banner = (
                f"\n⚠️ SPECIAL IDENTITY / STAGNATION CHECKPOINT TRIGGERED: {trigger_reason}\n"
                "Evaluate candidly whether the track's core elevated machinery has peeled away (requiring `STOP_EARLY` + "
                "a 'Two Chairs' split, NEVER renaming classical constraints after the peeled gadget!) OR whether recent "
                "passes are grinding a saturated sub-basin that must be frozen (`COMBINATORIAL_DRIFT` / `stop_early: true`).\n"
                if trigger_reason
                else ""
            )
            arch_audit_rule = (
                "On `concrete_object_program`, REJECT any fabricated post-hoc axiom wrapper or `0/1`/`\\mathbf{2}^2` toy independence table; audit joint regularity/foundation compatibility and same-space controls instead."
                if spine_archetype == "concrete_object_program"
                else "On `axiomatic_framework`, verify Categorical Quartet (`Objects | Morphisms | Products | Universal Property`), demote any clause implied by the rest (or 'Clause 4' existential embeddings), ban `0/1`/`\\mathbf{2}^2` junk toys, and verify the Two-Sided Significance Test."
            )

            cr_prompt = f"""You are a **Cold, Strictly Non-Managerial Senior Mathematical Campaign Referee** auditing track `{track_label}` (`Primary foundation: {primary_foundation}`, `archetype: {spine_archetype}`, at pass `{at_cycle_label}`).
You have ZERO authorship loyalty and ZERO budget-spending obligation! **`duration_minutes` is strictly a time ceiling, NEVER a clock to pad:** set `stop_early: true` cleanly whenever core pillars are consolidated, core elevated machinery has peeled away, or sub-basins are stagnating!{trigger_banner}

{TWO_SIDED_SEARCH_WEB_RULE}

COLD INPUTS (CHARTER §§1-4 & §6 + `RESEARCH_STATE.md`)
{cr_bundle}

RECENT KEPT NOTES & TESTBED
{notes_fmt}
- Reusable testbed: {build_testbed_hint()}
- Target `.tex` manuscripts to cross-check directly: {tex_targets}

MANDATORY 5-PART HOSTILE REFEREE PROTOCOL (`<= 12` MIN — READ-ONLY ON `.tex` & KEPT NOTES!)
0. **Jargon-Free Textbook Decompilation (`jargon_free_textbook_decompilation` — COMPLETE THIS FIRST!):** Before grading `campaign_verdict`, rewrite the Active Working Spine and the latest 2-3 passes in `<= 5` plain sentences using **ZERO project-coined nouns** (use only standard textbook algebra, order theory, topology, or analysis). Grade `campaign_verdict` strictly on that decompiled mathematical content, NOT on the project's internal vocabulary!
1. **Direct `.tex` Manuscript Cross-Check:** Read actual `.tex` sections/outlines (`references/notes/*_local_outline.md` + targeted `.tex` slices). Does the Active Working Spine silently break any downstream theorem of the target manuscript?
2. **Mandatory Hostile `< 10s` Python Probe:** Write and run AT LEAST ONE stdlib probe (`{checks_dir}/_tmp_campaign_ref.py`, importing `testbed.py` / `stdlib_discovery_primitives.py`) attempting to BREAK cross-section compatibility, test Two-Sided Prototypes (Side A rank-$\\ge 2$ + Side B morphisms/products/scaling), or test a cross-note collision!
3. **Archetype-Appropriate Spine Audit & Pairwise Composition Matrix:** {arch_audit_rule} Compose any canonical reduction `X -> X_red` against every active §2 collapse/impossibility theorem to expose frozen quantifiers or empty-model scope-grafting.
4. **4-Bucket Anti-Sycophancy Audit & Anti-Clock-Padding Stop Check:** Check all peeling walls (`AGENTS.md` §1) without sunk-cost loyalty; ban post-peeling terminological camouflage and composite `"X-package"` headline inflation; freeze saturated sub-basins (`COMBINATORIAL_DRIFT` / `DECORATIVE_REPACKAGING` / `stop_early: true`); classify EVERY layer into `GENUINELY_LOAD_BEARING`, `USEFUL_ORGANIZING_LANGUAGE`, `OVERENGINEERED_SIMPLIFY_DOWNWARD`, or `DECORATIVE_WRAPPER_KILL` (reporting the 3-Layer Split: pure algebra / finite LP vs. classical spatial / Stone / Radon topology vs. irreducible point-free / categorical structure), and list the `2-3` most fragile infinitary/cited seams NOT covered by Python.
5. Do NOT edit `.tex` files, kept notes, or `RESULTS.tsv`, and do NOT run `git`. Python writes `{referee_audit_path}`, stamps any `invalidated_notes` into `RESEARCH_STATE.md` §2, and enforces your binding vetoes.
6. {WORKSPACE_TOOL_PATH_RULE} After `finish`, reply `Done.`
"""
            try:
                cr_res = await run_agent_with_retry(
                    cr_prompt,
                    CAMPAIGN_REFEREE_SCHEMA,
                    role=f"Senior Campaign Referee ({track_label})",
                    stage_timeout_sec=STAGE_TIMEOUT_CAMPAIGN_REF_SEC,
                )
            except QuotaExhaustedError:
                cleanup_tmp_checks(include_orphaned_drafts=False, clean_pycache_tmp=True)
                raise
            except Exception as exc:
                wlog(f"Senior Campaign Referee failed (continuing): {exc}")
                cleanup_tmp_checks(include_orphaned_drafts=False, clean_pycache_tmp=True)
                return None

            cleanup_tmp_checks(include_orphaned_drafts=False, clean_pycache_tmp=True)
            cur_last_campaign_ref_cycle = last_completed_cycle

            # Write `{notes_dir}/REFEREE_AUDIT.md` deterministically (`U11.4`, `U18`, `W4-7`, v0.5.1)
            decomp_txt = str(cr_res.get("jargon_free_textbook_decompilation") or "").strip()
            audit_md = (
                f"# Independent Senior Campaign Referee Audit (`{track_label}` — {today} {datetime.now().strftime('%H:%M')})\n\n"
                f"- **Campaign Verdict:** `{cr_res['campaign_verdict']}` | **At Pass:** `{at_cycle_label}`\n"
                + (
                    f"- **Trigger:** `{trigger_reason}`\n"
                    if trigger_reason
                    else ""
                )
                + (
                    f"- **Manuscript Section Broken:** {cr_res['manuscript_section_broken']}\n"
                    if str(cr_res.get("manuscript_section_broken") or "").strip()
                    else ""
                )
                + (
                    f"- **Invalidated / Reopened Notes:** {', '.join(cr_res['invalidated_notes'])}\n"
                    if cr_res.get("invalidated_notes")
                    else ""
                )
                + (
                    "\n## Jargon-Free Textbook Decompilation\n\n"
                    + f"{decomp_txt}\n"
                    if decomp_txt
                    else ""
                )
                + "\n## Independent Referee Critique\n\n"
                + f"{cr_res['independent_referee_critique'].strip()}\n\n"
                + "## Axiom-Independence & Pairwise Composition Check\n\n"
                + f"{cr_res['axiom_independence_and_demotions'].strip()}\n\n"
                + "## Layer-by-Layer Machinery Necessity Verdict\n\n"
                + f"{cr_res['machinery_necessity_verdict'].strip()}\n\n"
                + "## Fragile Seams, Hidden Assumptions & Human Verification Checklist\n\n"
                + f"{cr_res['fragile_seams_and_human_checklist'].strip()}\n"
            )
            rap = Path(referee_audit_path)
            rap.parent.mkdir(parents=True, exist_ok=True)
            with rap.open("w", encoding="utf-8", newline="\n") as f:
                f.write(audit_md)

            # Deterministically sync `invalidated_notes` into `RESEARCH_STATE.md` §2 (`B10`)!
            stamped_inv = stamp_invalidated_notes_in_state(cr_res.get("invalidated_notes") or [])
            if stamped_inv:
                wlog(f"Stamped {stamped_inv} invalidated row(s) as [REOPENED BY REFEREE_AUDIT] in `{state_path}`")

            verdict_c = cr_res["campaign_verdict"]
            if verdict_c in ("COMBINATORIAL_DRIFT", "DECORATIVE_REPACKAGING"):
                cur_drift_referee_strikes += 1
            elif verdict_c in ("GENUINE_CONCEPTUAL_ADVANCE", "SOLID_TECHNICAL_PROGRESS"):
                cur_drift_referee_strikes = 0
            # Binding Veto 1: `SPINE_REGRESSION_DETECTED` reopens working spine & preempts next pass (`U11.3`)
            if verdict_c == "SPINE_REGRESSION_DETECTED":
                cur_working_spine_consolidated = False
                sp = Path(state_path)
                if sp.is_file():
                    try:
                        st_txt = sp.read_text(encoding="utf-8", errors="replace")
                        reopen_banner = (
                            f"\n> **[REOPENED BY CAMPAIGN REFEREE at {at_cycle_label}]**: "
                            f"{cr_res.get('manuscript_section_broken') or cr_res['independent_referee_critique'][:180]}\n"
                        )
                        if "[REOPENED BY CAMPAIGN REFEREE" not in st_txt:
                            st_upd = re.sub(
                                r"(^###\s+(?:Active\s+Working\s+Spine|Canonical\s+Paper\s+Definition\s+Spine)[^\r\n]*\r?\n)",
                                r"\1" + reopen_banner,
                                st_txt,
                                count=1,
                                flags=re.IGNORECASE | re.MULTILINE,
                            )
                            with sp.open("w", encoding="utf-8", newline="\n") as f:
                                f.write(st_upd)
                    except Exception:
                        pass
                if str(cr_res.get("preempt_next_direction") or "").strip():
                    pre_dir, _ = cap_text_words(cr_res["preempt_next_direction"], 95)
                    active_direction = pre_dir
                    last_macro_direction = pre_dir
                    next_cycle_focal_tension = ""

            # Binding Veto 2: `COMBINATORIAL_DRIFT` / `DECORATIVE_REPACKAGING` freezes basin in §4 (`U11.3`)
            if verdict_c in ("COMBINATORIAL_DRIFT", "DECORATIVE_REPACKAGING"):
                freeze_txt = str(cr_res.get("freeze_drift_basin") or "").strip()
                sp = Path(state_path)
                if freeze_txt and sp.is_file():
                    try:
                        st_txt = sp.read_text(encoding="utf-8", errors="replace")
                        freeze_line = f"- **[FROZEN BASIN — Campaign Referee {at_cycle_label}]**: {freeze_txt[:220]}"
                        if freeze_line not in st_txt:
                            m_s4 = re.search(r"^##\s+4\.[^\r\n]*$", st_txt, flags=re.MULTILINE)
                            if m_s4:
                                st_upd = st_txt[: m_s4.end()] + "\n" + freeze_line + st_txt[m_s4.end() :]
                            else:
                                st_upd = st_txt.rstrip() + "\n\n## 4. Dead Ends & Frozen Basins\n" + freeze_line + "\n"
                            with sp.open("w", encoding="utf-8", newline="\n") as f:
                                f.write(st_upd)
                    except Exception:
                        pass
                if str(cr_res.get("preempt_next_direction") or "").strip():
                    pre_dir, _ = cap_text_words(cr_res["preempt_next_direction"], 95)
                    active_direction = pre_dir
                    last_macro_direction = pre_dir
                    next_cycle_focal_tension = ""

            # Charter refutation reconciliation (`U21.2`)
            cr_charter_ref = str(cr_res.get("reconcile_charter_hypothesis_refutation") or "").strip()
            if cr_charter_ref:
                if reconcile_charter_hypothesis_refutation(f"CampaignReferee-{at_cycle_label}", cr_charter_ref, referee_audit_path):
                    cur_charter_refutation_alert = (
                        f"⚠️ CHARTER HYPOTHESIS REFUTED (Campaign Referee {at_cycle_label}): {cr_charter_ref[:180]}"
                    )

            cr_git_ok, cr_git_detail = git_commit_track_files(
                f"research({track_label}): senior campaign referee audit ({at_cycle_label}) [{verdict_c}]"
            )
            if not cr_git_ok:
                wlog(f"Campaign Referee git commit warning: {cr_git_detail}")
            last_commit_sha = get_git_head()
            last_meta_update = f"Campaign Referee [{verdict_c}]: {cr_res['independent_referee_critique'][:160]}"
            wlog(f"Senior Campaign Referee complete: verdict={verdict_c} | stop_early={cr_res['stop_early']}")

            if not standalone and (cr_res.get("stop_early") or cur_drift_referee_strikes >= 2):
                stop_reason = (
                    f"campaign_referee_stop_early ({verdict_c})"
                    if cr_res.get("stop_early")
                    else f"campaign_referee_repeated_drift ({verdict_c}, strikes={cur_drift_referee_strikes})"
                )
            elif (
                not standalone
                and cr_res.get("request_carbon_kind") in ("proof_crux", "concept_unify")
                and cur_carbon_budget > 0
                and str(cr_res.get("carbon_brief") or "").strip()
                and rem_cr_min >= max(cur_wrapup_reserve + 18.0, 28.0)
            ):
                cur_carbon_seq += 1
                c_id = f"carbon-{cur_carbon_seq}"
                c_draft = f"{notes_dir}/_draft_{c_id}.md"
                c_kind = cr_res["request_carbon_kind"]
                c_node = f"Campaign Referee {c_kind} ({at_cycle_label})"
                pending_carbon_escalation = {
                    "source": f"campaign_referee_{at_cycle_label}",
                    "escalation_kind": c_kind,
                    "carbon_id": c_id,
                    "carbon_draft_path": c_draft,
                    "node_name": c_node,
                    "crux_brief": (
                        build_unify_brief(kept_for_cr, focus_hint=cr_res["carbon_brief"])
                        if c_kind == "concept_unify"
                        else wrap_proof_crux_brief(cr_res["carbon_brief"])
                    ),
                    "recent_note_paths": [p for p, _ in kept_for_cr],
                    "note_path": referee_audit_path,
                    "state_path": state_path,
                    "results_path": results_path,
                    "notes_dir": notes_dir,
                    "track": track_label,
                }
                stop_reason = "pause_for_carbon"
            return cr_res

        async def maybe_run_meta_strategist(
            at_cycle_label: Union[int, str],
            agent_claimed_done: bool = False,
        ) -> None:
            """Lightweight Charter-Anchored Meta-Strategist + Mid-Campaign Prior-Art Check (skipped when `force_inprocess_unify_next=True`, `W4-20`)."""
            nonlocal cur_last_meta_epoch, cur_cycles_since_meta, last_meta_update, last_commit_sha
            nonlocal cur_active_strategy, cur_adaptive_burst, stop_reason
            nonlocal active_mode, active_direction, last_macro_direction, next_cycle_focal_tension
            nonlocal cur_carbon_seq, pending_carbon_escalation
            nonlocal cur_foundational_ladder, cur_active_conjecture

            if cur_force_inprocess_unify_next:
                wlog("Skipping Meta-Strategist because `force_inprocess_unify_next` is pending (`W4-20`).")
                return

            rem_meta_min = (session_deadline_epoch - time.time()) / 60.0
            since_meta_min = (time.time() - cur_last_meta_epoch) / 60.0
            drift_triggered = detect_post_meta_repackaging_drift()
            force_meta_unstick = drift_triggered or agent_claimed_done
            due_by_cycles = cur_cycles_since_meta >= meta_interval_cycles
            due_by_time = since_meta_min >= meta_interval_minutes and cur_cycles_since_meta >= 2
            min_rem_for_meta = (
                max(cur_wrapup_reserve + 12.0, 24.0)
                if force_meta_unstick
                else max(cur_wrapup_reserve + 32.0, 45.0)
            )
            if not (
                (due_by_cycles or due_by_time or force_meta_unstick)
                and cur_verified_passes < max_session_cycles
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
                    else "Scheduled Mid-Campaign Routing"
                )
            )
            phase(f"Meta-Strategist ({trigger_tag} after {at_cycle_label})")
            wlog(
                f"Running Meta-Strategist [{trigger_tag}] after {cur_cycles_since_meta}c / "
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
                    f"off-Charter or exhausted basin under `## 4.` in `{state_path}`, remove off-Charter rows "
                    "from §2, and return strictly to **Charter §1 & §6** (or call `STOP_EARLY`)!\n"
                )
            elif agent_claimed_done:
                unstick_mandate = (
                    f"\n⚠️ EARLY-COMPLETION AUDIT (`{rem_meta_min:.0f}m` remaining):\n"
                    "Check whether core results are genuinely `LOAD_BEARING_CLASSICAL` / `UNIFYING_CONCEPT`, "
                    "and whether the 4-Pillar Foundational Maturation Arc / Charter §1 frontier is complete. "
                    "Call `STOP_EARLY` cleanly if finished rather than padding remaining hours with horizontal slop!\n"
                )

            meta_prompt = f"""You are the **Meta-Strategist & Mid-Campaign Agenda Router** [{trigger_tag}] (track: `{track_label}`, primary foundation: `{primary_foundation}`).
{unstick_mandate}
{TWO_SIDED_SEARCH_WEB_RULE}

SESSION STATUS
- Remaining time: {rem_meta_min:.1f}m | Carbon budget: {cur_carbon_budget} | Passes since unify: {cur_notes_since_unify}/{MAX_PASSES_WITHOUT_UNIFY}
- Original user direction: {direction} | Active direction: {active_direction}
- Strategy: {strategy} (active={cur_active_strategy}) | Active mode: {active_mode} | Completed pass: {at_cycle_label}

{meta_bundle}

RECENT KEPT NOTE PATHS
{recent_notes_meta_fmt}

IN-CYCLE SEARCH LEDGER (DO NOT REPEAT!) & LITERATURE DIGEST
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
1. **Mid-Campaign Bibliographic Prior-Art (`2-3` Natural-Language `search_web` Queries) & Cross-Note Peeling:**
   - Follow the Two-Sided Bibliographic `search_web` Protocol above (ZERO Boolean `OR` bags, ZERO `Yes/No` math truth questions!).
   - Demote unmasked rows in `{state_path}` §2 honestly, cache 1-line entries in `references/LITERATURE.md`, and move companion-paper spin-offs to `{companion_parking_path}`.
2. **Enforce Anti-Gaming `{state_path}` Hygiene (`<= 14,000` B, `<= 1,800` w, `### Active Working Spine (Provisional) <= 220` w, `<= 5` auxiliary symbols total, `<= 8` §2 rows with `1` theorem / `<= 2` links per row; park reusable lemmas in `§2b`).**
3. **Macro-Steer Along 4-Pillar Maturation Arc, Strict Word Caps (`<= 95` w / `<= 160` w) & Anti-Burn Carbon Rule:**
   - Advance cleanly along: *(I) Semantic/Logical Grounding & Simpler-Candidate Failure -> (II) Non-Circular Necessity (`iff` Floor) & Universal vs. Obstruction Boundary -> (III) Classical-Baseline Reduction & Literature Bridge -> (IV) Duality & Compositional Stress-Test*.
   - **`updated_direction` MUST be `<= 95` words and pose STRICTLY ONE atomic question!** Route secondary layers to `IDEA_BACKLOG.md` `[NEXT IN LADDER]`.
   - {adaptive_meta_rule}
   - **TIME-CEILING RULE (NEVER PAD THE CLOCK!):** `duration_minutes` (`4h`, `8h`, `24h`, `48h`) is strictly a **time ceiling, never a clock to fill**! Call `health_assessment: "STOP_EARLY"` cleanly as soon as Stage 4 consolidates, core elevated machinery peels away, or 3 passes stagnate without closing a primary §3 frontier — even if hours remain!
   - **ANTI-BURN CARBON RULE:** Unused `carbon_budget_remaining` is NOT a quota to burn! NEVER escalate off-Charter combinatorics just because Carbon budget remains. If setting `escalate_to_carbon: true`, cap `carbon_prompt_brief` at **`<= 160` words (`1` headline theorem, `<= 2` parts)** with 100% Charter-native/spatial inputs and zero unrequested `CH`/`MA` axioms!
   - Populate `completed_ladder_stage` (`""` if not completed) and `next_active_conjecture` (`""` if unchanged), and write `plain_english_summary` (`<= 70` words, pure tag-free rendered LaTeX `$...$`). Do NOT run `git`!
4. {WORKSPACE_TOOL_PATH_RULE} After `finish`, reply `Done.`
"""
            try:
                meta_res = await run_agent_with_retry(
                    meta_prompt,
                    META_SCHEMA,
                    role=f"Meta-Strategist ({track_label})",
                    stage_timeout_sec=STAGE_TIMEOUT_META_SEC,
                )
                cur_last_meta_epoch = time.time()
                cur_cycles_since_meta = 0
                merge_pdfs(meta_res.get("requested_pdfs", []))
                append_to_search_ledger(
                    f"Meta-{at_cycle_label}",
                    meta_res.get("desugared_prior_art_and_peeling_checks") or [],
                )
                # Enforce upstream word caps deterministically!
                capped_meta_dir, _ = cap_text_words(meta_res.get("updated_direction", ""), max_words=95)
                capped_meta_cbrief, _ = cap_text_words(meta_res.get("carbon_prompt_brief", ""), max_words=160)
                meta_res["updated_direction"] = capped_meta_dir
                meta_res["carbon_prompt_brief"] = capped_meta_cbrief

                # Persist durable ladder progress BEFORE committing Meta-Strategist changes!
                m_comp_stage = str(meta_res.get("completed_ladder_stage") or "").strip().lower()
                meta_ladder_all_done = False
                if m_comp_stage and cur_foundational_ladder:
                    for st_item in cur_foundational_ladder:
                        st_name = str(st_item.get("stage", "")).lower()
                        if st_item.get("status") != "done" and (m_comp_stage in st_name or st_name in m_comp_stage):
                            st_item["status"] = "done"
                            break
                    sync_ladder_in_research_state(cur_foundational_ladder)
                    meta_ladder_all_done = all(
                        str(st.get("status", "")).lower() == "done" for st in cur_foundational_ladder
                    )

                last_meta_update = meta_res["plain_english_summary"].strip()
                m_ok, m_git = git_commit_track_files(
                    f"research({track_label}): meta-strategist steer & mid-campaign audit ({at_cycle_label})"
                )
                if not m_ok:
                    wlog(f"Meta-Strategist git commit warning: {m_git}")
                last_commit_sha = get_git_head()
                meta_history.append(
                    {
                        "at_cycle": at_cycle_label,
                        "trigger": trigger_tag,
                        "prior_art_checks": len(meta_res.get("desugared_prior_art_and_peeling_checks") or []),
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
                    cur_active_strategy = meta_res["updated_strategy"]
                    cur_adaptive_burst = (
                        cur_active_strategy == "tournament"
                        and cur_regular_cycles >= adaptive_tournament_cycles
                    )
                wlog(
                    f"Meta-Strategist: {meta_res['health_assessment']} "
                    f"| next_mode={meta_res['updated_mode']} | next_strategy={cur_active_strategy}"
                )
                if meta_res["health_assessment"] == "STOP_EARLY":
                    stop_reason = f"meta_strategist_stop_early ({meta_res['substance_verdict'][:120]})"
                    wlog(f"Stopping session cleanly: {stop_reason}")
                    return
                if meta_ladder_all_done:
                    stop_reason = "foundational_ladder_complete (Meta-Strategist Stage 4 -> STOP_EARLY)"
                    wlog(f"Stopping session cleanly: {stop_reason}")
                    return
                m_next_conj = str(meta_res.get("next_active_conjecture") or "").strip()
                if m_next_conj and m_next_conj.lower() not in ("none", "n/a"):
                    cur_active_conjecture = {"statement": m_next_conj[:320], "bottleneck_lemmas": [], "siege_cycles_remaining": 2}
                active_mode = meta_res["updated_mode"]
                active_direction = meta_res["updated_direction"] or active_direction
                last_macro_direction = active_direction
                next_cycle_focal_tension = ""

                meta_node = meta_res["carbon_node_name"].strip() or "Meta-Strategist Unification / Crux"
                meta_kind = meta_res.get("carbon_escalation_kind") or "concept_unify"
                opening_consolidate_now = (
                    (not cur_working_spine_consolidated)
                    and detect_unsettled_foundations(active_direction)
                    and (max_session_cycles - cur_verified_passes) >= 2
                )
                if opening_consolidate_now and meta_kind == "proof_crux" and len(kept_for_meta) >= 2:
                    meta_kind = "concept_unify"
                    meta_node = f"Working Spine Consolidation ({at_cycle_label})"
                if (
                    cur_carbon_budget > 0
                    and meta_res["escalate_to_carbon"]
                    and meta_res["carbon_prompt_brief"].strip()
                    and not (opening_consolidate_now and meta_kind == "proof_crux")
                    and (meta_kind != "concept_unify" or len(kept_for_meta) >= 2)
                    and meta_node.lower() not in cur_already_escalated_lower
                    and (session_deadline_epoch - time.time()) / 60.0
                    >= max(cur_wrapup_reserve + 18.0, 28.0)
                ):
                    cur_carbon_seq += 1
                    c_id = f"carbon-{cur_carbon_seq}"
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
                    wlog(f"Meta-Strategist escalated '{meta_node}' [{meta_kind}] to Carbon High ({c_id})")
            except QuotaExhaustedError:
                raise
            except Exception as exc:
                wlog(f"Meta-Strategist failed (continuing run): {exc}")
                cur_last_meta_epoch = time.time()
                cur_cycles_since_meta = 0

        # -------------------------------------------------------------------
        # Standalone `/mp-critique` Mode (`standalone_critique=True`, `U11.4`)
        # -------------------------------------------------------------------
        if standalone_critique:
            try:
                cr_out = await run_senior_campaign_referee(
                    at_cycle_label=f"critique-{last_completed_cycle}", standalone=True
                )
            except QuotaExhaustedError as qexc:
                wlog(f"Standalone /mp-critique hit quota wall: {qexc}")
                print(
                    json.dumps(
                        {
                            "status": "quota_paused",
                            "quota_exhausted": True,
                            "mode": "standalone_critique",
                            "session_id": session_id,
                            "track": track_label,
                            "error": str(qexc)[:320],
                        },
                        indent=2,
                    )
                )
                return
            cleanup_tmp_checks(include_orphaned_drafts=False, clean_pycache_tmp=True)
            final_sha_cr = get_git_head()
            out_payload = {
                "status": "completed",
                "mode": "standalone_critique",
                "session_id": session_id,
                "track": track_label,
                "referee_audit_path": referee_audit_path,
                "commit_sha": final_sha_cr,
                "campaign_verdict": (cr_out or {}).get("campaign_verdict", "ERROR"),
                "stop_early": bool((cr_out or {}).get("stop_early", False)),
                "independent_referee_critique": str((cr_out or {}).get("independent_referee_critique", ""))[:600],
            }
            print(json.dumps(out_payload, indent=2))
            return

        # -------------------------------------------------------------------
        # Pre-Loop Branch A: Verify Incoming Carbon High Draft (`carbon_draft_path`)!
        # (`H16` Pre-Referee Carbon Split Gate + `W4-19c` Deferred Carbon Budget Commit + `B2` Quota Freeze!)
        # -------------------------------------------------------------------
        just_finished_carbon_referee = False
        c_kind_finished = ""
        if active_carbon_draft_path and not fast_wrap_up:
            c_path_obj = Path(active_carbon_draft_path)
            c_id_label = str(
                active_carbon_draft_meta.get("carbon_id") or f"carbon-{max(1, cur_carbon_seq)}"
            )
            c_kind = str(
                active_carbon_draft_meta.get("escalation_kind") or "proof_crux"
            )
            c_kind_finished = c_kind
            raw_c_node = str(
                active_carbon_draft_meta.get("node_name")
                or f"Carbon High Pass ({c_kind})"
            )
            c_already_rebutted = bool(
                active_carbon_draft_meta.get("carbon_rebuttal_done", False)
                or eff_args.get("carbon_rebuttal_done", False)
            )
            c_pass_start = time.time()
            if c_path_obj.is_file():
                # `H16` Pre-Referee Carbon Structure & Split Gate (auto-wrap + 1-turn split if oversized / multi-theorem!)
                c_raw_txt = c_path_obj.read_text(encoding="utf-8", errors="replace")
                c_wrapped, c_wcnt = wrap_overlong_prose_lines(c_raw_txt, max_line_bytes=500)
                if c_wcnt > 0 and c_wrapped != c_raw_txt:
                    with c_path_obj.open("w", encoding="utf-8", newline="\n") as f:
                        f.write(c_wrapped)
                    c_raw_txt = c_wrapped
                c_metrics = analyze_note_structure(c_raw_txt, is_unify=(c_kind == "concept_unify"))
                if c_metrics["needs_split"]:
                    wlog(
                        f"Carbon draft '{active_carbon_draft_path}' exceeded structure gate "
                        f"({c_metrics['body_bytes']} B / {c_metrics['body_words']}w / {c_metrics['structural_theorem_count']} thm); "
                        "running 1-turn pre-Referee Carbon trim"
                    )
                    c_trim_prompt = (
                        f"Carbon draft `{active_carbon_draft_path}` is `{c_metrics['body_words']}` words "
                        f"(`{c_metrics['body_bytes'] // 1024} KB`, `structural_theorem_count={c_metrics['structural_theorem_count']}`), "
                        f"exceeding the `{c_metrics['max_body_words']}`-word / single-theorem gate (`<= {4 if c_kind == 'concept_unify' else 3}` new defs). "
                        f"In ONE clean edit (ZERO shell byte-counting commands!), "
                        f"move secondary theorems/parts into `deferred_leads`, keep ONLY the single primary theorem/engine lemma "
                        f"with complete 1-step-per-line proof and Gemini-first `[Ambient | Foundation | Frozen-Quantifiers]` headers "
                        f"(`<= {c_metrics['max_body_words']}` words, `top_level_theorem_count = 1`), call `finish`, and reply `Done.`"
                    )
                    try:
                        await run_agent_with_retry(
                            c_trim_prompt,
                            EXPLORER_SCHEMA,
                            role=f"Carbon Pre-Referee Trim ({c_id_label})",
                            stage_timeout_sec=STAGE_TIMEOUT_TRIM_SEC,
                        )
                    except QuotaExhaustedError as qexc:
                        wlog(f"Quota exhausted during Carbon pre-Referee trim; freezing '{active_carbon_draft_path}' cleanly: {qexc}")
                        fast_wrap_up = True
                        stop_reason = f"quota_exhausted ({str(qexc)[:120]})"
                    except Exception as ctrim_exc:
                        wlog(f"Carbon pre-Referee trim warning (continuing to Referee): {ctrim_exc}")

                if not fast_wrap_up:
                    c_node = extract_markdown_h1_title(c_path_obj, raw_c_node)
                    phase(f"Cold Hostile Referee on Carbon High Draft ({c_id_label}, {track_label})")
                    wlog(
                        f"Auditing incoming Carbon High draft '{active_carbon_draft_path}' "
                        f"[{c_kind}, rebutted={c_already_rebutted}] via Read-Only Cold Hostile Referee"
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
                                "Re-auditing Carbon High draft after 1 targeted swarm repair; update any pre-rebuttal row in place."
                                if c_already_rebutted
                                else ""
                            ),
                            pass_start_epoch=c_pass_start,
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
                            # `W4-19c`: Deduct Carbon budget & record escalated node ONLY AFTER audit completes!
                            cur_carbon_budget = max(0, cur_carbon_budget - 1)
                            orig_node_label = str(active_carbon_draft_meta.get("node_name") or raw_c_node).strip()
                            if orig_node_label and orig_node_label.lower() not in cur_already_escalated_lower:
                                cur_already_escalated.append(orig_node_label)
                                cur_already_escalated_lower.add(orig_node_label.lower())
                            cycles_executed_in_slice += 1
                    except QuotaExhaustedError as qexc:
                        wlog(f"Quota exhausted auditing Carbon draft '{active_carbon_draft_path}'; preserving draft on disk (`B2`): {qexc}")
                        fast_wrap_up = True
                        stop_reason = f"quota_exhausted ({str(qexc)[:120]})"
                    except Exception as exc:
                        wlog(f"Referee failed on Carbon draft '{active_carbon_draft_path}' (draft preserved on disk via 0-LLM fast_wrap_up): {exc}")
                        if c_path_obj.is_file():
                            fast_wrap_up = True
                        stop_reason = f"carbon_referee_error ({exc})"
            else:
                carbon_worker_to_kill = c_id_label
                wlog(
                    f"Warning: expected Carbon draft '{active_carbon_draft_path}' not found on disk; "
                    "clearing carbon_draft_path without burning Carbon budget (`W4-19c`)"
                )

            if pending_carbon_rebuttal is None and (just_finished_carbon_referee or not c_path_obj.is_file()):
                active_carbon_draft_path = ""
                active_carbon_draft_meta = {}

            if just_finished_carbon_referee:
                # `U4.4`: Reset frozen post-Carbon `active_direction` back to overarching macro direction after `proof_crux`!
                if c_kind_finished == "proof_crux":
                    active_direction = direction
                    last_macro_direction = direction
                    wlog("Post-Carbon `proof_crux` reset (`U4.4`): restored `active_direction` to overarching session direction")
                # Trigger Cold Senior Campaign Referee automatically after every Carbon pass!
                try:
                    peel_c, peel_cr = detect_post_peeling_identity_trigger()
                    stag_c, stag_cr = detect_subbasin_stagnation()
                    await run_senior_campaign_referee(
                        c_id_label, standalone=False, trigger_reason=(peel_cr or stag_cr)
                    )
                    if not stop_reason:
                        await maybe_run_meta_strategist(
                            c_id_label,
                            agent_claimed_done=bool(c_ref_res.get("should_stop_session")),
                        )
                except QuotaExhaustedError as qexc:
                    wlog(f"Quota exhausted during post-Carbon audit; jumping to 0-LLM fast wrap-up: {qexc}")
                    fast_wrap_up = True
                    stop_reason = f"quota_exhausted ({str(qexc)[:120]})"
                if not stop_reason:
                    rem_after_c = (session_deadline_epoch - time.time()) / 60.0
                    if cur_verified_passes >= max_session_cycles or cur_attempted_passes >= max_session_cycles + 2:
                        stop_reason = f"max_session_cycles_reached ({max_session_cycles} passes this session)"
                    elif rem_after_c < cur_min_cycle_margin:
                        stop_reason = f"time_budget_reached ({rem_after_c:.1f}m left < {cur_min_cycle_margin:.1f}m margin)"
                    elif cycles_executed_in_slice >= cycles_per_slice:
                        stop_reason = "cycle_continue"

        # -------------------------------------------------------------------
        # Pre-Loop Branch A2: Verify Preserved Regular Draft (`pending_regular_draft_path` from prior quota freeze, v0.5.1)!
        # -------------------------------------------------------------------
        if active_regular_draft_path and not fast_wrap_up and not stop_reason:
            r_path_obj = Path(active_regular_draft_path)
            if r_path_obj.is_file():
                r_cycle_id = int(active_regular_draft_meta.get("cycle") or (last_completed_cycle + 1))
                r_node_title = extract_markdown_h1_title(
                    r_path_obj,
                    str(active_regular_draft_meta.get("node") or f"Cycle {r_cycle_id}"),
                )
                r_angle = str(active_regular_draft_meta.get("angle") or "direct")
                r_strat = str(active_regular_draft_meta.get("strategy") or cur_active_strategy)
                r_mode = str(active_regular_draft_meta.get("mode") or active_mode)
                r_is_unify = bool(active_regular_draft_meta.get("is_unify", r_mode == "unify"))
                phase(f"Cold Hostile Referee on Preserved Draft (Cycle {r_cycle_id}, {track_label})")
                wlog(f"Auditing preserved regular draft '{active_regular_draft_path}' from prior quota freeze")
                try:
                    await run_step_b_referee_and_commit(
                        cycle_id_val=r_cycle_id,
                        draft_rel_path=active_regular_draft_path,
                        node_title_val=r_node_title,
                        winning_angle_val=r_angle,
                        strategy_label=r_strat,
                        mode_label=r_mode,
                        deferred_leads_list=list(active_regular_draft_meta.get("deferred_leads") or []),
                        explorer_carbon_note="Preserved regular draft verified after quota resume.",
                        is_unify_pass=r_is_unify,
                        prover_audit_notes=str(active_regular_draft_meta.get("prover_audit_notes") or ""),
                        pi_search_notes=str(active_regular_draft_meta.get("pi_search_notes") or ""),
                        prover_meta=dict(active_regular_draft_meta.get("prover_meta") or {}),
                        pass_start_epoch=time.time(),
                    )
                    last_completed_cycle = max(last_completed_cycle, r_cycle_id)
                    cycles_executed_in_slice += 1
                    active_regular_draft_path = ""
                    active_regular_draft_meta = {}
                    if cycles_executed_in_slice >= cycles_per_slice and not stop_reason:
                        stop_reason = "cycle_continue"
                except QuotaExhaustedError as qexc:
                    wlog(f"Quota exhausted auditing preserved draft '{active_regular_draft_path}'; keeping draft on disk: {qexc}")
                    fast_wrap_up = True
                    stop_reason = f"quota_exhausted ({str(qexc)[:120]})"
                except Exception as r_exc:
                    wlog(f"Referee failed on preserved draft '{active_regular_draft_path}' (kept on disk via 0-LLM fast_wrap_up): {r_exc}")
                    if r_path_obj.is_file():
                        fast_wrap_up = True
                    stop_reason = f"preserved_referee_error ({r_exc})"
            else:
                active_regular_draft_path = ""
                active_regular_draft_meta = {}

        # -------------------------------------------------------------------
        # Main Research Loop (`cycles_per_slice=1` default per Override on U32; opt-in `> 1`)
        # -------------------------------------------------------------------
        while not synthesize_only and not stop_reason:
            remaining_min = (session_deadline_epoch - time.time()) / 60.0

            if cur_verified_passes >= max_session_cycles or cur_attempted_passes >= max_session_cycles + 2:
                stop_reason = f"max_session_cycles_reached ({cur_verified_passes}/{max_session_cycles} verified passes)"
                wlog(f"Stopping loop: {stop_reason}")
                break

            if cur_attempted_passes > 0 and remaining_min < cur_min_cycle_margin:
                stop_reason = f"time_budget_reached ({remaining_min:.1f}m left < {cur_min_cycle_margin:.1f}m rolling margin)"
                wlog(f"Stopping loop before next cycle: {stop_reason}")
                break

            recent_kept_4 = discover_recent_kept_notes(4)

            # Planned Milestone Carbon Dispatch via `request_carbon_next` (`U30.1`)
            if (
                cur_req_carbon_next in ("proof_crux", "concept_unify")
                and cur_carbon_budget > 0
                and remaining_min >= max(cur_wrapup_reserve + 18.0, 28.0)
            ):
                cur_carbon_seq += 1
                c_id = f"carbon-{cur_carbon_seq}"
                c_draft = f"{notes_dir}/_draft_{c_id}.md"
                planned_kind = cur_req_carbon_next
                planned_brief_raw = cur_req_carbon_brief or active_direction
                planned_node = f"Planned Milestone ({planned_kind}, C{last_completed_cycle + 1})"
                cur_req_carbon_next = "none"
                cur_req_carbon_brief = ""
                pending_carbon_escalation = {
                    "source": "planned_milestone_arg",
                    "escalation_kind": planned_kind,
                    "carbon_id": c_id,
                    "carbon_draft_path": c_draft,
                    "node_name": planned_node,
                    "crux_brief": (
                        build_unify_brief(recent_kept_4, focus_hint=planned_brief_raw)
                        if planned_kind == "concept_unify"
                        else wrap_proof_crux_brief(planned_brief_raw)
                    ),
                    "recent_note_paths": [p for p, _ in recent_kept_4],
                    "note_path": recent_kept_4[-1][0] if recent_kept_4 else state_path,
                    "state_path": state_path,
                    "results_path": results_path,
                    "notes_dir": notes_dir,
                    "track": track_label,
                }
                stop_reason = "pause_for_carbon"
                wlog(f"Scheduled planned milestone Carbon High [{planned_kind}] ({c_id} -> {c_draft})")
                break

            # Immediate Carbon High Unifier trigger on `/mp-unify` when budget & prior notes exist!
            if (
                active_mode == "unify"
                and cur_carbon_budget > 0
                and len(recent_kept_4) >= 1
                and remaining_min >= max(cur_wrapup_reserve + 15.0, 25.0)
            ):
                latest_stem = re.sub(
                    r"^\d{4}-\d{2}-\d{2}_", "", Path(recent_kept_4[-1][0]).stem
                )[:36]
                unify_node = f"Subtractive Unification ({latest_stem})"
                if unify_node.lower() not in cur_already_escalated_lower:
                    cur_carbon_seq += 1
                    c_id = f"carbon-{cur_carbon_seq}"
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
                    wlog(f"Escalating `/mp-unify` directly to Carbon High ({c_id} -> {c_draft})")
                    break

            cycle = last_completed_cycle + 1
            cycle_start_epoch = time.time()
            # Pull next queued atomic clause if prior cycle closed its direction (`U31.1`)
            if not next_cycle_focal_tension and cur_queued_ladder_steps and cur_regular_cycles > 0:
                next_q = cur_queued_ladder_steps.pop(0)
                active_direction = next_q
                last_macro_direction = next_q
                wlog(f"Popped next queued atomic clause for Cycle {cycle}: {next_q[:90]}")

            eff_cycle_mode = (
                "unify"
                if (
                    active_mode == "unify"
                    or cur_force_inprocess_unify_next
                    or (cur_notes_since_unify >= MAX_PASSES_WITHOUT_UNIFY and len(recent_kept_4) >= 2)
                )
                else active_mode
            )
            is_unify_cycle = eff_cycle_mode == "unify"
            cur_force_inprocess_unify_next = False

            bundle_txt, state_was_oversized = build_charter_and_state_bundle(44000)
            if state_was_oversized:
                wlog(f"Warning: {state_path} exceeded inlined UTF-8 bundle cap; flagging Referee prune")
            focal_target = extract_default_focal_target(
                active_direction, eff_cycle_mode, next_cycle_focal_tension
            )
            anti_port_block = "" if is_unify_cycle else build_anti_port_steer_block()
            stale_spine_ctx = f"\n⚠️ {stale_spine_note}\n" if (stale_spine_flag and cur_regular_cycles == 0) else ""
            active_chat_block = (
                stale_spine_ctx + (f"\nHandoff / User / Carbon Context:\n{start_context}\n" if start_context else "")
            )
            lit_digest_block = build_literature_digest()
            backlog_digest_block = build_open_backlog_digest()
            results_tail_block = read_results_tail(8)
            recent_notes_for_pitch = recent_kept_4 if is_unify_cycle else recent_kept_4[-2:]

            # Check Galois-Wrapper Cooldown (`U14`): rotate 3rd-angle method prior if state already has an active closure/adjunction
            state_txt_now = (
                Path(state_path).read_text(encoding="utf-8", errors="replace").lower()
                if Path(state_path).is_file()
                else ""
            )
            has_active_closure = bool(
                re.search(r"\b(?:galois\s+connection|moore\s+closure|closure\s+operator|adjunction|\\dashv)\b", state_txt_now)
            )

            resolved_base_strat = cur_active_strategy if strategy == "adaptive" else strategy
            if is_unify_cycle:
                cycle_strategy_used = (
                    "tournament" if resolved_base_strat == "tournament" else "standard_unify"
                )
            else:
                cycle_strategy_used = resolved_base_strat

            # ---------------------------------------------------------------
            # Step A: Stateful Virtual-PI Loop (Gear-1 Pitch -> PI Critic + Diet -> export.arxiv.org -> Turn-2 Proof)
            # ---------------------------------------------------------------
            handles: Dict[str, Any] = {}
            pitches: List[dict] = []
            draft_cycle_path = f"{notes_dir}/_draft_cycle-{cycle}.md"
            cycle_arxiv_temp_paths: Set[Path] = set()
            fetched_arxiv_summaries: List[str] = []
            preserved_probe_paths: List[str] = []

            try:
                # --- Round 1: Fast Gear-1 In-Memory Stateful Pitch(es) ---
                if cycle_strategy_used == "tournament":
                    phase(f"Cycle {cycle} Round 1: 3-Angle Parallel Pitches ({track_label})")
                    wlog(
                        f"Cycle {cycle} Round 1 starting (tournament, mode={eff_cycle_mode}) "
                        f"| focal='{focal_target[:72]}' | rem={max(0.0, remaining_min):.1f}m"
                    )
                    for r_cfg in TOURNAMENT_PITCH_ROLES:
                        handles[r_cfg["key"]] = agent(
                            role=f"Cycle {cycle} {r_cfg['role']} ({track_label})"
                        )

                    async def run_pitch_key_safe(a_key: str) -> dict:
                        r_title = next(r["role"] for r in TOURNAMENT_PITCH_ROLES if r["key"] == a_key)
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
                            method_prior_idx_val=cur_method_prior_idx,
                            has_active_closure_in_state=has_active_closure,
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
                        except QuotaExhaustedError as q_exc:
                            pop_and_free_handle(handles, a_key)
                            return {"_error": str(q_exc), "_quota_exhausted": True, "angle": a_key}
                        except Exception as p_exc:
                            pop_and_free_handle(handles, a_key)
                            return {"_error": str(p_exc), "angle": a_key}

                    angle_keys = [r["key"] for r in TOURNAMENT_PITCH_ROLES]
                    raw_pitches = await parallel(angle_keys, run_pitch_key_safe)
                    valid_pitches = [p for p in raw_pitches if "_error" not in p]
                    for fp in [p for p in raw_pitches if "_error" in p]:
                        wlog(f"Cycle {cycle} pitch '{fp['angle']}' failed: {fp['_error'][:110]}")
                    if len(valid_pitches) >= 2:
                        pitches = valid_pitches
                    elif len(valid_pitches) == 1:
                        wlog(
                            f"Cycle {cycle}: 1/3 tournament pitch survived ({valid_pitches[0]['angle']}); continuing"
                        )
                        pitches = valid_pitches
                        cycle_strategy_used = "standard_fallback"
                    elif any(p.get("_quota_exhausted") for p in raw_pitches):
                        q_msg = next(p["_error"] for p in raw_pitches if p.get("_quota_exhausted"))
                        raise QuotaExhaustedError(q_msg)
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
                    wlog(f"Cycle {cycle} Round 1 starting ({cycle_strategy_used}) | rem={max(0.0, remaining_min):.1f}m")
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
                        method_prior_idx_val=cur_method_prior_idx,
                        has_active_closure_in_state=has_active_closure,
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

                if has_active_closure:
                    cur_method_prior_idx += 1

                if all(bool(p.get("blocked_on_human")) for p in pitches):
                    free_all_handles(handles)
                    stop_reason = "explorer_blocked_on_human"
                    wlog(f"Stopping session on Round-1 human blocker: {stop_reason}")
                    break

                # `W4-18`: Preserve Round-1 discovery probes (`_tmp_pitch_c{cycle}_*.py`) so PI Critic & Round 2 can inspect/reuse them!
                r1_probes_now = sorted(
                    str(p).replace("\\", "/")
                    for p in Path(checks_dir).glob(f"_tmp_pitch_c{cycle}_*.py")
                    if p.is_file()
                )
                recent_angles_hist = [
                    str(c.get("winning_angle") or "")
                    for c in cycle_history
                    if "error" not in c and c.get("winning_angle")
                ]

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
                            recent_angles_hist,
                            r1_probes_now,
                        ),
                        PI_CRITIC_SCHEMA,
                        role=f"Cycle {cycle} Virtual PI Critic ({track_label})",
                        stage_timeout_sec=STAGE_TIMEOUT_PI_CRITIC_SEC,
                    )
                    merge_pdfs(pi_res.get("requested_pdfs", []))
                    append_to_search_ledger(
                        f"C{cycle}", pi_res.get("desugared_queries_and_hits") or []
                    )
                    wlog(
                        f"Cycle {cycle} PI Critic selected '{pi_res['selected_angle']}' "
                        f"({len(pi_res.get('desugared_queries_and_hits') or [])} search queries)"
                    )
                except QuotaExhaustedError:
                    raise
                except Exception as pi_exc:
                    wlog(
                        f"Cycle {cycle} PI Critic hit persistent error ({pi_exc}); using self-interrogation fallback"
                    )
                    pref_order = (
                        ["unifier", "skeptic", "direct", "standard"]
                        if (is_unify_cycle or cur_notes_since_unify >= 2)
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
                        "community_native_search_terms": [],
                        "desugared_queries_and_hits": [],
                        "arxiv_ids_to_fetch": [],
                        "definition_decompilation_and_smell_check": "Fallback self-interrogation.",
                        "gate_audit_summary": "Fallback self-interrogation.",
                        "selected_angle": chosen_k,
                        "headline_question": str(avail[chosen_k].get("headline_question") or focal_target)[:220],
                        "target_core_pillar": focal_target[:180],
                        "ambient_change_kind": str(avail[chosen_k].get("ambient_change_kind") or "CHARTER_NATIVE"),
                        "single_theorem_contract": avail[chosen_k]["candidate_theorem_or_reduction"],
                        "pi_pushbacks": [
                            "Verify against root Charter §1 forbidden primitives and peel all conservative wrappers candidly.",
                            "Restrict quantifiers strictly to what your proof steps prove without hand-waving.",
                        ],
                        "deferred_leads": [],
                        "requested_pdfs": [],
                    }

                # Mechanical Post-PI Contract Diet (`W4-15`, `U37`): cap `<= 120` w contract & `<= 2` pushbacks BEFORE Round 2!
                pi_res, pi_overflow = enforce_pi_critic_contract_diet(pi_res)
                if pi_overflow:
                    wlog(f"Cycle {cycle} PI Contract Diet trimmed {len(pi_overflow)} overflow clause(s)/pushback(s) to deferred_leads")

                # Unpack up to 4 arXiv preprints via `export.arxiv.org` verification + permanent `24` KB outlines (`W4-16`)!
                arxiv_candidates = list(pi_res.get("arxiv_ids_to_fetch") or []) + list(
                    pi_res.get("requested_pdfs") or []
                )
                if arxiv_candidates:
                    fetched_arxiv_summaries, cycle_arxiv_temp_paths = (
                        fetch_and_index_arxiv_preprints(arxiv_candidates, max_fetch=4)
                    )
                    if fetched_arxiv_summaries:
                        wlog(
                            f"Cycle {cycle}: unpacked {len(fetched_arxiv_summaries)} permanent arXiv outline(s) for Round 2 & Referee"
                        )

                avail_map = {p["angle"]: p for p in pitches}
                selected_key = str(pi_res.get("selected_angle") or "").strip()
                if selected_key not in avail_map:
                    selected_key = pitches[0]["angle"]
                    pi_res["selected_angle"] = selected_key
                selected_pitch = avail_map[selected_key]

                # Deterministic 0-cycle HORIZONTAL_EXTENSION block while Charter frontiers remain open
                if has_open_charter_frontiers() and (
                    selected_pitch.get("ambient_change_kind") == "HORIZONTAL_EXTENSION"
                    or pi_res.get("ambient_change_kind") == "HORIZONTAL_EXTENSION"
                ):
                    alt_pitch = next(
                        (p for p in pitches if p.get("ambient_change_kind") != "HORIZONTAL_EXTENSION"),
                        None,
                    )
                    if alt_pitch is not None and alt_pitch["angle"] != selected_key:
                        blocked_k = selected_key
                        selected_key = alt_pitch["angle"]
                        selected_pitch = alt_pitch
                        pi_res["selected_angle"] = selected_key
                        pi_res["headline_question"] = str(alt_pitch.get("headline_question") or focal_target)[:220]
                        pi_res["ambient_change_kind"] = str(alt_pitch.get("ambient_change_kind") or "CHARTER_NATIVE")
                        pi_res["single_theorem_contract"] = alt_pitch["candidate_theorem_or_reduction"]
                        pi_res, _ = enforce_pi_critic_contract_diet(pi_res)
                        wlog(
                            f"Cycle {cycle}: blocked 0-cycle HORIZONTAL_EXTENSION pitch '{blocked_k}'; "
                            f"redirected to '{selected_key}' ({pi_res['ambient_change_kind']})"
                        )
                    else:
                        pi_res["ambient_change_kind"] = "CHARTER_NATIVE"
                        pi_res["single_theorem_contract"] = (
                            f"[0-CYCLE HORIZONTAL_EXTENSION BLOCKED: Work strictly on Charter §1-§2 to answer `{focal_target}`!] "
                            + str(pi_res.get("single_theorem_contract") or "")
                        )
                        wlog(f"Cycle {cycle}: clamped single-pitch HORIZONTAL_EXTENSION contract back to Charter §1-§2")

                # Immediately pop and `del` unchosen Explorer handles AND delete ONLY unchosen pitch probes (`W4-18`)!
                for k in list(handles.keys()):
                    if k != selected_key:
                        pop_and_free_handle(handles, k)
                        unchosen_probe = Path(checks_dir) / f"_tmp_pitch_c{cycle}_{k}.py"
                        try:
                            unchosen_probe.unlink(missing_ok=True)
                        except Exception:
                            pass

                # Collect surviving winning pitch probe + PI probe so Round 2 & Referee can reuse/promote them (`W4-18`)
                for cand_probe in (
                    Path(checks_dir) / f"_tmp_pitch_c{cycle}_{selected_key}.py",
                    Path(checks_dir) / f"_tmp_pi_c{cycle}.py",
                ):
                    if cand_probe.is_file():
                        preserved_probe_paths.append(str(cand_probe).replace("\\", "/"))
                        cycle_arxiv_temp_paths.add(cand_probe)

                collected_deferred: List[str] = list(pi_res.get("deferred_leads") or [])
                for p in pitches:
                    for bl in (p.get("bonus_side_leads") or []):
                        if str(bl).strip():
                            collected_deferred.append(str(bl).strip())

                # --- Round 2: Hot-Cache Turn 2 on `selected_agent` -> `_draft_cycle-<k>.md` ---
                open_stage_r2 = next(
                    (st for st in cur_foundational_ladder if str(st.get("status", "open")).lower() != "done"),
                    None,
                )
                is_stage1_cycle = bool(
                    open_stage_r2
                    and "stage 1" in str(open_stage_r2.get("stage", "")).lower()
                    and not is_unify_cycle
                )
                phase(f"Cycle {cycle} Round 2: Hot-Cache Proof ({selected_key}, {track_label})")
                rem_r2 = (session_deadline_epoch - time.time()) / 60.0
                turn2_prompt = build_round2_turn_prompt(
                    cycle,
                    draft_cycle_path,
                    pi_res,
                    rem_r2,
                    fetched_arxiv_summaries,
                    is_unify_cycle,
                    preserved_probe_paths,
                    is_stage1_flag=is_stage1_cycle,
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

                # Word/Paragraph/Footer-Aware Structure Gate (skip on cheap early abort)
                if exp_res.get("status") != "peeled_or_trivial_abort" and Path(actual_draft).is_file():
                    raw_draft_txt = Path(actual_draft).read_text(encoding="utf-8", errors="replace")
                    wrapped_d, wrap_cnt_d = wrap_overlong_prose_lines(raw_draft_txt, max_line_bytes=500)
                    if wrap_cnt_d > 0 and wrapped_d != raw_draft_txt:
                        with Path(actual_draft).open("w", encoding="utf-8", newline="\n") as f:
                            f.write(wrapped_d)
                        raw_draft_txt = wrapped_d
                    st_metrics = analyze_note_structure(
                        raw_draft_txt, is_unify=is_unify_cycle, is_stage1=is_stage1_cycle
                    )
                    exp_thm_cnt = max(
                        1,
                        int(exp_res.get("top_level_theorem_count") or 1),
                        int(st_metrics["structural_theorem_count"]),
                    )
                    needs_theorem_split = st_metrics["needs_split"] or (exp_thm_cnt >= 2 and not is_unify_cycle)
                    if needs_theorem_split and selected_key in handles:
                        wlog(
                            f"Cycle {cycle} draft exceeded structure gate "
                            f"({st_metrics['body_bytes'] // 1024} KB body / {st_metrics['body_words']}w / "
                            f"struct_thm={st_metrics['structural_theorem_count']}); running 1-edit Turn-2b split"
                        )
                        max_defs_t2b = 4 if (is_unify_cycle or is_stage1_cycle) else 3
                        trim_prompt = (
                            f"`{actual_draft}` is `{st_metrics['body_words']}` words (`{st_metrics['body_bytes'] // 1024} KB` body, "
                            f"`structural_theorem_count={exp_thm_cnt}`), exceeding the `{st_metrics['max_body_words']}`-word / "
                            f"single-theorem gate (`<= {max_defs_t2b}` new defs). In ONE clean edit "
                            f"(ZERO shell byte-counting commands, NEVER compress prose into 500-byte lines!), **move all secondary "
                            f"theorems/parts in full into `deferred_leads`**, keeping ONLY your single primary theorem/engine lemma "
                            f"with complete 1-step-per-line proof and Gemini-first `[Ambient | Foundation | Frozen-Quantifiers]` headers "
                            f"(`<= {st_metrics['max_body_words']}` words, `top_level_theorem_count = 1`), "
                            f"call `finish`, and reply `Done.`"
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
                            post_t2b_txt = Path(actual_draft).read_text(encoding="utf-8", errors="replace")
                            post_t2b_m = analyze_note_structure(
                                post_t2b_txt, is_unify=is_unify_cycle, is_stage1=is_stage1_cycle
                            )
                            wlog(
                                f"Post-Turn-2b structure check: {post_t2b_m['body_bytes'] // 1024} KB / "
                                f"{post_t2b_m['body_words']}w / struct_thm={post_t2b_m['structural_theorem_count']}"
                            )
                        except QuotaExhaustedError:
                            raise
                        except Exception as trim_exc:
                            wlog(f"Hot split warning (continuing to Referee): {trim_exc}")

            except QuotaExhaustedError as qexc:
                free_all_handles(handles)
                if Path(draft_cycle_path).is_file():
                    active_regular_draft_path = draft_cycle_path
                    active_regular_draft_meta = {
                        "cycle": cycle,
                        "node": extract_markdown_h1_title(Path(draft_cycle_path), f"Cycle {cycle}"),
                        "angle": locals().get("selected_key", "direct"),
                        "strategy": cycle_strategy_used,
                        "mode": eff_cycle_mode,
                        "is_unify": is_unify_cycle,
                    }
                    wlog(f"Cycle {cycle} Step A hit quota wall; preserving '{draft_cycle_path}' on disk for resume (`B2`): {qexc}")
                else:
                    wlog(f"Cycle {cycle} Step A hit quota wall; jumping to 0-LLM fast wrap-up (`B2`): {qexc}")
                fast_wrap_up = True
                stop_reason = f"quota_exhausted ({str(qexc)[:120]})"
                break
            except Exception as exc:
                free_all_handles(handles)
                try:
                    Path(draft_cycle_path).unlink(missing_ok=True)
                except Exception:
                    pass
                cleanup_tmp_checks(
                    include_orphaned_drafts=True,
                    preserve_paths=_live_draft_preserve_set(),
                    clean_pycache_tmp=True,
                )
                consecutive_errors += 1
                wlog(f"Cycle {cycle} Step A failed: {exc}")
                cycle_history.append({"cycle": cycle, "error": f"Step A failed: {exc}"})
                if consecutive_errors >= 2 or cycles_per_slice == 1:
                    stop_reason = f"explorer_error ({exc})"
                    break
                continue

            if exp_res.get("status") == "peeled_or_trivial_abort":
                free_all_handles(handles)
                try:
                    Path(actual_draft).unlink(missing_ok=True)
                    Path(draft_cycle_path).unlink(missing_ok=True)
                except Exception:
                    pass
                cleanup_tmp_checks(
                    include_orphaned_drafts=True,
                    preserve_paths=_live_draft_preserve_set(),
                    clean_pycache_tmp=True,
                )
                abort_node = (
                    str(exp_res.get("node_name") or "").strip()
                    or selected_pitch.get("proposed_title", f"Cycle {cycle} Peeled Abort")
                )
                abort_sum = re.sub(r"\s+", " ", str(exp_res.get("summary") or "Peeled to trivial textbook consequence.")).strip()
                sp_ab = Path(state_path)
                if sp_ab.is_file():
                    try:
                        st_ab = sp_ab.read_text(encoding="utf-8", errors="replace")
                        ab_line = f"- **[PEELED / TRIVIAL ABORT — Cycle {cycle}]**: {abort_node[:80]} — {abort_sum[:200]}"
                        if ab_line not in st_ab:
                            m_s4 = re.search(r"^##\s+4\.[^\r\n]*$", st_ab, flags=re.MULTILINE)
                            if m_s4:
                                st_ab = st_ab[: m_s4.end()] + "\n" + ab_line + st_ab[m_s4.end() :]
                            else:
                                st_ab = st_ab.rstrip() + "\n\n## 4. Dead Ends & Frozen Basins\n" + ab_line + "\n"
                            with sp_ab.open("w", encoding="utf-8", newline="\n") as f:
                                f.write(st_ab)
                    except Exception:
                        pass
                last_completed_at_hm = datetime.now().strftime("%H:%M")
                append_results_tsv_row(
                    f"{datetime.now().strftime('%Y-%m-%d')} {last_completed_at_hm}",
                    cycle,
                    abort_node,
                    "REFUTED",
                    "CRISP",
                    "TRIVIAL_REPACKAGING",
                    "DECORATIVE_PORT",
                    "",
                    f"[peeled_or_trivial_abort] {abort_sum[:220]}",
                )
                git_commit_track_files(
                    f"{commit_prefix.format(cycle=cycle)}: {abort_node[:56]} [PEELED_OR_TRIVIAL_ABORT]"
                )
                last_commit_sha = get_git_head()
                cur_attempted_passes += 1
                cur_regular_cycles += 1
                last_completed_cycle = cycle
                cycles_executed_in_slice += 1
                last_chat_update = f"- Cycle {cycle} aborted early (`peeled_or_trivial_abort`): {abort_sum[:160]}"
                last_cycle_record = {
                    "cycle": cycle,
                    "completed_at": last_completed_at_hm,
                    "strategy": cycle_strategy_used,
                    "next_active_strategy": cur_active_strategy,
                    "mode": eff_cycle_mode,
                    "node": abort_node,
                    "winning_angle": selected_key,
                    "ambient_change_kind": str(pi_res.get("ambient_change_kind") or "CHARTER_NATIVE"),
                    "top_level_theorem_count": 0,
                    "uses_extra_set_axioms": False,
                    "retired_count": 0,
                    "closed_backlog_count": 0,
                    "note_path": "",
                    "rigor_verdict": "REFUTED",
                    "clarity_verdict": "CRISP",
                    "novelty_verdict": "TRIVIAL_REPACKAGING",
                    "framework_role": "DECORATIVE_PORT",
                    "unbundled_clause_count": 0,
                    "clause_debt": False,
                    "scope_boundary_caveat": "",
                    "what_survives": abort_sum[:220],
                    "sore_thumbs": "",
                    "gaps_or_counterexamples": abort_sum[:220],
                    "escalate_to_carbon": False,
                    "commit_sha": last_commit_sha,
                    "git_commit": "peeled_abort",
                    "takeaway": _clean_tsv_cell(f"[peeled_or_trivial_abort] {abort_sum}", 260),
                }
                cycle_history.append(last_cycle_record)
                wlog(f"Cycle {cycle} exited cheaply via peeled_or_trivial_abort (skipped Referee & Scribe): {abort_sum[:120]}")
                if cycles_executed_in_slice >= cycles_per_slice:
                    stop_reason = "cycle_continue"
                    break
                continue

            if exp_res.get("status") == "blocked_on_human":
                free_all_handles(handles)
                try:
                    Path(actual_draft).unlink(missing_ok=True)
                except Exception:
                    pass
                cleanup_tmp_checks(
                    include_orphaned_drafts=True,
                    preserve_paths=_live_draft_preserve_set(),
                    clean_pycache_tmp=True,
                )
                stop_reason = "explorer_blocked_on_human"
                wlog(f"Stopping session on Round-2 human blocker: {stop_reason}")
                break

            # ---------------------------------------------------------------
            # Step B: Strictly Read-Only Cold Hostile Referee (+ Hot-Cache Rebuttal) & Atomic Promotion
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
                f"- Prover Hypothesis-Sharpness Audit (`used_hypotheses_audit`): {exp_res.get('used_hypotheses_audit', 'n/a')}\n"
                f"- Prover `verifier_scope`: {exp_res.get('verifier_scope', 'n/a')}\n"
                f"- Prover `delicate_step_to_check`: {exp_res.get('delicate_step_to_check', 'n/a')}"
            )
            pi_search_lines = [
                f"- {qh}" for qh in (pi_res.get("desugared_queries_and_hits") or [])[:6]
            ] + fetched_arxiv_summaries
            pi_search_block = (
                "\n".join(pi_search_lines)
                if pi_search_lines
                else "No prior-art collisions recorded by PI Critic in Round 1.5."
            )
            prover_meta_dict = {
                "used_hypotheses_audit": exp_res.get("used_hypotheses_audit", ""),
                "verifier_scope": exp_res.get("verifier_scope", ""),
                "closed_backlog_items": exp_res.get("closed_backlog_items") or [],
            }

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
                    prover_meta=prover_meta_dict,
                    pass_start_epoch=cycle_start_epoch,
                )
                last_completed_cycle = cycle
                cycles_executed_in_slice += 1
            except QuotaExhaustedError as qexc:
                free_all_handles(handles)
                if Path(actual_draft).is_file():
                    active_regular_draft_path = actual_draft
                    active_regular_draft_meta = {
                        "cycle": cycle,
                        "node": node_title,
                        "angle": selected_key,
                        "strategy": cycle_strategy_used,
                        "mode": eff_cycle_mode,
                        "is_unify": is_unify_cycle,
                        "deferred_leads": dedup_deferred,
                        "prover_audit_notes": prover_audit_block,
                        "pi_search_notes": pi_search_block,
                        "prover_meta": prover_meta_dict,
                    }
                    wlog(f"Cycle {cycle} Referee hit quota wall; preserving '{actual_draft}' on disk for resume (`B2`): {qexc}")
                else:
                    wlog(f"Cycle {cycle} Referee hit quota wall; jumping to 0-LLM fast wrap-up (`B2`): {qexc}")
                fast_wrap_up = True
                stop_reason = f"quota_exhausted ({str(qexc)[:120]})"
                break
            except Exception as exc:
                free_all_handles(handles)
                consecutive_errors += 1
                wlog(f"Cycle {cycle} Referee failed: {exc}")
                try:
                    Path(actual_draft).unlink(missing_ok=True)
                except Exception:
                    pass
                cleanup_tmp_checks(
                    include_orphaned_drafts=True,
                    preserve_paths=_live_draft_preserve_set(),
                    clean_pycache_tmp=True,
                )
                cycle_history.append(
                    {
                        "cycle": cycle,
                        "node": node_title,
                        "strategy": cycle_strategy_used,
                        "error": f"Referee failed: {exc}",
                    }
                )
                if consecutive_errors >= 2 or cycles_per_slice == 1:
                    stop_reason = f"referee_error ({exc})"
                    break
                continue
            finally:
                free_all_handles(handles)

            # Bounded 1-cycle Adaptive Tournament transitions
            if strategy == "adaptive" and not is_unify_cycle:
                needs_tournament_burst = (
                    referee_res["rigor_verdict"] in ("GAP", "REFUTED")
                    or referee_res["clarity_verdict"] == "NEEDS_RECAST"
                    or is_decorative_or_noncharter_port(referee_res)
                )
                clean_tournament_resolution = (
                    cycle_strategy_used == "tournament"
                    and not needs_tournament_burst
                    and referee_res["clarity_verdict"] == "CRISP"
                )
                if cur_regular_cycles >= adaptive_tournament_cycles:
                    if needs_tournament_burst:
                        cur_active_strategy = "tournament"
                        cur_adaptive_burst = True
                    elif cur_active_strategy == "tournament" and (
                        cur_regular_cycles == adaptive_tournament_cycles
                        or (cur_adaptive_burst and clean_tournament_resolution)
                    ):
                        cur_active_strategy = "standard"
                        cur_adaptive_burst = False
                if last_cycle_record is not None:
                    last_cycle_record["next_active_strategy"] = cur_active_strategy

            remaining_after_min = (session_deadline_epoch - time.time()) / 60.0
            kept_after_cycle = discover_recent_kept_notes(4)
            clause_debt_now = bool(last_cycle_record and last_cycle_record.get("clause_debt"))

            # Automatic Cold Senior Campaign Referee trigger: Post-Peeling Identity Check, 3-Pass Stagnation, spine consolidation, OR every 3 verified passes (`U11.1`, `B11`)
            peel_trig, peel_reason = detect_post_peeling_identity_trigger()
            stag_trig, stag_reason = detect_subbasin_stagnation()
            cr_trigger_reason = peel_reason or stag_reason
            if (
                peel_trig
                or stag_trig
                or (is_unify_cycle and cur_working_spine_consolidated)
                or (cur_verified_passes > 0 and (last_completed_cycle - cur_last_campaign_ref_cycle) >= 3)
            ):
                try:
                    await run_senior_campaign_referee(
                        cycle, standalone=False, trigger_reason=cr_trigger_reason
                    )
                except QuotaExhaustedError as qexc:
                    wlog(f"Quota exhausted during Senior Campaign Referee; jumping to 0-LLM fast wrap-up: {qexc}")
                    fast_wrap_up = True
                    stop_reason = f"quota_exhausted ({str(qexc)[:120]})"
                    break
                if stop_reason:
                    break

            # ---------------------------------------------------------------
            # Step B.5: Carbon High Proof-Crux OR Gated Proof-Reading Unification (`MAX_PASSES_WITHOUT_UNIFY = 5` & `U30.2` Harvest!)
            # ---------------------------------------------------------------
            opening_consolidate_active = (not cur_working_spine_consolidated) and detect_unsettled_foundations(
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
            can_reserve_for_spine = (
                opening_consolidate_active
                and (max_session_cycles - cur_verified_passes) >= 2
            )
            if can_reserve_for_spine and ref_escalate and cur_carbon_budget > 0:
                wlog(
                    f"Cycle {cycle}: reserving opening Carbon High slot for Working Spine Consolidation "
                    "(deferring early proof_crux escalation until spine is unified)"
                )
            elif (
                cur_carbon_budget > 0
                and ref_escalate
                and carbon_brief
                and node_title.lower() not in cur_already_escalated_lower
                and remaining_after_min >= max(cur_wrapup_reserve + 18.0, 28.0)
            ):
                cur_carbon_seq += 1
                c_id = f"carbon-{cur_carbon_seq}"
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
                wlog(
                    f"Pausing for Carbon High [proof_crux] ({c_id}) on '{node_title}' "
                    f"(rem={remaining_after_min:.1f}m, budget={cur_carbon_budget})"
                )
                break

            ladder_active = (
                active_mode == "deepen"
                and "[ladder" in f"{active_direction} {next_cycle_focal_tension}".lower()
            )
            unify_note_threshold = (
                2
                if (
                    total_session_minutes <= 260.0
                    or opening_consolidate_active
                    or ladder_active
                )
                else 3
            )
            late_harvest_due = should_trigger_late_campaign_carbon_unify(
                cur_carbon_budget, cur_verified_passes, remaining_after_min, cur_notes_since_unify
            )
            unify_due = len(kept_after_cycle) >= 2 and (
                cur_notes_since_unify >= unify_note_threshold
                or cur_notes_since_unify >= MAX_PASSES_WITHOUT_UNIFY
                or late_harvest_due
                or (
                    cur_notes_since_unify >= 2
                    and (
                        referee_res["clarity_verdict"] == "NEEDS_RECAST"
                        or clause_debt_now
                    )
                )
            )
            if (
                unify_due
                and cur_verified_passes < max_session_cycles
                and remaining_after_min >= max(cur_wrapup_reserve + 18.0, 28.0)
            ):
                unify_tag = (
                    f"Working Spine Consolidation after Cycle {cycle}"
                    if opening_consolidate_active
                    else (
                        f"Late-Campaign Cross-Pillar Unification after Cycle {cycle}"
                        if late_harvest_due
                        else f"Unify Spine after Cycle {cycle}"
                    )
                )
                unify_hint = (
                    "WORKING SPINE CONSOLIDATION: Settle ONE provisional self-contained numbered-clause definition in "
                    "`RESEARCH_STATE.md` §1 (`### Active Working Spine (Provisional — Open to Falsification)`), check "
                    "non-degenerate axiom independence (`C_{-i} |- C_i`), prove the comparison functor across competing `[CYCLE-AUXILIARY]` "
                    "formalisms, and retire pre-existing dominated formalisms into §5!"
                    if opening_consolidate_active
                    else (
                        "LATE-CAMPAIGN CROSS-PILLAR UNIFICATION HARVEST: Compress this campaign's verified pillars "
                        "into ONE subtractive engine lemma + clean Working Spine (passing the 3-Line Compression & Generative "
                        "Surplus Test) and retire duplicate auxiliary symbols to §5!"
                        if late_harvest_due
                        else (
                            "LEMMA LADDER STEP-3 ASSEMBLY: Combine the recent 2-step Lemma Ladder notes into the complete "
                            "Main Theorem and retire scaffolding notes to §5!"
                            if ladder_active
                            else ""
                        )
                    )
                )
                if cur_carbon_budget > 0 and unify_tag.lower() not in cur_already_escalated_lower:
                    cur_carbon_seq += 1
                    c_id = f"carbon-{cur_carbon_seq}"
                    c_draft = f"{notes_dir}/_draft_{c_id}.md"
                    pending_carbon_escalation = {
                        "source": f"auto_unify_cycle_{cycle}",
                        "escalation_kind": "concept_unify",
                        "carbon_id": c_id,
                        "carbon_draft_path": c_draft,
                        "node_name": unify_tag,
                        "crux_brief": build_unify_brief(kept_after_cycle, focus_hint=unify_hint),
                        "recent_note_paths": [p for p, _ in kept_after_cycle],
                        "note_path": (last_cycle_record or {}).get("note_path", ""),
                        "state_path": state_path,
                        "results_path": results_path,
                        "notes_dir": notes_dir,
                        "track": track_label,
                    }
                    stop_reason = "pause_for_carbon"
                    wlog(
                        f"Triggering automatic Carbon High [concept_unify] ({c_id}: '{unify_tag}') after "
                        f"{cur_notes_since_unify} passes without unify (rem={remaining_after_min:.1f}m)"
                    )
                    break
                else:
                    cur_force_inprocess_unify_next = True
                    wlog(
                        f"Scheduling in-process Proof-Reading Unification for next cycle "
                        f"({cur_notes_since_unify} passes without unify, carbon_budget={cur_carbon_budget})"
                    )

            agent_claimed_done = bool(referee_res["should_stop_session"]) or (
                exp_res.get("status") == "session_complete"
            )
            if agent_claimed_done and (
                max_session_cycles <= 1 or remaining_after_min < cur_min_cycle_margin
            ):
                stop_reason = "session_goal_completed"
                wlog(f"Ending session cleanly: {stop_reason}")
                break

            # ---------------------------------------------------------------
            # Step C: Charter-Anchored Meta-Strategist (skipped when `cur_force_inprocess_unify_next=True`, `W4-20`!)
            # ---------------------------------------------------------------
            try:
                await maybe_run_meta_strategist(cycle, agent_claimed_done=agent_claimed_done)
            except QuotaExhaustedError as qexc:
                wlog(f"Quota exhausted during Meta-Strategist; jumping to 0-LLM fast wrap-up: {qexc}")
                fast_wrap_up = True
                stop_reason = f"quota_exhausted ({str(qexc)[:120]})"
                break
            if stop_reason:
                break

            remaining_now_min = (session_deadline_epoch - time.time()) / 60.0
            if (
                cycles_executed_in_slice >= cycles_per_slice
                and cur_verified_passes < max_session_cycles
                and cur_attempted_passes < max_session_cycles + 2
                and remaining_now_min >= cur_min_cycle_margin
            ):
                stop_reason = "cycle_continue"
                break

        # -------------------------------------------------------------------
        # Handback: carbon_rebuttal_needed | pause_for_carbon | cycle_continue | End-of-Session Audit & Synthesis
        # -------------------------------------------------------------------
        remaining_final_min = max(0.0, (session_deadline_epoch - time.time()) / 60.0)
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
                "remaining_active_seconds": round(max(60.0, session_deadline_epoch - time.time()), 1),
                "mode": mode,
                "active_mode": active_mode,
                "strategy": strategy,
                "active_strategy": cur_active_strategy,
                "session_start_cycle_offset": session_start_cycle_offset,
                "verified_passes_this_session": cur_verified_passes,
                "attempted_passes_this_session": cur_attempted_passes,
                "regular_cycles_this_session": cur_regular_cycles,
                "notes_since_last_unify": cur_notes_since_unify,
                "force_inprocess_unify_next": cur_force_inprocess_unify_next,
                "working_spine_consolidated": cur_working_spine_consolidated,
                "opening_spine_locked": cur_working_spine_consolidated,
                "low_quota_policy": low_quota_policy,
                "carbon_seq": cur_carbon_seq,
                "carbon_draft_path": next_carbon_draft_path,
                "carbon_draft_meta": next_carbon_draft_meta or {},
                "pending_regular_draft_path": active_regular_draft_path,
                "pending_regular_draft_meta": active_regular_draft_meta or {},
                "drift_referee_strikes": cur_drift_referee_strikes,
                "adaptive_tournament_cycles": adaptive_tournament_cycles,
                "adaptive_burst_active": cur_adaptive_burst,
                "track": track,
                "direction": direction,
                "active_direction": active_direction,
                "last_macro_direction": last_macro_direction,
                "next_cycle_focal_tension": next_cycle_focal_tension,
                "queued_ladder_steps": cur_queued_ladder_steps[:12],
                "foundational_ladder": cur_foundational_ladder,
                "active_conjecture": cur_active_conjecture,
                "session_search_ledger": session_search_ledger[-28:],
                "last_prior_art_audited_cycle": cur_last_prior_art_cycle,
                "pending_prior_art_notes": cur_pending_prior_art_notes[-12:],
                "last_campaign_referee_cycle": cur_last_campaign_ref_cycle,
                "pass_durations_min": cur_pass_durations[-8:],
                "method_prior_idx": cur_method_prior_idx,
                "start_context": ctx,
                "meta_interval_minutes": meta_interval_minutes,
                "meta_interval_cycles": meta_interval_cycles,
                "cycles_since_meta": cur_cycles_since_meta,
                "last_meta_epoch": cur_last_meta_epoch,
                "carbon_budget_remaining": new_carbon_budget,
                "already_escalated_nodes": new_escalated,
                "cycle_offset": last_completed_cycle,
                "max_session_cycles": max_session_cycles,
                "stop_after_one_cycle": stop_after_one_cycle,
                "cycles_per_slice": cycles_per_slice,
                "session_start_sha": start_sha,
                "recent_cycles": cycle_history[-12:],
                "meta_history": meta_history[-6:],
                "requested_pdfs": requested_pdfs,
            }
            if for_synthesize_only:
                res["synthesize_only"] = True
            return res

        thin_ptr = {"track": track, "session_id": session_id, "resume_session": True}

        if pending_carbon_rebuttal is not None:
            rebuttal_resume_dict = build_resume_args(
                cur_carbon_budget,
                cur_already_escalated,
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
                "hostile_rejection_case": pending_carbon_rebuttal["hostile_rejection_case"][:360],
                "gaps_or_counterexamples": pending_carbon_rebuttal["gaps_or_counterexamples"][:360],
                "sore_thumbs_and_hypotheses": pending_carbon_rebuttal["sore_thumbs_and_hypotheses"][:240],
                "referee_verify_scripts": pending_carbon_rebuttal["referee_verify_scripts"],
                "remaining_minutes": round(remaining_final_min, 1),
                "commit_sha": end_sha,
                "thin_next_args": thin_ptr,
            }
            wlog(
                f"Requesting 1 Carbon High swarm repair on '{pending_carbon_rebuttal['carbon_draft_path']}' "
                f"({pending_carbon_rebuttal['carbon_id']}) | rem={payload['remaining_minutes']}m"
            )
            print(json.dumps(payload, ensure_ascii=False))

        elif pending_carbon_escalation is not None:
            # `W4-19c`: Do NOT decrement `cur_carbon_budget` or append `node_name` to `already_escalated_nodes` BEFORE Carbon runs!
            c_meta = {
                "carbon_id": pending_carbon_escalation["carbon_id"],
                "escalation_kind": pending_carbon_escalation["escalation_kind"],
                "node_name": pending_carbon_escalation["node_name"],
                "source": pending_carbon_escalation["source"],
                "carbon_rebuttal_done": False,
            }
            resume_dict = build_resume_args(
                cur_carbon_budget,
                cur_already_escalated,
                next_carbon_draft_path=pending_carbon_escalation["carbon_draft_path"],
                next_carbon_draft_meta=c_meta,
            )
            save_session_state(resume_dict)
            brief_file_rel = f"{notes_dir}/.carbon_brief_{pending_carbon_escalation['carbon_id']}.txt"
            try:
                Path(brief_file_rel).write_text(pending_carbon_escalation["crux_brief"], encoding="utf-8")
            except Exception:
                brief_file_rel = ""
            lc = last_cycle_record or {}
            full_crux_brief = pending_carbon_escalation["crux_brief"][:2800]
            carbon_esc_block = {
                "carbon_id": pending_carbon_escalation["carbon_id"],
                "escalation_kind": pending_carbon_escalation["escalation_kind"],
                "carbon_draft_path": pending_carbon_escalation["carbon_draft_path"],
                "node_name": pending_carbon_escalation["node_name"],
                "recent_note_paths": pending_carbon_escalation["recent_note_paths"],
                "crux_brief": full_crux_brief,
                "crux_brief_file": brief_file_rel,
                "state_path": state_path,
                "results_path": results_path,
                "notes_dir": notes_dir,
            }
            payload = {
                "status": "pause_for_carbon",
                "session_id": session_id,
                "track": track_label,
                "low_quota_policy": low_quota_policy,
                "cycle": lc.get("cycle", last_completed_cycle),
                "completed_at": last_completed_at_hm,
                "rigor_verdict": lc.get("rigor_verdict", ""),
                "clarity_verdict": lc.get("clarity_verdict", ""),
                "novelty_verdict": lc.get("novelty_verdict", ""),
                "framework_role": lc.get("framework_role", ""),
                "note_path": lc.get("note_path", ""),
                "commit_sha": end_sha,
                "chat_update": last_chat_update,
                "meta_update": last_meta_update,
                "remaining_minutes": round(remaining_final_min, 1),
                "kill_carbon_worker": carbon_worker_to_kill,
                "carbon_id": pending_carbon_escalation["carbon_id"],
                "escalation_kind": pending_carbon_escalation["escalation_kind"],
                "carbon_draft_path": pending_carbon_escalation["carbon_draft_path"],
                "node_name": pending_carbon_escalation["node_name"],
                "recent_note_paths": pending_carbon_escalation["recent_note_paths"],
                "crux_brief": full_crux_brief,
                "crux_brief_file": brief_file_rel,
                "carbon_escalation": carbon_esc_block,
                "thin_next_args": thin_ptr,
            }
            wlog(
                f"Paused for Carbon High [{pending_carbon_escalation['escalation_kind']}] "
                f"on '{pending_carbon_escalation['node_name']}' -> "
                f"'{pending_carbon_escalation['carbon_draft_path']}' | rem={payload['remaining_minutes']}m"
            )
            print(json.dumps(payload, ensure_ascii=False))

        elif stop_reason == "cycle_continue":
            next_dict = build_resume_args(cur_carbon_budget, cur_already_escalated)
            save_session_state(next_dict)
            uncommitted_now = get_uncommitted_mp_files()
            lc = last_cycle_record or {}
            done_id = lc.get("cycle", last_completed_cycle)
            raw_payload: Dict[str, Any] = {
                "status": "cycle_continue",
                "session_id": session_id,
                "track": track_label,
                "low_quota_policy": low_quota_policy,
                "cycle": done_id,
                "completed_at": last_completed_at_hm,
                "active_strategy": cur_active_strategy,
                "rigor_verdict": lc.get("rigor_verdict", ""),
                "clarity_verdict": lc.get("clarity_verdict", ""),
                "novelty_verdict": lc.get("novelty_verdict", ""),
                "framework_role": lc.get("framework_role", ""),
                "note_path": lc.get("note_path", ""),
                "commit_sha": end_sha,
                "remaining_minutes": round(remaining_final_min, 1),
                "margin_min": cur_min_cycle_margin,
                "kill_carbon_worker": carbon_worker_to_kill,
                "chat_update": last_chat_update,
                "thin_next_args": thin_ptr,
            }
            if uncommitted_now:
                raw_payload["uncommitted_mp_files"] = uncommitted_now[:4]
            if last_meta_update:
                raw_payload["meta_update"] = last_meta_update
            if cur_charter_refutation_alert:
                raw_payload["charter_refutation_alert"] = cur_charter_refutation_alert
            thin_payload = build_thin_return_payload(raw_payload, max_bytes=1200)
            wlog(
                f"Pass {done_id} complete at {last_completed_at_hm} (sha={end_sha}); "
                f"thin handback ({len(json.dumps(thin_payload).encode('utf-8'))} B, rem={remaining_final_min:.1f}m)"
            )
            print(json.dumps(thin_payload, ensure_ascii=False))

        elif fast_wrap_up:
            # `0`-LLM Emergency `fast_wrap_up` (`U27.1`, `B2`): NEVER clobber `SESSION_BRIEF.md`, NEVER unlink live drafts!
            phase(f"Fast Wrap-Up ({track_label})")
            wlog(f"Running 0-LLM fast_wrap_up (`B2`, reason='{stop_reason or 'fast_wrap_up'}'): preserving live drafts & writing archived fast wrap-up")
            delta_notes = [
                str(c.get("note_path") or "")
                for c in cycle_history
                if "error" not in c
                and str(c.get("note_path") or "")
                and (not isinstance(c.get("cycle"), int) or int(c.get("cycle") or 0) > cur_last_prior_art_cycle)
            ]
            rolled_pending = list(dict.fromkeys(cur_pending_prior_art_notes + delta_notes))[-12:]
            cur_pending_prior_art_notes = rolled_pending
            fast_brief_rel = f"{briefs_dir}/{session_stamp}_fast_wrapup.md"
            session_end_hm = datetime.now().strftime("%H:%M")
            quick_rows = "\n".join(
                f"- **Pass {c.get('cycle')}** (`{c.get('rigor_verdict')}/{c.get('clarity_verdict')}` · "
                f"`{c.get('novelty_verdict')}`): [{c.get('node', 'Result')}]({c.get('note_path', '')}): {c.get('takeaway', '')}"
                for c in cycle_history[-8:]
                if "error" not in c
            ) or "- No new passes completed before fast wrap-up."
            preserved_lines = []
            preserve_fast_paths: Set[Path] = set()
            if active_carbon_draft_path and Path(active_carbon_draft_path).is_file():
                preserve_fast_paths.add(Path(active_carbon_draft_path))
                preserved_lines.append(f"- Preserved unverified Carbon High draft: `{active_carbon_draft_path}`")
            if active_regular_draft_path and Path(active_regular_draft_path).is_file():
                preserve_fast_paths.add(Path(active_regular_draft_path))
                preserved_lines.append(f"- Preserved unverified regular draft: `{active_regular_draft_path}`")
            preserved_blk = (
                "\n## Preserved Unverified Drafts (Auto-Audited on Next Resume)\n\n"
                + "\n".join(preserved_lines)
                + "\n"
                if preserved_lines
                else ""
            )
            fast_brief_md = (
                f"# Fast Wrap-Up Snapshot: `{track_label}` ({today} {session_end_hm})\n\n"
                f"- **Stop Reason:** `{stop_reason or 'fast_wrap_up'}` | **Verified Passes:** `{cur_verified_passes}` | "
                f"**Active Time Remaining:** `{remaining_final_min:.1f}m` | **Diff:** `git diff {start_sha}..HEAD{git_diff_scope}`\n"
                f"- **Note:** Existing `{brief_path}` was left untouched. Resume with `resume_session: true` to pick up remaining active time and verify any preserved drafts.\n"
                f"- **Deferred Prior-Art Audit:** `{len(rolled_pending)}` unaudited pass(es) rolled forward into `.session_state.json`.\n\n"
                f"## Completed Passes (Current Session)\n\n{quick_rows}\n"
                f"{preserved_blk}\n"
                f"## Fragile Seams & Next Steps\n\n"
                f"- Fast wrap-up executed with zero LLM calls and skipped Prior-Art / Senior Campaign Referee audits; run `/mp-critique` or resume after quota resets.\n"
            )
            fbp = Path(fast_brief_rel)
            fbp.parent.mkdir(parents=True, exist_ok=True)
            with fbp.open("w", encoding="utf-8", newline="\n") as f:
                f.write(fast_brief_md)
            sanitize_portable_links_in_md(fbp, repo_root_resolved)
            sync_session_brief_pdfs_to_literature(brief_path, requested_pdfs)
            cleanup_tmp_checks(
                include_orphaned_drafts=True,
                preserve_paths=preserve_fast_paths,
                clean_pycache_tmp=True,
            )
            git_ok, git_detail = git_commit_track_files(f"research({track_label}): fast wrap-up snapshot {today}")
            final_sha = get_git_head()
            push_detail = git_push_safe()[1] if should_auto_push() else "disabled"
            # Preserve `pending_prior_art_notes`, active-runtime clock, and any live unverified drafts cleanly (`B2`)!
            save_session_state(
                build_resume_args(
                    cur_carbon_budget,
                    cur_already_escalated,
                    next_carbon_draft_path=active_carbon_draft_path if active_carbon_draft_path and Path(active_carbon_draft_path).is_file() else "",
                    next_carbon_draft_meta=active_carbon_draft_meta if active_carbon_draft_path and Path(active_carbon_draft_path).is_file() else {},
                )
            )
            print(
                json.dumps(
                    {
                        "status": "completed",
                        "fast_wrap_up": True,
                        "stop_reason": stop_reason or "fast_wrap_up",
                        "session_id": session_id,
                        "completed_at": session_end_hm,
                        "track": track_label,
                        "highest_cycle": last_completed_cycle,
                        "commit_sha": final_sha,
                        "auto_push": push_detail,
                        "kill_carbon_worker": carbon_worker_to_kill,
                        "brief_path": brief_path,
                        "fast_wrapup_path": fast_brief_rel,
                        "preserved_carbon_draft": active_carbon_draft_path if active_carbon_draft_path and Path(active_carbon_draft_path).is_file() else "",
                        "preserved_regular_draft": active_regular_draft_path if active_regular_draft_path and Path(active_regular_draft_path).is_file() else "",
                        "remaining_active_minutes": round(remaining_final_min, 1),
                        "pending_prior_art_count": len(rolled_pending),
                        "thin_resume_args": thin_ptr,
                        "headline": f"0-LLM fast wrap-up preserved {cur_verified_passes} verified pass(es) & {len(preserve_fast_paths)} live draft(s).",
                    },
                    ensure_ascii=False,
                )
            )

        else:
            # Pre-synthesis Cold Senior Campaign Referee if >= 2 passes ran since last critique (`U11.1`)
            cycles_done_this_session = max(
                cur_verified_passes,
                max(0, last_completed_cycle - session_start_cycle_offset),
            )
            quota_hit_in_endgame = False
            if cycles_done_this_session >= 2 and (last_completed_cycle - cur_last_campaign_ref_cycle) >= 2:
                try:
                    await run_senior_campaign_referee(f"pre-synth-{last_completed_cycle}", standalone=False)
                except QuotaExhaustedError as qexc:
                    wlog(f"Quota exhausted before synthesis Campaign Referee; skipping cleanly: {qexc}")
                    quota_hit_in_endgame = True

            # Delta-Only Cold Adversarial Prior-Art Auditor + Deterministic 3-File Demotion Sync (`U27.1`, `W4-13`)
            delta_claims_to_audit = [
                c
                for c in cycle_history
                if "error" not in c
                and (
                    not isinstance(c.get("cycle"), int)
                    or int(c.get("cycle") or 0) > cur_last_prior_art_cycle
                )
            ]
            prior_art_res = None
            if not quota_hit_in_endgame and (len(delta_claims_to_audit) >= 2 or cur_pending_prior_art_notes):
                phase(f"Delta-Only Adversarial Prior-Art Audit ({track_label})")
                wlog(
                    f"Running Delta-Only Cold Prior-Art Auditor ({len(delta_claims_to_audit)} delta pass(es) "
                    f"+ {len(cur_pending_prior_art_notes)} rolled-over note(s))"
                )
                pa_bundle, _ = build_charter_and_state_bundle(40000)
                ledger_fmt = (
                    "\n".join(f"- {x}" for x in session_search_ledger[-24:])
                    if session_search_ledger
                    else "No in-cycle search ledger entries recorded."
                )
                pending_pa_blk = (
                    "\nROLLED-OVER UNAUDITED NOTES FROM PRIOR FAST WRAP-UP:\n"
                    + "\n".join(f"- `{p}`" for p in cur_pending_prior_art_notes)
                    if cur_pending_prior_art_notes
                    else ""
                )
                prior_art_prompt = f"""You are a cold, skeptical **Delta-Only Adversarial Prior-Art & Functorial-Peeling Auditor** reviewing unaudited passes on track `{track_label}` (`Primary foundation: {primary_foundation}`).
Your SOLE job is to test whether the unaudited headline claims below are already known in the literature (`Year+1 -> present` follow-ups!) OR reduce to known classical results once conservative wrappers are peeled off.

{TWO_SIDED_SEARCH_WEB_RULE}

{pa_bundle}

UNAUDITED DELTA CYCLE CLAIMS (AUDIT THESE ONLY!)
{json.dumps(delta_claims_to_audit[-10:], indent=2)}{pending_pa_blk}

ALREADY-EXECUTED IN-CYCLE SEARCH LEDGER (DO NOT REPEAT!)
{ledger_fmt}

LOCAL LITERATURE DIGEST & `RESULTS.tsv` TAIL
{build_literature_digest()}
```
{read_results_tail(10)}
```

TASK (`<= 7` minutes!)
1. Pick the top 3-5 unaudited headline claims above. Never edit `.tex` or `{brief_path}`, never run `git`.
2. **JARGON DECOMPILATION FIRST (`community_native_search_terms`) & TWO-SIDED NATURAL-LANGUAGE SEARCH:** First populate `community_native_search_terms` by translating EVERY project-coined term into standard established community-native algebraic/topological/order-theoretic terminology (ZERO coined nouns!), then run concise natural-language paper-retrieval queries (ZERO Boolean `OR` bags, ZERO `Yes/No` truth questions!).
3. For EVERY audited claim, populate `cycle_id` (exact numeric cycle or `carbon-<k>`), `status`, AND `recommended_novelty_verdict` (`KNOWN_BACKGROUND | TRIVIAL_REPACKAGING | PROVISIONAL_UNREAD | SHARPENS_PRIOR_ART | NONTRIVIAL_BRIDGE | GENUINELY_NEW`) — **Python deterministically syncs every novelty demotion across `{state_path}` §2, `{results_path}`, AND the kept note's `## Audit & Verification Footer`!**
4. Append newly discovered papers as compact 1-line entries in `references/LITERATURE.md` (paywalled only under §1; portable relative links only).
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
                    demoted_sync_cnt = sync_prior_art_demotions(prior_art_res.get("audited_claims") or [])
                    if demoted_sync_cnt:
                        wlog(f"Deterministic 3-file Prior-Art demotion sync updated {demoted_sync_cnt} location(s) (`W4-13`)")
                    cur_last_prior_art_cycle = last_completed_cycle
                    cur_pending_prior_art_notes = []
                    pa_ok, pa_git = git_commit_track_files(
                        f"research({track_label}): delta prior-art audit 3-file demotion sync & literature cache",
                        references_only=False,
                    )
                    if not pa_ok:
                        wlog(f"Prior-Art git commit warning: {pa_git}")
                    end_sha = get_git_head()
                    wlog(f"Prior-Art Auditor classified {len(prior_art_res['audited_claims'])} claim(s)")
                except QuotaExhaustedError as qexc:
                    wlog(f"Quota exhausted during Prior-Art Auditor; preserving state cleanly: {qexc}")
                    quota_hit_in_endgame = True
                    prior_art_res = None
                except Exception as exc:
                    wlog(f"Prior-Art Auditor skipped on error (continuing to brief): {exc}")
                    prior_art_res = None

            # Final Phase: Pure Journal-Prose Session Synthesizer -> SESSION_BRIEF.md + IDEA_BACKLOG.md + LITERATURE §1 Sync
            phase(f"Final Synthesis: Editorial-Triage Session Brief ({track_label})")
            archived_brief_rel = f"{briefs_dir}/{session_stamp}_brief.md"
            track_hint = f" track: {track}" if track else ""
            diff_stat_block = get_git_diff_stat(start_sha)
            session_end_hm = datetime.now().strftime("%H:%M")
            synth_bundle, _ = build_charter_and_state_bundle(40000)
            prior_art_block = (
                json.dumps(prior_art_res, indent=2)
                if prior_art_res
                else "Not run (< 2 unaudited delta passes); apply functorial peeling and separate known background from genuine deltas candidly."
            )
            referee_audit_blk = ""
            if Path(referee_audit_path).is_file():
                try:
                    referee_audit_blk = Path(referee_audit_path).read_text(encoding="utf-8", errors="replace")[:3500]
                except Exception:
                    referee_audit_blk = ""
            charter_ref_note = (
                f"\n⚠️ CHARTER REFUTATION ALERT: {cur_charter_refutation_alert}\n"
                if cur_charter_refutation_alert
                else ""
            )

            synth_prompt = f"""You are the **Session Synthesizer & Editorial Triage Lead** writing `{brief_path}` and updating `{backlog_path}` (`{track_label}`, primary foundation: `{primary_foundation}`).
{charter_ref_note}
SESSION METADATA
- Date & time: {today} ({session_end_hm}) | Track: {track_label} | Strategy: {strategy} (ended active={cur_active_strategy})
- Brief path to write: `{brief_path}` *(DO NOT write `{archived_brief_rel}` — Python copies and adjusts relative links automatically!)*
- Idea backlog path: `{backlog_path}`
- Mode: {mode} -> {active_mode} | Original direction: {direction}
- Stop reason: {stop_reason or "time_budget_reached"}
- Starting SHA: {start_sha} | Pre-brief HEAD SHA: {end_sha}
- Highest numeric cycle: {last_completed_cycle} ({cycles_done_this_session} verified passes this session)
- Carbon High escalations: {json.dumps(cur_already_escalated)}
- Paywalled / Requested PDFs collected: {json.dumps(requested_pdfs)}

{synth_bundle}

INDEPENDENT SENIOR CAMPAIGN REFEREE AUDIT (`{referee_audit_path}` — EMBED CRITIQUE VERBATIM WITHOUT PROMOTIONAL SOFTENING!)
{referee_audit_blk or "Not generated this session."}

GIT DIFF STAT (`git diff --stat {start_sha}..HEAD{git_diff_scope}`)
```
{diff_stat_block}
```

ADVERSARIAL PRIOR-ART & WRAPPER-PEELING AUDIT (HONOR EVERY DEMOTION CANDIDLY!)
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

TASK 1 — WRITE PURE, TAG-FREE HUMAN JOURNAL-PROSE `{brief_path}` (`<= ~1,100` WORDS & `<= 160` LINES!)
1. Inspect `{backlog_path}` and targeted slices of key notes only as needed. Do NOT read `{results_path}`, do NOT run `git`, and NEVER run shell byte/word-count loops.
2. **PURE HUMAN-FACING EXPOSITION & EPISTEMIC HUMILITY RULES:**
   - **Portable file-relative forward-slash links ONLY** (NEVER `file:///` or OS paths, NEVER raw `\\label{{}}` tags, NEVER call any `.tex` file "submission-ready" unless tagged `[HUMAN-VETTED]`).
   - **Tag-Free Journal Prose + Strict Rendered LaTeX (`$...$` / `$$...$$`):** Strip ALL internal harness bracket tags (`[OBJECT SWITCH]`, `[CHARTER-NATIVE]`, `[PROVED HERE]`) from `{brief_path}`! Zero backticked math spans; inside Markdown tables use `\\vert` / `\\lVert\\cdot\\rVert` (never bare `|`); expand acronyms on first use; attach `6-12` word inline recalls whenever re-introducing a project-defined symbol.
   - **BAN PREMATURE-CLOSURE RHETORIC, EM-DASHES & LLM TICS:** Avoid em-dashes (`—` / `---`; use commas, colons, parentheses, or periods; keep en-dashes `--` for ranges/names), remove filler intensifiers (*"genuinely"*, *"subtly"*, *"crucially"*, *"seamlessly"*), empty metaphors (*"landscape"*, *"natural home"*, *"anchors in"*), participial *"..., offering a ..."* tails, and question-begging names, and NEVER write *"locked"*, *"solid ground"*, *"essentially finished"*, *"closes Pillar X"*, *"paper-ready §2"*, *"flagship"*, or *"capstone"*! Remember a failed search leaves priority open and fast multi-paper combinations make zero priority claim. Explicitly distinguish what is **proved under current working axioms** from what is **still stipulated/provisional** or **coordinate-dependent**.
3. Required sections of `{brief_path}`:
   - **Header:** `{today} {session_end_hm}`, track `{track_label}`, strategy, mode, verified passes completed, Carbon escalations, `git diff {start_sha}..HEAD{git_diff_scope}`.
   - **Executive Summary (`3-5` short sentences, `<= 120` words, max `2-3` clean symbols):** Sentence 1 names central prior-art precursors (`Author Year`); middle sentences state our verified delta; final sentence gives a candid **Substance Verdict**.
   - **Independent Referee Critique** *(if `{referee_audit_path}` exists, embed its `## Independent Referee Critique` block verbatim!)*.
   - **1. Ground-Up Conceptual Picture & Active Working Spine (Provisional — Open to Falsification):**
     - Open with an **Apples-to-Apples Same-Input Baseline** paragraph (`6-8` lines) holding the fixed operational/problem input identical between the strongest standard literature baseline and our model, naming the ONE structural shift.
     - Display ONE self-contained boxed/numbered **`Central Definition` (`2-4` short clauses, zero dangling symbols; separate Representation Theorems out of the definition!)**, followed immediately by the **3-Line Classical / Degenerate-Limit Collapse Check** (naming which exact clause blocks trivial classical solutions) and a `What Survives Removing the Wrapper?` note (omitted if purely classical `NOT_APPLICABLE`).
   - **2. Ranked 3-Tier Editorial Triage, Multi-Paper Scope Split & 4-Bucket Machinery Necessity Verdict:**
     - State in 1 sentence whether the track coheres as **one paper** or splits into **`>= 2` community-native papers** (**"Two Chairs" Rule**: split rather than hybridize whenever peeling separates a zero-wrapper classical domain result from a pure logic/categorical result!), and include a compact `4-6` line **Layer-by-Layer Machinery Necessity Verdict** grading each layer into `GENUINELY_LOAD_BEARING`, `USEFUL_ORGANIZING_LANGUAGE`, `OVERENGINEERED_SIMPLIFY_DOWNWARD`, or `DECORATIVE_WRAPPER_KILL` (plus the 3-Layer Split: pure algebra / finite LP vs. classical spatial / Stone / Radon topology vs. irreducible point-free / categorical structure).
   - **3. Open Gaps, Necessary-Condition Pruning & Fragile Seams Checklist:**
     - List open gaps + a necessary condition pruning naive candidate extensions, followed by **`### Fragile Seams, Hidden Assumptions & Human Verification Checklist`** (`4-6` lines naming the `2-3` most fragile working assumptions + infinitary/cited steps NOT covered by Python scripts!).
   - **4. Paywalled / Requested PDFs (Drop into `references/`)** *(omit if empty; genuinely paywalled non-arXiv sources only; also return these exact strings in `SYNTH_SCHEMA["requested_pdfs"]` so Python syncs them into `references/LITERATURE.md` §1!)*
   - **5. Next Session Options (`3` Ranked Single-Tension Leads) + Quick-Queue Line** (e.g. `Quick queue: /mp-day Option A{track_hint}`, `/mp-overnight Option A{track_hint}`, `/mp-critique{track_hint}`, `/mp-spar{track_hint}`, `/mp-draft{track_hint}`).

TASK 2 — UPDATE `{backlog_path}` (`<= ~1,200` WORDS — CURRENTLY {get_backlog_word_line_counts()[0]}w / {get_backlog_word_line_counts()[1]}L; NO SHELL `wc`/`Measure-Object`, NO `git`!)
- Keep ~15 concise single-tension `[OPEN]` items (preserving `[HUMAN]` leads and unchosen Options `B`, `C`); collapse `[DONE]`/`[DROPPED]` to 1-line archive titles.

TASK 3 — SYNC `{concept_guide_path}` §1 (`<= 12` KB, PURE TAG-FREE JOURNAL PROSE!)
- Update `## 1. Core Definitions, Prototypes & Intuition` inside `{concept_guide_path}` (creating it cleanly if absent; preserve any `## 2.` Q&A entries below it — Python automatically rolls overflow `> 28` KB into `CONCEPT_GUIDE_ARCHIVE.md`!) so a reader returning to the track can grasp the current Active Working Spine's ground-up motivation, classical prototypes, morphisms/products, and intuition for each clause in calm, tag-free rendered LaTeX prose (zero em-dashes, zero leaked harness tags, zero custom `.tex` macros).
- {WORKSPACE_TOOL_PATH_RULE} After calling `finish`, reply with ONE word (`Done.`).
"""

            try:
                if quota_hit_in_endgame:
                    raise QuotaExhaustedError("Quota exhausted prior to Session Synthesizer")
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
                    use_brit_lint = detect_repo_british_style()
                    brief_lint_res = lint_author_style(
                        bp.read_text(encoding="utf-8", errors="replace"),
                        is_tex=False,
                        check_british=use_brit_lint,
                    )
                    if not brief_lint_res["ok"]:
                        wlog(f"Style lint advisory on `{brief_path}` ({brief_lint_res['issue_count']} issue(s)): {brief_lint_res['issues'][:3]}")
                cg_rolled = sync_and_archive_concept_guide(28_000)
                if cg_rolled:
                    wlog(cg_rolled)
                if Path(concept_guide_path).is_file():
                    cg_lint_res = lint_author_style(
                        Path(concept_guide_path).read_text(encoding="utf-8", errors="replace"),
                        is_tex=False,
                        check_british=detect_repo_british_style(),
                    )
                    if not cg_lint_res["ok"]:
                        wlog(f"Style lint advisory on `{concept_guide_path}` ({cg_lint_res['issue_count']} issue(s)): {cg_lint_res['issues'][:3]}")

                # Deterministic `SESSION_BRIEF.md` §4 -> `LITERATURE.md` §1 paywalled PDF sync (`W4-5.2`)
                synced_pdfs = sync_session_brief_pdfs_to_literature(
                    brief_path, list(requested_pdfs) + list(synth_res.get("requested_pdfs") or [])
                )
                if synced_pdfs:
                    wlog(f"Synced {synced_pdfs} paywalled PDF request(s) from SESSION_BRIEF §4 into references/LITERATURE.md §1")

                live_after_synth = _live_draft_preserve_set()
                cleanup_tmp_checks(
                    include_orphaned_drafts=True,
                    preserve_paths=live_after_synth,
                    clean_pycache_tmp=True,
                )
                git_ok, git_detail = git_commit_track_files(
                    f"research({track_label}): session brief {today}"
                )
                if not git_ok:
                    wlog(f"Session brief git commit warning: {git_detail}")
                final_sha = get_git_head()
                push_detail = git_push_safe()[1] if should_auto_push() else "disabled"
                if live_after_synth:
                    save_session_state(
                        build_resume_args(
                            cur_carbon_budget,
                            cur_already_escalated,
                            next_carbon_draft_path=active_carbon_draft_path if active_carbon_draft_path and Path(active_carbon_draft_path).is_file() else "",
                            next_carbon_draft_meta=active_carbon_draft_meta if active_carbon_draft_path and Path(active_carbon_draft_path).is_file() else {},
                        )
                    )
                else:
                    clear_session_state()
                uncommitted_end = get_uncommitted_mp_files()
                completed_hm = datetime.now().strftime("%H:%M")
                wlog(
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
                            "active_strategy": cur_active_strategy,
                            "highest_cycle": last_completed_cycle,
                            "cycles_completed_this_session": cycles_done_this_session,
                            "meta_checkpoints": len(meta_history),
                            "prior_art_audited": bool(prior_art_res),
                            "stop_reason": stop_reason or "time_budget_reached",
                            "start_sha": start_sha,
                            "end_sha": final_sha,
                            "commit_sha": final_sha,
                            "git_commit": git_detail,
                            "uncommitted_mp_files": uncommitted_end[:6],
                            "auto_push": push_detail,
                            "kill_carbon_worker": carbon_worker_to_kill,
                            "brief_path": brief_path,
                            "archived_brief_path": archived_brief_rel,
                            "referee_audit_path": referee_audit_path if Path(referee_audit_path).is_file() else "",
                            "backlog_path": backlog_path,
                            "headline": synth_res["headline"],
                            "substance_verdict": synth_res["substance_verdict"],
                            "carbon_escalations_count": synth_res["carbon_escalations_count"],
                        },
                        ensure_ascii=False,
                    )
                )
            except Exception as exc:
                is_q = isinstance(exc, QuotaExhaustedError)
                wlog(f"Synthesizer {'paused on quota' if is_q else 'failed'} (preserving commits & prior-art audit): {exc}")
                cleanup_tmp_checks(
                    include_orphaned_drafts=True,
                    preserve_paths=_live_draft_preserve_set(),
                    clean_pycache_tmp=True,
                )
                fb_ok, fb_git = git_commit_track_files(
                    f"research({track_label}): preserve pre-brief state {today}"
                )
                final_sha = get_git_head()
                push_detail = git_push_safe()[1] if should_auto_push() else "disabled"
                retry_synth_dict = build_resume_args(
                    cur_carbon_budget, cur_already_escalated, for_synthesize_only=True
                )
                save_session_state(retry_synth_dict)
                print(
                    json.dumps(
                        {
                            "status": "quota_paused" if is_q else "error",
                            "quota_exhausted": is_q,
                            "session_id": session_id,
                            "completed_at": datetime.now().strftime("%H:%M"),
                            "track": track_label,
                            "highest_cycle": last_completed_cycle,
                            "commit_sha": final_sha,
                            "git_commit": fb_git,
                            "auto_push": push_detail,
                            "kill_carbon_worker": carbon_worker_to_kill,
                            "thin_retry_synthesize_args": {
                                "track": track,
                                "session_id": session_id,
                                "resume_session": True,
                                "synthesize_only": True,
                            },
                            "error": str(exc)[:320],
                        },
                        ensure_ascii=False,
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


# === RUN_WORKFLOW ENTRYPOINT ===
await _run_workflow_main()
