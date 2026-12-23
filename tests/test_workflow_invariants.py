"""Zero-token stdlib invariant test suite for Machina Ponens v0.5.0.

Run via:
    python -m unittest discover -s tests -v

Target runtime: < 2 seconds, 0 LLM tokens, 100% Python stdlib, 100% generic
textbook mathematics (finite posets, Stone duality, compact Hausdorff spaces,
rational LPs, Q(sqrt(2))). Accepts optional env var `MP_CONFIDENTIALITY_REGEX`
for local private-vocabulary pre-commit leak scanning.
"""
import ast
import contextlib
from fractions import Fraction
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest
import warnings

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / "skills" / "research-cycle" / "scripts" / "cycle_workflow.py"
PRIMITIVES_PATH = REPO_ROOT / "skills" / "research-cycle" / "resources" / "stdlib_discovery_primitives.py"
ENTRYPOINT_MARKER = "# === RUN_WORKFLOW ENTRYPOINT ==="


def _load_workflow_module_ns() -> dict:
    src = WORKFLOW_PATH.read_text(encoding="utf-8")
    assert ENTRYPOINT_MARKER in src, "Missing RUN_WORKFLOW ENTRYPOINT marker"
    prefix = src.split(ENTRYPOINT_MARKER, 1)[0]
    ns = {"args": {}, "log": lambda *a, **k: None}
    exec(compile(prefix, str(WORKFLOW_PATH), "exec"), ns)
    return ns


def _load_primitives_module():
    sys.path.insert(0, str(PRIMITIVES_PATH.parent))
    import stdlib_discovery_primitives as sdp
    return sdp


class TestMachinaPonensInvariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.wf = _load_workflow_module_ns()
        cls.sdp = _load_primitives_module()
        cls.orig_cwd = os.getcwd()

    def tearDown(self) -> None:
        os.chdir(self.orig_cwd)

    @contextlib.contextmanager
    def _sandbox(self, track: str = "stone"):
        with tempfile.TemporaryDirectory() as td:
            try:
                yield self._init_sandbox(td, track=track)
            finally:
                os.chdir(self.orig_cwd)

    def _init_sandbox(self, tmpdir: str, track: str = "stone") -> Path:
        root = Path(tmpdir).resolve()
        os.chdir(root)
        (root / "references" / "notes").mkdir(parents=True, exist_ok=True)
        (root / "PROJECT_CHARTER.md").write_text(
            "# Project Charter: Stone Duality Sandbox\n\n"
            "## 1. Overarching Mathematical Vision & Novelty Frontier\n"
            "- **Original frontier:** Characterize compact Hausdorff duals on finite poset limits.\n\n"
            "## 2. Logical & Mathematical Conventions\n"
            "- **Primary foundation:** classical (ZFC)\n\n"
            "## 3. Protected Manuscripts & File Map\n"
            "| Relative Path | Role | Verification Status | Notes |\n"
            "| :--- | :--- | :--- | :--- |\n"
            "| `references/draft_notes.tex` | Draft | `[UNVETTED DRAFT — AUDIT FROM SCRATCH]` | Sec 1 |\n\n"
            "## 5. Git Sync & Quota Settings\n"
            "- **Auto-push on session end:** no\n"
            "- **On low model quota:** wrap_up\n\n"
            "## 6. Standing User Steers & Framing\n"
            "- Keep proofs elementary.\n",
            encoding="utf-8",
        )
        if track:
            tdir = root / "auto_notes" / "tracks" / track
            (tdir / "notes").mkdir(parents=True, exist_ok=True)
            (tdir / "checks").mkdir(parents=True, exist_ok=True)
            (tdir / "TRACK_CHARTER.md").write_text(
                "# Track Charter: Stone\n\n"
                "## 1. Strand Vision & Novelty Frontier\n"
                "- **Original frontier:** Minimal axiom list for Stone spaces.\n\n"
                "## 2. Strand-Specific Conventions\n"
                "- **Primary foundation:** inherit\n\n"
                "## 3. Strand File Map\n"
                "| Relative Path | Role | Status | Notes |\n"
                "| :--- | :--- | :--- | :--- |\n"
                "| `../../../references/draft_notes.tex` | Draft | `[UNVETTED DRAFT — AUDIT FROM SCRATCH]` | Sec 1 |\n\n"
                "## 6. Standing User Steers & Framing\n"
                "- Target finite Boolean algebras first.\n",
                encoding="utf-8",
            )
        else:
            (root / "auto_notes" / "checks").mkdir(parents=True, exist_ok=True)
        self.wf["_init_runtime_context"]({"track": track, "duration_minutes": 240, "mode": "balanced", "strategy": "tournament"})
        return root

    # 1. Syntax & zero-warning compilation
    def test_01_syntax_compile_zero_warnings(self) -> None:
        wf_src = WORKFLOW_PATH.read_text(encoding="utf-8")
        pr_src = PRIMITIVES_PATH.read_text(encoding="utf-8")
        with warnings.catch_warnings():
            warnings.simplefilter("error", SyntaxWarning)
            compile(wf_src, str(WORKFLOW_PATH), "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
            compile(pr_src, str(PRIMITIVES_PATH), "exec")
        self.assertLessEqual(len(pr_src.splitlines()), 180)
        self.assertEqual(self.wf["MP_VERSION"], "0.5.0")

    # 2. Unification counter, retirement validation & 5-pass hard ceiling (W4-1, U4.1, U30.2)
    def test_02_unification_counter_and_retirement_validation(self) -> None:
        self.assertEqual(self.wf["MAX_PASSES_WITHOUT_UNIFY"], 5)
        upd = self.wf["update_unify_state_after_pass"]
        # Non-unify pass NEVER resets notes_since_last_unify or consolidates spine
        n1, sp1 = upd(2, False, False, "VERIFIED", "CRISP", "notes/c3.md")
        self.assertEqual(n1, 3)
        self.assertFalse(sp1)
        # Unify pass with NEEDS_RECAST does NOT reset
        n2, sp2 = upd(3, False, True, "VERIFIED", "NEEDS_RECAST", "notes/c4.md")
        self.assertEqual(n2, 4)
        self.assertFalse(sp2)
        # Dedicated VERIFIED + CRISP unify pass resets to 0 & consolidates working spine
        n3, sp3 = upd(4, False, True, "VERIFIED", "CRISP", "notes/c5.md")
        self.assertEqual(n3, 0)
        self.assertTrue(sp3)
        # Validate retirements strictly against pre-cycle §1-§2 identifiers
        pre_state = (
            "## 1. Active Spines\n| `$L_1$` | Old lattice spine | `[CYCLE-AUXILIARY: C1]` |\n"
            "## 2. Core Paper Spine\n| `OldProp` | `[VERIFIED]` | `notes/c1.md` | old |\n"
        )
        ids = self.wf["extract_state_active_identifiers"](pre_state)
        valid_r, invalid_r = self.wf["validate_retired_formulations"](
            ["OldProp subsumed by unified Stone lemma", "No-go obstruction for non-Boolean poset"], ids
        )
        self.assertEqual(len(valid_r), 1)
        self.assertEqual(len(invalid_r), 1)
        # Late-campaign Carbon unification harvest trigger
        trig = self.wf["should_trigger_late_campaign_carbon_unify"]
        self.assertTrue(trig(1, 4, 80.0, 2))
        self.assertFalse(trig(0, 4, 80.0, 2))
        self.assertFalse(trig(1, 3, 80.0, 2))
        self.assertFalse(trig(1, 4, 120.0, 2))
        self.assertFalse(trig(1, 4, 80.0, 1))

    # 3. Carbon budget accounting, SLOP_DISCARD pass exclusion & Meta skip (W4-19b/c, W4-20)
    def test_03_carbon_budget_and_loop_invariants(self) -> None:
        src = WORKFLOW_PATH.read_text(encoding="utf-8")
        # Pause-for-carbon block must NOT decrement cur_carbon_budget before Carbon runs
        p_idx = src.index('"status": "pause_for_carbon"')
        window_before_pause = src[max(0, p_idx - 1600):p_idx]
        self.assertNotIn("cur_carbon_budget = max(0, cur_carbon_budget - 1)", window_before_pause)
        self.assertNotIn("cur_carbon_budget -= 1", window_before_pause)
        self.assertNotIn("cur_already_escalated.append", window_before_pause)
        # Post-Carbon verification block MUST commit the budget decrement
        self.assertIn("cur_carbon_budget = max(0, cur_carbon_budget - 1)", src)
        # SLOP_DISCARD must not increment cur_verified_passes
        self.assertIn('kept_note = ""', src)
        self.assertIn('if kept_note and ref_res["rigor_verdict"] in ("VERIFIED", "MINOR_ERRATA"):', src)
        # Meta-Strategist must skip while cur_force_inprocess_unify_next is True
        self.assertIn("if cur_force_inprocess_unify_next:", src)

    # 4. Unconditional footer overwrite & verdict clamps (W4-17, U35.2, U33.2, W4-2)
    def test_04_unconditional_footer_overwrite_and_verdict_clamps(self) -> None:
        with self._sandbox(track="stone") as root:
            note_rel = "auto_notes/tracks/stone/notes/2026-01-01_cycle-1_test.md"
            note_p = root / note_rel
            note_p.write_text(
                "# Test Note\n\nPlain body text.\n\n"
                "## Referee Verdict\n- **Rigor:** `VERIFIED`\n- **Novelty:** `GENUINELY_NEW`\n",
                encoding="utf-8",
            )
            ref = {
                "rigor_verdict": "VERIFIED",
                "clarity_verdict": "CRISP",
                "novelty_verdict": "GENUINELY_NEW",
                "framework_role": "DECORATIVE_PORT",
                "winning_angle": "prover",
                "ambient_change_kind": "CHARTER_NATIVE",
                "top_level_theorem_count": 2,
                "unbundled_clause_count": 2,
                "uses_extra_set_axioms_beyond_charter": True,
                "tautology_clause_detected": True,
                "what_survives_removing_wrapper": "Reduces to classical Stone duality.",
                "scope_boundary_caveat": "Holds only for finite Boolean lattices.",
                "hostile_rejection_case": "Checked on 4-element Boolean algebra.",
                "sore_thumbs_and_hypotheses": "None.",
                "retired_formulations": [],
            }
            notes, forced = self.wf["apply_verdict_clamp"](
                ref, foundation="classical", is_unify_pass=False,
                note_metrics={"structural_theorem_count": 2, "post_footer_overrun": True, "body_bytes": 26500, "effective_max_note_bytes": 28000},
            )
            self.assertTrue(forced)
            self.assertEqual(ref["clarity_verdict"], "NEEDS_RECAST")
            # DECORATIVE_PORT + GENUINELY_NEW clamps all the way to TRIVIAL_REPACKAGING
            self.assertEqual(ref["novelty_verdict"], "TRIVIAL_REPACKAGING")
            self.assertGreaterEqual(len(notes), 2)

            # Separate checks for extra set axioms, tautology clause, and post-footer overrun
            ref_ax = dict(ref, novelty_verdict="GENUINELY_NEW", framework_role="LOAD_BEARING_CLASSICAL", clarity_verdict="CRISP", top_level_theorem_count=1, tautology_clause_detected=False)
            self.wf["apply_verdict_clamp"](ref_ax, foundation="classical", is_unify_pass=False)
            self.assertEqual(ref_ax["novelty_verdict"], "SHARPENS_PRIOR_ART")

            ref_taut = dict(ref, novelty_verdict="SHARPENS_PRIOR_ART", framework_role="NOT_APPLICABLE", clarity_verdict="CRISP", top_level_theorem_count=1, uses_extra_set_axioms_beyond_charter=False, tautology_clause_detected=True)
            clamps_taut, _ = self.wf["apply_verdict_clamp"](ref_taut, foundation="classical", is_unify_pass=False)
            self.assertGreaterEqual(len(clamps_taut), 1)
            self.assertEqual(ref_taut["clarity_verdict"], "NEEDS_RECAST")

            ref_ov = dict(ref_taut, clarity_verdict="CRISP", tautology_clause_detected=False)
            clamps_ov, debt_ov = self.wf["apply_verdict_clamp"](
                ref_ov, foundation="classical", is_unify_pass=False,
                note_metrics={"structural_theorem_count": 1, "full_bytes": 29000, "effective_max_bytes": 28000},
            )
            self.assertTrue(debt_ov)
            self.assertEqual(ref_ov["clarity_verdict"], "NEEDS_RECAST")
            self.assertGreaterEqual(len(clamps_ov), 1)

            # Unconditional overwrite must replace old VERIFIED/GENUINELY_NEW footer!
            self.wf["ensure_referee_verdict_footer"](note_rel, ref, foundation="classical")
            updated = note_p.read_text(encoding="utf-8")
            self.assertIn("## Audit & Verification Footer", updated)
            self.assertIn("`NEEDS_RECAST`", updated)
            self.assertIn("`TRIVIAL_REPACKAGING`", updated)
            self.assertNotIn("`GENUINELY_NEW`", updated)
            self.assertEqual(updated.count("## Audit & Verification Footer"), 1)
            self.assertNotIn("## Referee Verdict", updated)

            # Purely classical note (NOT_APPLICABLE) omits wrapper-removal line
            ref_cl = dict(ref, framework_role="NOT_APPLICABLE", clarity_verdict="CRISP")
            self.wf["ensure_referee_verdict_footer"](note_rel, ref_cl, foundation="classical")
            updated_cl = note_p.read_text(encoding="utf-8")
            self.assertNotIn("What Survives Removing the Wrapper", updated_cl)

    # 5. Structure gate, prose wrapper, PI Critic diet & active_direction atomicity (U5, U31, W4-2, W4-15)
    def test_05_structure_gate_and_upstream_diets(self) -> None:
        with self._sandbox(track="stone") as root:
            tc = root / "auto_notes" / "tracks" / "stone" / "TRACK_CHARTER.md"
            tc.write_text(tc.read_text(encoding="utf-8") + "\n- Working note budget: <= 22 KB\n", encoding="utf-8")
            self.assertEqual(self.wf["parse_charter_max_note_bytes"](), 22_000)

            # Well-wrapped 400-line short note (~800 words) must NOT fail on a 360-line cliff!
            short_many_lines = "# Single Theorem\n\n## Theorem 1\n" + "\n".join(f"- Step {i} holds." for i in range(380))
            m_short = self.wf["analyze_note_structure"](short_many_lines, charter_max_bytes=28_000, is_unify=False)
            self.assertFalse(m_short["needs_split"], m_short)

            # Multi-theorem omnibus note MUST trigger split
            two_thms = "# Omnibus\n\n## Theorem 1\nFirst result.\n\n## Theorem 2\nSecond independent result.\n"
            m_two = self.wf["analyze_note_structure"](two_thms, charter_max_bytes=28_000, is_unify=False)
            self.assertGreaterEqual(m_two["structural_theorem_count"], 2)
            self.assertTrue(m_two["needs_split"])

            # Overlong single prose line (>500 B) wraps cleanly while preserving tables
            long_para = " ".join(["compact"] * 100)
            table_line = "| " + "a" * 300 + " | " + "b" * 300 + " |"
            wrapped, n_wrap = self.wf["wrap_overlong_prose_lines"](long_para + "\n\n" + table_line)
            self.assertEqual(n_wrap, 1)
            self.assertIn(table_line, wrapped)

            # PI Critic contract diet caps contract <= 120 words and pushbacks <= 2 (<= 45 words each)
            pi_res = {
                "single_theorem_contract": " ".join(["word"] * 180),
                "pi_pushbacks": [" ".join(["hazard"] * 60), "Short hazard two.", "Extra third theorem deliverable."],
                "deferred_leads": [],
            }
            diet_res, notes = self.wf["enforce_pi_critic_contract_diet"](pi_res)
            self.assertLessEqual(len(diet_res["single_theorem_contract"].split()), 121)
            self.assertLessEqual(len(diet_res["pi_pushbacks"]), 2)
            self.assertLessEqual(len(diet_res["pi_pushbacks"][0].split()), 46)
            self.assertGreaterEqual(len(diet_res["deferred_leads"]), 1)
            self.assertTrue(len(notes) >= 2)

            # Active direction atomicity splits (1)... (2)... into Clause 1 + queued tail
            d_clean, queued = self.wf["enforce_active_direction_atomicity"](
                "(1) Prove finite Boolean Stone duality. (2) Extend to Priestley spaces. (3) Check profinite limits."
            )
            self.assertIn("finite Boolean", d_clean)
            self.assertEqual(len(queued), 2)

    # 6. Charter frontiers [CLOSED], SUPERSEDES foundations, stale spine, verbatim .tex & charter refutation
    def test_06_charter_frontier_supersedes_and_verbatim_tex(self) -> None:
        with self._sandbox(track="stone") as root:
            tdir = root / "auto_notes" / "tracks" / "stone"
            # Before RESEARCH_STATE.md exists -> falls back to Charter Original frontier -> True
            self.assertTrue(self.wf["has_open_charter_frontiers"]())
            # When RESEARCH_STATE.md marks all §3 frontiers [CLOSED BY C1] -> False!
            state_p = tdir / "RESEARCH_STATE.md"
            state_p.write_text(
                "# Research State\n## 1. Current\n### Active Working Spine (Provisional — Open to Falsification)\n"
                "Stone space spine on finite Boolean algebras with exact clopen basis.\n"
                "## 3. Open Frontiers\n1. `[CLOSED BY C1]` Minimal axiom list settled.\n"
                "- [x] Secondary check done.\n## 4. Dead Ends\n- none\n",
                encoding="utf-8",
            )
            self.assertFalse(self.wf["has_open_charter_frontiers"]())

            # [YYYY-MM-DD — SUPERSEDES] in Charter §6 (newer than RESEARCH_STATE) re-flags unsettled foundations & collapses older §6 steers
            tc_p = tdir / "TRACK_CHARTER.md"
            tc_p.write_text(
                tc_p.read_text(encoding="utf-8")
                + "\n- [2026-02-01 — SUPERSEDES] Replace Boolean axioms with distributive lattice spine.\n",
                encoding="utf-8",
            )
            now = time.time()
            os.utime(state_p, (now - 100, now - 100))
            os.utime(tc_p, (now + 10, now + 10))
            self.assertTrue(self.wf["detect_unsettled_foundations"]("Test new spine"))
            collapsed = self.wf["_collapse_superseded_charter_sec6"]([
                "## 6. Standing User Steers & Framing",
                "- Old rule 1", "- [2026-02-01 — SUPERSEDES] New rule 2", "- Active rule 3"
            ])
            self.assertTrue(any("Historical / Superseded" in ln for ln in collapsed))

            # detect_unvetted_tex_in_charter includes references/*.tex & URL-encoded Markdown links `[draft.tex](../../../references/My%20Drafts/draft.tex)`, excludes link labels & references/arxiv_tex/
            (root / "references" / "draft_notes.tex").write_text(
                "\\section{Intro}\n\\begin{theorem}Every finite poset is compact Hausdorff in the discrete topology.\\end{theorem}\n",
                encoding="utf-8",
            )
            (root / "references" / "My Drafts").mkdir(parents=True, exist_ok=True)
            (root / "references" / "My Drafts" / "spaced.tex").write_text("\\section{Spaced}\n", encoding="utf-8")
            tc_p.write_text(
                tc_p.read_text(encoding="utf-8")
                + "\n## 3. Strand File Map\n| [spaced.tex](../../../references/My%20Drafts/spaced.tex) | Draft | `[UNVETTED]` | S1 |\n",
                encoding="utf-8",
            )
            (root / "references" / "arxiv_tex").mkdir(parents=True, exist_ok=True)
            (root / "references" / "arxiv_tex" / "2501_flat.tex").write_text("% cached arxiv", encoding="utf-8")
            unvetted = self.wf["detect_unvetted_tex_in_charter"]()
            self.assertIn("references/draft_notes.tex", unvetted)
            self.assertIn("references/My Drafts/spaced.tex", unvetted)
            self.assertNotIn("spaced.tex", unvetted)
            self.assertFalse(any("arxiv_tex" in u for u in unvetted))

            # Verbatim .tex quote gate
            ok_bad, _ = self.wf["check_verbatim_tex_quote_gate"]("We refute `references/draft_notes.tex` line 2 because it is wrong.")
            self.assertFalse(ok_bad)
            ok_good, _ = self.wf["check_verbatim_tex_quote_gate"](
                'We refute `references/draft_notes.tex`: "Every finite poset is compact Hausdorff in the discrete topology." fails non-discrete.'
            )
            self.assertTrue(ok_good)

            # Stale spine detector (bump TRACK_CHARTER mtime ahead of RESEARCH_STATE)
            now = time.time()
            os.utime(state_p, (now - 100, now - 100))
            os.utime(tc_p, (now + 10, now + 10))
            stale, reason = self.wf["detect_stale_spine_vs_charter"]()
            self.assertTrue(stale, reason)

            # Non-destructive Charter hypothesis refutation reconciliation
            self.assertTrue(self.wf["reconcile_charter_hypothesis_refutation"]("cycle-2", "Old finiteness assumption fails.", "notes/c2.md"))
            self.assertIn("[AUTO-AMENDED AFTER VERIFIED PASS cycle-2", tc_p.read_text(encoding="utf-8"))

    # 7. Explicit git staging allowlist, _resolve_repo_target is_file() & _tmp_ cleanup (W4-21c, H13, W4-5.4)
    def test_07_git_allowlist_link_resolver_and_tmp_cleanup(self) -> None:
        with self._sandbox(track="stone") as root:
            allow = self.wf["is_path_allowed_for_track"]
            # Allowed artifacts
            for p in [
                "auto_notes/tracks/stone/RESEARCH_STATE.md",
                "auto_notes/tracks/stone/RESULTS.tsv",
                "auto_notes/tracks/stone/AUDIT_LEDGER.tsv",
                "auto_notes/tracks/stone/notes/AUDIT_LEDGER.tsv",
                "auto_notes/tracks/stone/REFEREE_AUDIT.md",
                "auto_notes/tracks/stone/notes/REFEREE_AUDIT.md",
                "auto_notes/tracks/stone/COMPANION_PARKING.md",
                "auto_notes/tracks/stone/notes/2026-01-01_cycle-1_test.md",
                "auto_notes/tracks/stone/notes/checks/testbed.py",
                "auto_notes/tracks/stone/notes/checks/verify_c1.py",
                "auto_notes/tracks/stone/checks/testbed.py",
                "auto_notes/tracks/stone/checks/verify_c1.py",
                "references/LITERATURE.md",
                "references/notes/Stone_1936_outline.md",
                "references/Stone_1936.pdf",
                "PROJECT_CHARTER.md",
            ]:
                self.assertTrue(allow(p), f"Should allow: {p}")
            # Blocked files
            for p in [
                "references/arxiv_tex/2501_flat.tex",
                "auto_notes/tracks/stone/.workflow_last_cycle.log",
                "auto_notes/tracks/stone/notes/_draft_cycle-1.md",
                "auto_notes/tracks/stone/checks/_tmp_pitch_c1.py",
                "auto_notes/tracks/other/RESEARCH_STATE.md",
                "paper.tex",
                "random_dir/scratch.txt",
            ]:
                self.assertFalse(allow(p), f"Should block: {p}")

            # _resolve_repo_target rejects repo-level directory matches when link lacks trailing slash (H13)
            notes_dir_p = root / "auto_notes" / "tracks" / "stone" / "notes"
            res_dir = self.wf["_resolve_repo_target"]("references", notes_dir_p, root)
            self.assertIsNone(res_dir)
            res_dir_slash = self.wf["_resolve_repo_target"]("references/", notes_dir_p, root)
            self.assertEqual(res_dir_slash, (root / "references").resolve())

            # cleanup_tmp_checks purges _tmp_* in checks/, notes/, and __pycache__/_tmp_*.pyc while preserving kept probe
            tdir = root / "auto_notes" / "tracks" / "stone"
            cdir = tdir / "notes" / "checks"
            cdir.mkdir(parents=True, exist_ok=True)
            keep_p = cdir / "_tmp_pitch_c1_prover.py"
            del_p1 = cdir / "_tmp_pitch_c1_skeptic.py"
            del_p2 = tdir / "notes" / "_tmp_scratch.md"
            del_cbrief = tdir / "notes" / ".carbon_brief_carbon-1.txt"
            pyc_dir = cdir / "__pycache__"
            pyc_dir.mkdir(exist_ok=True)
            del_pyc = pyc_dir / "_tmp_pitch_c1_skeptic.cpython-313.pyc"
            for fp in (keep_p, del_p1, del_p2, del_cbrief, del_pyc):
                fp.write_text("x", encoding="utf-8")
            removed = self.wf["cleanup_tmp_checks"](include_orphaned_drafts=True, preserve_paths={keep_p.resolve()})
            self.assertGreaterEqual(removed, 4)
            self.assertTrue(keep_p.exists())
            self.assertFalse(del_p1.exists())
            self.assertFalse(del_p2.exists())
            self.assertFalse(del_cbrief.exists())
            self.assertFalse(del_pyc.exists())

            # discover_recent_kept_notes must exclude REFEREE_AUDIT.md and COMPANION_PARKING.md
            (tdir / "notes" / "REFEREE_AUDIT.md").write_text("# Audit", encoding="utf-8")
            (tdir / "notes" / "COMPANION_PARKING.md").write_text("# Companion", encoding="utf-8")
            real_note = tdir / "notes" / "2026-01-01_cycle-1_stone.md"
            real_note.write_text("# Real Cycle Note", encoding="utf-8")
            kept_list = self.wf["discover_recent_kept_notes"](4)
            kept_names = [Path(p).name for p, _ in kept_list]
            self.assertIn("2026-01-01_cycle-1_stone.md", kept_names)
            self.assertNotIn("REFEREE_AUDIT.md", kept_names)
            self.assertNotIn("COMPANION_PARKING.md", kept_names)

    # 8. Balanced-brace multi-line .sty flattener & revtex4 LaTeX outliner (W4-9, W4-16, W4-21a)
    def test_08_latex_flattener_and_revtex4_outliner(self) -> None:
        files_map = {
            "custom.sty": "\\newcommand{\\Clop}[1]{\\operatorname{Clop}\n  \\left(#1\\right)}\n",
            "sec1.tex": "\\begin{observation}[Finite Boolean]\nEvery finite Boolean algebra is atomic.\n\\end{observation}\n",
            "sub/app.tex": "{\\em Main Reduction.---} By Stone duality on $\\Clop{X}$.\n\\textbf{Theorem 2.} Exact equivalence.\n",
            "main.tex": (
                "\\documentclass{revtex4-2}\n\\usepackage{custom}\n"
                "\\title{Duality on $\\mathcal{O}(X)$ and {Compact} Spaces}\n"
                "\\author{M. H. Stone}\n\\begin{document}\n\\maketitle\n"
                "\\section{Introduction to $\\mathcal{O}(X)$}\n"
                "\\subfile{sec1}\n\\import{sub/}{app}\n\\end{document}\n"
            ),
        }
        flat = self.wf["flatten_arxiv_latex_bundle"](files_map)
        self.assertIn("Every finite Boolean algebra is atomic.", flat)
        self.assertIn("Main Reduction.---", flat)
        self.assertIn("\\Clop", flat)
        outline = self.wf["extract_latex_outline_markdown"](flat, "2501.00001", "references/arxiv_tex/2501_flat.tex", max_bytes=24_000)
        self.assertIn("M. H. Stone", outline.splitlines()[0] + "\n" + outline.splitlines()[1])
        self.assertIn("Introduction to $\\mathcal{O}(X)$", outline)
        self.assertIn("Observation", outline)
        self.assertIn("Main Reduction", outline)
        self.assertIn("Theorem 2", outline)
        self.assertLessEqual(len(outline.encode("utf-8")), 24_000)

        # Spec parser & author verification
        self.assertEqual(self.wf["parse_arxiv_fetch_spec"]("2501.12345 | Stone | Compact Spaces"), ("2501.12345", "Stone", "Compact Spaces"))
        self.assertEqual(self.wf["parse_arxiv_fetch_spec"](" | Priestley | Lattices"), ("", "Priestley", "Lattices"))
        self.assertTrue(self.wf["verify_tex_matches_author"](flat, "Stone"))
        self.assertFalse(self.wf["verify_tex_matches_author"](flat, "Grothendieck"))

    # 9. LITERATURE §1 sweep, SESSION_BRIEF PDF dedup, backlog closure, ledger & 3-file demotion sync
    def test_09_literature_sync_backlog_ledger_and_3file_demotion(self) -> None:
        with self._sandbox(track="stone") as root:
            tdir = root / "auto_notes" / "tracks" / "stone"
            lit_p = root / "references" / "LITERATURE.md"
            lit_p.write_text(
                "# Cached Literature Index\n\n"
                "## 1. Paywalled / Institutional-Access PDFs Only\n"
                "- [ ] **Stone (1936)**, *Representations* (Trans. AMS — paywalled)\n"
                "- [ ] **AuthorA (2024)**, *Preprint A* (`arXiv:2401.11111`)\n"
                "- [x] **AuthorB (2023)**, *Preprint B* (`arXiv:2305.22222`)\n\n"
                "## 2. Compact Cached Papers Index\n",
                encoding="utf-8",
            )
            swept, _ = self.wf["sanitize_legacy_literature_md"]()
            self.assertEqual(swept, 2)
            lit_after = lit_p.read_text(encoding="utf-8")
            sec1 = lit_after.split("## 2.")[0]
            self.assertNotIn("2401.11111", sec1)
            self.assertNotIn("2305.22222", sec1)
            self.assertIn("Stone (1936)", sec1)

            # Sync SESSION_BRIEF §4 paywalled PDFs with (author, year, title) dedup
            brief_rel = "auto_notes/tracks/stone/SESSION_BRIEF.md"
            (root / brief_rel).write_text(
                "# Session Brief\n\n## 4. Requested PDFs\n"
                "- **Stone (1936)**, *Representations of Boolean Algebras* (paywalled)\n"
                "- **Priestley (1970)**, *Ordered Topological Spaces* (Bull. LMS — paywalled)\n",
                encoding="utf-8",
            )
            added = self.wf["sync_session_brief_pdfs_to_literature"](brief_rel)
            self.assertEqual(added, 1)
            self.assertIn("Priestley (1970)", lit_p.read_text(encoding="utf-8"))

            # Backlog closures
            bl_p = tdir / "IDEA_BACKLOG.md"
            bl_p.write_text(
                "# Idea Backlog\n\n## Open Ideas\n\n"
                "### [OPEN] Finite poset duality check\n- Question: test.\n\n"
                "### [OPEN] Keep open lead\n- Question: still open.\n\n"
                "## Completed or Dropped (1-Line Archive)\n",
                encoding="utf-8",
            )
            closed_n = self.wf["apply_backlog_closures"](["Finite poset duality check"], "cycle-1")
            self.assertEqual(closed_n, 1)
            bl_after = bl_p.read_text(encoding="utf-8")
            self.assertIn("[DONE — cycle-1] Finite poset duality check", bl_after)
            self.assertIn("Keep open lead", bl_after)

            # Audit ledger (lives at track_root/AUDIT_LEDGER.tsv on named tracks)
            n_led = self.wf["init_or_update_audit_ledger"](
                updates=[{"section_id": "references/draft_notes.tex", "claim_label": "Thm 1", "line_range": "L1-L4", "status": "PROOF_GAP_REPAIRED", "note_path": "notes/c1.md"}]
            )
            self.assertGreaterEqual(n_led, 1)
            self.assertIn("PROOF_GAP_REPAIRED", (tdir / "AUDIT_LEDGER.tsv").read_text(encoding="utf-8"))

            # 3-file Prior-Art demotion sync (RESEARCH_STATE + RESULTS.tsv + kept note footer)
            note_rel = "auto_notes/tracks/stone/notes/2026-01-01_cycle-1_stone.md"
            (root / note_rel).write_text(
                "# Stone Note\n\nBody.\n\n## Audit & Verification Footer\n"
                "- **Rigor:** `VERIFIED` | **Clarity:** `CRISP` | **Novelty:** `GENUINELY_NEW` | **Role:** `LOAD_BEARING_CLASSICAL`\n",
                encoding="utf-8",
            )
            (tdir / "RESEARCH_STATE.md").write_text(
                "# Research State\n## 2. Core Paper Spine\n"
                "| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
                "| Stone equivalence | `[VERIFIED]` `[GENUINELY_NEW]` | `notes/2026-01-01_cycle-1_stone.md` | test |\n",
                encoding="utf-8",
            )
            (tdir / "RESULTS.tsv").write_text(
                "date\tcycle\tnode\trigor\tclarity\tnote_file\ttakeaway\n"
                "2026-01-01 10:00\t1\tStone equivalence\tVERIFIED\tCRISP|GENUINELY_NEW\tnotes/2026-01-01_cycle-1_stone.md\ttest\n",
                encoding="utf-8",
            )
            n_dem = self.wf["sync_prior_art_demotions"]([{
                "claim": "Stone equivalence",
                "cycle_id": "1",
                "verdict": "KNOWN_RECOVERED",
                "recommended_novelty_verdict": "TRIVIAL_REPACKAGING",
                "closest_prior_art": "Stone (1936)",
            }])
            self.assertEqual(n_dem, 3)
            self.assertIn("TRIVIAL_REPACKAGING", (tdir / "RESEARCH_STATE.md").read_text(encoding="utf-8"))
            self.assertIn("CRISP|TRIVIAL_REPACKAGING", (tdir / "RESULTS.tsv").read_text(encoding="utf-8"))
            self.assertIn("`TRIVIAL_REPACKAGING`", (root / note_rel).read_text(encoding="utf-8"))

    # 10. Anti-gaming RESEARCH_STATE validator, >=16 KB bundle floor & testbed.py regression gate
    def test_10_state_validator_bundle_floor_and_testbed_gate(self) -> None:
        with self._sandbox(track="stone") as root:
            tdir = root / "auto_notes" / "tracks" / "stone"
            bad_state = (
                "# Research State\n## 1. Current\n"
                "### Active Working Spine (Provisional — Open to Falsification)\n"
                + " ".join(["clause"] * 240) + "\n\n"
                "| Symbol | Def | Provenance |\n| :--- | :--- | :--- |\n"
                "| `$A, B, C, D, E, F$` | Bundled symbols | `[CYCLE-AUXILIARY: C1]` |\n\n"
                "## 2. Core Paper Spine\n| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
                "| Bundled | `[VERIFIED]` | [a](notes/a.md) [b](notes/b.md) [c](notes/c.md) | 3 links |\n"
            )
            val = self.wf["validate_research_state_md"](bad_state)
            self.assertFalse(val["ok"])
            joined = " ".join(val["violations"])
            self.assertIn("Active Working Spine", joined)
            self.assertIn("CYCLE-AUXILIARY", joined)
            self.assertIn("note links", joined)

            # Spine word counter must stop before the §1 Symbol Provenance table (`| Symbol | ... |`)
            good_spine_with_table = (
                "# Research State\n## 1. Current\n"
                "### Active Working Spine (Provisional — Open to Falsification)\n"
                + (" ".join(["short"] * 80)) + "\n\n"
                "| Symbol | Concrete Def | Provenance |\n| :--- | :--- | :--- |\n"
                + "\n".join(f"| `$S_{i}$` | " + ("word " * 30) + " | `[CHARTER-NATIVE]` |" for i in range(6))
                + "\n\n## 2. Core Paper Spine\n| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
            )
            val_good = self.wf["validate_research_state_md"](good_spine_with_table)
            self.assertTrue(val_good["ok"], val_good)
            self.assertEqual(val_good["spine_words"], 80)

            # Bundle floor guarantees >= 16,000 B for RESEARCH_STATE.md even with huge Charters
            (root / "PROJECT_CHARTER.md").write_text(
                "# Project Charter\n## 1. Vision\n" + ("vision " * 2500) + "\n## 6. Steers\n" + ("steer " * 2500),
                encoding="utf-8",
            )
            state_12k = "# Research State\n## 1. Current\n" + ("math " * 2000) + "\n## 5. Retired\n- `[RETIRED]` sentinel_tail_marker\n"
            (tdir / "RESEARCH_STATE.md").write_text(state_12k, encoding="utf-8")
            bundle, oversized = self.wf["build_charter_and_state_bundle"](max_bytes=44_000)
            self.assertFalse(oversized)
            self.assertIn("sentinel_tail_marker", bundle)
            self.assertIn("draft_notes.tex", bundle)

            # Executable testbed.py regression gate (canonical {notes_dir}/checks/testbed.py)
            tb = tdir / "notes" / "checks" / "testbed.py"
            tb.parent.mkdir(parents=True, exist_ok=True)
            tb.write_text("assert 2 + 2 == 4\nprint('ok')\n", encoding="utf-8")
            ok_pass, _ = self.wf["run_testbed_regression_gate"]()
            self.assertTrue(ok_pass)
            tb.write_text("assert 2 + 2 == 5\n", encoding="utf-8")
            ok_fail, _ = self.wf["run_testbed_regression_gate"]()
            self.assertFalse(ok_fail)

    # 11. Dynamic rolling margin, <=1,200 B thin return payload, default 1-cycle slicing & track guard
    def test_11_dynamic_margin_thin_return_hydration_and_track_guard(self) -> None:
        margin = self.wf["compute_dynamic_margin"]
        self.assertEqual(margin([], "tournament", 240.0, unaudited_delta_passes=0), 43.0)  # 38 + 5
        self.assertEqual(margin([20.0, 30.0, 40.0, 50.0], "tournament", 240.0, unaudited_delta_passes=2), 46.0)  # median 35 + 11

        # Thin return payload cap <= 1,200 bytes
        fat = {
            "status": "cycle_continue",
            "track": "stone",
            "chat_update": "A" * 1500,
            "meta_update": "B" * 800,
            "thin_next_args": {"track": "stone", "session_id": "s1", "resume_session": True},
        }
        thin = self.wf["build_thin_return_payload"](fat, max_bytes=1200)
        self.assertLessEqual(len(json.dumps(thin, ensure_ascii=False).encode("utf-8")), 1200)
        self.assertTrue(thin["thin_next_args"]["resume_session"])

        # Hydrate session args: Override U32 default stop_after_one_cycle=True & cycles_per_slice=1
        saved = {
            "session_id": "s1", "track": "stone", "duration_minutes": 240,
            "direction": "Original charter goal", "active_direction": "Original charter goal",
            "next_cycle_focal_tension": "Refine finite lattice axiom",
            "carbon_budget_remaining": 1, "cycles_per_slice": 1, "stop_after_one_cycle": True,
        }
        h1, resumed = self.wf["hydrate_session_args"](
            {"track": "stone", "session_id": "s1", "resume_session": True, "add_minutes": 60, "add_carbon_budget": 1},
            saved,
        )
        self.assertTrue(resumed)
        self.assertTrue(h1["stop_after_one_cycle"])
        self.assertEqual(h1["cycles_per_slice"], 1)
        self.assertEqual(h1["duration_minutes"], 300)
        self.assertEqual(h1["carbon_budget_remaining"], 2)
        self.assertEqual(h1["next_cycle_focal_tension"], "Refine finite lattice axiom")

        # Opt-in cycles_per_slice > 1 override AND single_cycle=False full multi-cycle override
        h2, _ = self.wf["hydrate_session_args"]({"track": "stone", "cycles_per_slice": 3}, {})
        self.assertFalse(h2["stop_after_one_cycle"])
        self.assertEqual(h2["cycles_per_slice"], 3)
        h3, _ = self.wf["hydrate_session_args"]({"track": "stone", "single_cycle": False}, {})
        self.assertFalse(h3["stop_after_one_cycle"])
        self.assertEqual(h3["cycles_per_slice"], 999)

        # check_track_required fires when tracks exist and root RESEARCH_STATE.md does not, plus request_carbon_next=True coercion
        with self._sandbox(track="stone") as root:
            self.assertEqual(self.wf["check_track_required"]("", root), ["stone"])
            self.assertIsNone(self.wf["check_track_required"]("stone", root))
            self.wf["_init_runtime_context"]({"track": "stone", "request_carbon_next": True})
            self.assertEqual(self.wf["request_carbon_next"], "proof_crux")

    # 12. Stdlib discovery primitives (exact LP + Farkas, QExt, closure quotient, orbit LP, RK4)
    def test_12_stdlib_discovery_primitives(self) -> None:
        sdp = self.sdp
        r_opt = sdp.solve_lp_exact([3, 2], [[1, 1], [1, 0], [0, 1]], [4, 2, 3], maximize=True)
        self.assertEqual(r_opt["status"], "optimal")
        self.assertEqual(r_opt["obj"], Fraction(10))
        self.assertEqual(r_opt["x"], [Fraction(2), Fraction(2)])
        self.assertEqual(sum(r_opt["dual_y"][i] * [4, 2, 3][i] for i in range(3)), Fraction(10))

        r_inf = sdp.solve_lp_exact([1], [[1], [-1]], [1, -2])
        self.assertEqual(r_inf["status"], "infeasible")
        fy = r_inf["farkas_y"]
        self.assertTrue(all(v >= 0 for v in fy))
        self.assertGreaterEqual(fy[0] - fy[1], 0)
        self.assertLess(fy[0] - 2 * fy[1], 0)

        r_unb = sdp.solve_lp_exact([1], maximize=True)
        self.assertEqual(r_unb["status"], "unbounded")

        q1, q2 = sdp.QExt(1, 1, 2), sdp.QExt(1, -1, 2)
        self.assertEqual(q1 * q2, sdp.QExt(-1, 0, 2))
        self.assertEqual((q1 / q2) * q2, q1)
        with self.assertRaises(ValueError):
            _ = q1 + sdp.QExt(1, 1, 3)

        fc = sdp.finite_closure_quotient([0, 1, 2], lambda a, b: a <= b, lambda a: 1 if a == 0 else a)
        self.assertTrue(fc["valid"])
        self.assertEqual(fc["closed"], [1, 2])
        fc_bad = sdp.finite_closure_quotient([0, 1, 2], lambda a, b: a <= b, lambda a: 0)
        self.assertFalse(fc_bad["valid"])

        orb = sdp.orbit_quotient_lp([1, 1, 1], [[1, 1, 0], [0, 1, 1], [1, 0, 1]], [2, 2, 2], [[1, 2, 0]], maximize=True)
        self.assertEqual(orb["status"], "optimal")
        self.assertEqual(orb["obj"], Fraction(3))
        self.assertEqual(orb["orbit_vars"], 1)
        self.assertEqual(orb["reduced_rows"], 1)

        rk = sdp.rk4_asymptotic_slope(lambda t, y: [2.5], [1.0], 0.0, 10.0, steps=100)
        self.assertAlmostEqual(rk["asymptotic_slopes"][0], 2.5, places=6)

    # 13. Version-string parity (0.5.0) across plugin metadata, rules, docs & all skills
    def test_13_version_string_parity(self) -> None:
        pj = json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(pj["version"], "0.5.0")
        self.assertIn("0.5.0", pj["description"])
        for cmd in ["/mp-critique", "/mp-spar", "/mp-draft"]:
            self.assertIn(cmd, pj["suggestedPrompts"])

        must_have_050 = [
            REPO_ROOT / "README.md",
            REPO_ROOT / "rules" / "AGENTS.md",
            WORKFLOW_PATH,
            PRIMITIVES_PATH,
        ] + sorted((REPO_ROOT / "skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(list((REPO_ROOT / "skills").glob("*/SKILL.md"))), 11)
        for fp in must_have_050:
            txt = fp.read_text(encoding="utf-8")
            self.assertIn("0.5.0", txt, f"Missing 0.5.0 version string in {fp.relative_to(REPO_ROOT)}")
            # Ensure no stale 0.4.9 / 0.4.8 active headers in skills, README, AGENTS.md, or primitives
            if fp != WORKFLOW_PATH:
                self.assertNotIn("v0.4.9", txt, f"Stale v0.4.9 in {fp.relative_to(REPO_ROOT)}")
                self.assertNotIn("v0.4.8", txt, f"Stale v0.4.8 in {fp.relative_to(REPO_ROOT)}")

    # 14. Confidentiality Firewall scan across all tracked AND untracked repository files
    def test_14_confidentiality_firewall_scan(self) -> None:
        all_disk_files = [
            str(p.relative_to(REPO_ROOT)).replace("\\", "/")
            for p in REPO_ROOT.rglob("*")
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
        ]
        res = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "ls-files"],
            capture_output=True, text=True, check=False,
        )
        tracked = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()] if res.returncode == 0 else []
        rel_files = sorted(set(all_disk_files) | set(tracked))

        generic_patterns = [
            (r"[A-Za-z]:[/\\]Users[/\\](?!<user>)", "Windows OS user path"),
            (r"(?<![A-Za-z0-9_])/Users/[A-Za-z0-9_.-]+/", "macOS OS user path"),
            (r"(?<![A-Za-z0-9_])/home/[A-Za-z0-9_.-]+/", "Linux OS user path"),
            (r"antigravity[/\\]brain", "Antigravity brain artifact path"),
            (r"conversation://[0-9a-f-]{8,}", "Internal conversation link"),
            (r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", "Raw UUID"),
        ]
        custom_rx = os.environ.get("MP_CONFIDENTIALITY_REGEX", "").strip()
        if custom_rx:
            generic_patterns.append((custom_rx, "MP_CONFIDENTIALITY_REGEX private term"))

        hits = []
        for rel in rel_files:
            if rel == "tests/test_workflow_invariants.py":
                continue
            fp = REPO_ROOT / rel
            if not fp.is_file():
                continue
            try:
                txt = fp.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for rx, label in generic_patterns:
                m = re.search(rx, txt, re.IGNORECASE)
                if m:
                    hits.append(f"{rel}: [{label}] matched {m.group(0)!r}")
        self.assertEqual(hits, [], "Confidentiality Firewall violations:\n" + "\n".join(hits))


if __name__ == "__main__":
    unittest.main()
