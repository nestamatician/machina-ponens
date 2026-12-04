"""Time-boxed, fresh-context pure-mathematics research workflow for Machina Ponens.

Runs via `run_workflow(ScriptPath=..., Args=...)`.
Args:
  duration_minutes (number): Wall-clock budget for this chunk (default: 240).
  mode (str): "balanced" | "explore" | "deepen" (default: "balanced").
  strategy (str): "tournament" | "standard" (default: "tournament").
    - "tournament": Target Picker -> 3 parallel Explorers (Direct Builder,
      Skeptic/Counterexample Hunter, Conceptual/Literature Reframer) ->
      Adversarial Referee Judge picks the sharpest winner & deletes drafts.
    - "standard": 1 Explorer -> 1 Adversarial Referee per cycle.
  direction (str): User's steer, option choice, or multi-item marathon agenda.
  track (str): Optional topic track slug (e.g., "global-hyperbolicity",
    "strassen"). Empty string uses the repo root layout (backward-compatible).
  start_context (str): Optional concise summary from an active chat or from a
    completed Carbon High swarm escalation before resuming.
  meta_interval_minutes (number): Elapsed wall-clock interval between automatic
    Meta-Strategist check-ins (default: 180 = 3 hours).
  meta_interval_cycles (int): Cycle interval between automatic Meta-Strategist
    check-ins (default: 3 cycles; whichever of cycles or minutes fires first).
  carbon_budget_remaining (int): Remaining automatic Gemini 4 Carbon (High)
    swarm escalations allowed in this session (default: 0 = flag only).
  already_escalated_nodes (list[str]): Nodes already sent to Carbon High in
    this session (prevents ping-pong re-escalation on the same impasse).
  cycle_offset (int): Starting cycle index when resuming after Carbon escalation.
  session_start_sha (str): Original session starting commit SHA across chunks.
  synthesize_only (bool): If True, skip cycles and write final SESSION_BRIEF.md.
  max_cycles (int): Optional upper cap on number of cycles in this chunk.
"""

from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
import time


# ---------------------------------------------------------------------------
# Parse inputs, track paths & session timing
# ---------------------------------------------------------------------------
duration_minutes = max(10.0, float(args.get("duration_minutes", 240)))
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
synthesize_only = bool(args.get("synthesize_only", False))
max_cycles = int(
    args.get("max_cycles", max(2, min(48, int(duration_minutes / 20) + 2)))
)

if track:
    track_label = track
    track_root = f"auto_notes/tracks/{track}"
    state_path = f"{track_root}/RESEARCH_STATE.md"
    results_path = f"{track_root}/RESULTS.tsv"
    brief_path = f"{track_root}/SESSION_BRIEF.md"
    notes_dir = f"{track_root}/notes"
    briefs_dir = f"{track_root}/briefs"
    git_scope_desc = f"`{track_root}`"
    git_diff_scope = f" -- {track_root}"
    commit_prefix = f"research({track}/cycle-{{cycle}})"
else:
    track_label = "root"
    track_root = "."
    state_path = "RESEARCH_STATE.md"
    results_path = "RESULTS.tsv"
    brief_path = "SESSION_BRIEF.md"
    notes_dir = "auto_notes"
    briefs_dir = "auto_notes/briefs"
    git_scope_desc = (
        "`RESEARCH_STATE.md`, `RESULTS.tsv`, `SESSION_BRIEF.md`, and "
        "top-level `auto_notes/*.md` + `auto_notes/briefs/` (NOT `auto_notes/tracks/`)"
    )
    git_diff_scope = ""
    commit_prefix = "research(cycle-{cycle})"

Path(notes_dir).mkdir(parents=True, exist_ok=True)
Path(briefs_dir).mkdir(parents=True, exist_ok=True)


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

start_time = time.time()
deadline = start_time + duration_minutes * 60.0
wrapup_reserve_min = min(20.0, max(5.0, duration_minutes * 0.12))
min_cycle_margin_min = wrapup_reserve_min + (
    5.0 if duration_minutes < 45.0 else 12.0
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

# ---------------------------------------------------------------------------
# JSON Schemas
# ---------------------------------------------------------------------------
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
        "escalate_to_carbon",
        "carbon_prompt_brief",
        "ratchet_action",
        "takeaway",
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
        "escalate_to_carbon": {"type": "boolean"},
        "carbon_node_name": {"type": "string"},
        "carbon_prompt_brief": {"type": "string"},
        "checkpoint_brief_written": {"type": "boolean"},
    },
    "required": [
        "health_assessment",
        "updated_mode",
        "updated_direction",
        "rationale",
        "escalate_to_carbon",
        "carbon_node_name",
        "carbon_prompt_brief",
        "checkpoint_brief_written",
    ],
}

