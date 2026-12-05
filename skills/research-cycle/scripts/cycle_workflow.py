"""Time-boxed, fresh-context pure-mathematics research workflow for Machina Ponens (v0.4.0).

Runs via `run_workflow(ScriptPath=..., Args=...)`.
Key v0.4.0 features:
  - 1-cycle-per-chunk execution (`stop_after_one_cycle=True` by default) returning
    a plain-English 3-line `chat_update` + ready-made `next_args` so the parent chat
    posts a clean update after every cycle and seamlessly launches the next cycle.
  - Per-track lockfile (`{notes_dir}/.running.lock`) preventing ghost-duplicate runs
    after server restarts.
  - Optional per-track `TRACK_CHARTER.md` alongside root `PROJECT_CHARTER.md`.
  - Stricter Anti-Hype-Naming & 2-Sentence Plain-English Referee test + inline
    1-3 line errata repair in Standard mode (no patch debt).
  - 60-second hard cap on throwaway Python finite counterexample scripts.
  - Local reference caching (`references/LITERATURE.md` + selective open-access PDFs)
    and `Requested PDFs` reporting for paywalled papers.
  - Persistent `IDEA_BACKLOG.md` updated automatically by the Session Synthesizer.
  - Plain-English narrative `SESSION_BRIEF.md` (<= 160 lines, zero undefined codes/jargon).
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
if strategy not in ("tournament", "standard"):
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
    git_scope_desc = f"`{track_root}` (plus `references/LITERATURE.md` and new `references/*.pdf` if updated)"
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
    git_scope_desc = (
        "`RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, `IDEA_BACKLOG.md`, "
        "top-level `auto_notes/*.md` + `auto_notes/briefs/` (NOT `auto_notes/tracks/`), "
        "plus `references/LITERATURE.md` and new `references/*.pdf` if updated"
    )
    git_diff_scope = ""
    commit_prefix = "research(cycle-{cycle})"

Path(notes_dir).mkdir(parents=True, exist_ok=True)
Path(briefs_dir).mkdir(parents=True, exist_ok=True)
Path("references").mkdir(parents=True, exist_ok=True)

has_track_charter = bool(track_charter_path and Path(track_charter_path).exists())
charter_read_desc = (
    f"`PROJECT_CHARTER.md` and `{track_charter_path}` (`{track_charter_path}` specializes/overrides root for this strand)"
    if has_track_charter
    else "`PROJECT_CHARTER.md`"
)

today = datetime.now().strftime("%Y-%m-%d")
session_stamp = datetime.now().strftime("%Y-%m-%d_%H%M")


def get_git_head() -> str:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except Exception:
        pass
    return "untracked"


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
            "LOCAL LITERATURE RULE: Check `references/LITERATURE.md` and `references/*.pdf` "
            "FIRST before running web searches. If you find a genuinely useful paper online, "
            "log a compact summary (citation, URL/arXiv/DOI, exact hypotheses/theorems, relevance) "
            "in `references/LITERATURE.md` (and for a core open-access paper, you may save its PDF "
            "under `references/Author_Year_ShortTitle.pdf`, < 15 MB, never paywall HTML). "
            "If you need a paywalled paper you cannot access, do NOT stall — list it in "
            "`requested_pdfs` (and under Requested PDFs in `references/LITERATURE.md`)."
        )

        PYTHON_RULES = (
            "PYTHON COUNTEREXAMPLE RULE: You may quietly run tiny throwaway Python scripts "
            "on small finite lattices/frames, Heyting algebras, posets, categories, or small "
            "matrices to hunt for counterexamples — hard cap <= 60 seconds runtime per script, "
            "NEVER launch heavy brute-force searches! Delete throwaway scripts afterward (or save "
            "only decisive counterexample verifiers cleanly under `{notes_dir}/checks/`)."
        ).format(notes_dir=notes_dir)

        NAMING_RULES = (
            "INTERNAL SHORTHAND VS. HUMAN-FACING PROSE RULE: Never output raw LaTeX "
            "`\\label{{...}}` tags. Compact internal tags/taxonomies are fine INSIDE working "
            "notes and `RESEARCH_STATE.md` if they help you stay organized, PROVIDED the "
            "underlying mathematics is genuinely motivated (not filler taxonomy) and every "
            "human-facing output (`chat_update`, `SESSION_BRIEF.md`, `CONCEPT_GUIDE.md`) "
            "translates them into plain mathematical English and standard literature "
            "terminology (with a brief conceptual gloss on first mention of specialized "
            "literature terms)."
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
                    "proof, characterization, or construction for the target node. Keep "
                    "machinery lean and check every hypothesis explicitly."
                ),
            },
            {
                "key": "skeptic",
                "role": "Skeptic & Counterexample Hunter",
                "draft_suffix": "angle-2_skeptic",
                "mission": (
                    "SKEPTIC / COUNTEREXAMPLE ANGLE: Actively try to BREAK the target "
                    "claim or find obstructions, edge cases, and necessary hypotheses. "
                    "Test degenerate/extreme cases (empty/terminal locale, 2-element "
                    "Boolean algebra, Sierpinski space, finite posets, M_2(C), etc.) and "
                    "optionally run a fast Python check (<= 60s, NO brute-force loops) "
                    "if small finite cases can falsify the conjecture quickly. If the "
                    "claim resists breaking, explain precisely which hypotheses prevent "
                    "counterexamples."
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
                    "makes the target theorem transparent and inevitable. Check whether "
                    "hypotheses can be weakened and verify genuine value-add over simpler "
                    "or classical/spatial formulations."
                ),
            },
        ]

        log(
            f"Starting research-cycle v0.4.0 | track={track_label} | mode={active_mode_in} "
            f"| strategy={strategy} | rem={(session_deadline_epoch - start_time) / 60.0:.0f}m "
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
            return f"""You are the **Explorer / Prover** for Cycle {cycle_num} of a pure-mathematics autonomous research session.
