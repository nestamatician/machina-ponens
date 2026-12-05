"""Time-boxed, fresh-context pure-mathematics research workflow for Machina Ponens (v0.4.2).

Runs via `run_workflow(ScriptPath=..., Args=...)`.
Key v0.4.2 features:
  - Paper-introduction & working-note exposition style: conceptual, math-literate
    chat updates and briefs (inline-bound standard notation, crisp displayed chains,
    classical-to-general anchors, glossed conditions, trap flags, exact literature
    comparisons, and state-first Executive Summary pruning superseded cycles).
  - Adaptive strategy (`strategy="adaptive"`): runs 3-Angle Tournament for the first
    2-3 cycles of a session (3 fresh / 2 resumed) to establish a rock-solid conceptual
    base, automatically switches to Standard (with inline Referee errata repair) for
    cost-effective deepening, and lets the Meta-Strategist switch dynamically between
    `standard` and `tournament` on pivots or gaps.
  - In-Python track-scoped git commits on `main` (zero subagent `git` commands,
    eliminating `.git/index.lock` sandbox denials and approval stalls).
  - Workspace-only Python verification discipline (`{notes_dir}/checks/`, target < 10s,
    hard cap <= 60s, max 2-3 focused scripts per Explorer) and existence-checked
    file paths in prompts.
  - 1-cycle-per-chunk execution (`stop_after_one_cycle=True` by default), per-track
    PID lockfile (`.running.lock`), optional `TRACK_CHARTER.md`, local literature
    caching (`references/LITERATURE.md` + selective open-access PDFs), automatic
    Meta-Strategist checkpoints, and Gemini 4 Carbon (High) escalation handback.
"""

import ctypes
from datetime import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import time


# ---------------------------------------------------------------------------
# Parse inputs, track paths & session timing
# ---------------------------------------------------------------------------
duration_minutes = max(10.0, float(args.get("duration_minutes", 240)))
total_session_minutes = max(
    duration_minutes, float(args.get("total_session_minutes", duration_minutes))
)
mode = str(args.get("mode", "balanced")).strip().lower()
if mode not in ("balanced", "explore", "deepen"):
    mode = "balanced"

strategy = str(args.get("strategy", "tournament")).strip().lower()
if strategy not in ("tournament", "standard", "adaptive"):
    strategy = "tournament"

raw_track = str(args.get("track", "")).strip().lower()
track = re.sub(r"[^a-z0-9_-]+", "-", raw_track).strip("-_")
if track in ("default", "root", "main"):
    track = ""

direction = str(
    args.get(
        "direction",
        "Pick the highest-leverage open node in RESEARCH_STATE.md",
    )
).strip()
active_direction_in = str(args.get("active_direction", "")).strip() or direction
active_mode_in = str(args.get("active_mode", "")).strip().lower()
if active_mode_in not in ("balanced", "explore", "deepen"):
    active_mode_in = mode

start_context = str(args.get("start_context", "")).strip()
meta_interval_minutes = max(
    60.0, float(args.get("meta_interval_minutes", 180.0))
)
meta_interval_cycles = max(2, int(args.get("meta_interval_cycles", 3)))
carbon_budget_remaining = max(0, int(args.get("carbon_budget_remaining", 0)))
already_escalated_nodes = [
    str(x).strip()
    for x in (args.get("already_escalated_nodes") or [])
    if str(x).strip()
]
already_escalated_lower = {x.lower() for x in already_escalated_nodes}

cycle_offset = max(0, int(args.get("cycle_offset", 0)))
session_start_cycle_offset = max(
    0, int(args.get("session_start_cycle_offset", cycle_offset))
)
adaptive_tournament_cycles = max(
    1,
    int(
        args.get(
            "adaptive_tournament_cycles",
            3 if session_start_cycle_offset == 0 else 2,
        )
    ),
)
active_strategy_in = str(args.get("active_strategy", "")).strip().lower()
if strategy == "adaptive":
    active_strategy = (
        active_strategy_in
        if active_strategy_in in ("tournament", "standard")
        else "tournament"
    )
else:
    active_strategy = strategy

cycles_since_meta = max(0, int(args.get("cycles_since_meta", 0)))
stop_after_one_cycle = bool(args.get("stop_after_one_cycle", True))
synthesize_only = bool(args.get("synthesize_only", False))
max_total_cycles = int(
    args.get(
        "max_total_cycles",
        args.get(
            "max_cycles",
            max(1, min(48, int(total_session_minutes / 20) + 2)),
        ),
    )
)

start_time = time.time()
session_deadline_epoch = float(
    args.get("session_deadline_epoch") or (start_time + duration_minutes * 60.0)
)
last_meta_epoch = float(args.get("last_meta_epoch") or start_time)
wrapup_reserve_min = min(20.0, max(5.0, total_session_minutes * 0.12))
min_cycle_margin_min = wrapup_reserve_min + (
    5.0 if total_session_minutes < 45.0 else 12.0
)

prior_recent_cycles = list(args.get("recent_cycles") or [])
prior_meta_history = list(args.get("meta_history") or [])
prior_requested_pdfs = list(args.get("requested_pdfs") or [])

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
    git_diff_scope = ""
    commit_prefix = "research(cycle-{cycle})"

checks_dir = f"{notes_dir}/checks"
Path(notes_dir).mkdir(parents=True, exist_ok=True)
Path(briefs_dir).mkdir(parents=True, exist_ok=True)
Path("references").mkdir(parents=True, exist_ok=True)

today = datetime.now().strftime("%Y-%m-%d")
session_stamp = datetime.now().strftime("%Y-%m-%d_%H%M")


# ---------------------------------------------------------------------------
# Git helpers (in-Python track-scoped commits — zero subagent git prompts!)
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


