"""Time-boxed, fresh-context pure-mathematics research workflow for Antigravity.

Runs via `run_workflow(ScriptPath=..., Args=...)`.
Args:
  duration_minutes (number): Wall-clock budget for the session (default: 240).
  mode (str): "balanced" | "explore" | "deepen" (default: "balanced").
  direction (str): User's steer or option choice for the session.
  track (str): Optional topic track slug (e.g., "global-hyperbolicity",
    "strassen"). Empty string uses the repo root layout (backward-compatible).
  start_context (str): Optional concise summary when launched from an active chat.
  max_cycles (int): Optional upper cap on number of cycles.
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
max_cycles = int(
    args.get("max_cycles", max(2, min(18, int(duration_minutes / 12) + 2)))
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
wrapup_reserve_min = min(15.0, max(4.0, duration_minutes * 0.15))
min_cycle_margin_min = wrapup_reserve_min + (
    5.0 if duration_minutes < 45.0 else 10.0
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


start_sha = get_git_head()

MODE_GUIDANCE = {
    "balanced": (
        "BALANCED MODE: Follow the highest-leverage next step for the session "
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

EXPLORER_SCHEMA = {
    "type": "object",
    "properties": {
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

log(
    f"Starting research-cycle | track={track_label} | mode={mode} "
    f"| budget={duration_minutes:.0f}m | start_sha={start_sha} | max_cycles={max_cycles}"
)
log(f"Direction: {direction}")

cycle_history = []
consecutive_errors = 0
stop_reason = "time_budget_reached"
cycle = 0

while True:
    cycle += 1
    elapsed_min = (time.time() - start_time) / 60.0
    remaining_min = (deadline - time.time()) / 60.0

    if cycle > 1 and remaining_min < min_cycle_margin_min:
        stop_reason = (
            f"time_budget_reached ({remaining_min:.1f}m left, reserving wrap-up)"
        )
        log(f"Stopping loop before Cycle {cycle}: {stop_reason}")
        break

    if cycle > max_cycles:
        stop_reason = f"max_cycles_reached ({max_cycles})"
        log(f"Stopping loop: {stop_reason}")
        break

    recent_history_block = (
        json.dumps(cycle_history[-4:], indent=2)
        if cycle_history
        else "None yet (this is Cycle 1)."
    )
    active_chat_block = (
        f"\nActive chat handoff context:\n{start_context}\n"
        if start_context and cycle == 1
        else ""
    )

    # -----------------------------------------------------------------------
    # Step A: Fresh-Context Explorer / Prover
    # -----------------------------------------------------------------------
    phase(f"Cycle {cycle}: Explore & Prove ({track_label})")
    log(
        f"Cycle {cycle} starting | elapsed={elapsed_min:.1f}m | "
        f"remaining={max(0.0, remaining_min):.1f}m"
    )

    explorer_prompt = f"""You are the **Explorer / Prover** for Cycle {cycle} of a pure-mathematics autonomous research session.
You have a completely fresh context window.

SESSION PARAMETERS
- Date: {today}
- Track: {track_label}
- Track state file: `{state_path}`
- Track results ledger: `{results_path}`
- Track notes directory: `{notes_dir}/`
- Mode: {mode}
- {MODE_GUIDANCE[mode]}
- Session direction: {direction}
- Time remaining in overall session: ~{max(0.0, remaining_min):.0f} minutes (do NOT pad time; close this cycle cleanly as soon as your chosen node finishes or stalls after 2-3 serious attempts).
{active_chat_block}
SIBLING TRACKS
{sibling_tracks_block}

RECENT CYCLES TODAY
{recent_history_block}