You have a completely fresh context window.

SESSION PARAMETERS
- Date: {today} | Track: {track_label}
- Charters to read: {charter_read_desc}
- Track state file: `{state_path}` | Results ledger: `{results_path}`
- Track notes directory: `{notes_dir}/`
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
1. Read {charter_read_desc}, `{state_path}`, and the tail of `{results_path}` first (and consult sibling tracks read-only if relevant). Do NOT read `CONCEPT_GUIDE.md` or `IDEA_BACKLOG.md` during routine exploration.
2. NEVER read massive `.tex` files wholesale — use the Charter File Map and targeted searches/line ranges. NEVER edit `.tex` files or other tracks' files. Do NOT start Lean formalizations.
3. Classical mathematics is allowed by default unless the Charter explicitly requires constructivity; always flag Choice, LEM, spatiality, completeness, or coherence explicitly.
4. {NAMING_RULES}
5. {PYTHON_RULES}
6. {LIT_RULES}
7. Stay strictly anchored to the Charter's core questions — do NOT wander into unmotivated self-invented technical side-quests.

MANDATORY NOTE FORMAT (write to `{notes_dir}/{today}_cycle-{cycle_num}_<short-slug>.md`, <= 250 lines)
Start with a crisp **Conceptual Gate** (max 8 lines):
- **Target question & why it matters for the project:** ...
- **Organizing concept:** What intuitive/spatial notion OR established literature concept (briefly explained) makes this tick?
- **Genuine value-add:** What does this achieve beyond simpler or classical/spatial formulations?
- **Machinery tax & minimal hypotheses:** Is every layer earning its keep? What is the weakest natural setting?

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
- Charters (READ-ONLY): {charter_read_desc}
- Track state (READ-ONLY during tournament fan-out!): `{state_path}`
- Remaining session time: ~{max(0.0, remaining_min):.0f}m (do NOT pad; finish crisply once your angle yields a clear result, counterexample, reframing, or hits a wall after 2-3 attempts).
{active_chat_block}
SIBLING TRACKS (READ-ONLY)
{sibling_tracks_block}

