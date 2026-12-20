---
name: mp-audit
description: >-
  Zero-question Machina Ponens v0.4.9 falsification-first manuscript audit
  preset (ready to queue): 1-2 passes (~2.5h default), Deepen/Tournament mode
  stress-testing unvetted working .tex drafts in Charter §3 line-by-line against
  small non-T1, non-Boolean, non-metrizable, and sheaf prototypes (keeping all
  .tex files 100% read-only and writing line-referenced audit notes + stdlib
  counterexample scripts strictly inside auto_notes/).
---

# `/mp-audit` — Falsification-First Manuscript Audit Pass (2.5h | Deepen | Virtual-PI Tournament | Read-Only `.tex`)

Read and execute `../research-cycle/SKILL.md` (v0.4.9) immediately in **Mode A (Zero-Question Launch — DO NOT call `ask_question`!)**, passing explicit `Cwd="<abs_repo_root>"` to `run_workflow` with these preset defaults (overriding any item written after `/mp-audit`, e.g., `1 pass`, `4h`, `carbon: off`, `track: ...`, or a specific `.tex` file/section):

- `duration_minutes`: `150` (2.5 hours default — or `240` / custom if specified)
- `mode`: `"deepen"`
- `strategy`: `"tournament"`
- `max_session_cycles`: `2` (`1` if the user wrote `1 pass` or `1 cycle`)
- `carbon_budget_remaining`: `1` (`0` if `carbon: off`)
- `stop_after_one_cycle`: `true`
- `direction`: whatever specific `.tex` draft/section the user named after `/mp-audit`, otherwise `"Falsification-first manuscript audit: line-by-line stress-test the main definitions, equivalences, and hidden hypotheses of the unvetted working .tex draft(s) in Charter §3 (keeping all .tex files 100% READ-ONLY!) against small non-T1, non-Boolean, non-metrizable, and internal-sheaf prototypes, isolating one sharp counterexample or minimal-hypothesis repair note in auto_notes/"`.

**Strict Read-Only `.tex` Rule:** Never edit, stage, or touch any `.tex` file! All audit reports (with exact `.tex` section/line citations) and stdlib Python counterexample scripts (`verify_*.py`) are written strictly inside `auto_notes/`.