SYNTH_SCHEMA = {
    "type": "object",
    "properties": {
        "brief_path": {"type": "string"},
        "archived_brief_path": {"type": "string"},
        "headline": {"type": "string"},
        "carbon_escalations_count": {"type": "integer"},
    },
    "required": [
        "brief_path",
        "archived_brief_path",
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
            "run a tiny throwaway Python script if finite counterexamples could "
            "falsify the conjecture quickly. If the claim resists breaking, explain "
            "precisely *which* hypotheses prevent counterexamples."
        ),
    },
    {
        "key": "concept",
        "role": "Conceptual & Literature Reframer",
        "draft_suffix": "angle-3_concept",
        "mission": (
            "CONCEPTUAL / LITERATURE REFRAMING ANGLE: Step back and search for a "
            "central organizing notion — either a crisp intuitive/spatial concept "
            "OR an established, important notion from the literature (use web "
            "search if helpful!) — that makes the target theorem transparent and "
            "inevitable. Check whether hypotheses can be weakened and verify "
            "genuine value-add over simpler or classical/spatial formulations."
        ),
    },
]

log(
    f"Starting research-cycle | track={track_label} | mode={mode} "
    f"| strategy={strategy} | budget={duration_minutes:.0f}m "
    f"| meta_every={meta_interval_cycles}c/{meta_interval_minutes:.0f}m "
    f"| carbon_budget={carbon_budget_remaining} | cycle_offset={cycle_offset} "
    f"| start_sha={start_sha} | synthesize_only={synthesize_only}"
)
log(f"Direction: {direction}")

active_mode = mode
active_direction = direction
cycle_history = []
meta_history = []
consecutive_errors = 0
stop_reason = "synthesize_only" if synthesize_only else "time_budget_reached"
local_cycle = 0
cycle = cycle_offset
last_meta_time = start_time
cycles_since_meta = 0
pending_carbon_escalation = None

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
- Date: {today}
- Track: {track_label}
- Track state file: `{state_path}`
- Track results ledger: `{results_path}`
- Track notes directory: `{notes_dir}/`
- Active mode: {active_mode}
- {MODE_GUIDANCE[active_mode]}
- Active direction: {active_direction}
- Original user direction/agenda: {direction}
- Time remaining in overall session: ~{max(0.0, remaining_min):.0f} minutes (do NOT pad time; close this cycle cleanly as soon as your chosen node finishes or stalls after 2-3 serious attempts).
{active_chat_block}
{already_escalated_block}
SIBLING TRACKS
{sibling_tracks_block}

RECENT CYCLES IN THIS CHUNK
{recent_history_block}