STRICT PARALLEL SAFETY RULES
1. Write ONLY to your dedicated draft file: `{draft_path}` (<= 220 lines).
2. Do NOT edit `{state_path}`, `{results_path}`, `{brief_path}`, `{backlog_path}`, `references/LITERATURE.md`, any `.tex` file, or any other draft file — and do NOT run `git add` or `git commit`! (The Referee Judge handles state updates, literature caching, and git commits after comparing all 3 drafts. Put any newly discovered papers/URLs or paywalled `requested_pdfs` directly in your draft and return `requested_pdfs`.)
3. Do NOT read `CONCEPT_GUIDE.md` or `IDEA_BACKLOG.md`, NEVER read massive `.tex` files wholesale, and NEVER start Lean formalizations.
4. Classical mathematics is allowed by default unless the Charter explicitly requires constructivity; flag Choice, LEM, spatiality, completeness, or coherence explicitly.
5. {NAMING_RULES}
6. {PYTHON_RULES}
7. Check `references/LITERATURE.md` and `references/*.pdf` FIRST before web searches.
8. Start `{draft_path}` with a 6-line **Conceptual Gate** (Target question & why it matters; Organizing concept [intuitive/spatial or standard literature]; Genuine value-add; Machinery tax & minimal hypotheses), then give your sharpest mathematical development.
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

            # ---------------------------------------------------------------
            # Step A: Exploration (Tournament 3-Way Parallel OR Standard)
            # ---------------------------------------------------------------
            cycle_strategy_used = strategy
            explorer_outputs = []
            draft_paths_to_clean = []

            if strategy == "tournament":
                phase(f"Cycle {cycle}: Target Selection ({track_label})")
                log(
                    f"Cycle {cycle} starting (tournament) | remaining={max(0.0, remaining_min):.1f}m"
                )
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
1. Read {charter_read_desc}, `{state_path}`, and the tail of `{results_path}` (DO NOT read large `.tex` files wholesale, DO NOT read `CONCEPT_GUIDE.md`, and DO NOT edit any files).
2. Choose ONE high-leverage target question tightly anchored to the Charter's goals — prioritizing any `NEEDS_RECAST` node needing a cleaner organizing concept, or the highest-value open gap/conjecture matching `{active_direction}`. Avoid unmotivated technical tangents.
3. Write a crisp, self-contained `problem_statement` (5-12 lines, plain mathematical English, zero `\\label{{}}` tags, no undefined local axiom codes) and list the 1-3 specific `relevant_files` (with approximate section/line ranges) the 3 agents should inspect.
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
                    f"Cycle {cycle} starting ({cycle_strategy_used}) "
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

            if cycle_strategy_used == "tournament":
                drafts_block = json.dumps(explorer_outputs, indent=2)
                referee_mode_instructions = f"""TOURNAMENT JUDGE MODE (3 INDEPENDENT ANGLES)
You have 3 competing drafts attacking `{node_title}`:
{drafts_block}

YOUR JUDGING PROCEDURE
1. Read {charter_read_desc}, `{state_path}`, ALL THREE draft files listed above, and ONLY the exact referenced definitions/theorems needed to verify them.
2. Compare all three ruthlessly:
   - Did the **Skeptic** break the claim or expose a sharp counterexample / necessary hypothesis? (A verified counterexample beats a flawed proof immediately!)
   - Did the **Conceptual/Literature Reframer** discover an organizing notion (intuitive/spatial OR an established literature concept) or weaken hypotheses dramatically?
   - Did the **Direct Builder** supply a rock-solid proof that can be stated cleanly in the Reframer's organizing concept?
3. Synthesize or select ONLY the **single sharpest winning result** and write ONE clean, self-contained final note (<= 250 lines, zero `\\label{{}}` tags, no hype-naming) to `{notes_dir}/{today}_cycle-{cycle}_<short-slug>.md`, including a concise `## Referee Verdict` section at the bottom — UNLESS all three angles yield `SLOP_DISCARD`, in which case write NO final note.
4. **MANDATORY CLEANUP:** Delete ALL THREE temporary draft files (`{", ".join(draft_paths_to_clean)}`) so zero draft litter remains!
5. Set `winning_angle` to `"direct"`, `"skeptic"`, `"concept"`, `"hybrid"`, or `"none_discarded"`, and `kept_note_path` to the final kept note path (or `""` if discarded).
"""
            else:
                single = explorer_outputs[0]
                referee_mode_instructions = f"""SINGLE-EXPLORER AUDIT MODE (WITH INLINE MINOR-ERRATA REPAIR)
Explorer output:
{json.dumps(single, indent=2)}

YOUR AUDITING PROCEDURE
1. Read {charter_read_desc}, `{state_path}`, `{single['note_path']}`, and ONLY the specific referenced definitions/theorems needed to verify the claims.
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
   - Audit every step line-by-line for hidden hypotheses, unverified naturality/coherence, overstated theorem citations, and unflagged Choice/LEM/spatiality/sobriety/completeness/commutativity assumptions.
   - Stress-test on extreme/trivial toy cases (empty/terminal locale, 2-element Boolean algebra, Sierpinski space, finite posets, $M_2(\\mathbb{{C}})$). {PYTHON_RULES}
2. **Conceptual Clarity, Tangent Check & Anti-Slop Axis (`CRISP` | `NEEDS_RECAST` | `SLOP_DISCARD`):**
   - **2-Sentence Plain-English Test (STRICT!):** Concise internal shorthand/taxonomies inside the working note are fine if they genuinely help organize the math, BUT before awarding `CRISP`, verify that the main theorem and organizing concept can be stated cleanly in **two plain sentences** to a working mathematician without hiding behind private acronyms or filler taxonomy.
   - **Self-Invented Side-Quest / Tangent & Anti-Overselling Check:** Would the human researcher immediately recognize *why* this is being studied for the Charter's core goals, or did the cycle drift into an unmotivated technical tangent? Also flag and strip any attempt to oversell a standard literature dictionary or tautological corollary as a "new result" (keep tone candid, not cheerleading).
   - `CRISP`: Passes both tests; genuinely advances the Charter's conceptual understanding with lean machinery.
   - `NEEDS_RECAST`: Technically true/promising, but the underlying characterization is quantifier soup, over-heavy machinery, or lacks a clean organizing concept — MUST be recast before building on top.
   - `SLOP_DISCARD`: Unmotivated tangent, heavy machinery for negligible payoff, or trivial spatial-to-localic relabeling with nothing new.
3. **Mandatory Extra Checks:**
   - **Weakest-hypotheses check:** Can any hypothesis or algebraic/categorical structure be weakened or dropped?
   - **Literature organizing-notion check & caching:** {LIT_RULES} Cache any key newly found papers from the drafts into `references/LITERATURE.md` (and save selective core open-access PDFs < 15 MB if helpful). Check whether technical conditions secretly coincide with an established literature concept.
   - **Carbon escalation check:** Set `escalate_to_carbon: true` ONLY for genuinely tough, blocking proof bottlenecks or deep conceptual cruxes where Gemini 4 Carbon (High) would add major value (and NOT for a node already escalated earlier), with a crisp `carbon_prompt_brief` (<= 8 lines, plain English, zero `\\label{{}}`s).
   - **Plain-English `chat_update` (MANDATORY — 3-4 sentences for the user's live chat feed!):**
     Write a self-contained, plain-English update structured as:
     **(1) What question from the project this cycle tackled**, **(2) What idea or concept (defined in plain words — NO undefined local symbols, axiom codes like `(A2)` or `(R)`, or private acronyms!) was used**, and **(3) What was verified, broken, or left open — and why it matters for the project.**

STATE & GIT RATCHET ON `main` (STRICTLY SCOPED TO THIS TRACK)
1. {NAMING_RULES}
2. Append ONE tab-separated row to `{results_path}` (`date\\tcycle\\tnode\\trigor\\tclarity\\tnote_file\\ttakeaway`).
3. Update `{state_path}` (STRICTLY <= 250 lines by unifying/pruning superseded details; NEVER edit `.tex` files or other tracks' files; do NOT read or edit `CONCEPT_GUIDE.md` or `IDEA_BACKLOG.md`).
4. Git ratchet on `main` (if git repo):
   - Stage and commit **ONLY** explicit paths belonging to this track ({git_scope_desc}): `git add -- <explicit_files>` and `git commit -m "{commit_msg_prefix}: <short node> [<rigor>/<clarity>]" -- <explicit_files>`.
   - NEVER use `git add -A` or `git add .`. NEVER stage `.tex`, locally built `.pdf`, LaTeX aux files, `_draft_cycle-*`, or `.running.lock`.
   - Retry up to 3 times (2-3s pause) if `.git/index.lock` is busy. NEVER push.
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

            for dp in draft_paths_to_clean:
                try:
                    Path(dp).unlink(missing_ok=True)
                except Exception:
                    pass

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
                meta_prompt = f"""You are the **Meta-Strategist** zooming out at a checkpoint (every ~{meta_interval_cycles} cycles / ~{meta_interval_minutes / 60.0:.1f}h) during an autonomous pure-mathematics session (track: `{track_label}`).