STRICT RULES
1. Read `PROJECT_CHARTER.md`, `{state_path}`, and the tail of `{results_path}` first (and consult sibling tracks' `RESEARCH_STATE.md` read-only if relevant).
2. NEVER read massive `.tex` files wholesale — use `PROJECT_CHARTER.md`'s File Map and targeted searches or small line ranges.
3. NEVER edit `.tex` manuscripts/drafts, and NEVER edit files belonging to other tracks. Write ONLY inside `{notes_dir}/`.
4. Do NOT start Lean 4 formalizations.
5. Classical mathematics is allowed by default unless `PROJECT_CHARTER.md` explicitly requires constructivity; always flag Choice, LEM, spatiality, completeness, or coherence assumptions explicitly.
6. NEVER output raw LaTeX `\\label{{...}}` tags anywhere in notes or summaries.
7. If testing a conjecture on finite frames, Heyting algebras, small posets, finite categories, or low-dimensional matrices can quickly catch a counterexample, you may run a tiny throwaway Python script (delete it afterward or save cleanly under `{notes_dir}/checks/`).
8. Choose ONE focused node (or a tight bundle of 2-3 closely linked small lemmas) — especially:
   - Any `NEEDS_RECAST` item from an earlier cycle that needs a cleaner organizing notion (intuitive/spatial OR an established concept from the literature), OR
   - The highest-leverage open gap / conceptual question aligned with the session direction.

MANDATORY NOTE FORMAT (write to `{notes_dir}/{today}_cycle-{cycle}_<short-slug>.md`, <= 250 lines)
Start the note with a crisp **Conceptual Gate** (max 8 lines):
- **Target node:** ...
- **Organizing concept:** What intuitive/spatial notion OR established literature concept makes this tick?
- **Genuine value-add:** What does this achieve beyond simpler or classical/spatial formulations? (If merely translating spatial topology into locales with zero change, abort and pivot!)
- **Machinery tax & minimal hypotheses:** Is every layer of abstraction earning its keep? What is the weakest natural setting?

Then write the mathematical development (definitions, proof, conceptual reformulation, literature check, or counterexample) clearly and rigorously with zero hand-waving.

STOPPING DISCIPLINE
- Finish cleanly as soon as the node reaches a solid result, a crisp counterexample/obstruction, or stalls after 2-3 genuinely distinct attempts (if stalled on a deep conceptual or proof crux, set `escalate_to_carbon: true` with a crisp `escalation_reason`).
- Set `status` to `"session_complete"` ONLY if the entire user direction is decisively completed with no worthwhile follow-up left, or `"blocked_on_human"` ONLY if progress genuinely cannot continue without a human conceptual decision.
"""

    try:
        explorer_res = await agent(
            explorer_prompt,
            schema=EXPLORER_SCHEMA,
            role=f"Cycle {cycle} Explorer ({track_label}/{mode})",
        )
        log(
            f"Cycle {cycle} Explorer finished: node={explorer_res['node_name']} "
            f"| status={explorer_res['status']} | note={explorer_res['note_path']}"
        )
    except Exception as exc:
        consecutive_errors += 1
        log(f"Cycle {cycle} Explorer failed: {exc}")
        cycle_history.append(
            {
                "cycle": cycle,
                "error": f"Explorer failed: {exc}",
            }
        )
        if consecutive_errors >= 2:
            stop_reason = "two_consecutive_errors"
            break
        continue

    # -----------------------------------------------------------------------
    # Step B: Fresh-Context Adversarial Referee & Keep/Discard Ratchet
    # -----------------------------------------------------------------------
    phase(f"Cycle {cycle}: Adversarial Referee & Ratchet ({track_label})")

    commit_msg_prefix = commit_prefix.format(cycle=cycle)

    referee_prompt = f"""You are the **Adversarial Referee & State Ratchet** for Cycle {cycle} (track: `{track_label}`).
You have a completely fresh context window and ZERO loyalty to the Explorer. Your job is to protect the researcher from both subtle proof errors AND "math slop" (technically true but ugly, unmotivated results).

EXPLORER OUTPUT
- Node: {explorer_res['node_name']}
- Status: {explorer_res['status']}
- Note path: {explorer_res['note_path']}
- Organizing concept claimed: {explorer_res['organizing_concept']}
- Explorer summary: {explorer_res['summary']}
- Explorer Carbon escalation flag: {explorer_res['escalate_to_carbon']} ({explorer_res['escalation_reason']})

SIBLING TRACKS (READ-ONLY)
{sibling_tracks_block}

READ FIRST
Read `PROJECT_CHARTER.md`, `{state_path}`, `{explorer_res['note_path']}`, and ONLY the specific referenced definitions/theorems needed to verify the claims. NEVER read huge `.tex` files wholesale, NEVER edit `.tex` files, and NEVER edit files outside this track.

TWO-AXIS AUDIT
1. **Rigor Axis (`VERIFIED` | `GAP` | `REFUTED`):**
   - Check every step line-by-line for hidden hypotheses, unverified naturality/coherence, overstated theorem citations, and unflagged Choice/LEM/spatiality/sobriety/completeness/commutativity assumptions.
   - Stress-test on extreme/trivial toy cases (e.g., empty/terminal locale, 2-element Boolean algebra, Sierpinski space, finite posets, $M_2(\\mathbb{{C}})$). Run a quick throwaway Python script if helpful to test finite counterexamples.
2. **Conceptual Clarity & Anti-Slop Axis (`CRISP` | `NEEDS_RECAST` | `SLOP_DISCARD`):**
   - `CRISP`: Well-motivated by an intuitive/spatial or literature organizing notion; machinery earns its keep; genuinely advances understanding.
   - `NEEDS_RECAST`: Technically true (or promising), but stated as ugly quantifier soup or over-heavy machinery — needs a better organizing concept before building anything on top.
   - `SLOP_DISCARD`: Unmotivated technical sprawl, heavy machinery for negligible payoff, or trivial point-set-to-locale relabeling with nothing new.
3. **Mandatory Extra Checks:**
   - **Weakest-hypotheses check:** Can any hypothesis or algebraic/categorical structure be weakened or dropped?
   - **Literature organizing-notion check:** Does this technical condition secretly coincide with an established, important concept in the literature (e.g., $T_0$-ordered spaces, sobriety, stably compact locales, etc.)? Use web search if helpful.
   - **Carbon escalation check:** Set `escalate_to_carbon: true` ONLY for genuinely tough proof bottlenecks or deep conceptual cruxes where Gemini 4 Carbon (High) would add major value, and provide a tight self-contained `carbon_prompt_brief` (<= 8 lines, zero `\\label{{}}`s).

KEEP / DISCARD RATCHET ON `main` (STRICTLY SCOPED TO THIS TRACK)
1. If `clarity_verdict == "SLOP_DISCARD"`:
   - Delete `{explorer_res['note_path']}` (do NOT clutter the repo with slop) and set `ratchet_action = "discarded_and_cleaned"`.
   - Still append ONE row to `{results_path}` recording why it was discarded so later cycles never retry it.
2. Otherwise:
   - Append a concise `## Referee Verdict` section to the bottom of `{explorer_res['note_path']}` (rigor verdict, clarity verdict, gaps/counterexamples, weakened-hypotheses note, literature-notion note; NO `\\label{{}}` tags).
   - Append ONE tab-separated row to `{results_path}` with columns:
     `date\\tcycle\\tnode\\trigor\\tclarity\\tnote_file\\ttakeaway`
   - Update `{state_path}`:
     - Update the Dependency Blueprint status tags (`[VERIFIED]`, `[GAP: ...]`, `[NEEDS_RECAST]`, `[REFUTED]`, `[ESCALATE: CARBON]`).
     - Keep `{state_path}` STRICTLY <= 250 lines by unifying/pruning superseded details rather than appending blindly.
3. Git ratchet on `main` (if this workspace is a git repo):
   - Stage and commit **ONLY** this track's files ({git_scope_desc}) using explicit paths (`git add -- <explicit_files>` and `git commit -m "{commit_msg_prefix}: <short node> [<rigor>/<clarity>]" -- <explicit_files>`).
   - NEVER use `git add -A` or `git add .` (another chat in another track may have files open!).
   - NEVER stage `.tex` files, locally compiled `.pdf` files, or LaTeX build artifacts.
   - If `git` fails due to a transient `.git/index.lock` held by another chat, wait 2-3 seconds and retry up to 3 times.
   - Do NOT push and do NOT force-push.
"""

    try:
        referee_res = await agent(
            referee_prompt,
            schema=REFEREE_SCHEMA,
            role=f"Cycle {cycle} Adversarial Referee ({track_label})",
        )
        consecutive_errors = 0
        log(
            f"Cycle {cycle} Referee finished: rigor={referee_res['rigor_verdict']} "
            f"| clarity={referee_res['clarity_verdict']} "
            f"| ratchet={referee_res['ratchet_action']}"
        )
    except Exception as exc:
        consecutive_errors += 1
        log(f"Cycle {cycle} Referee failed: {exc}")
        cycle_history.append(
            {
                "cycle": cycle,
                "explorer": explorer_res,
                "error": f"Referee failed: {exc}",
            }
        )
        if consecutive_errors >= 2:
            stop_reason = "two_consecutive_errors"
            break
        continue

    cycle_history.append(
        {
            "cycle": cycle,
            "node": explorer_res["node_name"],
            "explorer_status": explorer_res["status"],
            "note_path": explorer_res["note_path"],
            "organizing_concept": explorer_res["organizing_concept"],
            "rigor_verdict": referee_res["rigor_verdict"],
            "clarity_verdict": referee_res["clarity_verdict"],
            "weakened_hypotheses_note": referee_res["weakened_hypotheses_note"],
            "literature_notion_check": referee_res["literature_notion_check"],
            "gaps_or_counterexamples": referee_res["gaps_or_counterexamples"],
            "escalate_to_carbon": bool(
                explorer_res["escalate_to_carbon"]
                or referee_res["escalate_to_carbon"]
            ),
            "carbon_prompt_brief": referee_res["carbon_prompt_brief"]
            or explorer_res["escalation_reason"],
            "ratchet_action": referee_res["ratchet_action"],
            "takeaway": referee_res["takeaway"],
        }
    )

    if explorer_res["status"] in ("session_complete", "blocked_on_human"):
        stop_reason = f"explorer_{explorer_res['status']}"
        log(f"Ending loop early: {stop_reason}")
        break

    if referee_res["should_stop_session"]:
        stop_reason = "referee_requested_stop"
        log(f"Ending loop early: {stop_reason}")
        break


# ---------------------------------------------------------------------------
# Final Phase: Fresh-Context Synthesizer -> 1-Page SESSION_BRIEF.md
# ---------------------------------------------------------------------------
phase(f"Final Synthesis: Session Brief ({track_label})")
total_elapsed_min = (time.time() - start_time) / 60.0
end_sha = get_git_head()
archived_brief_rel = f"{briefs_dir}/{session_stamp}_brief.md"

synth_prompt = f"""You are the **Session Synthesizer** writing the concise end-of-session brief for the researcher.
You have a fresh context window.

SESSION METADATA
- Date: {today}
- Track: {track_label}
- Brief path: `{brief_path}`
- Archived brief path: `{archived_brief_rel}`
- Mode: {mode}
- Direction: {direction}
- Elapsed time: {total_elapsed_min:.1f} minutes (budget: {duration_minutes:.0f} minutes)
- Stop reason: {stop_reason}
- Starting commit SHA: {start_sha}
- Ending commit SHA: {end_sha}
- Cycles completed: {len(cycle_history)}

CYCLE LOG
{json.dumps(cycle_history, indent=2)}

TASK
1. Read `{state_path}` and the tail of `{results_path}`. If git is available and `{start_sha}` != `"untracked"`, inspect `git diff --stat {start_sha}..HEAD{git_diff_scope}` (never dump giant diffs).
2. Write `{brief_path}` (STRICTLY <= 100 lines!) AND save an identical archive copy to `{archived_brief_rel}`.
3. Formatting rules:
   - NEVER use raw LaTeX `\\label{{...}}` tags.
   - Use descriptive theorem/concept names and clickable markdown links to files in `{notes_dir}/`.
   - Lead with high-level conceptual intuition.
4. Required structure of `{brief_path}`:
   - **Header:** Date, track (`{track_label}`), mode, elapsed time, cycles run, and one-line git diff command (`git diff {start_sha}..HEAD{git_diff_scope}` if tracked).
   - **1. Conceptual Progress & Organizing Notions:** What intuition sharpened, what organizing notion (new or from the literature) emerged, and what assumptions were weakened or challenged.
   - **2. Referee-Verified Results & Counterexamples:** Strictly ONLY `VERIFIED` and `REFUTED` (counterexample) findings, with links to their short notes. Never smuggle unverified claims here.
   - **3. Open Gaps & `NEEDS_RECAST` Items:** Exact bottlenecks or clunky characterizations needing conceptual recasting.
   - **4. `[ESCALATE: CARBON]` Cruxes (only if any):** For each genuinely hard crux, include a compact self-contained problem statement so the researcher can hand it straight to Gemini 4 Carbon (High).
   - **5. Next Session Options (Ranked):**
     - **Option A:** ... *(recommended mode + 1-line rationale)*
     - **Option B:** ... *(recommended mode + 1-line rationale)*
     - **Option C:** ... *(recommended mode + 1-line rationale)*
5. If this is a git repo, commit ONLY `{brief_path}` and `{archived_brief_rel}` cleanly on `main` using explicit file paths (`git add -- "{brief_path}" "{archived_brief_rel}"` and `git commit -m "research({track_label}): session brief {today}" -- "{brief_path}" "{archived_brief_rel}"`). Retry up to 3 times with a 2-3s pause if `.git/index.lock` is temporarily busy. Never commit `.tex` or locally compiled `.pdf` files, and never push.
"""

try:
    synth_res = await agent(
        synth_prompt,
        schema=SYNTH_SCHEMA,
        role=f"Session Synthesizer ({track_label})",
    )
    log(
        f"Session complete | track={track_label} | brief={synth_res['brief_path']} "
        f"| carbon_escalations={synth_res['carbon_escalations_count']} "
        f"| headline={synth_res['headline']}"
    )
    print(
        json.dumps(
            {
                "track": track_label,
                "elapsed_minutes": round(total_elapsed_min, 1),
                "cycles_run": len(cycle_history),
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
                "track": track_label,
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