STRICT RULES
1. Read `PROJECT_CHARTER.md`, `{state_path}`, and the tail of `{results_path}` first (and consult sibling tracks' `RESEARCH_STATE.md` read-only if relevant).
2. NEVER read massive `.tex` files wholesale — use `PROJECT_CHARTER.md`'s File Map and targeted searches or small line ranges.
3. NEVER edit `.tex` manuscripts/drafts, and NEVER edit files belonging to other tracks. Write ONLY inside `{notes_dir}/`.
4. Do NOT start Lean 4 formalizations.
5. Classical mathematics is allowed by default unless `PROJECT_CHARTER.md` explicitly requires constructivity; always flag Choice, LEM, spatiality, completeness, or coherence assumptions explicitly.
6. NEVER output raw LaTeX `\\label{{...}}` tags anywhere in notes or summaries.
7. If testing a conjecture on finite frames, Heyting algebras, small posets, finite categories, or low-dimensional matrices can quickly catch a counterexample, you may run a tiny throwaway Python script (delete it afterward or save cleanly under `{notes_dir}/checks/`).
8. Choose ONE focused node (or a tight bundle of 2-3 closely linked small lemmas) — especially any `NEEDS_RECAST` item or the highest-leverage open gap aligned with the active direction.

MANDATORY NOTE FORMAT (write to `{notes_dir}/{today}_cycle-{cycle_num}_<short-slug>.md`, <= 250 lines)
Start with a crisp **Conceptual Gate** (max 8 lines):
- **Target node:** ...
- **Organizing concept:** What intuitive/spatial notion OR established literature concept makes this tick?
- **Genuine value-add:** What does this achieve beyond simpler or classical/spatial formulations? (If merely translating spatial topology into locales with zero change, abort and pivot!)
- **Machinery tax & minimal hypotheses:** Is every layer of abstraction earning its keep? What is the weakest natural setting?

Set `angle` to `"standard"`. Close cleanly as soon as the node reaches a solid result, a crisp counterexample/obstruction, or stalls after 2-3 genuinely distinct attempts (set `escalate_to_carbon: true` only for a genuine Carbon-level crux). Set `status` to `"session_complete"` or `"blocked_on_human"` ONLY if the entire user direction is decisively completed or blocked on human judgment.
"""


def build_angle_explorer_prompt(
    cycle_num: int,
    angle_cfg: dict,
    target_res: dict,
    remaining_min: float,
    active_chat_block: str,
) -> str:
    draft_path = f"{notes_dir}/_draft_cycle-{cycle_num}_{angle_cfg['draft_suffix']}.md"
    files_list = (
        "\n".join(f"- {f}" for f in target_res["relevant_files"])
        if target_res["relevant_files"]
        else "- Use PROJECT_CHARTER.md File Map as needed"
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
- Track state (READ-ONLY during tournament fan-out!): `{state_path}`
- Remaining session time: ~{max(0.0, remaining_min):.0f}m (do NOT pad; finish crisply once your angle yields a clear result, counterexample, reframing, or hits a real wall after 2-3 attempts).
{active_chat_block}
SIBLING TRACKS (READ-ONLY)
{sibling_tracks_block}

STRICT PARALLEL SAFETY RULES
1. Write ONLY to your dedicated draft file: `{draft_path}` (<= 220 lines).
2. Do NOT edit `{state_path}`, `{results_path}`, `{brief_path}`, any `.tex` file, or any other draft file — and do NOT run `git add` or `git commit`! (The Referee Judge handles state updates and git commits after comparing all 3 drafts.)
3. NEVER read massive `.tex` files wholesale, NEVER start Lean formalizations, and NEVER print raw `\\label{{...}}` tags.
4. Classical mathematics is allowed by default unless `PROJECT_CHARTER.md` explicitly requires constructivity; flag Choice, LEM, spatiality, completeness, or coherence explicitly.
5. Start `{draft_path}` with a 6-line **Conceptual Gate** (Organizing concept [intuitive/spatial or literature], Genuine value-add, Machinery tax & minimal hypotheses), then give your sharpest mathematical development for this angle.
6. Set `angle` to `"{angle_cfg['key']}"` and `note_path` to `"{draft_path}"`.
"""


# ---------------------------------------------------------------------------
# Main Research Loop
# ---------------------------------------------------------------------------
while not synthesize_only:
    local_cycle += 1
    cycle = cycle_offset + local_cycle
    elapsed_min = (time.time() - start_time) / 60.0
    remaining_min = (deadline - time.time()) / 60.0

    if local_cycle > 1 and remaining_min < min_cycle_margin_min:
        stop_reason = (
            f"time_budget_reached ({remaining_min:.1f}m left, reserving wrap-up)"
        )
        log(f"Stopping loop before Cycle {cycle}: {stop_reason}")
        break

    if local_cycle > max_cycles:
        stop_reason = f"max_cycles_reached ({max_cycles})"
        log(f"Stopping loop: {stop_reason}")
        break

    recent_history_block = (
        json.dumps(cycle_history[-4:], indent=2)
        if cycle_history
        else "None yet in this chunk."
    )
    active_chat_block = (
        f"\nHandoff context from active chat / prior Carbon specialist:\n{start_context}\n"
        if start_context and local_cycle == 1
        else ""
    )

    # -----------------------------------------------------------------------
    # Step A: Exploration (Tournament 3-Way Parallel OR Standard Single)
    # -----------------------------------------------------------------------
    cycle_strategy_used = strategy
    explorer_outputs = []
    draft_paths_to_clean = []

    if strategy == "tournament":
        phase(f"Cycle {cycle}: Target Selection ({track_label})")
        log(
            f"Cycle {cycle} starting (tournament) | elapsed={elapsed_min:.1f}m "
            f"| remaining={max(0.0, remaining_min):.1f}m"
        )
        picker_prompt = f"""You are the **Cycle Target Picker** for Cycle {cycle} (track: `{track_label}`, mode: `{active_mode}`).
Your job is fast and surgical: pick ONE crisp mathematical node/question that 3 parallel mathematicians (Direct Builder, Skeptic/Counterexample Hunter, Conceptual/Literature Reframer) will attack simultaneously.

INPUTS
- Active direction: {active_direction}
- Original user direction/agenda: {direction}
- Mode guidance: {MODE_GUIDANCE[active_mode]}
{active_chat_block}
{already_escalated_block}
SIBLING TRACKS (READ-ONLY)
{sibling_tracks_block}

RECENT CYCLES IN THIS CHUNK
{recent_history_block}

TASK
1. Read `PROJECT_CHARTER.md`, `{state_path}`, and the tail of `{results_path}` (DO NOT read large `.tex` files wholesale and DO NOT edit any files).
2. Choose ONE high-leverage target node — prioritizing:
   - Any `NEEDS_RECAST` node that needs a clean organizing concept (intuitive/spatial or from the literature), OR
   - The highest-value open proof gap, conjecture, or conceptual question matching `{active_direction}`.
3. Write a crisp, self-contained `problem_statement` (5-12 lines, zero `\\label{{}}` tags) with exact notation and list the 1-3 specific `relevant_files` (with approximate section names/line ranges if known) that the 3 parallel agents should consult.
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
            if consecutive_errors >= 2:
                stop_reason = "two_consecutive_errors"
                break
            continue

        if target_res["stop_session"]:
            stop_reason = f"target_picker_stop ({target_res['stop_reason_note']})"
            log(f"Ending loop cleanly before fan-out: {stop_reason}")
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
                        cycle, a, target_res, remaining_min, active_chat_block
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
            f"Cycle {cycle} starting ({cycle_strategy_used}) | elapsed={elapsed_min:.1f}m "
            f"| remaining={max(0.0, remaining_min):.1f}m"
        )
        try:
            single_res = await agent(
                build_standard_explorer_prompt(
                    cycle, remaining_min, recent_history_block, active_chat_block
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
            if consecutive_errors >= 2:
                stop_reason = "two_consecutive_errors"
                break
            continue

    # -----------------------------------------------------------------------
    # Step B: Fresh-Context Adversarial Referee / Judge & Track-Scoped Ratchet
    # -----------------------------------------------------------------------
    phase(f"Cycle {cycle}: Adversarial Referee & Ratchet ({track_label})")
    commit_msg_prefix = commit_prefix.format(cycle=cycle)
    node_title = explorer_outputs[0]["node_name"]

    if cycle_strategy_used == "tournament":
        drafts_block = json.dumps(explorer_outputs, indent=2)
        referee_mode_instructions = f"""TOURNAMENT JUDGE MODE (3 INDEPENDENT ANGLES)
You have 3 competing drafts attacking `{node_title}`:
{drafts_block}

YOUR JUDGING PROCEDURE
1. Read `PROJECT_CHARTER.md`, `{state_path}`, ALL THREE draft files listed above, and ONLY the exact referenced definitions/theorems needed to verify them.
2. Compare all three ruthlessly:
   - Did the **Skeptic** break the claim or find a sharp counterexample / necessary hypothesis? (A verified counterexample beats a flawed proof immediately!)
   - Did the **Conceptual/Literature Reframer** discover an organizing notion (intuitive/spatial OR an established notion from the literature) or weaken hypotheses dramatically?
   - Did the **Direct Builder** supply a rock-solid proof that can be stated cleanly in the Reframer's organizing concept?
3. Synthesize or select ONLY the **single sharpest winning result** and write ONE clean, self-contained final note (<= 250 lines, zero `\\label{{}}` tags) to `{notes_dir}/{today}_cycle-{cycle}_<short-slug>.md`, including a concise `## Referee Verdict` section at the bottom — UNLESS all three angles yield `SLOP_DISCARD`, in which case write NO final note.
4. **MANDATORY CLEANUP:** Delete ALL THREE temporary draft files (`{", ".join(draft_paths_to_clean)}`) so zero draft litter remains in the repo!
5. Set `winning_angle` to `"direct"`, `"skeptic"`, `"concept"`, `"hybrid"`, or `"none_discarded"`, and `kept_note_path` to the final kept note path (or `""` if discarded).
"""
    else:
        single = explorer_outputs[0]
        referee_mode_instructions = f"""SINGLE-EXPLORER AUDIT MODE
Explorer output:
{json.dumps(single, indent=2)}

YOUR AUDITING PROCEDURE
1. Read `PROJECT_CHARTER.md`, `{state_path}`, `{single['note_path']}`, and ONLY the specific referenced definitions/theorems needed to verify the claims.
2. If `clarity_verdict == "SLOP_DISCARD"`: delete `{single['note_path']}` and set `kept_note_path = ""`.
3. Otherwise: append a concise `## Referee Verdict` section at the bottom of `{single['note_path']}` and set `kept_note_path = "{single['note_path']}"`.
4. Set `winning_angle` to `"standard"` (or `"none_discarded"`).
"""

    referee_prompt = f"""You are the **Adversarial Referee, Judge & State Ratchet** for Cycle {cycle} (track: `{track_label}`).
You have a completely fresh context window and ZERO loyalty to the Explorer(s). Protect the researcher from both subtle proof gaps AND "math slop" (technically true but ugly, unmotivated characterizations).

{referee_mode_instructions}

{already_escalated_block}
SIBLING TRACKS (READ-ONLY)
{sibling_tracks_block}

TWO-AXIS AUDIT (MANDATORY)
1. **Rigor Axis (`VERIFIED` | `GAP` | `REFUTED`):**
   - Audit every step line-by-line for hidden hypotheses, unverified naturality/coherence, overstated theorem citations, and unflagged Choice/LEM/spatiality/sobriety/completeness/commutativity assumptions.
   - Stress-test on extreme/trivial toy cases (empty/terminal locale, 2-element Boolean algebra, Sierpinski space, finite posets, $M_2(\\mathbb{{C}})$). Run a quick throwaway Python script if helpful.
2. **Conceptual Clarity & Anti-Slop Axis (`CRISP` | `NEEDS_RECAST` | `SLOP_DISCARD`):**
   - `CRISP`: Well-motivated by an intuitive/spatial or literature organizing notion; machinery earns its keep; genuinely advances understanding.
   - `NEEDS_RECAST`: Technically true/promising, but stated as ugly quantifier soup or over-heavy machinery — needs a better organizing concept before building anything on top.
   - `SLOP_DISCARD`: Unmotivated technical sprawl, heavy machinery for negligible payoff, or trivial point-set-to-locale relabeling with nothing new.
3. **Mandatory Extra Checks:**
   - **Weakest-hypotheses check:** Can any hypothesis or algebraic/categorical structure be weakened or dropped?
   - **Literature organizing-notion check:** Does this technical condition secretly coincide with an established, important concept in the literature (e.g., $T_0$-ordered spaces, sobriety, stably compact locales)? Use web search if helpful.
   - **Carbon escalation check:** Set `escalate_to_carbon: true` ONLY for genuinely tough proof bottlenecks or deep conceptual cruxes where Gemini 4 Carbon (High) would add major value (and NOT for a node already escalated to Carbon earlier in this session), and provide a tight self-contained `carbon_prompt_brief` (<= 8 lines, zero `\\label{{}}`s).

STATE & GIT RATCHET ON `main` (STRICTLY SCOPED TO THIS TRACK)
1. Append ONE tab-separated row to `{results_path}` with columns:
   `date\\tcycle\\tnode\\trigor\\tclarity\\tnote_file\\ttakeaway`
   (Record discarded/refuted outcomes too so later cycles never repeat them!)
2. Update `{state_path}`:
   - Update Dependency Blueprint status tags (`[VERIFIED]`, `[GAP: ...]`, `[NEEDS_RECAST]`, `[REFUTED]`, `[ESCALATE: CARBON]`).
   - Keep `{state_path}` STRICTLY <= 250 lines by unifying/pruning superseded details.
   - NEVER edit `.tex` files and NEVER edit other tracks' files.
3. Git ratchet on `main` (if this workspace is a git repo):
   - Stage and commit **ONLY** this track's files ({git_scope_desc}) using explicit paths (`git add -- <explicit_files>` and `git commit -m "{commit_msg_prefix}: <short node> [<rigor>/<clarity>]" -- <explicit_files>`).
   - Confirm no `_draft_cycle-*` files remain untracked or staged.
   - NEVER use `git add -A` or `git add .`. NEVER stage `.tex`, locally built `.pdf`, or LaTeX aux files.
   - If `git` fails due to a transient `.git/index.lock`, wait 2-3 seconds and retry up to 3 times.
   - Do NOT push and do NOT force-push.
"""

    try:
        referee_res = await agent(
            referee_prompt,
            schema=REFEREE_SCHEMA,
            role=f"Cycle {cycle} Adversarial Referee ({track_label})",
        )
        consecutive_errors = 0
        cycles_since_meta += 1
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
        if consecutive_errors >= 2:
            stop_reason = "two_consecutive_errors"
            break
        continue

    for dp in draft_paths_to_clean:
        try:
            Path(dp).unlink(missing_ok=True)
        except Exception:
            pass

    any_carbon = any(o["escalate_to_carbon"] for o in explorer_outputs) or bool(
        referee_res["escalate_to_carbon"]
    )
    carbon_brief = referee_res["carbon_prompt_brief"] or next(
        (o["escalation_reason"] for o in explorer_outputs if o["escalation_reason"]),
        "",
    )
    cycle_history.append(
        {
            "cycle": cycle,
            "strategy": cycle_strategy_used,
            "mode": active_mode,
            "node": node_title,
            "winning_angle": referee_res["winning_angle"],
            "note_path": referee_res["kept_note_path"],
            "rigor_verdict": referee_res["rigor_verdict"],
            "clarity_verdict": referee_res["clarity_verdict"],
            "weakened_hypotheses_note": referee_res["weakened_hypotheses_note"],
            "literature_notion_check": referee_res["literature_notion_check"],
            "gaps_or_counterexamples": referee_res["gaps_or_counterexamples"],
            "escalate_to_carbon": any_carbon,
            "carbon_prompt_brief": carbon_brief,
            "ratchet_action": referee_res["ratchet_action"],
            "takeaway": referee_res["takeaway"],
        }
    )

    # Check if we should pause cleanly to hand a Referee-flagged crux to Carbon High
    remaining_after_min = (deadline - time.time()) / 60.0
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
            f"Pausing cleanly for automatic Carbon High escalation on '{node_title}' "
            f"(remaining={remaining_after_min:.1f}m, carbon_budget={carbon_budget_remaining})"
        )
        break

    if any(
        o["status"] in ("session_complete", "blocked_on_human")
        for o in explorer_outputs
    ):
        stop_reason = "explorer_completed_or_blocked"
        log(f"Ending loop early: {stop_reason}")
        break

    if referee_res["should_stop_session"]:
        stop_reason = "referee_requested_stop"
        log(f"Ending loop early: {stop_reason}")
        break

    # -----------------------------------------------------------------------
    # Step C: Periodic Meta-Strategist (every 3 cycles OR every ~3h elapsed)
    # -----------------------------------------------------------------------
    since_meta_min = (time.time() - last_meta_time) / 60.0
    due_by_cycles = cycles_since_meta >= meta_interval_cycles
    due_by_time = since_meta_min >= meta_interval_minutes and cycles_since_meta >= 2
    if (due_by_cycles or due_by_time) and remaining_after_min >= max(
        wrapup_reserve_min + 35.0, 50.0
    ):
        phase(
            f"Meta-Strategist Checkpoint (cycle {cycle}, "
            f"{(time.time() - start_time) / 3600.0:.1f}h elapsed)"
        )
        log(
            f"Running Meta-Strategist after {cycles_since_meta} cycles / "
            f"{since_meta_min:.1f}m (remaining={remaining_after_min:.1f}m)"
        )
        meta_prompt = f"""You are the **Meta-Strategist** zooming out at a checkpoint (every ~{meta_interval_cycles} cycles / ~{meta_interval_minutes / 60.0:.1f}h) during an autonomous pure-mathematics session (track: `{track_label}`).
Your job is to prevent strategic drift, spinning, and diminishing-return "math slop", check literature for fresh leads, decide whether to summon Gemini 4 Carbon (High) on a persistent conceptual impasse, and save a checkpoint `{brief_path}`.

SESSION STATUS
- Elapsed in chunk: {(time.time() - start_time) / 60.0:.1f}m | Remaining: {remaining_after_min:.1f}m
- Carbon High auto-escalations remaining: {carbon_budget_remaining}
- Original user direction/agenda: {direction}
- Current active mode: {active_mode}
- Current active direction: {active_direction}
- Cycles completed in chunk: {len(cycle_history)}
{already_escalated_block}

RECENT CYCLES
{json.dumps(cycle_history[-6:], indent=2)}

TASK
1. Read `PROJECT_CHARTER.md`, `{state_path}`, and the tail of `{results_path}`.
2. **Literature inspiration & positioning check:** Use web search (and consult titles/notes in `references/` if relevant) to check whether the concepts, gaps, or technical conditions from recent cycles connect to established theorems, important organizing notions, or related papers in the literature — both to spark high-payoff next directions and to avoid reinventing known results.
3. Critically evaluate macro-progress:
   - `PRODUCTIVE`: Good conceptual progress; continue along the current direction (refining focus or weaving in a sharp literature lead as needed).
   - `PIVOT_RECOMMENDED`: We have saturated the current sub-question, hit a stubborn crux, or started producing peripheral corollaries — pivot cleanly to the next highest-leverage item in the user's agenda / `PROJECT_CHARTER.md` or a promising literature-grounded angle (or switch to `deepen` on a `NEEDS_RECAST` node, or `explore` for a fresh conceptual bridge).
   - `STOP_EARLY`: Every productive autonomous avenue in the user's direction is either complete or genuinely gated on a human conceptual decision; continuing would only create slop.
4. **Carbon High escalation check:** If a deep conceptual impasse or stubborn `NEEDS_RECAST` / proof bottleneck has persisted across cycles (and was NOT already escalated earlier) AND `carbon_budget_remaining > 0`, you may set `escalate_to_carbon: true` with a sharp `carbon_node_name` and self-contained `carbon_prompt_brief` (<= 8 lines, zero `\\label{{}}`s). Otherwise set `escalate_to_carbon: false`.
5. Also write an updated **Checkpoint `{brief_path}`** (<= 100 lines, zero `\\label{{}}` tags, clearly marked `[CHECKPOINT - IN PROGRESS]`, covering Conceptual Progress, Verified Results, Open Gaps / `[ESCALATE: CARBON]`, literature leads found, and current pivot plan) and commit ONLY `{brief_path}` on `main` using explicit path staging (retry `.git/index.lock` up to 3x, never push).
"""
        try:
            meta_res = await agent(
                meta_prompt,
                schema=META_SCHEMA,
                role=f"Meta-Strategist Checkpoint ({track_label})",
            )
            last_meta_time = time.time()
            cycles_since_meta = 0
            meta_history.append(
                {
                    "at_cycle": cycle,
                    "elapsed_min": round((time.time() - start_time) / 60.0, 1),
                    **meta_res,
                }
            )
            log(
                f"Meta-Strategist verdict={meta_res['health_assessment']} "
                f"| next_mode={meta_res['updated_mode']} "
                f"| carbon={meta_res['escalate_to_carbon']} "
                f"| rationale={meta_res['rationale']}"
            )
            if meta_res["health_assessment"] == "STOP_EARLY":
                stop_reason = f"meta_strategist_stop_early ({meta_res['rationale']})"
                log(f"Stopping session cleanly: {stop_reason}")
                break
            active_mode = meta_res["updated_mode"]
            active_direction = meta_res["updated_direction"]

            meta_node = meta_res["carbon_node_name"].strip() or "Meta-Strategist Conceptual Crux"
            if (
                carbon_budget_remaining > 0
                and meta_res["escalate_to_carbon"]
                and meta_res["carbon_prompt_brief"].strip()
                and meta_node.lower() not in already_escalated_lower
                and (deadline - time.time()) / 60.0 >= max(wrapup_reserve_min + 20.0, 30.0)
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
            last_meta_time = time.time()
            cycles_since_meta = 0


# ---------------------------------------------------------------------------
# Handback: Either Pause Cleanly for Carbon High OR Write Final SESSION_BRIEF
# ---------------------------------------------------------------------------
total_elapsed_min = (time.time() - start_time) / 60.0
remaining_final_min = max(0.0, (deadline - time.time()) / 60.0)
end_sha = get_git_head()

if pending_carbon_escalation is not None:
    payload = {
        "status": "pause_for_carbon",
        "track": track_label,
        "strategy": strategy,
        "active_mode": active_mode,
        "active_direction": active_direction,
        "elapsed_minutes": round(total_elapsed_min, 1),
        "remaining_minutes": round(remaining_final_min, 1),
        "cycles_run_in_chunk": len(cycle_history),
        "next_cycle_offset": cycle,
        "session_start_sha": start_sha,
        "end_sha": end_sha,
        "carbon_budget_remaining": carbon_budget_remaining,
        "already_escalated_nodes": already_escalated_nodes
        + [pending_carbon_escalation["node_name"]],
        "carbon_escalation": pending_carbon_escalation,
    }
    log(
        f"Chunk paused for Carbon High escalation on '{pending_carbon_escalation['node_name']}' "
        f"| remaining_minutes={payload['remaining_minutes']}"
    )
    print(json.dumps(payload, indent=2))
else:
    phase(f"Final Synthesis: Session Brief ({track_label})")
    archived_brief_rel = f"{briefs_dir}/{session_stamp}_brief.md"

    synth_prompt = f"""You are the **Session Synthesizer** writing the final, concise end-of-session brief for the researcher.
You have a fresh context window.

SESSION METADATA
- Date: {today}
- Track: {track_label}
- Strategy: {strategy}
- Brief path: `{brief_path}`
- Archived brief path: `{archived_brief_rel}`
- Starting mode: {mode} | Ending mode: {active_mode}
- Original direction: {direction}
- Elapsed time in final chunk: {total_elapsed_min:.1f} minutes (chunk budget: {duration_minutes:.0f} minutes)
- Stop reason: {stop_reason}
- Session starting commit SHA: {start_sha}
- Ending commit SHA: {end_sha}
- Cycles completed in final chunk: {len(cycle_history)} (highest cycle number: {cycle})
- Meta-Strategist checkpoints in final chunk: {len(meta_history)}
- Nodes escalated to Carbon High during session: {json.dumps(already_escalated_nodes)}

FINAL HANDOFF CONTEXT (if any)
{start_context or "None."}

META-STRATEGIST LOG
{json.dumps(meta_history, indent=2) if meta_history else "None in this chunk."}

CYCLE LOG
{json.dumps(cycle_history, indent=2)}

TASK
1. Read `{state_path}` and the tail of `{results_path}`. If git is available and `{start_sha}` != `"untracked"`, inspect `git diff --stat {start_sha}..HEAD{git_diff_scope}` (never dump giant diffs).
2. Write the FINAL `{brief_path}` (STRICTLY <= 100 lines! Remove any `[CHECKPOINT]` marker) AND save an identical archive copy to `{archived_brief_rel}`.
3. Formatting rules:
   - NEVER use raw LaTeX `\\label{{...}}` tags.
   - Use descriptive theorem/concept names and clickable markdown links to files in `{notes_dir}/`.
   - Lead with high-level conceptual intuition.
4. Required structure of `{brief_path}`:
   - **Header:** Date, track (`{track_label}`), strategy (`{strategy}`), mode, cycles run, any Carbon High escalations run, and one-line git diff command (`git diff {start_sha}..HEAD{git_diff_scope}` if tracked).
   - **1. Conceptual Progress & Organizing Notions:** What intuition sharpened, what organizing notion (new or from the literature) emerged, and what assumptions were weakened or challenged.
   - **2. Referee-Verified Results & Counterexamples:** Strictly ONLY `VERIFIED` and `REFUTED` (counterexample) findings (including any Carbon High breakthroughs), with links to their short notes. Never smuggle unverified claims here.
   - **3. Open Gaps & `NEEDS_RECAST` Items:** Exact bottlenecks or clunky characterizations needing conceptual recasting.
   - **4. Remaining `[ESCALATE: CARBON]` Cruxes (only if any unresolved):** For each genuinely hard crux still open, include a compact self-contained problem statement so the researcher can hand it straight to Gemini 4 Carbon (High).
   - **5. Next Session Options (Ranked):**
     - **Option A:** ... *(recommended mode + strategy + 1-line rationale)*
     - **Option B:** ... *(recommended mode + strategy + 1-line rationale)*
     - **Option C:** ... *(recommended mode + strategy + 1-line rationale)*
5. If this is a git repo, commit ONLY `{brief_path}` and `{archived_brief_rel}` cleanly on `main` using explicit file paths (`git add -- "{brief_path}" "{archived_brief_rel}"` and `git commit -m "research({track_label}): session brief {today}" -- "{brief_path}" "{archived_brief_rel}"`). Retry up to 3 times with a 2-3s pause if `.git/index.lock` is temporarily busy. Never commit `.tex` or locally compiled `.pdf` files, and never push.
"""

    try:
        synth_res = await agent(
            synth_prompt,
            schema=SYNTH_SCHEMA,
            role=f"Session Synthesizer ({track_label})",
        )
        log(
            f"Session complete | track={track_label} | strategy={strategy} "
            f"| brief={synth_res['brief_path']} "
            f"| carbon_escalations={synth_res['carbon_escalations_count']} "
            f"| headline={synth_res['headline']}"
        )
        print(
            json.dumps(
                {
                    "status": "completed",
                    "track": track_label,
                    "strategy": strategy,
                    "elapsed_minutes": round(total_elapsed_min, 1),
                    "cycles_run": len(cycle_history),
                    "highest_cycle": cycle,
                    "meta_checkpoints": len(meta_history),
                    "stop_reason": stop_reason,
                    "start_sha": start_sha,
                    "end_sha": end_sha,
                    "brief_path": synth_res["brief_path"],
                    "archived_brief_path": synth_res["archived_brief_path"],
                    "headline": synth_res["headline"],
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
                    "elapsed_minutes": round(total_elapsed_min, 1),
                    "cycles_run": len(cycle_history),
                    "stop_reason": stop_reason,
                    "start_sha": start_sha,
                    "end_sha": end_sha,
                    "error": str(exc),
                },
                indent=2,
            )
        )