Your job is to prevent strategic drift, tangent sprawl, and diminishing-return "math slop", check the literature for fresh conceptual leads, inspect `{backlog_path}` for timely deferred ideas, and decide whether to summon Gemini 4 Carbon (High) on a persistent impasse.

SESSION STATUS
- Remaining session time: {remaining_after_min:.1f}m
- Carbon High auto-escalations remaining: {carbon_budget_remaining}
- Original user direction/agenda: {direction}
- Current active mode: {active_mode}
- Current active direction: {active_direction}
- Cycles completed so far: {cycle}
{already_escalated_block}

RECENT CYCLES
{json.dumps(cycle_history[-6:], indent=2)}

TASK
1. Read {charter_read_desc}, `{state_path}`, the tail of `{results_path}`, and `{backlog_path}` (if it exists). Do NOT read `CONCEPT_GUIDE.md` or edit `.tex` files.
2. **Literature inspiration & positioning check:** {LIT_RULES} Check whether recent concepts, gaps, or technical conditions connect to established theorems or important organizing notions in the literature.
3. Critically evaluate macro-progress:
   - `PRODUCTIVE`: Genuine conceptual progress aligned with the Charter; continue (refining focus or weaving in a sharp literature lead).
   - `PIVOT_RECOMMENDED`: We saturated the current sub-question, wandered into a technical tangent, or hit a stubborn crux — pivot cleanly to the next highest-leverage item in the user's agenda, `{backlog_path}`, or a literature-grounded angle (or switch to `deepen` on a `NEEDS_RECAST` node, or `explore` for a fresh bridge). Valid modes are ONLY `balanced`, `explore`, or `deepen`.
   - `STOP_EARLY`: Every productive autonomous avenue in the user's direction is complete or genuinely gated on a human conceptual decision.
