#!/usr/bin/env python3
"""Tests that kill surviving mutants of scripts/gate_check.py.

Each test names the mutant it kills from the Mutacao.py run documented in
docs/mutacao/2026-12-07-gate_check.md (seed 1, max 60).
"""
import ast
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from scripts import gate_check


class GateCheckMutantTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def _write_file(self, path: str, content: str = ""):
        f = self.root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content, encoding="utf-8")
        return f

    def test_sh_timeout_returns_124(self):
        """Mutants #8 (return None) and #9 (124 -> 125)."""
        with patch("scripts.gate_check.subprocess.run", side_effect=subprocess.TimeoutExpired("x", 1)):
            code, out = gate_check.sh(["x"], self.root, timeout=1)
        self.assertEqual(code, 124)
        self.assertEqual(out, "tempo esgotado")

    def test_is_src_rejects_docs_inside_src(self):
        """Mutant #19 (and -> or) makes documentation count as production code."""
        self.assertTrue(gate_check.is_src("realms/lotbook/lotbook.gno"))
        self.assertFalse(gate_check.is_src("src/notes.md"))
        self.assertFalse(gate_check.is_src("src/data.json"))
        self.assertFalse(gate_check.is_src("docs/readme.txt"))

    def test_is_subproject_is_false_outside_git(self):
        """Mutant #35 (return None) must stay a real boolean False."""
        self.assertIs(gate_check.is_subproject(self.root), False)

    def test_tdd_rule_lists_only_three_sources(self):
        """Mutant #25 (src[:3] -> src[:4])."""
        files = [f"src/mod{index}.py" for index in range(4)]
        result = gate_check.tdd_rule(files, "N1", "commit")
        self.assertEqual(result.status, "WARN")
        self.assertIn("src/mod2.py", result.detalhe)
        self.assertNotIn("src/mod3.py", result.detalhe)

    def test_status_evidence_accepts_claim_with_command(self):
        """Mutant #76 (and -> or) flags a line that carries evidence."""
        self._write_file(
            "docs/STATUS.md",
            "A suíte passou com `.venv/bin/pytest -q` em 2026-12-07.\n",
        )
        result = gate_check.check_status_evidence(self.root)
        self.assertEqual(result.status, "PASS")

    def test_status_evidence_limits_reported_lines_to_eight(self):
        """Mutant #78 (ruins[:8] -> [:9])."""
        lines = [f"o teste passou e aprovado {index}" for index in range(9)]
        self._write_file("docs/STATUS.md", "\n".join(lines) + "\n")
        result = gate_check.check_status_evidence(self.root)
        self.assertEqual(result.status, "FAIL")
        reported = ast.literal_eval(result.detalhe.split(": ", 1)[1])
        self.assertEqual(len(reported), 8)
        self.assertEqual(reported, [1, 2, 3, 4, 5, 6, 7, 8])

    def test_review_without_reviewer_is_rejected(self):
        """Mutant #66 (or -> and) ignores a review missing its reviewer line."""
        self._write_file("docs/reviews/r.md", "construtor: codex\n")
        result = gate_check.check_reviews(self.root)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("faltam construtor/revisor", result.detalhe)

    def test_review_with_same_builder_and_reviewer_is_rejected(self):
        self._write_file("docs/reviews/r.md", "construtor: codex\nrevisor: Codex\n")
        result = gate_check.check_reviews(self.root)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("revisor igual ao construtor", result.detalhe)

    def test_competicao_ledger_reports_both_outcomes(self):
        """Mutant #90 (code == 0 -> != 0) inverts the ledger verdict."""
        self._write_file("QUALIDADE.md", "nivel: N3\nledger_real: data/live.json\n")
        (self.root / "data").mkdir()
        (self.root / "data" / "live.json").write_text("{}", encoding="utf-8")
        with patch("scripts.gate_check.sh", return_value=(0, "")):
            ledger = [r for r in gate_check.check_competicao(self.root) if r.id == "LEDGER"]
        self.assertEqual(len(ledger), 1)
        self.assertEqual(ledger[0].status, "PASS")
        with patch("scripts.gate_check.sh", return_value=(1, "linha de teste encontrada")):
            ledger = [r for r in gate_check.check_competicao(self.root) if r.id == "LEDGER"]
        self.assertEqual(ledger[0].status, "FAIL")
        self.assertIn("linha de teste encontrada", ledger[0].detalhe)

    def test_push_mode_checks_secrets_without_staged(self):
        """Mutants #127/#128 (staged flag and git rev-parse check)."""
        self._write_file("QUALIDADE.md", "nivel: N3\n")
        calls = []

        def fake_secrets(root, level, staged):
            calls.append(staged)
            return gate_check.Result("SEG", "fake", "PASS")

        with patch("scripts.gate_check.check_secrets", side_effect=fake_secrets):
            with patch("scripts.gate_check.git_files", return_value=[]):
                with patch("scripts.gate_check.sh", return_value=(1, "")):
                    gate_check.collect(self.root, "push", False)
        self.assertEqual(calls, [False])

    def test_run_make_marks_target_failure(self):
        """Mutant #113 (code == 0 -> != 0) inverts make results."""
        with patch("scripts.gate_check.sh", side_effect=[(0, ""), (0, ""), (0, ""), (1, "boom")]):
            results = gate_check.run_make(self.root, "N1")
        self.assertEqual([r.status for r in results], ["PASS", "FAIL"])
        self.assertEqual(results[1].detalhe, "boom")

    def test_tests_exist_ignores_readme_only_directory(self):
        """Mutant #105 (and -> or) accepts a directory holding only README.md."""
        self._write_file("tests/README.md", "# tests\n")
        result = gate_check.check_tests_exist(self.root)
        self.assertEqual(result.status, "FAIL")

    def test_n3_risk_register_older_than_ninety_days_fails(self):
        """Mutant #59 (90 -> 91)."""
        stale = (date.today() - timedelta(days=91)).isoformat()
        self._write_file("docs/risk-register.md", f"Última revisão: {stale}\n")
        results = gate_check.check_placeholders(self.root, "N3")
        riscos = [r for r in results if r.id == "RISCO-data"]
        self.assertEqual(riscos[0].status, "FAIL")
        self.assertIn("limite 90", riscos[0].detalhe)

    def test_n2_retro_limit_is_seventy_days(self):
        """Mutant #100 (35 -> 36 for N3, 70 -> 71 for N2 must both stay exact)."""
        retro = self._write_file("docs/retro/r.md", "retro\n")
        stamp = time.time() - 70.5 * 86400
        os.utime(retro, (stamp, stamp))
        result = gate_check.check_retro(self.root, "N2")
        # 70.5 days old: still WARN at the 70-day limit, PASS if the limit were 71.
        self.assertEqual(result.status, "WARN")

    def test_n3_retro_limit_is_thirty_five_days(self):
        """Mutant #100 (35 -> 36)."""
        retro = self._write_file("docs/retro/r.md", "retro\n")
        stamp = time.time() - 35.5 * 86400
        os.utime(retro, (stamp, stamp))
        result = gate_check.check_retro(self.root, "N3")
        # 35.5 days old: still WARN at the 35-day limit, PASS if the limit were 36.
        self.assertEqual(result.status, "WARN")

    def test_n2_risk_register_older_than_180_days_fails(self):
        """Mutant #59 (180 -> 181)."""
        stale = (date.today() - timedelta(days=181)).isoformat()
        self._write_file("docs/risk-register.md", f"Última revisão: {stale}\n")
        results = gate_check.check_placeholders(self.root, "N2")
        riscos = [r for r in results if r.id == "RISCO-data"]
        self.assertEqual(riscos[0].status, "FAIL")
        self.assertIn("limite 180", riscos[0].detalhe)

    def test_full_mode_checks_secrets_without_staged(self):
        """Mutant #130 (staged=False -> True in full mode)."""
        self._write_file("QUALIDADE.md", "nivel: N0\n")
        calls = []

        def fake_secrets(root, level, staged):
            calls.append(staged)
            return gate_check.Result("SEG", "fake", "PASS")

        with patch("scripts.gate_check.check_secrets", side_effect=fake_secrets):
            gate_check.collect(self.root, "full", False)
        self.assertEqual(calls, [False])


    def test_main_returns_one_on_failure(self):
        """Mutant #142 (1 -> 2) must keep the documented exit code."""
        code = gate_check.main(["--root", str(self.root)])
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