def get_git_diff_stat(base_sha: str) -> str:
    if not base_sha or base_sha == "untracked" or not is_git_repo():
        return "Unavailable (untracked or non-git repository)."
    try:
        cmd = ["git", "diff", "--stat", f"{base_sha}..HEAD"]
        if track:
            cmd.extend(["--", track_root])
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
    if name.startswith("_draft_cycle-") or name == ".running.lock":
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
    if p == "references/LITERATURE.md" or (
        low.startswith("references/") and ext == ".pdf"
    ):
        return True
    if references_only:
        return False
    if track:
        return p.startswith(f"{track_root}/")
    if p in {
        "PROJECT_CHARTER.md",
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


def git_commit_track_files(
    commit_msg: str, references_only: bool = False
) -> tuple[bool, str]:
    if not is_git_repo():
        return True, "not_a_git_repo"
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain", "-z", "-uall"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
        if proc.returncode != 0:
            return False, f"git_status_failed: {proc.stderr.strip()}"
        raw_entries = proc.stdout.split("\0")
        candidates = []
        idx = 0
        while idx < len(raw_entries):
            entry = raw_entries[idx]
            idx += 1
            if len(entry) < 4:
                continue
            xy = entry[:2]
            path_str = entry[3:]
            if xy[0] in ("R", "C") or xy[1] in ("R", "C"):
                idx += 1
            norm = path_str.replace("\\", "/")
            if is_path_allowed_for_track(norm, references_only=references_only):
                candidates.append(norm)
        files = list(dict.fromkeys(candidates))
        if not files:
            return True, "nothing_to_commit"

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
                log(f"Git committed ({sha}): {commit_msg} [{len(files)} file(s)]")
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
    except Exception as exc:
        return False, f"git_exception: {exc}"


def format_existing_reads(paths: list[str], fallback: str = "none yet") -> str:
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


start_sha = str(args.get("session_start_sha", "")).strip() or get_git_head()


def is_pid_alive(pid: int) -> bool:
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
                return bool(ok and code.value == STILL_ACTIVE)
            finally:
                ctypes.windll.kernel32.CloseHandle(handle)
        else:
            os.kill(pid, 0)
            return True
    except Exception:
        return False


lock_path = Path(notes_dir) / ".running.lock"
lock_conflict_pid = None

if lock_path.exists():
    try:
        lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
        old_pid = int(lock_data.get("pid", 0))
        old_ts = float(lock_data.get("started_at", 0.0))
        if (
            old_pid != os.getpid()
            and is_pid_alive(old_pid)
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
                }
            ),
            encoding="utf-8",
        )

        def discover_sibling_tracks() -> list[str]:
            siblings = []
            if track and Path("RESEARCH_STATE.md").exists():
                siblings.append("root: RESEARCH_STATE.md (and SESSION_BRIEF.md)")
            tracks_base = Path("auto_notes/tracks")
            if tracks_base.is_dir():
                for child in sorted(tracks_base.iterdir()):
                    if child.is_dir() and child.name != track:
                        st = child / "RESEARCH_STATE.md"
                        if st.exists():
                            siblings.append(
                                f"{child.name}: auto_notes/tracks/{child.name}/RESEARCH_STATE.md"
                            )
            return siblings

        sibling_tracks = discover_sibling_tracks()
        sibling_tracks_block = (
            "Other tracks in this same repo (READ-ONLY — consult their `RESEARCH_STATE.md` "
            "if topics overlap to avoid duplicating work and to reuse verified insights, "
            "but NEVER edit or commit files outside your own track):\n"
            + "\n".join(f"- {s}" for s in sibling_tracks)
            if sibling_tracks
            else "No other tracks detected in this repo."
        )

        MODE_GUIDANCE = {
            "balanced": (
                "BALANCED MODE: Follow the highest-leverage next step for the active "
                "direction, naturally blending conceptual development, targeted proving, "
                "weakest-hypothesis sharpening, and opportunistic literature/connection checks."
            ),
            "explore": (
                "EXPLORE MODE: Prioritize creative breadth — hunt for new adjunctions, "
                "dualities, unexpected conceptual bridges, organizing notions from the "
                "literature, streamlining opportunities, and novel angles. Keep machinery "
                "lean and test whether each idea genuinely adds something new."
            ),
            "deepen": (
                "DEEPEN MODE: Prioritize focused mathematical hammering — close a specific "
                "proof gap, weaken hypotheses, construct sharp obstructions/counterexamples, "
                "or recast a clunky technical characterization into a crisp, intuitive or "
                "literature-grounded organizing concept."
            ),
        }

        LIT_RULES = (
            "LOCAL LITERATURE RULE: Check `references/LITERATURE.md` (if present) and "
            "`references/*.pdf` FIRST before running web searches. If you find a genuinely "
            "useful paper online, log a compact summary (citation, URL/arXiv/DOI, exact "
            "hypotheses/theorems, exact technical relationship to our setting) in "
            "`references/LITERATURE.md` (and for a core open-access paper, you may save its "
            "PDF under `references/Author_Year_ShortTitle.pdf`, < 15 MB, never paywall HTML). "
            "If you need a paywalled paper you cannot access, do NOT stall — list it in "
            "`requested_pdfs` (and under Requested PDFs in `references/LITERATURE.md`)."
        )

        PYTHON_RULES = (
            f"PYTHON COUNTEREXAMPLE RULE: You may quietly run small throwaway Python checks "
            f"on finite lattices/frames, Heyting algebras, posets, small categories, or small "
            f"matrices — write ALL scripts strictly inside `{checks_dir}/` (create the folder "
            f"if needed; NEVER write scripts outside the workspace!). Target < 10 seconds per "
            f"script (hard cap <= 60s), run at most 2-3 focused verification scripts per "
            f"agent (combine related checks into one script rather than looping many tiny "
            f"scripts), pass `WaitMsBeforeAsync: 10000`, and NEVER launch brute-force loops "
            f"or poll/kill-loop backgrounded tasks. Delete throwaway scripts afterward, keeping "
            f"only clean decisive verifiers in `{checks_dir}/`."
        )

        NAMING_RULES = (
            "EXPOSITION & NOTATION RULE (PAPER-INTRODUCTION STYLE): Never print raw LaTeX "
            "`\\label{...}` tags. Compact internal tags/taxonomies are fine INSIDE working "
            "notes and `RESEARCH_STATE.md` if genuinely useful, provided the main theorem "
            "passes the 2-sentence conceptual test. Inside working notes, motivate "
            "constructions with their target equation or classical/spatial prototype first, "
            "ground new notions on 1-2 canonical/toy examples, flag subtle traps or "
            "non-equivalences and exact literature comparisons, state proof strategies before "
            "heavy steps, and annotate multi-step equational/order chains inline (e.g. "
            "`(f_! -| f^{-1})`, `(preserves wedge)`). In ALL human-facing outputs "
            "(`chat_update`, `SESSION_BRIEF.md`, `CONCEPT_GUIDE.md`), write conceptual, "
            "math-literate prose like a clean paper Abstract/Introduction/Discussion: use "
            "standard symbols as visual domain anchors (bound inline on first use) and crisp "
            "displayed chains/equivalences/universal properties where formulas clarify faster "
            "than wordy prose, pair technical conditions with a 1-phrase conceptual gloss, "
            "and translate all private codes/acronyms into standard mathematical terminology."
        )

        # -------------------------------------------------------------------
        # JSON Schemas
        # -------------------------------------------------------------------
        TARGET_SCHEMA = {
            "type": "object",
            "properties": {
                "node_name": {"type": "string"},
                "problem_statement": {"type": "string"},
                "relevant_files": {"type": "array", "items": {"type": "string"}},
                "stop_session": {"type": "boolean"},
                "stop_reason_note": {"type": "string"},
            },
            "required": [
                "node_name",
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
                "weakened_hypotheses_note": {"type": "string"},
                "literature_notion_check": {"type": "string"},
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
                "weakened_hypotheses_note",
                "literature_notion_check",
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
                "rationale": {"type": "string"},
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
                "rationale",
                "plain_english_summary",
                "requested_pdfs",
                "escalate_to_carbon",
                "carbon_node_name",
                "carbon_prompt_brief",
            ],
        }

        SYNTH_SCHEMA = {
            "type": "object",
            "properties": {
                "brief_path": {"type": "string"},
                "archived_brief_path": {"type": "string"},
                "backlog_updated": {"type": "boolean"},
                "headline": {"type": "string"},
                "carbon_escalations_count": {"type": "integer"},
            },
            "required": [
                "brief_path",
                "archived_brief_path",
                "backlog_updated",
                "headline",
                "carbon_escalations_count",
            ],
        }

        TOURNAMENT_ANGLES = [
            {
                "key": "direct",
                "role": "Direct Builder",
                "draft_suffix": "angle-1_direct",
                "mission": (
                    "DIRECT BUILDER ANGLE: Construct the cleanest, most rigorous direct "
                    "proof, characterization, or construction for the target node. Lead "
                    "constructions with the motivating equation/prototype, keep machinery "
                    "lean, check every hypothesis explicitly, and annotate equational/order "
                    "proof chains inline."
                ),
            },
            {
                "key": "skeptic",
                "role": "Skeptic & Counterexample Hunter",
                "draft_suffix": "angle-2_skeptic",
                "mission": (
                    "SKEPTIC / COUNTEREXAMPLE ANGLE: Actively try to BREAK the target "
                    "claim or expose obstructions, subtle traps/non-equivalences, and "
                    "necessary hypotheses. Test canonical/extreme cases (empty/terminal "
                    "locale, 2-element Boolean algebra, Sierpinski space, finite posets, "
                    "M_2(C), etc.) and optionally run a fast Python check inside "
                    f"`{checks_dir}/` (< 10s target, <= 60s hard cap, max 2-3 scripts). "
                    "If you find a counterexample, give the minimal witness, 1-2 line "
                    "contradiction, and 1-sentence structural cause; if the claim resists "
                    "breaking, pinpoint exactly which hypotheses prevent counterexamples."
                ),
            },
            {
                "key": "concept",
                "role": "Conceptual & Literature Reframer",
                "draft_suffix": "angle-3_concept",
                "mission": (
                    "CONCEPTUAL / LITERATURE REFRAMING ANGLE: Step back and search for a "
                    "central organizing notion — either a crisp intuitive/spatial concept "
                    "OR an established, important notion from the literature (check "
                    "`references/LITERATURE.md` first, then web search if needed!) — that "
                    "makes the target theorem transparent and inevitable. Give exact "
                    "technical comparisons to prior literature (coincides under H, strictly "
                    "stronger/weaker, positive generalization), check whether hypotheses can "
                    "be weakened, and verify genuine value-add over simpler formulations."
                ),
            },
        ]

        log(
            f"Starting research-cycle v0.4.2 | track={track_label} | mode={active_mode_in} "
            f"| strategy={strategy} (active={active_strategy}) "
            f"| rem={(session_deadline_epoch - start_time) / 60.0:.0f}m "
            f"| meta_every={meta_interval_cycles}c/{meta_interval_minutes:.0f}m "
            f"| carbon_budget={carbon_budget_remaining} | cycle_offset={cycle_offset} "
            f"| one_cycle_chunk={stop_after_one_cycle} | synthesize_only={synthesize_only}"
        )

        active_mode = active_mode_in
        active_direction = active_direction_in
        cycle_history = list(prior_recent_cycles)
        meta_history = list(prior_meta_history)
        requested_pdfs = list(prior_requested_pdfs)
        consecutive_errors = 0
        stop_reason = "synthesize_only" if synthesize_only else ""
        cycle = cycle_offset
        cycles_run_this_chunk = 0
        pending_carbon_escalation = None
        last_chat_update = ""
        last_meta_update = ""
        last_cycle_record = None

        def merge_pdfs(new_items: list[str]) -> None:
            seen = {p.lower().strip() for p in requested_pdfs}
            for item in new_items or []:
                clean = str(item).strip()
                if clean and clean.lower() not in seen:
                    requested_pdfs.append(clean)
                    seen.add(clean.lower())

        already_escalated_block = (
            "Nodes already escalated to Gemini 4 Carbon (High) earlier in this session "
            "(do NOT re-escalate the same node unless a fundamentally new framing changes it): "
            + ", ".join(already_escalated_nodes)
            if already_escalated_nodes
            else ""
        )

        def build_standard_explorer_prompt(
            cycle_num: int,
            remaining_min: float,
            recent_history_block: str,
            active_chat_block: str,
        ) -> str:
            existing_state_reads = format_existing_reads([state_path, results_path])
            return f"""You are the **Explorer / Prover** for Cycle {cycle_num} of a pure-mathematics autonomous research session.
You have a completely fresh context window.

SESSION PARAMETERS
- Date: {today} | Track: {track_label}
- Charters to read: {charter_read_desc()}
- Existing track state files to read: {existing_state_reads}
- Track notes directory: `{notes_dir}/` (temp/verifier Python scripts strictly in `{checks_dir}/`)
- Active mode: {active_mode}
- {MODE_GUIDANCE[active_mode]}
- Active direction: {active_direction}
- Original user direction/agenda: {direction}
- Time remaining in session: ~{max(0.0, remaining_min):.0f} minutes (do NOT pad time; close cleanly once your node finishes or stalls after 2-3 serious attempts).
{active_chat_block}
{already_escalated_block}
SIBLING TRACKS
{sibling_tracks_block}

RECENT CYCLES
{recent_history_block}

STRICT RULES
1. Read {charter_read_desc()} and existing state files ({existing_state_reads}; tail of `{results_path}` only) first, consulting sibling tracks read-only if relevant. Do NOT read `CONCEPT_GUIDE.md` or `IDEA_BACKLOG.md` during routine exploration, and do NOT run `git add` or `git commit` (handled automatically in Python after Referee review).
2. NEVER read massive `.tex` files wholesale — use the Charter File Map and targeted searches/line ranges. NEVER edit `.tex` files or other tracks' files. Do NOT start Lean formalizations.
3. Classical mathematics is allowed by default unless the Charter explicitly requires constructivity; always flag Choice, LEM, spatiality, completeness, finiteness, or coherence explicitly.
4. {NAMING_RULES}
5. {PYTHON_RULES}
6. {LIT_RULES}
7. Stay strictly anchored to the Charter's core questions — do NOT wander into unmotivated self-invented technical side-quests.

MANDATORY NOTE FORMAT (write to `{notes_dir}/{today}_cycle-{cycle_num}_<short-slug>.md`, <= 250 lines)
Start with a crisp **Conceptual Gate** (max 8 lines):
- **Target question & motivating equation/prototype:** ...
- **Organizing concept:** What intuitive/spatial notion OR established literature concept (with exact technical comparison) makes this tick?
- **Canonical toy examples & subtle traps:** 1-2 sanity cases + any non-equivalence / "what this is not" warning.
- **Genuine value-add & minimal hypotheses:** What does this achieve beyond simpler formulations, and what is the weakest natural setting?

Set `angle` to `"standard"`. Close cleanly as soon as the node finishes, yields a sharp counterexample, or stalls after 2-3 serious attempts. Set `status` to `"session_complete"` or `"blocked_on_human"` ONLY if the entire direction is decisively finished or blocked on human judgment.
"""

        def build_angle_explorer_prompt(
            cycle_num: int,
            angle_cfg: dict,
            target_res: dict,
            remaining_min: float,
            active_chat_block: str,
        ) -> str:
            draft_path = (
                f"{notes_dir}/_draft_cycle-{cycle_num}_{angle_cfg['draft_suffix']}.md"
            )
            files_list = (
                "\n".join(f"- {f}" for f in target_res["relevant_files"])
                if target_res["relevant_files"]
                else "- Use Charter File Map as needed"
            )
            state_ro = (
                f"`{state_path}`"
                if Path(state_path).exists()
                else "(not created yet)"
            )
            return f"""You are **{angle_cfg['role']}** (Tournament Angle `{angle_cfg['key']}`) for Cycle {cycle_num}.
Two other independent fresh-context mathematicians are attacking the EXACT SAME target in parallel from different angles; an Adversarial Referee Judge will compare all three drafts and keep only the single sharpest winner.

YOUR SPECIFIC MISSION
{angle_cfg['mission']}

SHARED TARGET FOR CYCLE {cycle_num}
- Node: {target_res['node_name']}
- Problem statement:
{target_res['problem_statement']}
- Relevant files to inspect (targeted ranges only):
{files_list}

SESSION CONTEXT
- Date: {today} | Track: {track_label} | Mode: {active_mode}
- Charters (READ-ONLY): {charter_read_desc()}
- Track state (READ-ONLY during tournament fan-out!): {state_ro}
- Remaining session time: ~{max(0.0, remaining_min):.0f}m (do NOT pad; finish crisply once your angle yields a clear result, counterexample, reframing, or hits a wall after 2-3 attempts).
{active_chat_block}
SIBLING TRACKS (READ-ONLY)
{sibling_tracks_block}

STRICT PARALLEL SAFETY RULES
1. Write ONLY to your dedicated draft file: `{draft_path}` (<= 220 lines) — plus optional small verification scripts strictly inside `{checks_dir}/` (delete throwaway scripts afterward).
2. Do NOT edit `{state_path}`, `{results_path}`, `{brief_path}`, `{backlog_path}`, `references/LITERATURE.md`, any `.tex` file, or any other draft file — and do NOT run `git add` or `git commit`! (The Referee updates state/literature and Python commits automatically afterward. Put any newly discovered papers/URLs or paywalled `requested_pdfs` directly in your draft and return `requested_pdfs`.)
3. Do NOT read `CONCEPT_GUIDE.md` or `IDEA_BACKLOG.md`, NEVER read massive `.tex` files wholesale, and NEVER start Lean formalizations.
4. Classical mathematics is allowed by default unless the Charter explicitly requires constructivity; flag Choice, LEM, spatiality, completeness, finiteness, or coherence explicitly.
5. {NAMING_RULES}
6. {PYTHON_RULES}
7. Check `references/LITERATURE.md` (if present) and `references/*.pdf` FIRST before web searches.
8. Start `{draft_path}` with a 6-line **Conceptual Gate** (Target question & motivating equation/prototype; Organizing concept [intuitive/spatial or exact literature comparison]; Canonical toy examples & subtle traps; Genuine value-add & minimal hypotheses), then give your sharpest mathematical development with inline-justified proof steps.
9. Set `angle` to `"{angle_cfg['key']}"` and `note_path` to `"{draft_path}"`.
"""

        # -------------------------------------------------------------------
        # Main Research Loop (1 cycle per chunk when stop_after_one_cycle=True)
        # -------------------------------------------------------------------
        while not synthesize_only:
            remaining_min = (session_deadline_epoch - time.time()) / 60.0

            if cycle >= max_total_cycles:
                stop_reason = f"max_total_cycles_reached ({max_total_cycles})"
                log(f"Stopping loop: {stop_reason}")
                break

            if cycle > 0 and remaining_min < min_cycle_margin_min:
                stop_reason = (
                    f"time_budget_reached ({remaining_min:.1f}m left, reserving wrap-up)"
                )
                log(f"Stopping loop before next cycle: {stop_reason}")
                break

            cycle += 1
            cycles_run_this_chunk += 1

            recent_history_block = (
                json.dumps(cycle_history[-4:], indent=2)
                if cycle_history
                else "None yet."
            )
            active_chat_block = (
                f"\nHandoff context from user/chat/Carbon specialist:\n{start_context}\n"
                if start_context and cycles_run_this_chunk == 1
                else ""
            )

            # Determine effective strategy for this cycle
            cycles_completed_before_this = (cycle - 1) - session_start_cycle_offset
            if strategy == "adaptive":
                if cycles_completed_before_this < adaptive_tournament_cycles:
                    cycle_strategy_used = "tournament"
                else:
                    cycle_strategy_used = active_strategy
            else:
                cycle_strategy_used = strategy

            # ---------------------------------------------------------------
            # Step A: Exploration (Tournament 3-Way Parallel OR Standard)
            # ---------------------------------------------------------------
            explorer_outputs = []
            draft_paths_to_clean = []

            if cycle_strategy_used == "tournament":
                phase(f"Cycle {cycle}: Target Selection ({track_label})")
                log(
                    f"Cycle {cycle} starting (tournament; configured={strategy}) "
                    f"| remaining={max(0.0, remaining_min):.1f}m"
                )
                picker_reads = format_existing_reads([state_path, results_path])
                picker_prompt = f"""You are the **Cycle Target Picker** for Cycle {cycle} (track: `{track_label}`, mode: `{active_mode}`).
Your job is fast and surgical: pick ONE crisp mathematical question that 3 parallel mathematicians (Direct Builder, Skeptic/Counterexample Hunter, Conceptual/Literature Reframer) will attack simultaneously.

INPUTS
- Active direction: {active_direction}
- Original user direction/agenda: {direction}
- Mode guidance: {MODE_GUIDANCE[active_mode]}
{active_chat_block}
{already_escalated_block}
SIBLING TRACKS (READ-ONLY)
{sibling_tracks_block}

RECENT CYCLES
{recent_history_block}

TASK
1. Read {charter_read_desc()} and existing state files ({picker_reads}; tail of `{results_path}` only). DO NOT read large `.tex` files wholesale, DO NOT read `CONCEPT_GUIDE.md`, and DO NOT edit any files.
2. Choose ONE high-leverage target question tightly anchored to the Charter's goals — prioritizing any `NEEDS_RECAST` node needing a cleaner organizing concept, or the highest-value open gap/conjecture matching `{active_direction}`. Avoid unmotivated technical tangents.
3. Write a crisp, self-contained `problem_statement` (5-12 lines, paper-introduction register with inline-bound standard notation, zero `\\label{{}}` tags, no undefined local axiom codes) and list the 1-3 specific existing `relevant_files` (with approximate section/line ranges) the 3 agents should inspect.
4. Set `stop_session: true` ONLY if the entire user direction/agenda is decisively completed or genuinely blocked on a human decision.
"""
                try:
                    target_res = await agent(
                        picker_prompt,
                        schema=TARGET_SCHEMA,
                        role=f"Cycle {cycle} Target Picker ({track_label})",
                    )
                    log(f"Cycle {cycle} target selected: {target_res['node_name']}")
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

                if target_res["stop_session"]:
                    stop_reason = (
                        f"target_picker_stop ({target_res['stop_reason_note']})"
                    )
                    log(f"Ending session cleanly before fan-out: {stop_reason}")
                    break

                phase(f"Cycle {cycle}: 3-Angle Tournament ({track_label})")
                draft_paths_to_clean = [
                    f"{notes_dir}/_draft_cycle-{cycle}_{a['draft_suffix']}.md"
                    for a in TOURNAMENT_ANGLES
                ]
                try:
                    explorer_outputs = await parallel(
                        TOURNAMENT_ANGLES,
                        lambda a: agent(
                            build_angle_explorer_prompt(
                                cycle,
                                a,
                                target_res,
                                remaining_min,
                                active_chat_block,
                            ),
                            schema=EXPLORER_SCHEMA,
                            role=f"Cycle {cycle} {a['role']}",
                        ),
                    )
                    log(
                        f"Cycle {cycle} Tournament finished all 3 angles: "
                        + ", ".join(
                            f"{o['angle']}={o['status']}" for o in explorer_outputs
                        )
                    )
                except Exception as exc:
                    log(
                        f"Cycle {cycle} parallel tournament hit error ({exc}); "
                        "cleaning partial drafts and falling back to Standard Explorer"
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
                    f"| remaining={max(0.0, remaining_min):.1f}m"
                )
                try:
                    single_res = await agent(
                        build_standard_explorer_prompt(
                            cycle,
                            remaining_min,
                            recent_history_block,
                            active_chat_block,
                        ),
                        schema=EXPLORER_SCHEMA,
                        role=f"Cycle {cycle} Explorer ({track_label}/{active_mode})",
                    )
                    explorer_outputs = [single_res]
                    log(
                        f"Cycle {cycle} Explorer finished: node={single_res['node_name']} "
                        f"| status={single_res['status']} | note={single_res['note_path']}"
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
            node_title = explorer_outputs[0]["node_name"]
            ref_state_reads = format_existing_reads([state_path, results_path])

            if cycle_strategy_used == "tournament":
                drafts_block = json.dumps(explorer_outputs, indent=2)
                referee_mode_instructions = f"""TOURNAMENT JUDGE MODE (3 INDEPENDENT ANGLES)
You have 3 competing drafts attacking `{node_title}`:
{drafts_block}

YOUR JUDGING PROCEDURE
1. Read {charter_read_desc()}, existing state files ({ref_state_reads}), ALL THREE draft files listed above, and ONLY the exact referenced definitions/theorems needed to verify them.
2. Compare all three ruthlessly:
   - Did the **Skeptic** break the claim or expose a sharp counterexample / subtle trap / necessary hypothesis? (A verified counterexample beats a flawed proof immediately!)
   - Did the **Conceptual/Literature Reframer** discover an organizing notion (intuitive/spatial OR an established literature concept with exact comparison) or weaken hypotheses dramatically?
   - Did the **Direct Builder** supply a rock-solid proof that can be stated cleanly in the Reframer's organizing concept?
3. Synthesize or select ONLY the **single sharpest winning result** and write ONE clean, self-contained final note (<= 250 lines, zero `\\label{{}}` tags, no hype-naming, with target equation/prototype upfront, 1-2 canonical toy examples, explicit trap flags, and inline-justified proof chains) to `{notes_dir}/{today}_cycle-{cycle}_<short-slug>.md`, including a concise `## Referee Verdict` section at the bottom — UNLESS all three angles yield `SLOP_DISCARD`, in which case write NO final note.
4. **MANDATORY CLEANUP:** Delete ALL THREE temporary draft files (`{", ".join(draft_paths_to_clean)}`) so zero draft litter remains!
5. Set `winning_angle` to `"direct"`, `"skeptic"`, `"concept"`, `"hybrid"`, or `"none_discarded"`, and `kept_note_path` to the final kept note path (or `""` if discarded).
"""
            else:
                single = explorer_outputs[0]
                referee_mode_instructions = f"""SINGLE-EXPLORER AUDIT MODE (WITH INLINE MINOR-ERRATA REPAIR)
Explorer output:
{json.dumps(single, indent=2)}

YOUR AUDITING PROCEDURE
1. Read {charter_read_desc()}, existing state files ({ref_state_reads}), `{single['note_path']}`, and ONLY the specific referenced definitions/theorems needed to verify the claims.
2. If `clarity_verdict == "SLOP_DISCARD"`: delete `{single['note_path']}` and set `kept_note_path = ""`.
3. **Zero-patch-debt rule:** If the main theorems are TRUE and you catch only minor, self-contained 1-3 line errata (e.g., a wrong row in an independence table, a missing standing hypothesis on a lemma, or a 1-line proof repair you have fully verified), **patch those fixes directly inline in `{single['note_path']}`**, record what you repaired under `## Referee Verdict`, and grade `rigor_verdict = "VERIFIED"`. Reserve `rigor_verdict = "GAP"` strictly for genuinely unresolved mathematical bottlenecks!
4. Append a concise `## Referee Verdict` section to `{single['note_path']}` and set `kept_note_path = "{single['note_path']}"`, `winning_angle = "standard"` (or `"none_discarded"`).
"""

            referee_prompt = f"""You are the **Adversarial Referee, Judge & State Ratchet** for Cycle {cycle} (track: `{track_label}`).
You have a completely fresh context window and ZERO loyalty to the Explorer(s). Protect the researcher from subtle proof gaps, unmotivated tangents, AND "math slop" (including LLM hype-naming / taxonomy inflation!).

{referee_mode_instructions}

{already_escalated_block}
SIBLING TRACKS (READ-ONLY)
{sibling_tracks_block}

TWO-AXIS AUDIT (STRICT!)
1. **Rigor Axis (`VERIFIED` | `GAP` | `REFUTED`):**
   - Audit every step line-by-line for hidden hypotheses, unverified naturality/coherence, overstated theorem citations, and unflagged Choice/LEM/spatiality/sobriety/completeness/finiteness/commutativity assumptions.
   - Stress-test on extreme/trivial toy cases (empty/terminal locale, 2-element Boolean algebra, Sierpinski space, finite posets, $M_2(\\mathbb{{C}})$). {PYTHON_RULES}
2. **Conceptual Clarity, Tangent Check & Anti-Slop Axis (`CRISP` | `NEEDS_RECAST` | `SLOP_DISCARD`):**
   - **2-Sentence Conceptual Test (STRICT!):** Concise internal shorthand/taxonomies inside the working note are fine if they genuinely help organize the math, BUT before awarding `CRISP`, verify that the main theorem and organizing concept can be stated cleanly in **two crisp sentences** to a working mathematician without hiding behind private acronyms or filler taxonomy.
   - **Self-Invented Side-Quest / Tangent & Anti-Overselling Check:** Would the human researcher immediately recognize *why* this is being studied for the Charter's core goals, or did the cycle drift into an unmotivated technical tangent? Also flag and strip any attempt to oversell a standard literature dictionary or tautological corollary as a "new result" (keep tone calm, candid, and refereeable).
   - `CRISP`: Passes both tests; genuinely advances the Charter's conceptual understanding with lean machinery.
   - `NEEDS_RECAST`: Technically true/promising, but the underlying characterization is quantifier soup, over-heavy machinery, or lacks a clean organizing concept — MUST be recast before building on top.
   - `SLOP_DISCARD`: Unmotivated tangent, heavy machinery for negligible payoff, or trivial spatial-to-localic relabeling with nothing new.
3. **Mandatory Extra Checks:**
   - **Weakest-hypotheses check:** Can any hypothesis or algebraic/categorical structure be weakened or dropped?
   - **Literature organizing-notion check & caching:** {LIT_RULES} Cache any key newly found papers from the drafts into `references/LITERATURE.md` (and save selective core open-access PDFs < 15 MB if helpful). State the *exact* technical relationship (coincides under H, strictly stronger/weaker, positive generalization) to established literature concepts.
   - **Carbon escalation check:** Set `escalate_to_carbon: true` ONLY for genuinely tough, blocking proof bottlenecks or deep conceptual cruxes where Gemini 4 Carbon (High) would add major value (and NOT for a node already escalated earlier), with a crisp `carbon_prompt_brief` (<= 8 lines, paper-introduction style, zero `\\label{{}}`s).
   - **Paper-Introduction `chat_update` (MANDATORY — 3-4 crisp sentences or compact bullets for the user's live chat feed!):**
     Write in clean **paper-introduction register** — conceptual, scannable at a glance, using standard notation and crisp formal statements (e.g., $M$ for spacetimes, strict inclusion chains $A \\subsetneq B \\subsetneq C$, equivalences, universal properties, explicit minimal counterexample witness) wherever symbols clarify faster than wordy prose; bind any non-standard symbol inline with a 1-phrase gloss; ZERO bare internal axiom codes (like `(A2)+(A4)`), ZERO private acronyms, ZERO `\\label{{}}` tags. Cover:
     **(1) Question & idea** (project question, organizing concept/prototype, and exact literature link if new),
     **(2) Verified result or counterexample** (exact headline theorem/chain/minimal witness + 1-sentence structural takeaway, flagging key assumptions like classicality/finiteness and any subtle trap/non-equivalence), and
     **(3) Status & next** (what this settles for the paper, or the exact missing implication/obstruction left open).

STATE UPDATE (DO NOT RUN GIT — PYTHON COMMITS AUTOMATICALLY!)
1. {NAMING_RULES}
2. Append ONE tab-separated row to `{results_path}` (`date\\tcycle\\tnode\\trigor\\tclarity\\tnote_file\\ttakeaway`).
3. Update `{state_path}` (STRICTLY <= 250 lines by unifying/pruning superseded details; NEVER edit `.tex` files or other tracks' files; do NOT read or edit `CONCEPT_GUIDE.md` or `IDEA_BACKLOG.md`).
4. **DO NOT run `git add` or `git commit`!** The workflow runner stages and commits your track's files automatically in Python as soon as you return.
"""

            try:
                referee_res = await agent(
                    referee_prompt,
                    schema=REFEREE_SCHEMA,
                    role=f"Cycle {cycle} Adversarial Referee ({track_label})",
                )
                consecutive_errors = 0
                cycles_since_meta += 1
                merge_pdfs(referee_res.get("requested_pdfs", []))
                log(
                    f"Cycle {cycle} Referee finished: winner={referee_res['winning_angle']} "
                    f"| rigor={referee_res['rigor_verdict']} "
                    f"| clarity={referee_res['clarity_verdict']} "
                    f"| ratchet={referee_res['ratchet_action']}"
                )
            except Exception as exc:
                consecutive_errors += 1
                log(f"Cycle {cycle} Referee failed: {exc}")
                for dp in draft_paths_to_clean:
                    try:
                        Path(dp).unlink(missing_ok=True)
                    except Exception:
                        pass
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

            # Ensure all temporary tournament drafts are cleaned before committing
            for dp in draft_paths_to_clean:
                try:
                    Path(dp).unlink(missing_ok=True)
                except Exception:
                    pass

            # In-Python track-scoped git commit (zero sandbox/approval friction!)
            short_node = re.sub(r"\s+", " ", node_title).strip()[:72]
            cycle_commit_msg = (
                f"{commit_msg_prefix}: {short_node} "
                f"[{referee_res['rigor_verdict']}/{referee_res['clarity_verdict']}]"
            )
            git_ok, git_detail = git_commit_track_files(cycle_commit_msg)
            if not git_ok:
                log(f"Cycle {cycle} git commit warning (continuing): {git_detail}")

            # Adaptive strategy automatic transition after opening Tournament window
            if strategy == "adaptive":
                cycles_done_in_session = cycle - session_start_cycle_offset
                if (
                    cycles_done_in_session == adaptive_tournament_cycles
                    and active_strategy == "tournament"
                ):
                    active_strategy = "standard"
                    log(
                        f"Adaptive strategy: completed {adaptive_tournament_cycles} "
                        "opening Tournament cycle(s); switching active_strategy -> standard"
                    )
                elif (
                    cycles_done_in_session > adaptive_tournament_cycles
                    and referee_res["clarity_verdict"] == "NEEDS_RECAST"
                ):
                    active_strategy = "tournament"
                    log(
                        f"Adaptive strategy: Cycle {cycle} flagged NEEDS_RECAST; "
                        "switching active_strategy -> tournament for conceptual recast"
                    )

            any_carbon = any(
                o["escalate_to_carbon"] for o in explorer_outputs
            ) or bool(referee_res["escalate_to_carbon"])
            carbon_brief = referee_res["carbon_prompt_brief"] or next(
                (
                    o["escalation_reason"]
                    for o in explorer_outputs
                    if o["escalation_reason"]
                ),
                "",
            )
            last_chat_update = referee_res["chat_update"].strip()
            last_cycle_record = {
                "cycle": cycle,
                "strategy": cycle_strategy_used,
                "configured_strategy": strategy,
                "next_active_strategy": active_strategy,
                "mode": active_mode,
                "node": node_title,
                "winning_angle": referee_res["winning_angle"],
                "note_path": referee_res["kept_note_path"],
                "rigor_verdict": referee_res["rigor_verdict"],
                "clarity_verdict": referee_res["clarity_verdict"],
                "weakened_hypotheses_note": referee_res[
                    "weakened_hypotheses_note"
                ],
                "literature_notion_check": referee_res[
                    "literature_notion_check"
                ],
                "gaps_or_counterexamples": referee_res[
                    "gaps_or_counterexamples"
                ],
                "escalate_to_carbon": any_carbon,
                "carbon_prompt_brief": carbon_brief,
                "ratchet_action": referee_res["ratchet_action"],
                "git_commit": git_detail,
                "takeaway": referee_res["takeaway"],
                "chat_update": last_chat_update,
            }
            cycle_history.append(last_cycle_record)

            remaining_after_min = (session_deadline_epoch - time.time()) / 60.0

            # Trigger Carbon High escalation immediately if Referee flagged a genuine crux
            if (
                carbon_budget_remaining > 0
                and referee_res["escalate_to_carbon"]
                and carbon_brief.strip()
                and node_title.lower() not in already_escalated_lower
                and remaining_after_min >= max(wrapup_reserve_min + 20.0, 30.0)
            ):
                pending_carbon_escalation = {
                    "source": f"referee_cycle_{cycle}",
                    "node_name": node_title,
                    "crux_brief": carbon_brief.strip(),
                    "note_path": referee_res["kept_note_path"],
                    "state_path": state_path,
                    "results_path": results_path,
                    "notes_dir": notes_dir,
                    "track": track_label,
                }
                stop_reason = "pause_for_carbon"
                log(
                    f"Pausing cleanly for Carbon High escalation on '{node_title}' "
                    f"(remaining={remaining_after_min:.1f}m, carbon_budget={carbon_budget_remaining})"
                )
                break

            if any(
                o["status"] in ("session_complete", "blocked_on_human")
                for o in explorer_outputs
            ):
                stop_reason = "explorer_completed_or_blocked"
                log(f"Ending session early: {stop_reason}")
                break

            if referee_res["should_stop_session"]:
                stop_reason = "referee_requested_stop"
                log(f"Ending session early: {stop_reason}")
                break

            # ---------------------------------------------------------------
            # Step C: Periodic Meta-Strategist (every 3 cycles OR ~3h elapsed)
            # ---------------------------------------------------------------
            since_meta_min = (time.time() - last_meta_epoch) / 60.0
            due_by_cycles = cycles_since_meta >= meta_interval_cycles
            due_by_time = (
                since_meta_min >= meta_interval_minutes and cycles_since_meta >= 2
            )
            if (
                (due_by_cycles or due_by_time)
                and cycle < max_total_cycles
                and remaining_after_min >= max(wrapup_reserve_min + 35.0, 50.0)
            ):
                phase(f"Meta-Strategist Check-In (after Cycle {cycle})")
                log(
                    f"Running Meta-Strategist after {cycles_since_meta} cycles / "
                    f"{since_meta_min:.1f}m (remaining={remaining_after_min:.1f}m)"
                )
                meta_reads = format_existing_reads(
                    [state_path, results_path, backlog_path, "references/LITERATURE.md"]
                )
                adaptive_meta_rule = (
                    "ADAPTIVE STRATEGY STEERING (ACTIVE!): Set `updated_strategy` to "
                    "`\"standard\"` for linear proving, gap-closing, or deepening atop a "
                    "settled conceptual map (~45% token cost; Referee patches minor errata "
                    "inline), OR switch to `\"tournament\"` when pivoting to a brand-new "
                    "conceptual pillar, resolving a stubborn `GAP`, or recasting a "
                    "`NEEDS_RECAST` node."
                    if strategy == "adaptive"
                    else f"Configured strategy is fixed (`{strategy}`); set `updated_strategy` to `\"{strategy}\"`."
                )
                meta_prompt = f"""You are the **Meta-Strategist** zooming out at a checkpoint (every ~{meta_interval_cycles} cycles / ~{meta_interval_minutes / 60.0:.1f}h) during an autonomous pure-mathematics session (track: `{track_label}`).
Your job is to prevent strategic drift, tangent sprawl, and diminishing-return "math slop", check the literature for fresh conceptual leads, inspect `{backlog_path}` (if present) for timely deferred ideas, steer strategy/mode cleanly, and decide whether to summon Gemini 4 Carbon (High) on a persistent impasse.

SESSION STATUS
- Remaining session time: {remaining_after_min:.1f}m
- Carbon High auto-escalations remaining: {carbon_budget_remaining}
- Original user direction/agenda: {direction}
- Configured strategy: {strategy} | Current active strategy: {active_strategy}
- Current active mode: {active_mode}
- Current active direction: {active_direction}
- Cycles completed so far: {cycle}
{already_escalated_block}

RECENT CYCLES
{json.dumps(cycle_history[-6:], indent=2)}

TASK
1. Read {charter_read_desc()} and existing files ({meta_reads}; tail of `{results_path}` only). Do NOT read `CONCEPT_GUIDE.md` or edit `.tex` files.
2. **Literature inspiration & positioning check:** {LIT_RULES} Check whether recent concepts, gaps, or technical conditions connect to established theorems or important organizing notions in the literature.
3. Critically evaluate macro-progress:
   - `PRODUCTIVE`: Genuine conceptual progress aligned with the Charter; continue (refining focus or weaving in a sharp literature lead).
   - `PIVOT_RECOMMENDED`: We saturated the current sub-question, wandered into a technical tangent, or hit a stubborn crux — pivot cleanly to the next highest-leverage item in the user's agenda, `{backlog_path}`, or a literature-grounded angle (or switch to `deepen` on a `NEEDS_RECAST` node, or `explore` for a fresh bridge). Valid modes are ONLY `balanced`, `explore`, or `deepen`.
   - `STOP_EARLY`: Every productive autonomous avenue in the user's direction is complete or genuinely gated on a human conceptual decision.
4. **Strategy decision:** {adaptive_meta_rule}
5. **Carbon High escalation check:** If a deep conceptual impasse or stubborn proof bottleneck has persisted across cycles (and was NOT already escalated earlier) AND `carbon_budget_remaining > 0`, set `escalate_to_carbon: true` with a crisp `carbon_node_name` and self-contained `carbon_prompt_brief` (<= 8 lines, paper-introduction style, zero `\\label{{}}`s).
6. Write `plain_english_summary` (2-3 crisp sentences in **paper-introduction register** — inline-bound math notation welcome, zero bare internal codes/acronyms — naming the exact mathematical pivot, literature connection, or strategy shift driving your steer).
7. Do NOT overwrite `{brief_path}` mid-run, and do NOT run `git add` or `git commit` (if you updated `references/LITERATURE.md` or saved an open-access PDF, Python commits `references/` automatically).
"""
                try:
                    meta_res = await agent(
                        meta_prompt,
                        schema=META_SCHEMA,
                        role=f"Meta-Strategist ({track_label})",
                    )
                    last_meta_epoch = time.time()
                    cycles_since_meta = 0
                    merge_pdfs(meta_res.get("requested_pdfs", []))
                    last_meta_update = meta_res["plain_english_summary"].strip()
                    git_commit_track_files(
                        f"research({track_label}): meta-strategist literature cache (cycle {cycle})",
                        references_only=True,
                    )
                    meta_history.append(
                        {
                            "at_cycle": cycle,
                            **meta_res,
                        }
                    )
                    if (
                        strategy == "adaptive"
                        and meta_res.get("updated_strategy")
                        in ("standard", "tournament")
                    ):
                        active_strategy = meta_res["updated_strategy"]
                    log(
                        f"Meta-Strategist verdict={meta_res['health_assessment']} "
                        f"| next_mode={meta_res['updated_mode']} "
                        f"| next_strategy={active_strategy} "
                        f"| carbon={meta_res['escalate_to_carbon']}"
                    )
                    if meta_res["health_assessment"] == "STOP_EARLY":
                        stop_reason = (
                            f"meta_strategist_stop_early ({meta_res['rationale']})"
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
                        log(
                            f"Meta-Strategist requested Carbon High escalation on '{meta_node}'"
                        )
                        break
                except Exception as exc:
                    log(f"Meta-Strategist failed (continuing run): {exc}")
                    last_meta_epoch = time.time()
                    cycles_since_meta = 0

            # If running 1 cycle per chunk and time + cycles remain, hand back to parent
            # so parent posts a crisp chat update and immediately launches next cycle!
            remaining_now_min = (session_deadline_epoch - time.time()) / 60.0
            if (
                stop_after_one_cycle
                and cycle < max_total_cycles
                and remaining_now_min >= min_cycle_margin_min
            ):
                stop_reason = "cycle_continue"
                break

        # -------------------------------------------------------------------
        # Handback: pause_for_carbon | cycle_continue | Final Synthesis
        # -------------------------------------------------------------------
        remaining_final_min = max(
            0.0, (session_deadline_epoch - time.time()) / 60.0
        )
        end_sha = get_git_head()

        def build_resume_args(
            new_carbon_budget: int,
            new_escalated: list[str],
            handoff_context: str = "",
        ) -> dict:
            return {
                "duration_minutes": round(max(10.0, remaining_final_min), 1),
                "total_session_minutes": total_session_minutes,
                "session_deadline_epoch": session_deadline_epoch,
                "mode": mode,
                "active_mode": active_mode,
                "strategy": strategy,
                "active_strategy": active_strategy,
                "session_start_cycle_offset": session_start_cycle_offset,
                "adaptive_tournament_cycles": adaptive_tournament_cycles,
                "track": track,
                "direction": direction,
                "active_direction": active_direction,
                "start_context": handoff_context,
                "meta_interval_minutes": meta_interval_minutes,
                "meta_interval_cycles": meta_interval_cycles,
                "cycles_since_meta": cycles_since_meta,
                "last_meta_epoch": last_meta_epoch,
                "carbon_budget_remaining": new_carbon_budget,
                "already_escalated_nodes": new_escalated,
                "cycle_offset": cycle,
                "max_total_cycles": max_total_cycles,
                "stop_after_one_cycle": stop_after_one_cycle,
                "session_start_sha": start_sha,
                "recent_cycles": cycle_history[-6:],
                "meta_history": meta_history[-6:],
                "requested_pdfs": requested_pdfs,
            }

        if pending_carbon_escalation is not None:
            new_escalated = already_escalated_nodes + [
                pending_carbon_escalation["node_name"]
            ]
            payload = {
                "status": "pause_for_carbon",
                "track": track_label,
                "cycle": cycle,
                "strategy": strategy,
                "active_strategy": active_strategy,
                "chat_update": last_chat_update,
                "meta_update": last_meta_update,
                "last_cycle": last_cycle_record,
                "remaining_minutes": round(remaining_final_min, 1),
                "session_start_sha": start_sha,
                "end_sha": end_sha,
                "carbon_escalation": pending_carbon_escalation,
                "resume_args": build_resume_args(
                    max(0, carbon_budget_remaining - 1), new_escalated
                ),
            }
            log(
                f"Paused cleanly for Carbon High on '{pending_carbon_escalation['node_name']}' "
                f"| remaining={payload['remaining_minutes']}m"
            )
            print(json.dumps(payload, indent=2))

        elif stop_reason == "cycle_continue":
            payload = {
                "status": "cycle_continue",
                "track": track_label,
                "cycle": cycle,
                "strategy": strategy,
                "active_strategy": active_strategy,
                "remaining_minutes": round(remaining_final_min, 1),
                "session_start_sha": start_sha,
                "end_sha": end_sha,
                "chat_update": last_chat_update,
                "meta_update": last_meta_update,
                "last_cycle": last_cycle_record,
                "next_args": build_resume_args(
                    carbon_budget_remaining, already_escalated_nodes
                ),
            }
            log(
                f"Cycle {cycle} complete; handing back to parent for live chat update "
                f"(remaining={payload['remaining_minutes']}m, next_strategy={active_strategy})"
            )
            print(json.dumps(payload, indent=2))

        else:
            # Final Phase: Fresh-Context Synthesizer -> State-First Paper-Intro SESSION_BRIEF.md + IDEA_BACKLOG.md
            phase(f"Final Synthesis: Session Brief & Idea Backlog ({track_label})")
            archived_brief_rel = f"{briefs_dir}/{session_stamp}_brief.md"
            track_hint = f" (track: {track})" if track else ""
            synth_reads = format_existing_reads(
                [state_path, results_path, backlog_path, "references/LITERATURE.md"]
            )
            diff_stat_block = get_git_diff_stat(start_sha)

            synth_prompt = f"""You are the **Session Synthesizer** writing the final end-of-session brief and updating `{backlog_path}` for the researcher.
You have a fresh context window.

SESSION METADATA
- Date: {today} | Track: {track_label} | Strategy: {strategy} (ended active={active_strategy})
- Brief path: `{brief_path}` | Archived copy: `{archived_brief_rel}`
- Idea backlog path: `{backlog_path}`
- Starting mode: {mode} | Ending mode: {active_mode}
- Original direction: {direction}
- Stop reason: {stop_reason or "time_budget_reached"}
- Session starting commit SHA: {start_sha} | Pre-brief HEAD SHA: {end_sha}
- Highest cycle completed: {cycle} (session started after Cycle {session_start_cycle_offset})
- Nodes escalated to Carbon High during session: {json.dumps(already_escalated_nodes)}
- Paywalled / unavailable PDFs requested during session: {json.dumps(requested_pdfs)}

GIT DIFF STAT (`git diff --stat {start_sha}..HEAD{git_diff_scope}`)
```
{diff_stat_block}
```

FINAL HANDOFF CONTEXT (if any)
{start_context or "None."}

META-STRATEGIST LOG
{json.dumps(meta_history, indent=2) if meta_history else "None."}

RECENT CYCLE LOG
{json.dumps(cycle_history[-10:], indent=2)}

TASK 1 — WRITE A LUCID, STATE-FIRST `{brief_path}` (<= 160 LINES!)
1. Read {charter_read_desc()} and existing files ({synth_reads}; tail of `{results_path}` only). Do NOT run `git` commands (diff stat is already provided above, and Python commits automatically after you return!).
2. **CRITICAL STYLE & STRUCTURE RULES (DO NOT VIOLATE):**
   - **Target register: a clean paper's Abstract + Introduction + Discussion.** Blend lucid conceptual narrative with clean, purposeful math notation — standard symbols as visual domain anchors ($M$ for spacetimes, $(X,R)$, $\\mathcal{{O}}X$), crisp displayed formulas/equivalences/inclusion chains ($A \\subsetneq B \\subsetneq C$), and classical-to-general anchors — rather than either dense unglossed symbol soup *or* wordy symbol-free paragraphs.
   - **Executive Summary FIRST (paper-Abstract register):** Open immediately after the metadata header with a 3-5 line **Executive Summary** giving the unified bottom-line mathematical progress across the entire session before any thematic details.
   - **Organize by *current mathematical state*, NOT cycle chronology:** Synthesize into 2-3 coherent thematic threads presenting ONLY the sharpest *current* theorems, counterexamples, and obstructions. **Prune superseded intermediate versions from earlier cycles** (at most a 3-word parenthetical like *"superseding Cycle 10's 4-axiom version"*) instead of narrating obsolete stepping-stones!
   - **Define inline & gloss technical conditions:** Bind every non-standard symbol beside its name on first mention and pair specialized literature terms or axiom conditions with a 1-phrase intuitive/spatial gloss. ZERO bare internal axiom codes (e.g. `(A2)+(A4)`, `(O1*)`), ZERO private acronyms (`NTI`, `MGHD`, `OI`), ZERO raw LaTeX `\\label{{...}}` tags (use descriptive names + clickable markdown links to notes in `{notes_dir}/`).
   - **Candid scope, subtle traps & exact literature comparisons:** Explicitly state non-obvious ambient assumptions (classical logic, Choice, finiteness, spatiality), flag subtle non-equivalences or "what this is not" traps, state the *exact* technical relationship to cited prior work (coincides under H, strictly stronger/weaker, positive generalization), and never oversell routine dictionaries or use cheerleading exclamation marks.
   - **Strict valid modes & strategies only:** In Next Session Options, ONLY recommend valid modes (`balanced`, `explore`, or `deepen`) and strategies (`tournament`, `adaptive`, or `standard`). Never invent mode names like `tighten`.
3. Required sections of `{brief_path}` (save an identical archive copy to `{archived_brief_rel}`):
   - **Header:** Date, track (`{track_label}`), strategy, mode, cycles completed this session, Carbon High escalations run, and `git diff {start_sha}..HEAD{git_diff_scope}`.
   - **Executive Summary:** 3-5 crisp lines summarizing the unified current mathematical state achieved across the session.
   - **1. Current Mathematical Picture (State-First Narrative):** 2-3 thematic threads (NOT a cycle-by-cycle diary; omit superseded intermediate theorems!), each covering:
     - *Question & motivating prototype/equation*
     - *Organizing concept* (with clean inline notation, 1-phrase glosses, and a canonical toy example if illuminating)
     - *Sharpest current theorem/counterexample, structural takeaway, ambient assumptions, subtle traps, & exact literature positioning*
   - **2. Referee-Verified Results & Counterexamples:** Strictly ONLY current `VERIFIED` and `REFUTED` findings (including Carbon High results) with clickable links to their short notes.
   - **3. Open Gaps, `NEEDS_RECAST` Items & Remaining `[ESCALATE: CARBON]` Cruxes:** State each open gap by naming the *exact missing implication/inclusion* and precisely where the current proof mechanism stalls (with a self-contained problem brief if escalated to Carbon).
   - **4. Requested PDFs (Drop into `references/`)** *(omit section only if empty)*: Any paywalled/missing papers from this session or `references/LITERATURE.md` with exact citation, DOI/link, and why needed.
   - **5. Next Session Options (Ranked) + Quick-Queue Line:** Modeled on a paper's Discussion section — pair conceptual motivation with the **exact candidate object, formula, or conjecture to test next** plus a candid 1-line note on expected obstacles:
     - **Option A:** Descriptive title + 2 crisp sentences *(mode: `balanced`/`explore`/`deepen` | strategy: `tournament`/`adaptive`/`standard`)*
     - **Option B:** ...
     - **Option C:** ...
     - End with a 1-line copy-paste queue command using slash commands, e.g.:
       `Quick queue (no prompts): /mp-day Option A{track_hint}` or `/mp-overnight Option A{track_hint}`

TASK 2 — UPDATE `{backlog_path}` (SO GOOD UNCHOSEN IDEAS NEVER GET LOST!)
- Create `{backlog_path}` if missing.
- Add or update entries for Options `A`, `B`, `C` plus any promising side-ideas/generalizations noticed during this session (2-3 crisp paper-Discussion lines each: *What it is + exact candidate object/question*, *Why it is interesting*, *Origin note*, tagged `[OPEN]`, `[IN-PROGRESS]`, `[DONE]`, or `[DROPPED]`). Mark any completed backlog items `[DONE]`. Keep entries deduplicated and clean.

TASK 3 — DO NOT RUN GIT
- Do NOT run `git add` or `git commit`! The workflow runner commits `{brief_path}`, `{archived_brief_rel}`, `{backlog_path}`, and any updated `references/` automatically in Python as soon as you return.
"""

            try:
                synth_res = await agent(
                    synth_prompt,
                    schema=SYNTH_SCHEMA,
                    role=f"Session Synthesizer ({track_label})",
                )
                git_ok, git_detail = git_commit_track_files(
                    f"research({track_label}): session brief {today}"
                )
                if not git_ok:
                    log(f"Session brief git commit warning: {git_detail}")
                final_sha = get_git_head()
                log(
                    f"Session complete | track={track_label} | brief={synth_res['brief_path']} "
                    f"| backlog_updated={synth_res['backlog_updated']} "
                    f"| sha={final_sha} | headline={synth_res['headline']}"
                )
                print(
                    json.dumps(
                        {
                            "status": "completed",
                            "track": track_label,
                            "strategy": strategy,
                            "active_strategy": active_strategy,
                            "highest_cycle": cycle,
                            "meta_checkpoints": len(meta_history),
                            "stop_reason": stop_reason or "time_budget_reached",
                            "start_sha": start_sha,
                            "end_sha": final_sha,
                            "git_commit": git_detail,
                            "brief_path": synth_res["brief_path"],
                            "archived_brief_path": synth_res[
                                "archived_brief_path"
                            ],
                            "backlog_path": backlog_path,
                            "headline": synth_res["headline"],
                            "chat_update": last_chat_update,
                            "carbon_escalations_count": synth_res[
                                "carbon_escalations_count"
                            ],
                        },
                        indent=2,
                    )
                )
            except Exception as exc:
                log(f"Synthesizer failed: {exc}")
                print(
                    json.dumps(
                        {
                            "status": "error",
                            "track": track_label,
                            "strategy": strategy,
                            "active_strategy": active_strategy,
                            "highest_cycle": cycle,
                            "stop_reason": stop_reason,
                            "start_sha": start_sha,
                            "end_sha": end_sha,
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