4. **Carbon High escalation check:** If a deep conceptual impasse or stubborn proof bottleneck has persisted across cycles (and was NOT already escalated earlier) AND `carbon_budget_remaining > 0`, set `escalate_to_carbon: true` with a crisp `carbon_node_name` and self-contained `carbon_prompt_brief` (<= 8 lines, plain English, zero `\\label{{}}`s).
5. Write `plain_english_summary` (2-3 plain-English sentences explaining your steering decision for the user's chat update — zero undefined local codes/acronyms!).
6. Do NOT overwrite `{brief_path}` mid-run. If you updated `references/LITERATURE.md` (or saved an open-access PDF), commit ONLY those explicit `references/` paths cleanly on `main`.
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
                    meta_history.append(
                        {
                            "at_cycle": cycle,
                            **meta_res,
                        }
                    )
                    log(
                        f"Meta-Strategist verdict={meta_res['health_assessment']} "
                        f"| next_mode={meta_res['updated_mode']} "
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
            # so parent posts a crisp 3-line chat update and immediately launches next cycle!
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
                f"(remaining={payload['remaining_minutes']}m)"
            )
            print(json.dumps(payload, indent=2))

        else:
            # Final Phase: Fresh-Context Synthesizer -> Plain-English SESSION_BRIEF.md + IDEA_BACKLOG.md
            phase(f"Final Synthesis: Session Brief & Idea Backlog ({track_label})")
            archived_brief_rel = f"{briefs_dir}/{session_stamp}_brief.md"
            track_hint = f" (track: {track})" if track else ""

            synth_prompt = f"""You are the **Session Synthesizer** writing the final end-of-session brief and updating `{backlog_path}` for the researcher.
You have a fresh context window.

SESSION METADATA
- Date: {today} | Track: {track_label} | Strategy: {strategy}
- Brief path: `{brief_path}` | Archived copy: `{archived_brief_rel}`
- Idea backlog path: `{backlog_path}`
- Starting mode: {mode} | Ending mode: {active_mode}
- Original direction: {direction}
- Stop reason: {stop_reason or "time_budget_reached"}
- Session starting commit SHA: {start_sha} | Ending commit SHA: {end_sha}
- Highest cycle completed: {cycle}
- Nodes escalated to Carbon High during session: {json.dumps(already_escalated_nodes)}
- Paywalled / unavailable PDFs requested during session: {json.dumps(requested_pdfs)}

FINAL HANDOFF CONTEXT (if any)
{start_context or "None."}

META-STRATEGIST LOG
{json.dumps(meta_history, indent=2) if meta_history else "None."}

RECENT CYCLE LOG
{json.dumps(cycle_history[-10:], indent=2)}

TASK 1 — WRITE A LUCID, SELF-CONTAINED, PLAIN-ENGLISH `{brief_path}` (<= 160 LINES!)
1. Read {charter_read_desc}, `{state_path}`, the tail of `{results_path}`, `{backlog_path}` (if it exists), and `references/LITERATURE.md` (if it exists). If git is available and `{start_sha}` != `"untracked"`, inspect `git diff --stat {start_sha}..HEAD{git_diff_scope}`.
2. **CRITICAL READABILITY RULES (DO NOT VIOLATE):**
   - **NO dense telegraphic symbol dumps!** Prefer **2-4 lucid, self-contained paragraphs/stories** over cramped notation bullets.
   - **NO undefined local notation, axiom codes, or private acronyms!** Never drop `(A2)+(A4)`, `(R)`, `(O1*)`, `NTI`, `MGHD`, `OI`, or locally coined terms without explaining in plain mathematical English what they mean and *why* we care about them.
   - **Standard literature terminology with brief glosses:** Use standard names from the literature (never dramatic LLM nicknames) and give a 1-phrase conceptual explanation on first mention of specialized literature terms (e.g., *"Lorentzian metric spaces in the sense of Minguzzi–Suhr — spaces defined purely from time-separation without a background metric"*).
   - **No overselling & candid tone:** Never present a routine dictionary translation or immediate corollary of a known general theorem as a "new result"; clearly distinguish standard background from genuinely new content, and avoid exclamation-mark cheerleading.
   - **NEVER print raw LaTeX `\\label{{...}}` tags.** Use descriptive theorem/concept names + clickable markdown links to notes in `{notes_dir}/`.
   - **Strict mode names only:** In Next Session Options, ONLY recommend valid modes (`balanced`, `explore`, or `deepen`) and strategies (`tournament` or `standard`). Never invent mode names like `tighten`.
3. Required sections of `{brief_path}` (save an identical archive copy to `{archived_brief_rel}`):
   - **Header:** Date, track (`{track_label}`), strategy, mode, cycles completed, Carbon High escalations run, and `git diff {start_sha}..HEAD{git_diff_scope}`.
   - **1. What We Investigated & Why It Matters (Plain-English Narrative):** For each major thread (2-4 lucid blocks), explicitly walk through:
     - *The question:* What gap or problem from the project we were trying to answer.
     - *The idea (in plain words):* What concept or tool was used, intuitively defined.
     - *What it achieved (or broke) & role in the project:* What theorem/counterexample held up, what assumptions were weakened, and whether it belongs in the main story or is a side-branch.
   - **2. Referee-Verified Results & Counterexamples:** Strictly ONLY `VERIFIED` and `REFUTED` findings (including Carbon High results) with clickable links to their short notes.
   - **3. Open Gaps, `NEEDS_RECAST` Items & Remaining `[ESCALATE: CARBON]` Cruxes:** Clear plain-English statement of any unresolved bottlenecks or clunky characterizations needing recasting (with a self-contained problem brief if escalated to Carbon).
   - **4. Requested PDFs (Drop into `references/`)** *(omit section only if empty)*: Any paywalled/missing papers from this session or `references/LITERATURE.md` with exact citation, DOI/link, and why needed.
   - **5. Next Session Options (Ranked) + Quick-Queue Line:**
     - **Option A:** Plain-English title + 2-sentence explanation of what it aims to prove and why it matters *(mode: `balanced`/`explore`/`deepen` | strategy: `tournament`/`standard`)*
     - **Option B:** ...
     - **Option C:** ...
     - End with a 1-line copy-paste queue command using slash commands, e.g.:
       `Quick queue (no prompts): /mp-day Option A{track_hint}` or `/mp-overnight Option A{track_hint}`

TASK 2 — UPDATE `{backlog_path}` (SO GOOD UNCHOSEN IDEAS NEVER GET LOST!)
- Create `{backlog_path}` if missing.
- Add or update entries for Options `A`, `B`, `C` plus any promising side-ideas/generalizations noticed during this session (2-3 plain-English lines each: *What it is*, *Why it is interesting*, *Origin note*, tagged `[OPEN]`, `[IN-PROGRESS]`, `[DONE]`, or `[DROPPED]`). Mark any completed backlog items `[DONE]`. Keep entries deduplicated and clean.

TASK 3 — COMMIT CLEANLY ON `main`
- If git repo, stage and commit ONLY `{brief_path}`, `{archived_brief_rel}`, and `{backlog_path}` (plus `references/LITERATURE.md` if updated) using explicit paths (`git add -- ...` and `git commit -m "research({track_label}): session brief {today}" -- ...`). Retry up to 3x if `.git/index.lock` is busy. NEVER commit `.tex`, locally built `.pdf`, `_draft_cycle-*`, or `.running.lock`, and NEVER push.
"""

            try:
                synth_res = await agent(
                    synth_prompt,
                    schema=SYNTH_SCHEMA,
                    role=f"Session Synthesizer ({track_label})",
                )
                log(
                    f"Session complete | track={track_label} | brief={synth_res['brief_path']} "
                    f"| backlog_updated={synth_res['backlog_updated']} "
                    f"| headline={synth_res['headline']}"
                )
                print(
                    json.dumps(
                        {
                            "status": "completed",
                            "track": track_label,
                            "strategy": strategy,
                            "highest_cycle": cycle,
                            "meta_checkpoints": len(meta_history),
                            "stop_reason": stop_reason or "time_budget_reached",
                            "start_sha": start_sha,
                            "end_sha": end_sha,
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
