"""Zero-token stdlib invariant test suite for Machina Ponens v0.5.1.

Run via:
    python -m unittest discover -s tests -v

Target runtime: < 2 seconds, 0 LLM tokens, 100% Python stdlib, 100% generic
textbook mathematics (finite posets, Stone duality, compact Hausdorff spaces,
rational LPs, Q(sqrt(2))). Accepts optional env var `MP_CONFIDENTIALITY_REGEX`
for local private-vocabulary pre-commit leak scanning.
"""
import ast
import asyncio
import contextlib
from fractions import Fraction
import io
import json
import os
from pathlib import Path
import re
import subprocess
import symtable
import sys
import tempfile
import time
import unittest
import warnings

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / "skills" / "research-cycle" / "scripts" / "cycle_workflow.py"
LINTER_PATH = REPO_ROOT / "skills" / "research-cycle" / "scripts" / "lint_author_style.py"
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
        ln_src = LINTER_PATH.read_text(encoding="utf-8")
        with warnings.catch_warnings():
            warnings.simplefilter("error", SyntaxWarning)
            compile(wf_src, str(WORKFLOW_PATH), "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
            compile(pr_src, str(PRIMITIVES_PATH), "exec")
            compile(ln_src, str(LINTER_PATH), "exec")
        self.assertLessEqual(len(pr_src.splitlines()), 430)
        self.assertLessEqual(len(ln_src.splitlines()), 180)
        self.assertEqual(self.wf["MP_VERSION"], "0.5.1")

        # Compiler-grade symtable check: zero UnboundLocalError read-before-assign bugs across ALL functions!
        prefix = wf_src.split(ENTRYPOINT_MARKER, 1)[0]
        tree = ast.parse(prefix, filename=str(WORKFLOW_PATH))
        st_root = symtable.symtable(prefix, str(WORKFLOW_PATH), "exec")
        func_nodes = {
            (n.name, n.lineno): n
            for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        unbound_bugs = []

        def _audit_tbl(tbl) -> None:
            if tbl.get_type() == "function":
                node = func_nodes.get((tbl.get_name(), tbl.get_lineno()))
                if node is not None:
                    first_load = {}
                    first_store = {}

                    def _walk_own(n) -> None:
                        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                            first_store.setdefault(n.name, n.lineno)
                            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                                for d in n.decorator_list:
                                    _walk_own(d)
                                for d in n.args.defaults + [x for x in n.args.kw_defaults if x]:
                                    _walk_own(d)
                            return
                        if isinstance(n, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                            if not isinstance(n, ast.Lambda) and n.generators:
                                _walk_own(n.generators[0].iter)
                            return
                        if isinstance(n, ast.ExceptHandler):
                            if n.type:
                                _walk_own(n.type)
                            if n.name:
                                first_store.setdefault(n.name, n.lineno)
                            for b in n.body:
                                _walk_own(b)
                            return
                        if isinstance(n, (ast.Import, ast.ImportFrom)):
                            for a in n.names:
                                first_store.setdefault(a.asname or a.name.split(".")[0], n.lineno)
                            return
                        if isinstance(n, ast.Name):
                            if isinstance(n.ctx, ast.Load):
                                first_load.setdefault(n.id, n.lineno)
                            elif isinstance(n.ctx, ast.Store):
                                first_store.setdefault(n.id, n.lineno)
                        for ch in ast.iter_child_nodes(n):
                            _walk_own(ch)

                    for s in node.body:
                        _walk_own(s)
                    for sym in tbl.get_symbols():
                        nm = sym.get_name()
                        if sym.is_local() and not sym.is_parameter() and not sym.is_declared_global() and not sym.is_free():
                            ld, st = first_load.get(nm), first_store.get(nm)
                            if ld is not None and (st is None or ld < st):
                                unbound_bugs.append(f"{tbl.get_name()} (L{tbl.get_lineno()}): '{nm}' loaded L{ld} before assigned L{st}")
            for child in tbl.get_children():
                _audit_tbl(child)

        _audit_tbl(st_root)
        self.assertEqual(unbound_bugs, [], f"UnboundLocalError scoping bugs detected: {unbound_bugs}")

    # 2. Unification counter, stop-word-safe retirement validation & 5-pass hard ceiling (W4-1, U4.1, U30.2, v0.5.1)
    def test_02_unification_counter_and_retirement_validation(self) -> None:
        self.assertEqual(self.wf["MAX_PASSES_WITHOUT_UNIFY"], 5)
        upd = self.wf["update_unify_state_after_pass"]
        # Non-unify pass NEVER resets notes_since_last_unify or consolidates spine
        n1, sp1 = upd(2, False, False, "VERIFIED", "CRISP", "notes/c3.md")
        self.assertEqual(n1, 3)
        self.assertFalse(sp1)
        # Unify pass with NEEDS_RECAST and 0 genuine retirements does NOT reset
        n2, sp2 = upd(3, False, True, "VERIFIED", "NEEDS_RECAST", "notes/c4.md", genuine_retired_count=0)
        self.assertEqual(n2, 4)
        self.assertFalse(sp2)
        # Dedicated VERIFIED unify pass with NEEDS_RECAST + >= 1 genuine retirement DOES reset
        n2b, sp2b = upd(3, False, True, "VERIFIED", "NEEDS_RECAST", "notes/c4.md", genuine_retired_count=1)
        self.assertEqual(n2b, 0)
        self.assertFalse(sp2b)
        # Dedicated VERIFIED + CRISP unify pass resets to 0 & consolidates working spine
        n3, sp3 = upd(4, False, True, "VERIFIED", "CRISP", "notes/c5.md")
        self.assertEqual(n3, 0)
        self.assertTrue(sp3)
        # Validate retirements strictly against pre-cycle §1-§2 identifiers (stop-word safe!)
        pre_state = (
            "## 1. Active Spines\n| `$L_1$` | Old localic causal order spine | `[CYCLE-AUXILIARY: C1]` |\n"
            "## 2. Core Paper Spine\n| `OldProp` | `[VERIFIED]` | `notes/c1.md` | old |\n"
        )
        ids = self.wf["extract_state_active_identifiers"](pre_state)
        valid_r, invalid_r = self.wf["validate_retired_formulations"](
            [
                "OldProp subsumed by unified Stone lemma",
                "No-go obstruction for non-Boolean poset",
                "Generic localic causal order remark with zero identifier overlap",
            ],
            ids,
        )
        self.assertEqual(len(valid_r), 1)
        self.assertEqual(len(invalid_r), 2)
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
        # Zero-data-loss live draft protection across cleanup & non-quota Referee errors
        self.assertIn("def _live_draft_preserve_set", src)
        self.assertIn("if active_carbon_draft_path and not fast_wrap_up:", src)
        self.assertIn("fast_brief_rel = f\"{briefs_dir}/{session_stamp}_fast_wrapup.md\"", src)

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
                note_metrics={"structural_theorem_count": 1, "full_bytes": 33000, "effective_max_bytes": 32000, "body_words": 2300, "max_body_words": 2200},
            )
            self.assertTrue(debt_ov)
            self.assertEqual(ref_ov["clarity_verdict"], "NEEDS_RECAST")
            self.assertGreaterEqual(len(clamps_ov), 1)

            # v0.5.1: Classical-track constructive-only foundation escape hatch clamp + definition/symbol-soup bloat clamp
            ref_con = dict(ref_taut, clarity_verdict="CRISP", tautology_clause_detected=False, novelty_verdict="GENUINELY_NEW", framework_role="UNIFYING_CONCEPT", retired_formulations=["OldProp"])
            clamps_con, _ = self.wf["apply_verdict_clamp"](
                ref_con, foundation="classical", is_unify_pass=True,
                note_metrics={"has_constructive_only_foundation": True, "definition_bloat": True, "new_definition_count": 5, "symbol_soup_paragraphs": 1},
            )
            self.assertEqual(ref_con["framework_role"], "CONSTRUCTIVE_ONLY")
            self.assertEqual(ref_con["novelty_verdict"], "SHARPENS_PRIOR_ART")
            self.assertEqual(ref_con["clarity_verdict"], "NEEDS_RECAST")
            self.assertGreaterEqual(len(clamps_con), 2)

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
            short_many_lines = (
                "# Single Theorem\n\n## Theorem 1\n"
                "[Ambient: finite Boolean algebra | Foundation: classical (ZFC) | Frozen-Quantifiers: finite]\n"
                + "\n".join(f"- Step {i} holds." for i in range(380))
            )
            m_short = self.wf["analyze_note_structure"](short_many_lines, charter_max_bytes=32_000, is_unify=False)
            self.assertFalse(m_short["needs_split"], m_short)
            self.assertEqual(m_short["missing_metadata_headers"], 0)
            self.assertFalse(m_short["definition_bloat"])

            # v0.5.1: Symbol-soup paragraph (>= 6 inline :=), >3 new definitions, >=4-part omnibus Lemma & constructive foundation detection
            soup_note = (
                "# Soup Note\n\n"
                "## Definition 1\nA.\n## Definition 2\nB.\n## Definition 3\nC.\n## Definition 4\nD.\n\n"
                "Let $a := 1$, $b := 2$, $c := 3$, $d := 4$, $e := 5$, $f := 6$ in one dense paragraph.\n\n"
                "## Lemma 1\n[Ambient: elementary topos with NNO | Foundation: constructive (IZF) | Frozen-Quantifiers: none]\n"
                "(a) First.\n(b) Second.\n(c) Third.\n(d) Fourth.\n\n"
                "## Theorem 1\nMissing metadata header here.\n"
            )
            m_soup = self.wf["analyze_note_structure"](soup_note, is_unify=False)
            self.assertEqual(m_soup["new_definition_count"], 4)
            self.assertEqual(m_soup["symbol_soup_paragraphs"], 1)
            self.assertTrue(m_soup["definition_bloat"])
            self.assertGreaterEqual(m_soup["disguised_omnibus_lemma_parts"], 4)
            self.assertEqual(m_soup["missing_metadata_headers"], 1)
            self.assertTrue(m_soup["has_constructive_only_foundation"])
            self.assertTrue(m_soup["needs_split"])

            # Spaced multi-bullet Def. 1 symbol wall (>= 7 `:=` inside one Definition block) surfaces as advisory note!
            def_wall = (
                "# Def Wall\n\n## Definition 1\n"
                + "\n\n".join(f"- $x_{i} := {i}$" for i in range(7))
                + "\n\n## Theorem 1\n[Ambient: finite poset | Foundation: classical (ZFC) | Frozen-Quantifiers: finite]\nDone.\n"
            )
            m_wall = self.wf["analyze_note_structure"](def_wall, is_unify=False)
            self.assertGreaterEqual(m_wall["symbol_soup_paragraphs"], 1)
            self.assertTrue(m_wall["advisory_notes"])
            self.assertFalse(m_wall["definition_bloat"])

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

            # v0.5.1: Charter §6 is 100% human-owned; hypothesis refutations log into RESEARCH_STATE.md §4!
            tc_before = tc_p.read_text(encoding="utf-8")
            self.assertTrue(self.wf["reconcile_charter_hypothesis_refutation"]("cycle-2", "Old finiteness assumption fails.", "notes/c2.md"))
            self.assertEqual(tc_p.read_text(encoding="utf-8"), tc_before)
            self.assertIn("[CHARTER HYPOTHESIS REFUTED — Pass cycle-2", state_p.read_text(encoding="utf-8"))
            no_auto_collapse = self.wf["_collapse_superseded_charter_sec6"]([
                "## 6. Standing User Steers & Framing",
                "- Human rule 1", "- [AUTO-AMENDED] Should not supersede human steers"
            ])
            self.assertFalse(any("Historical / Superseded" in ln for ln in no_auto_collapse))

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
                "auto_notes/tracks/stone/CONCEPT_GUIDE_ARCHIVE.md",
                "auto_notes/tracks/stone/briefs/2026-01-01_1200_fast_wrapup.md",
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

        # v0.5.1: Affiliation / email / \ls letterspacing stripping in _extract_all_authors_balanced
        messy_tex = (
            "\\author{\\ls{M. H. Stone}\\\\ Department of Mathematics\\email{stone@example.edu}}\n"
            "\\author{H. A. Priestley\\affil{Oxford University}}\n"
        )
        authors_clean = self.wf["_extract_all_authors_balanced"](messy_tex)
        self.assertIn("M. H. Stone", authors_clean)
        self.assertIn("H. A. Priestley", authors_clean)
        self.assertNotIn("Department of Mathematics", authors_clean)
        self.assertNotIn("example.edu", authors_clean)
        self.assertNotIn("Oxford", authors_clean)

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
            closed_n = self.wf["apply_backlog_closures"](["Finite poset duality check", "duality"], "cycle-1")
            self.assertEqual(closed_n, 1)
            bl_after = bl_p.read_text(encoding="utf-8")
            self.assertIn("[DONE — cycle-1] Finite poset duality check", bl_after)
            self.assertIn("Keep open lead", bl_after)

            # v0.5.1: Sibling-track protection in compact_oversized_literature_md
            sib_dir = root / "auto_notes" / "tracks" / "sibling"
            sib_dir.mkdir(parents=True, exist_ok=True)
            (sib_dir / "TRACK_CHARTER.md").write_text("# Sibling\nCites Johnstone (1982).\n", encoding="utf-8")
            big_entries = [
                f"- **Author{i} ({1980 + (i % 40)})**, *Paper {i}* (`arXiv:2401.{i:05d}`): " + ("summary " * 45)
                for i in range(60)
            ]
            big_entries.insert(0, "- **Johnstone (1982)**, *Stone Spaces*: foundational locale text.")
            lit_p.write_text(
                "# Cached Literature Index\n\n## 1. Paywalled / Institutional-Access PDFs Only\n\n"
                "## 2. Compact Cached Papers Index\n" + "\n".join(big_entries) + "\n",
                encoding="utf-8",
            )
            comp_msg = self.wf["compact_oversized_literature_md"](12_000)
            self.assertTrue(comp_msg)
            self.assertIn("Johnstone (1982)", lit_p.read_text(encoding="utf-8"))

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
            # AND `(C1)-(C4)` axiom labels in §2 must NOT be miscounted as bundled cycle links (v0.5.1)!
            good_spine_with_table = (
                "# Research State\n## 1. Current\n"
                "### Active Working Spine (Provisional — Open to Falsification)\n"
                + (" ".join(["short"] * 80)) + "\n\n"
                "| Symbol | Concrete Def | Provenance |\n| :--- | :--- | :--- |\n"
                + "\n".join(f"| `$S_{i}$` | " + ("word " * 30) + " | `[CHARTER-NATIVE]` |" for i in range(6))
                + "\n\n## 2. Core Paper Spine\n| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
                "| Axioms (C1)-(C4) equivalence | `[VERIFIED]` | [c1](notes/c1.md) | (C1), (C2), (C3), (C4) hold |\n"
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

            # Executable testbed.py regression gate with auto-injected PYTHONPATH for stdlib_discovery_primitives + TESTBED_SUMMARY (v0.5.1)
            tb = tdir / "notes" / "checks" / "testbed.py"
            tb.parent.mkdir(parents=True, exist_ok=True)
            tb.write_text(
                "import stdlib_discovery_primitives as sdp\n"
                "assert sdp.QExt(1, 1, 2) > 2\n"
                "print('TESTBED_SUMMARY: 3/3 prototypes ok')\n",
                encoding="utf-8",
            )
            ok_pass, msg_pass = self.wf["run_testbed_regression_gate"]()
            self.assertTrue(ok_pass, msg_pass)
            self.assertIn("TESTBED_SUMMARY", msg_pass)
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

        # v0.5.1: Active-runtime clock survives 25h pause via remaining_active_seconds + 7-day TTL
        self.assertEqual(self.wf["SESSION_STATE_TTL_SEC"], 7 * 86400.0)
        saved_paused = {
            "session_id": "s2", "track": "stone", "duration_minutes": 240,
            "session_deadline_epoch": time.time() - 90000.0,  # 25h ago wall-clock!
            "remaining_active_seconds": 7200.0,  # 2h active time left!
            "pending_regular_draft_path": "auto_notes/tracks/stone/notes/_draft_cycle-3.md",
        }
        h_pause, resumed_p = self.wf["hydrate_session_args"](
            {"track": "stone", "session_id": "s2", "resume_session": True},
            saved_paused,
        )
        self.assertTrue(resumed_p)
        self.assertGreater(h_pause["session_deadline_epoch"] - time.time(), 7100.0)
        self.assertEqual(h_pause["pending_regular_draft_path"], "auto_notes/tracks/stone/notes/_draft_cycle-3.md")

        # check_track_required, request_carbon_next, last_campaign_referee_cycle_in default & spine_archetype (v0.5.1)
        with self._sandbox(track="stone") as root:
            self.assertEqual(self.wf["check_track_required"]("", root), ["stone"])
            self.assertIsNone(self.wf["check_track_required"]("stone", root))
            self.wf["_init_runtime_context"]({"track": "stone", "request_carbon_next": True, "cycle_offset": 12})
            self.assertEqual(self.wf["request_carbon_next"], "proof_crux")
            self.assertEqual(self.wf["last_campaign_referee_cycle_in"], 12)
            self.assertEqual(self.wf["resolve_spine_archetype"](), "axiomatic_framework")
            self.assertEqual(len(self.wf["init_default_foundational_ladder"]("axiomatic_framework")), 4)
            tc_p = root / "auto_notes" / "tracks" / "stone" / "TRACK_CHARTER.md"
            tc_p.write_text(tc_p.read_text(encoding="utf-8") + "\n- **Spine archetype:** concrete_object_program\n", encoding="utf-8")
            self.assertEqual(self.wf["resolve_spine_archetype"](), "concrete_object_program")
            self.assertEqual(len(self.wf["init_default_foundational_ladder"]("concrete_object_program")), 4)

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
        # v0.5.1: Exact zero-float QExt sign(), ordering, abs, reflected ops & hashing
        self.assertEqual(sdp.QExt(141421356, -100000000, 2).sign(), -1)  # 1.41421356 < sqrt(2)
        self.assertEqual(sdp.QExt(141421357, -100000000, 2).sign(), 1)   # 1.41421357 > sqrt(2)
        self.assertTrue(q2 < 0 < q1)
        self.assertTrue(q1 > 2)
        self.assertEqual(abs(q2), sdp.QExt(-1, 1, 2))
        self.assertEqual(2 - q1, sdp.QExt(1, -1, 2))
        self.assertEqual(1 / q1, sdp.QExt(-1, 1, 2))
        self.assertEqual(hash(sdp.QExt(3, 0, 2)), hash(Fraction(3)))
        with self.assertRaises(ValueError):
            _ = q1 + sdp.QExt(1, 1, 3)
        with self.assertRaises(ValueError):
            _ = sdp.QExt(1, 1, -1).sign()

        # v0.5.1: FinitePoset (downsets, co-Heyting subtraction, height, p-morphisms & products)
        chain2 = sdp.FinitePoset([0, 1], [(0, 1)])
        self.assertTrue(chain2.is_valid())
        self.assertEqual(chain2.height(), 2)
        self.assertEqual(len(chain2.downsets()), 3)
        self.assertEqual(chain2.coheyting_sub(frozenset({0, 1}), frozenset({0})), frozenset({0, 1}))
        # Constant map to bottom on 2-chain is monotone but NOT an upward p-morphism (open-map check!)
        self.assertTrue(chain2.is_monotone(chain2, {0: 0, 1: 0}))
        self.assertTrue(chain2.is_p_morphism(chain2, {0: 0, 1: 0}, direction="down"))
        self.assertFalse(chain2.is_p_morphism(chain2, {0: 0, 1: 0}, direction="up"))
        prod = chain2.product(chain2)
        self.assertEqual(prod.height(), 3)  # Height jump on binary product!
        self.assertEqual(len(prod.downsets()), 6)
        self.assertFalse(sdp.FinitePoset([0, 1], [(0, 1), (1, 0)]).is_valid())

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

    # 13. Version-string parity (0.5.1) across plugin metadata, rules, docs & all skills
    def test_13_version_string_parity(self) -> None:
        pj = json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(pj["version"], "0.5.1")
        self.assertIn("0.5.1", pj["description"])
        for cmd in ["/mp-critique", "/mp-spar", "/mp-draft"]:
            self.assertIn(cmd, pj["suggestedPrompts"])

        agents_md_bytes = len((REPO_ROOT / "rules" / "AGENTS.md").read_bytes())
        self.assertLessEqual(
            agents_md_bytes,
            19_000,
            f"rules/AGENTS.md ({agents_md_bytes} B) must stay strictly <= 19,000 B (well below Antigravity's 24,000-byte per-rule truncation cliff)!",
        )
        agents_md_txt = (REPO_ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
        for pillar_kw in (
            "Hofmann--Lawson",
            "Significance Test",
            "Full-and-faithfulness trap",
            "One-Way Downward Refactoring",
            "Finite-Example Collapse Fallacy",
            "terminological camouflage",
            "Decompile coined jargon",
            "Two Chairs",
            "manuscript/",
        ):
            self.assertIn(pillar_kw, agents_md_txt, f"Missing anti-slop pillar {pillar_kw!r} in rules/AGENTS.md")

        must_have_051 = [
            REPO_ROOT / "README.md",
            REPO_ROOT / "rules" / "AGENTS.md",
            WORKFLOW_PATH,
            PRIMITIVES_PATH,
            LINTER_PATH,
            REPO_ROOT / "skills" / "research-cycle" / "resources" / "LITERATURE.template.md",
            REPO_ROOT / "skills" / "research-cycle" / "resources" / "RESEARCH_STATE.template.md",
        ] + sorted((REPO_ROOT / "skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(list((REPO_ROOT / "skills").glob("*/SKILL.md"))), 11)
        for fp in must_have_051:
            txt = fp.read_text(encoding="utf-8")
            self.assertIn("0.5.1", txt, f"Missing 0.5.1 version string in {fp.relative_to(REPO_ROOT)}")
            if fp != WORKFLOW_PATH:
                self.assertNotIn("v0.5.0", txt, f"Stale v0.5.0 in {fp.relative_to(REPO_ROOT)}")
                self.assertNotIn("v0.4.9", txt, f"Stale v0.4.9 in {fp.relative_to(REPO_ROOT)}")
                self.assertNotIn("v0.4.8", txt, f"Stale v0.4.8 in {fp.relative_to(REPO_ROOT)}")

    # 15. v0.5.1 Dependency-regime gate, invalidation stamping, style/query linters, CONCEPT_GUIDE archive & schema order
    def test_15_v051_dependency_audit_invalidation_lint_and_guide(self) -> None:
        # Schema ordering checks (Pure Proof-First Cold Referee, State Scribe, PI Definition Decompilation & Round-2 Abort!)
        ref_req = self.wf["REFEREE_SCHEMA"]["required"]
        self.assertEqual(
            ref_req[:5],
            [
                "proof_skeleton_steps",
                "cited_dependency_hypothesis_audit",
                "hardest_nonfinite_step_attack",
                "hostile_rejection_case",
                "definition_and_unification_quality_audit",
            ],
        )
        self.assertEqual(
            self.wf["STATE_SCRIBE_SCHEMA"]["required"],
            ["updated_state", "updated_literature", "updated_concept_guide", "summary"],
        )
        self.assertIn("peeled_or_trivial_abort", self.wf["EXPLORER_SCHEMA"]["properties"]["status"]["enum"])
        self.assertIn("definition_decompilation_and_smell_check", self.wf["PI_CRITIC_SCHEMA"]["required"])
        self.assertIn("target_core_pillar", self.wf["PI_CRITIC_SCHEMA"]["required"])
        cr_req = self.wf["CAMPAIGN_REFEREE_SCHEMA"]["required"]
        self.assertEqual(cr_req[0], "jargon_free_textbook_decompilation")
        self.assertEqual(self.wf["PI_CRITIC_SCHEMA"]["required"][0], "community_native_search_terms")
        self.assertEqual(self.wf["PRIOR_ART_SCHEMA"]["required"][0], "community_native_search_terms")

        # Search query linter catches Yes/No questions & Boolean OR/AND chains
        self.assertTrue(self.wf["lint_search_query"]("Does every locally compact locale have points?"))
        self.assertTrue(self.wf["lint_search_query"]("Stone duality OR Priestley duality AND Esakia"))
        self.assertEqual(self.wf["lint_search_query"]("Hofmann Lawson 1978 locally compact locales spatiality"), [])

        # Author style linter (.md & .tex) + CLI execution
        bad_md = "This breakthrough — crucially — uses [PROVED HERE] and \\label{thm:foo}."
        md_res = self.wf["lint_author_style"](bad_md, is_tex=False)
        self.assertFalse(md_res["ok"])
        self.assertGreaterEqual(md_res["issue_count"], 4, md_res)
        bad_tex = "We analyze this phenomenon in detail. Another sentence on the same line --- with an em-dash.\n"
        tex_res = self.wf["lint_author_style"](bad_tex, is_tex=True)
        self.assertFalse(tex_res["ok"])
        self.assertGreaterEqual(tex_res["issue_count"], 3, tex_res)

        with self._sandbox(track="stone") as root:
            tdir = root / "auto_notes" / "tracks" / "stone"
            # Dependency-regime gate: broken GAP dep + Foundation Leakage (pure ZF citing ZFC)
            (tdir / "notes" / "2026-01-01_cycle-1_zfc.md").write_text(
                "# Cycle 1\n\n## Theorem 1\n[Ambient: compact Hausdorff | Foundation: classical (ZFC) | Frozen-Quantifiers: none]\nProof.\n",
                encoding="utf-8",
            )
            (tdir / "notes" / "2026-01-01_cycle-2_gap.md").write_text(
                "# Cycle 2\n\n## Lemma 1\n[Ambient: finite poset | Foundation: pure ZF | Frozen-Quantifiers: finite]\nGap.\n",
                encoding="utf-8",
            )
            (tdir / "RESULTS.tsv").write_text(
                "date\tcycle\tnode\trigor\tclarity\tnote_file\ttakeaway\n"
                "2026-01-01 10:00\t1\tZFC Lemma\tVERIFIED\tCRISP|SHARPENS_PRIOR_ART\tnotes/2026-01-01_cycle-1_zfc.md\tok\n"
                "2026-01-01 11:00\t2\tGap Lemma\tGAP\tNEEDS_RECAST|SHARPENS_PRIOR_ART\tnotes/2026-01-01_cycle-2_gap.md\tgap\n",
                encoding="utf-8",
            )
            draft_leak = (
                "# Cycle 3\n\n## Theorem 1\n[Ambient: compact Hausdorff | Foundation: pure ZF | Frozen-Quantifiers: none]\n"
                "By [VERIFIED-INTERNAL: Cycle 1, Theorem 1] and [VERIFIED-INTERNAL: Cycle 2, Lemma 1], done.\n"
            )
            dep_rep = self.wf["audit_internal_dependencies"](draft_leak)
            self.assertFalse(dep_rep["ok"])
            self.assertTrue(any("`2`" in b and "GAP" in b for b in dep_rep["broken_deps"]), dep_rep)
            self.assertTrue(any("classical (ZFC)" in f for f in dep_rep["foundation_leakage"]), dep_rep)
            self.assertTrue(any("classical (ZFC)" in h for h in dep_rep["dependency_headers"]), dep_rep)

            # Invalidation stamping in RESEARCH_STATE.md §2
            st_p = tdir / "RESEARCH_STATE.md"
            st_p.write_text(
                "# Research State\n## 2. Core Paper Spine\n"
                "| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
                "| ZFC Lemma | `[VERIFIED]` | `notes/2026-01-01_cycle-1_zfc.md` | ok |\n",
                encoding="utf-8",
            )
            n_st = self.wf["stamp_invalidated_notes_in_state"](["2026-01-01_cycle-1_zfc.md"])
            self.assertEqual(n_st, 1)
            self.assertIn("[REOPENED BY REFEREE_AUDIT]", st_p.read_text(encoding="utf-8"))

            # CONCEPT_GUIDE.md archival rolls overflow §2 entries into CONCEPT_GUIDE_ARCHIVE.md preserving §1
            cg_p = tdir / "CONCEPT_GUIDE.md"
            qa_blocks = "\n".join(f"### Entry {i}\n" + ("word " * 120) + "\n" for i in range(12))
            cg_p.write_text(
                "# Concept Guide\n\n## 1. Core Definitions, Prototypes & Intuition\nKeep this section intact.\n\n"
                "## 2. Sparring & Clarifying Q&A\n\n" + qa_blocks,
                encoding="utf-8",
            )
            rolled = self.wf["sync_and_archive_concept_guide"](max_bytes=3500)
            self.assertTrue(rolled and "Archived" in rolled, rolled)
            self.assertIn("Keep this section intact.", cg_p.read_text(encoding="utf-8"))
            self.assertTrue((tdir / "CONCEPT_GUIDE_ARCHIVE.md").is_file())

            # Dynamic n_lines chunking in format_recent_notes_for_proof_reading (no hardcoded EndLine=320!)
            long_note = tdir / "notes" / "2026-01-01_cycle-4_long.md"
            long_note.write_text("# Long\n" + "\n".join(f"Line {i} " + ("x" * 70) for i in range(520)), encoding="utf-8")
            fmt_out = self.wf["format_recent_notes_for_proof_reading"]([(str(long_note), long_note.stat().st_size)])
            self.assertNotIn("EndLine=320", fmt_out)
            self.assertIn("EndLine=521", fmt_out)

            # Standalone lint_author_style.py CLI test
            good_snip = root / "good_snippet.tex"
            good_snip.write_text("\\begin{lemma}\nEvery finite Boolean algebra is atomic.\n\\end{lemma}\n", encoding="utf-8")
            r_cli = subprocess.run([sys.executable, str(LINTER_PATH), str(good_snip)], capture_output=True, text=True)
            self.assertEqual(r_cli.returncode, 0, r_cli.stdout + r_cli.stderr)

    # 16. Pass-2 Rigor & Verification Upgrades: QExt squarefree/float safety, 5-tier lattice, cited scripts, spine lock & durable ladder
    def test_16_pass2_rigor_and_verification_upgrades(self) -> None:
        sdp = self.sdp
        # QExt squarefree canonicalization & zero-float / bool rejection
        self.assertEqual(sdp.QExt(2, -1, 4), 0)
        self.assertEqual(sdp.QExt(2, -1, 4).b, Fraction(0))
        self.assertEqual(sdp.QExt(0, 1, 8) + sdp.QExt(0, 1, 2), sdp.QExt(0, 3, 2))
        self.assertEqual(sdp.QExt(1, 0, 9), 1)
        self.assertFalse(sdp.QExt(1, 0, 2) == 1.0)
        self.assertFalse(sdp.QExt(1, 0, 2) == True)
        with self.assertRaises(TypeError):
            _ = sdp.QExt(1.5, 0, 2)
        with self.assertRaises(TypeError):
            _ = sdp.QExt(True, 0, 2)
        with self.assertRaises(TypeError):
            _ = sdp.QExt(1, 0, 2) < 1.5
        with self.assertRaises(TypeError):
            _ = sdp.QExt(1, 0, 2) + 0.5
        # FinitePoset product fast path (auto_close=False) remains strictly transitive & antisymmetric
        c3 = sdp.FinitePoset([0, 1, 2], [(0, 1), (1, 2)])
        p3 = c3.product(c3)
        self.assertTrue(p3.is_valid())
        self.assertEqual(p3.height(), 5)

        # 5-tier Foundation Lattice strict ordering
        tier = self.wf["classify_foundation_tier"]
        self.assertEqual(tier("constructive (IZF / topos)"), 0)
        self.assertEqual(tier("pure ZF"), 1)
        self.assertEqual(tier("ZF + DC / BPI"), 2)
        self.assertEqual(tier("classical (ZFC)"), 3)
        self.assertEqual(tier("ZFC + CH"), 4)

        with self._sandbox(track="stone") as root:
            tdir = root / "auto_notes" / "tracks" / "stone"
            (tdir / "notes" / "2026-01-01_cycle-1_zf.md").write_text(
                "# Cycle 1\n\n## Theorem 1\n[Ambient: compact | Foundation: pure ZF | Frozen-Quantifiers: none]\nProof.\n",
                encoding="utf-8",
            )
            (tdir / "notes" / "2026-01-01_cycle-2_reopened.md").write_text(
                "# Cycle 2\n\n## Lemma 1\n[Ambient: finite | Foundation: constructive (IZF) | Frozen-Quantifiers: none]\nProof.\n",
                encoding="utf-8",
            )
            (tdir / "RESULTS.tsv").write_text(
                "date\tcycle\tnode\trigor\tclarity\tnote_file\ttakeaway\n"
                "2026-01-01 10:00\t1\tZF Thm\tVERIFIED\tCRISP|SHARPENS_PRIOR_ART\tnotes/2026-01-01_cycle-1_zf.md\tok\n"
                "2026-01-01 11:00\t2\tReopened Lem\tVERIFIED\tCRISP|SHARPENS_PRIOR_ART\tnotes/2026-01-01_cycle-2_reopened.md\tok\n",
                encoding="utf-8",
            )
            # Persistent [REOPENED BY REFEREE_AUDIT] in RESEARCH_STATE.md §2 catches invalidated dep even with NO REFEREE_AUDIT.md!
            (tdir / "RESEARCH_STATE.md").write_text(
                "# Research State\n## 1. Current\n"
                "### Active Working Spine (Provisional — Open to Falsification)\nOriginal canonical spine text.\n\n"
                "## 2. Core Paper Spine\n| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
                "| Reopened Lem | `[REOPENED BY REFEREE_AUDIT]` `[VERIFIED]` | `notes/2026-01-01_cycle-2_reopened.md` | reopened |\n"
                "## 3. Core Theory Pillars (Provisional) & Open Frontiers\n1. Open frontier one.\n",
                encoding="utf-8",
            )
            # Plain note link catches reopened dep, IZF citing pure ZF catches leakage, AND intra-draft ZFC Lemma -> IZF Main Thm catches leakage!
            mixed_draft = (
                "# Cycle 3\n\n"
                "## Lemma 1\n[Ambient: compact | Foundation: classical (ZFC) | Frozen-Quantifiers: none]\nUses AC.\n\n"
                "## Main Theorem\n[Ambient: compact | Foundation: constructive (IZF) | Frozen-Quantifiers: none]\n"
                "By `notes/2026-01-01_cycle-1_zf.md` and `notes/2026-01-01_cycle-2_reopened.md`, and by Lemma 1 above.\n"
            )
            dep_rep = self.wf["audit_internal_dependencies"](mixed_draft, current_cycle_id="3")
            self.assertFalse(dep_rep["ok"])
            self.assertTrue(any("`2`" in b and "invalidated" in b.lower() for b in dep_rep["broken_deps"]), dep_rep)
            self.assertTrue(any("pure ZF" in f for f in dep_rep["foundation_leakage"]), dep_rep)
            self.assertTrue(any("Intra-draft" in f for f in dep_rep["foundation_leakage"]), dep_rep)

            # Casual historical prose mention of a prior GAP/reopened cycle MUST NOT false-block VERIFIED -> GAP!
            gap_closing_draft = (
                "# Cycle 3 Gap Repair\n\n## Main Theorem\n"
                "[Ambient: compact | Foundation: classical (ZFC) | Frozen-Quantifiers: none]\n"
                "In Cycle 2, the prior proof was reopened by the referee. Here we close that gap from scratch.\n"
            )
            dep_soft = self.wf["audit_internal_dependencies"](gap_closing_draft, current_cycle_id="3")
            self.assertTrue(dep_soft["ok"], dep_soft)
            self.assertEqual(dep_soft["broken_deps"], [])
            self.assertTrue(dep_soft["soft_advisories"], dep_soft)

            # Deterministic cited prover-script execution gate
            chk_dir = tdir / "notes" / "checks"
            chk_dir.mkdir(parents=True, exist_ok=True)
            (chk_dir / "verify_cycle3_ok.py").write_text(
                "import stdlib_discovery_primitives as sdp\nassert sdp.QExt(2, -1, 4) == 0\nprint('OK')\n",
                encoding="utf-8",
            )
            (chk_dir / "verify_cycle3_bad.py").write_text("assert 1 == 2\n", encoding="utf-8")
            rep_ok = self.wf["run_cited_prover_scripts"](
                "Verified via `checks/verify_cycle3_ok.py`. We do not need `testbed.py` yet, and prior `_tmp_pitch_c1_direct.py` was retired.",
                current_cycle_id="3",
            )
            self.assertTrue(rep_ok["ok"], rep_ok)
            self.assertEqual(rep_ok["ran"], ["verify_cycle3_ok.py"])
            self.assertGreaterEqual(len(rep_ok["advisories"]), 2, rep_ok)
            rep_bad = self.wf["run_cited_prover_scripts"](
                "Checked `checks/verify_cycle3_bad.py` and `checks/verify_cycle3_missing.py`.",
                current_cycle_id="3",
            )
            self.assertFalse(rep_bad["ok"], rep_bad)
            self.assertEqual(len(rep_bad["failures"]), 2)

            # Mechanical Spine-Mutation Lock restores ONLY §1 spine prose while preserving non-Symbol tables, ### subheadings & §2-§5 edits!
            orig_st = (
                "# Research State\n## 1. Current\n"
                "### Active Working Spine (Provisional — Open to Falsification)\n"
                "Original canonical spine text.\n\n"
                "| Object | Def | Provenance |\n| :--- | :--- | :--- |\n"
                "| `$X$` | Old row | `[CHARTER-NATIVE]` |\n\n"
                "### Auxiliary Notes\nOriginal note.\n\n"
                "## 2. Core Paper Spine\n| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
            )
            mutated_st = (
                "# Research State\n## 1. Current\n"
                "### Active Working Spine (Provisional — Open to Falsification)\n"
                "UNAUTHORIZED ROUTINE SPINE REWRITE!\n\n"
                "| Object | Def | Provenance |\n| :--- | :--- | :--- |\n"
                "| `$X$` | Updated Scribe table row | `[CHARTER-NATIVE]` |\n\n"
                "### Auxiliary Notes\nUpdated subheading.\n\n"
                "## 2. Core Paper Spine\n| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
                "\n## 4. Dead Ends\n- Keep this legitimate cycle 3 update.\n"
            )
            restored, did_rest = self.wf["restore_spine_section_only"](mutated_st, orig_st)
            self.assertTrue(did_rest)
            self.assertIn("Original canonical spine text.", restored)
            self.assertNotIn("UNAUTHORIZED ROUTINE SPINE REWRITE", restored)
            self.assertIn("Updated Scribe table row", restored)
            self.assertIn("Updated subheading.", restored)
            self.assertIn("Keep this legitimate cycle 3 update.", restored)

            # Durable ultra-compact foundational_ladder persistence (~200 B, goal re-hydrated on parse, excluded from 14KB cap!)
            lad = self.wf["init_default_foundational_ladder"]("axiomatic_framework")
            lad[0]["status"] = "done"
            st_before_bytes = self.wf["validate_research_state_md"](
                (tdir / "RESEARCH_STATE.md").read_text(encoding="utf-8")
            )["utf8_bytes"]
            self.assertTrue(self.wf["sync_ladder_in_research_state"](lad))
            st_after_txt = (tdir / "RESEARCH_STATE.md").read_text(encoding="utf-8")
            m_lad = re.search(r"<!--\s*MP_LADDER_JSON:\s*(\[[^\r\n]+\])\s*-->", st_after_txt)
            self.assertIsNotNone(m_lad)
            self.assertLess(len(m_lad.group(0).encode("utf-8")), 350)
            val_with_lad = self.wf["validate_research_state_md"](st_after_txt)
            self.assertEqual(val_with_lad["utf8_bytes"], st_before_bytes)
            lad_back = self.wf["parse_ladder_from_research_state"]()
            self.assertEqual(len(lad_back), 4)
            self.assertEqual(lad_back[0]["status"], "done")
            self.assertEqual(lad_back[1]["status"], "open")
            self.assertTrue(lad_back[0]["goal"], "Goal should re-hydrate from default archetype ladder")

            # Verify §1 spine mutation is rigor-gated (`allow_spine_mutation_now`) so failed GAP/REFUTED Stage-1/unify passes cannot overwrite §1!
            wf_src = WORKFLOW_PATH.read_text(encoding="utf-8")
            self.assertIn('allow_spine_mutation_now = bool(\n                allow_spine_mutation and ref_res["rigor_verdict"] in ("VERIFIED", "MINOR_ERRATA")', wf_src)

            # Domain-matched non-finite pathology checklist
            cl_ord = self.wf["select_nonfinite_pathology_checklist"]()
            self.assertIn("Order / Locale / Topos", cl_ord)
            (tdir / "TRACK_CHARTER.md").write_text(
                "# Track Charter\n## 1. Goal\nSobolev space H^1 regularity for nonlinear elliptic PDE and von Neumann operator algebras.\n",
                encoding="utf-8",
            )
            cl_pde = self.wf["select_nonfinite_pathology_checklist"]()
            self.assertIn("Analysis / PDE / Operator Algebras", cl_pde)

    # 17. Pass-2 Theory-Building, Helper Edge Cases & Zero-Ticket-Code Prompt Hygiene
    def test_17_pass2_theory_building_and_prompt_hygiene(self) -> None:
        # Structure gate exemptions: Background Recall, 3-part Universal Property, Stage-1 4-def Quartet
        recall_note = (
            "# Main Note\n\n## Recall (Stone 1936)\nEvery Boolean algebra embeds in a powerset.\n\n"
            "## Main Theorem (Universal Property)\n"
            "[Ambient: finite posets | Foundation: classical (ZFC) | Frozen-Quantifiers: finite]\n"
            "(1) Existence of universal arrow.\n(2) Uniqueness up to canonical iso.\n(3) Naturality in X.\n"
        )
        m_rec = self.wf["analyze_note_structure"](recall_note, is_unify=False, is_stage1=False)
        self.assertEqual(m_rec["structural_theorem_count"], 1, m_rec)
        self.assertFalse(m_rec["needs_split"], m_rec)

        stage1_quartet = (
            "# Stage-1 Genesis\n\n"
            "## Definition 1 (Objects)\nIntrinsic objects.\n\n"
            "## Definition 2 (Morphisms)\nStructure-preserving maps.\n\n"
            "## Definition 3 (Products)\nCategorical product.\n\n"
            "## Definition 4 (Universal Arrow)\nFree construction.\n\n"
            "## Main Theorem\n[Ambient: posets | Foundation: classical (ZFC) | Frozen-Quantifiers: none]\nSeparation holds.\n"
        )
        m_s1 = self.wf["analyze_note_structure"](stage1_quartet, is_unify=False, is_stage1=True)
        self.assertEqual(m_s1["new_definition_count"], 4)
        self.assertFalse(m_s1["definition_bloat"], m_s1)
        m_reg = self.wf["analyze_note_structure"](stage1_quartet, is_unify=False, is_stage1=False)
        self.assertTrue(m_reg["definition_bloat"], m_reg)

        # Inline math `(1)...(2)` is NEVER shredded by enforce_active_direction_atomicity
        inline_math = "Prove whether condition (1) implies condition (2) for every finite poset."
        d_in, q_in = self.wf["enforce_active_direction_atomicity"](inline_math)
        self.assertEqual(d_in, inline_math)
        self.assertEqual(q_in, [])

        # build_thin_return_payload NEVER drops note_path even under tight budget
        fat_np = {
            "status": "cycle_continue",
            "track": "stone",
            "note_path": "auto_notes/tracks/stone/notes/2026-01-01_cycle-1_stone.md",
            "chat_update": "X" * 1600,
            "meta_update": "Y" * 900,
            "thin_next_args": {"track": "stone", "session_id": "s1", "resume_session": True},
        }
        thin_np = self.wf["build_thin_return_payload"](fat_np, max_bytes=350)
        self.assertEqual(thin_np.get("note_path"), fat_np["note_path"])

        with self._sandbox(track="stone") as root:
            tdir = root / "auto_notes" / "tracks" / "stone"
            # Hybrid repo (BOTH root RESEARCH_STATE.md AND auto_notes/tracks/stone/) returns ["root", "stone"]!
            (root / "RESEARCH_STATE.md").write_text("# Root State\n", encoding="utf-8")
            self.assertEqual(self.wf["check_track_required"]("", root), ["root", "stone"])

            # build_charter_and_state_bundle preserves compact root PROJECT_CHARTER.md §4 on named tracks!
            (root / "PROJECT_CHARTER.md").write_text(
                "# Project Charter\n## 1. Vision\nRoot vision.\n"
                "## 4. Known Peeling Walls & Dead Ends\nHofmann-Lawson sentinel_root_sec4_marker.\n"
                "## 6. Standing User Steers\nKeep classical.\n",
                encoding="utf-8",
            )
            bundle_named, _ = self.wf["build_charter_and_state_bundle"](44_000)
            self.assertIn("sentinel_root_sec4_marker", bundle_named)

            # extract_default_focal_target skips [CLOSED BY C1] and - [x] in RESEARCH_STATE.md §3!
            (tdir / "RESEARCH_STATE.md").write_text(
                "# Research State\n## 1. Current\n"
                "### Active Working Spine (Provisional — Open to Falsification)\n"
                "Spine anchored in `notes/2026-01-01_cycle-1_spine.md`.\n\n"
                "## 3. Core Theory Pillars (Provisional) & Open Frontiers\n"
                "1. `[CLOSED BY C1]` First frontier already settled.\n"
                "- [x] Done checkbox frontier.\n"
                "2. Active open frontier on product naturality.\n",
                encoding="utf-8",
            )
            ft = self.wf["extract_default_focal_target"]("", "balanced", "")
            self.assertIn("product naturality", ft)
            self.assertNotIn("already settled", ft)

            # discover_recent_kept_notes resolves track-relative paths, prefers VERIFIED over GAP, and includes §1 spine note!
            (tdir / "notes" / "2026-01-01_cycle-1_spine.md").write_text("# Spine Note\n", encoding="utf-8")
            (tdir / "notes" / "2026-01-01_cycle-2_verified.md").write_text("# Verified Note\n", encoding="utf-8")
            (tdir / "notes" / "2026-01-01_cycle-3_gap.md").write_text("# Gap Note\n", encoding="utf-8")
            (tdir / "RESULTS.tsv").write_text(
                "date\tcycle\tnode\trigor\tclarity\tnote_file\ttakeaway\n"
                "2026-01-01 10:00\t1\tSpine\tVERIFIED\tCRISP|GENUINELY_NEW\tnotes/2026-01-01_cycle-1_spine.md\tok\n"
                "2026-01-01 11:00\t2\tGood\tVERIFIED\tCRISP|SHARPENS_PRIOR_ART\tnotes/2026-01-01_cycle-2_verified.md\tok\n"
                "2026-01-01 12:00\t3\tGap\tGAP\tNEEDS_RECAST|SHARPENS_PRIOR_ART\tnotes/2026-01-01_cycle-3_gap.md\tgap\n",
                encoding="utf-8",
            )
            kept2 = self.wf["discover_recent_kept_notes"](2)
            kept2_names = [Path(p).name for p, _ in kept2]
            self.assertIn("2026-01-01_cycle-1_spine.md", kept2_names)
            self.assertIn("2026-01-01_cycle-2_verified.md", kept2_names)
            self.assertNotIn("2026-01-01_cycle-3_gap.md", kept2_names)

            # sync_prior_art_demotions: GENUINELY_NEW -> NONTRIVIAL_BRIDGE + role downgrade on KNOWN_BACKGROUND!
            n1_p = tdir / "notes" / "2026-01-01_cycle-1_spine.md"
            n1_p.write_text(
                "# Spine\n\n## Audit & Verification Footer\n"
                "- **Rigor:** `VERIFIED` | **Clarity:** `CRISP` | **Novelty:** `GENUINELY_NEW` | **Framework Role:** `LOAD_BEARING_CLASSICAL`\n",
                encoding="utf-8",
            )
            (tdir / "RESEARCH_STATE.md").write_text(
                "# State\n## 2. Core Paper Spine\n| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
                "| Spine | `[VERIFIED]` `[GENUINELY_NEW]` `[LOAD_BEARING_CLASSICAL]` | `notes/2026-01-01_cycle-1_spine.md` | ok |\n",
                encoding="utf-8",
            )
            self.wf["sync_prior_art_demotions"]([{
                "cycle_id": "1",
                "claim": "Spine",
                "recommended_novelty_verdict": "NONTRIVIAL_BRIDGE",
            }])
            self.assertIn("`NONTRIVIAL_BRIDGE`", n1_p.read_text(encoding="utf-8"))
            self.wf["sync_prior_art_demotions"]([{
                "cycle_id": "1",
                "claim": "Spine",
                "recommended_novelty_verdict": "KNOWN_BACKGROUND",
            }])
            self.assertIn("`DECORATIVE_PORT`", n1_p.read_text(encoding="utf-8"))
            self.assertIn("DECORATIVE_PORT", (tdir / "RESEARCH_STATE.md").read_text(encoding="utf-8"))

            # build_unvetted_ledger_digest focal prioritization & detect_repo_british_style
            (tdir / "AUDIT_LEDGER.tsv").write_text(
                "section_id\tclaim_label\tline_range\tstatus\tnote_path\n"
                "sec1.tex\tLemma Alpha\tL1-L5\tUNVETTED\t\n"
                "sec2.tex\tTheorem Product Naturality\tL6-L15\tUNVETTED\t\n",
                encoding="utf-8",
            )
            dig = self.wf["build_unvetted_ledger_digest"](1, focal_hint="product naturality", cycle_num=1)
            self.assertIn("Theorem Product Naturality", dig)
            (root / "style-references").mkdir(exist_ok=True)
            (root / "style-references" / "guide.md").write_text("Use American English spelling.\n", encoding="utf-8")
            self.assertFalse(self.wf["detect_repo_british_style"]())

        # Zero internal changelog ticket codes in ALL LLM-facing prompt builders/constants & skills/*/SKILL.md!
        ticket_pat = re.compile(r"\b(?:U\d+(?:\.\d+)?|W4-\d+(?:\.\d+)?[a-z]?|B\d+|H16)\b")
        wf_src = WORKFLOW_PATH.read_text(encoding="utf-8")
        wf_tree = ast.parse(wf_src, filename=str(WORKFLOW_PATH))
        leaked_codes = []
        for node in ast.walk(wf_tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and any(
                k in node.name for k in ("prompt", "brief", "scribe")
            ):
                seg = ast.get_source_segment(wf_src, node) or ""
                for ln in seg.splitlines():
                    s = ln.strip()
                    if s.startswith("#") or s.startswith('"""') or "wlog(" in s:
                        continue
                    if ticket_pat.search(s):
                        leaked_codes.append(f"{node.name}: {s[:90]}")
        for sk in sorted((REPO_ROOT / "skills").glob("*/SKILL.md")):
            sk_txt = sk.read_text(encoding="utf-8")
            if ticket_pat.search(sk_txt):
                leaked_codes.append(f"{sk.relative_to(REPO_ROOT)}: {ticket_pat.findall(sk_txt)}")
        self.assertEqual(leaked_codes, [], f"Internal changelog ticket codes leaked into prompts/skills: {leaked_codes}")

        # Live runtime smoke test of `_run_workflow_main()` (0-LLM fast_wrap_up AND mocked standalone_critique!)
        with self._sandbox(track="stone") as root:
            tdir = root / "auto_notes" / "tracks" / "stone"
            (tdir / "RESEARCH_STATE.md").write_text(
                "# Research State\n## 1. Current\n### Active Working Spine (Provisional — Open to Falsification)\n"
                "Stone duality spine.\n## 2. Core Paper Spine\n| Node | Status | Link | Takeaway |\n| :--- | :--- | :--- | :--- |\n"
                "## 3. Core Theory Pillars (Provisional) & Open Frontiers\n1. Open frontier.\n",
                encoding="utf-8",
            )
            orig_args = self.wf.get("args")
            orig_agent = self.wf.get("agent")
            try:
                # Path A: 0-LLM fast_wrap_up executes full startup + lock + fast_wrap_up cleanly!
                self.wf["args"] = {
                    "track": "stone",
                    "duration_minutes": 30,
                    "synthesize_only": True,
                    "fast_wrap_up": True,
                }
                buf_a = io.StringIO()
                with contextlib.redirect_stdout(buf_a):
                    asyncio.run(self.wf["_run_workflow_main"]())
                out_a = json.loads(buf_a.getvalue().strip())
                self.assertEqual(out_a["status"], "completed")
                self.assertTrue(out_a["fast_wrap_up"])

                # Path B: mocked standalone_critique executes startup + Senior Campaign Referee + REFEREE_AUDIT.md write!
                class _MockAgent:
                    def __init__(self, role: str = ""):
                        self.conversation_id = None
                    async def __call__(self, prompt: str, schema: dict):
                        self.conversation_id = "mock-1"
                        return {
                            "jargon_free_textbook_decompilation": "Finite Boolean algebras match finite sets.",
                            "campaign_verdict": "SOLID_TECHNICAL_PROGRESS",
                            "manuscript_section_broken": "",
                            "invalidated_notes": [],
                            "axiom_independence_and_demotions": "All clauses independent.",
                            "machinery_necessity_verdict": "GENUINELY_LOAD_BEARING",
                            "fragile_seams_and_human_checklist": "Check infinite compactness.",
                            "freeze_drift_basin": "",
                            "reconcile_charter_hypothesis_refutation": "",
                            "preempt_next_direction": "",
                            "request_carbon_kind": "none",
                            "carbon_brief": "",
                            "stop_early": False,
                            "independent_referee_critique": "Clean progress.",
                        }

                self.wf["agent"] = lambda role="": _MockAgent(role=role)
                self.wf["args"] = {
                    "track": "stone",
                    "duration_minutes": 30,
                    "standalone_critique": True,
                    "carbon_budget_remaining": 0,
                }
                buf_b = io.StringIO()
                with contextlib.redirect_stdout(buf_b):
                    asyncio.run(self.wf["_run_workflow_main"]())
                out_b = json.loads(buf_b.getvalue().strip())
                self.assertEqual(out_b["status"], "completed")
                self.assertEqual(out_b["mode"], "standalone_critique")
                self.assertEqual(out_b["campaign_verdict"], "SOLID_TECHNICAL_PROGRESS")
                self.assertTrue((tdir / "REFEREE_AUDIT.md").is_file())
            finally:
                self.wf["args"] = orig_args
                if orig_agent is None:
                    self.wf.pop("agent", None)
                else:
                    self.wf["agent"] = orig_agent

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
