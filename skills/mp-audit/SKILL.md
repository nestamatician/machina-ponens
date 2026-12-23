---
name: mp-audit
description: >-
  Quick-queue Machina Ponens v0.5.0 falsification-first manuscript audit preset:
  1-2 passes (~2.5h default), Deepen/Tournament mode stress-testing unvetted
  working .tex drafts in Charter §3 line-by-line (backed by auto-indexed 24 KB
  local .tex outlines, Verbatim .tex Quote Gate, and AUDIT_LEDGER.tsv) against
  small non-T1, non-Boolean, non-metrizable, and sheaf prototypes while keeping
  all .tex files 100% read-only. Prompts only for track selection if
  auto_notes/tracks/* has tracks and none was named inline.
---

# `/mp-audit` — Falsification-First Manuscript Audit Pass (2.5h | Deepen | Virtual-PI Tournament | Read-Only `.tex`)

Read and execute `../research-cycle/SKILL.md` (`v0.5.0`) in **Mode A (Quick-Queue Launch — do NOT call `ask_question` EXCEPT for the mandatory `U29` Track Picker if `auto_notes/tracks/*` has `>= 1` track and none was named inline!)**, passing **`ScriptPath` FIRST** and explicit **`Cwd="<abs_repo_root>"`** to `run_workflow` with these defaults (overriding any item written after `/mp-audit`, e.g., `1 pass`, `4h`, `carbon: off`, `track: ...`, or a specific `.tex` file/section):

- `duration_minutes`: `150` (2.5 hours default — or `240` / custom if specified)
- `mode`: `"deepen"`
- `strategy`: `"tournament"`
- `max_session_cycles`: `2` (`1` if the user wrote `1 pass` or `1 cycle`)
- `carbon_budget_remaining`: `1` (`0` if `carbon: off`)
- `stop_after_one_cycle`: `true` (`cycles_per_slice`: `1` default)
- `direction`: whatever specific `.tex` draft/section the user named after `/mp-audit`, otherwise `"Falsification-first manuscript audit: line-by-line stress-test the main definitions, equivalences, and hidden hypotheses of the unvetted working .tex draft(s) in Charter §3 (using references/notes/*_local_outline.md and AUDIT_LEDGER.tsv while keeping all .tex files 100% READ-ONLY!) against small non-T1, non-Boolean, non-metrizable, and internal-sheaf prototypes, enforcing verbatim .tex quotes (+/-40 lines) and isolating one sharp counterexample or minimal-hypothesis repair note in auto_notes/"`.

**Strict Read-Only `.tex` Rule:** Never edit, stage, or touch any `.tex` file! All audit reports (with verbatim `.tex` quotes & exact section/line citations), `AUDIT_LEDGER.tsv` status updates (`VERIFIED_INTACT | PROSE_SCOPE_TIGHTENED | PROOF_GAP_REPAIRED | REFUTED`), and stdlib Python counterexample scripts (`verify_*.py`) live strictly inside `auto_notes/`.
