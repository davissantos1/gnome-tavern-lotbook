#!/usr/bin/env python3
"""Extended tests for gate_check.py"""
import tempfile
import unittest
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from scripts import gate_check


class GateCheckExtendedTests(unittest.TestCase):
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

    def test_level_of_reads_qualidade_md(self):
        self._write_file("QUALIDADE.md", "nivel: N3\n")
        level = gate_check.level_of(self.root)
        self.assertEqual(level, "N3")

    def test_level_of_returns_none_when_missing(self):
        level = gate_check.level_of(self.root)
        self.assertIsNone(level)

    def test_at_least_comparison(self):
        self.assertTrue(gate_check.at_least("N3", "N2"))
        self.assertTrue(gate_check.at_least("N2", "N2"))
        self.assertFalse(gate_check.at_least("N1", "N2"))

    def test_is_test_recognizes_test_files(self):
        self.assertTrue(gate_check.is_test("tests/test_module.py"))
        self.assertTrue(gate_check.is_test("module_test.py"))
        self.assertTrue(gate_check.is_test("tests/__tests__/test.py"))
        self.assertTrue(gate_check.is_test("spec/test.spec.ts"))
        self.assertFalse(gate_check.is_test("src/module.py"))
        self.assertFalse(gate_check.is_test("module.py"))
        self.assertFalse(gate_check.is_test("test_module.py"))  # not in TEST_HINTS and doesn't end with TEST_SUFFIX

    def test_is_src_recognizes_source_files(self):
        self.assertTrue(gate_check.is_src("src/module.py"))
        self.assertTrue(gate_check.is_src("app/main.py"))
        self.assertTrue(gate_check.is_src("lib/utils.py"))
        self.assertTrue(gate_check.is_src("backend/server.py"))
        self.assertTrue(gate_check.is_src("cmd/main.go"))
        self.assertTrue(gate_check.is_src("pkg/utils.go"))
        self.assertTrue(gate_check.is_src("realms/lotbook/lotbook.gno"))
        self.assertFalse(gate_check.is_src("tests/test_module.py"))
        self.assertFalse(gate_check.is_src("docs/readme.md"))
        self.assertFalse(gate_check.is_src("config.json"))

    def test_tdd_rule_pass_with_tests(self):
        files = ["src/module.py", "tests/test_module.py"]
        result = gate_check.tdd_rule(files, "N3", "commit")
        self.assertEqual(result.status, "PASS")
        self.assertIn("1 arquivo(s) de código com 1 de teste", result.detalhe)

    def test_tdd_rule_fail_without_tests_n2(self):
        files = ["src/module.py"]
        result = gate_check.tdd_rule(files, "N2", "commit")
        self.assertEqual(result.status, "FAIL")
        self.assertIn("código mudou sem teste", result.detalhe)

    def test_tdd_rule_warn_without_tests_n1(self):
        files = ["src/module.py"]
        result = gate_check.tdd_rule(files, "N1", "commit")
        self.assertEqual(result.status, "WARN")

    def test_tdd_rule_pass_no_src_changes(self):
        files = ["docs/readme.md", "config.json"]
        result = gate_check.tdd_rule(files, "N3", "commit")
        self.assertEqual(result.status, "PASS")
        self.assertIn("sem mudança em código de produção", result.detalhe)

    def test_tdd_rule_pass_with_no_test_reason(self):
        import os
        os.environ["NO_TEST_REASON"] = "generated code"
        try:
            files = ["src/module.py"]
            result = gate_check.tdd_rule(files, "N3", "commit")
            self.assertEqual(result.status, "WARN")
            self.assertIn("exceção declarada", result.detalhe)
        finally:
            del os.environ["NO_TEST_REASON"]

    def test_check_files_n0_requirements(self):
        self._write_file("QUALIDADE.md", "nivel: N0\n")
        self._write_file("AGENTS.md", "")
        self._write_file("SECURITY.md", "")
        self._write_file(".gitignore", "")
        self._write_file(".ai-memory.toml", "")
        results = gate_check.check_files(self.root, "N0")
        for r in results:
            self.assertEqual(r.status, "PASS", f"Failed: {r.nome}")

    def test_check_files_n1_requirements(self):
        self._write_file("QUALIDADE.md", "nivel: N1\n")
        self._write_file("AGENTS.md", "")
        self._write_file("SECURITY.md", "")
        self._write_file(".gitignore", "")
        self._write_file(".ai-memory.toml", "")
        self._write_file(".github/workflows/ci.yml", "")
        self._write_file("Makefile", "")
        self._write_file(".pre-commit-config.yaml", "")
        results = gate_check.check_files(self.root, "N1")
        for r in results:
            self.assertEqual(r.status, "PASS", f"Failed: {r.nome}")

    def test_check_files_n2_requirements(self):
        self._write_file("QUALIDADE.md", "nivel: N2\n")
        self._write_file("AGENTS.md", "")
        self._write_file("SECURITY.md", "")
        self._write_file(".gitignore", "")
        self._write_file(".ai-memory.toml", "")
        self._write_file(".github/workflows/ci.yml", "")
        self._write_file("Makefile", "")
        self._write_file(".pre-commit-config.yaml", "")
        self._write_file("docs/threat-model.md", "")
        self._write_file("docs/risk-register.md", "")
        self._write_file(".github/workflows/security.yml", "")
        results = gate_check.check_files(self.root, "N2")
        for r in results:
            self.assertEqual(r.status, "PASS", f"Failed: {r.nome}")

    def test_check_files_n3_requirements(self):
        self._write_file("QUALIDADE.md", "nivel: N3\n")
        self._write_file("AGENTS.md", "")
        self._write_file("SECURITY.md", "")
        self._write_file(".gitignore", "")
        self._write_file(".ai-memory.toml", "")
        self._write_file(".github/workflows/ci.yml", "")
        self._write_file("Makefile", "")
        self._write_file(".pre-commit-config.yaml", "")
        self._write_file("docs/threat-model.md", "")
        self._write_file("docs/risk-register.md", "")
        self._write_file(".github/workflows/security.yml", "")
        self._write_file("docs/STATUS.md", "")
        self._write_file("docs/protocolo/04_Revisao_Cruzada.md", "")
        self._write_file("docs/adr/0002-decision.md", "")
        self._write_file("docs/adr/0003-decision.md", "")
        results = gate_check.check_files(self.root, "N3")
        for r in results:
            self.assertEqual(r.status, "PASS", f"Failed: {r.nome}")

    def test_check_files_n3_requires_adr(self):
        self._write_file("QUALIDADE.md", "nivel: N3\n")
        self._write_file("docs/adr/0002-decision.md", "")
        self._write_file("docs/adr/0003-decision.md", "")
        results = gate_check.check_files(self.root, "N3")
        adr_result = next(r for r in results if r.id == "ARQ-adr")
        self.assertEqual(adr_result.status, "PASS")

    def test_check_files_n3_adr_fail_when_insufficient(self):
        self._write_file("QUALIDADE.md", "nivel: N3\n")
        self._write_file("docs/adr/0001-record.md", "")  # template, doesn't count
        results = gate_check.check_files(self.root, "N3")
        adr_result = next(r for r in results if r.id == "ARQ-adr")
        self.assertEqual(adr_result.status, "FAIL")

    def test_check_placeholders_detects_todo(self):
        self._write_file("QUALIDADE.md", "nivel: N2\n")
        self._write_file("docs/threat-model.md", "TODO: fill this")
        results = gate_check.check_placeholders(self.root, "N2")
        self.assertEqual(results[0].status, "FAIL")
        self.assertIn("<preencher>/TODO", results[0].detalhe)

    def test_check_placeholders_pass_when_filled(self):
        self._write_file("QUALIDADE.md", "nivel: N2\n")
        self._write_file("docs/threat-model.md", "All filled properly")
        results = gate_check.check_placeholders(self.root, "N2")
        self.assertEqual(results[0].status, "PASS")

    def test_check_risk_register_date_recent(self):
        self._write_file("QUALIDADE.md", "nivel: N3\n")
        today = "2026-12-07"
        self._write_file("docs/risk-register.md", f"Última revisão: {today}")
        results = gate_check.check_placeholders(self.root, "N3")
        risk_result = next(r for r in results if r.id == "RISCO-data")
        self.assertEqual(risk_result.status, "PASS")

    def test_check_risk_register_date_expired_n3(self):
        self._write_file("QUALIDADE.md", "nivel: N3\n")
        old_date = "2026-08-01"  # > 90 days
        self._write_file("docs/risk-register.md", f"Última revisão: {old_date}")
        results = gate_check.check_placeholders(self.root, "N3")
        risk_result = next(r for r in results if r.id == "RISCO-data")
        self.assertEqual(risk_result.status, "FAIL")

    def test_check_risk_register_date_ok_n2(self):
        self._write_file("QUALIDADE.md", "nivel: N2\n")
        old_date = "2026-08-01"  # < 180 days for N2
        self._write_file("docs/risk-register.md", f"Última revisão: {old_date}")
        results = gate_check.check_placeholders(self.root, "N2")
        risk_result = next(r for r in results if r.id == "RISCO-data")
        self.assertEqual(risk_result.status, "PASS")

    def test_check_reviews_pass_with_valid_review(self):
        self._write_file("docs/reviews/review1.md", "construtor: agent1\nrevisor: agent2\n\n### Finding\nSeveridade: Baixa\nStatus: ABERTO")
        result = gate_check.check_reviews(self.root)
        self.assertEqual(result.status, "PASS")

    def test_check_reviews_fail_no_reviews(self):
        result = gate_check.check_reviews(self.root)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("nenhuma revisão", result.detalhe)

    def test_check_reviews_fail_same_builder_reviewer(self):
        self._write_file("docs/reviews/review1.md", "construtor: agent1\nrevisor: agent1\n\n### Finding\nSeveridade: Baixa\nStatus: ABERTO")
        result = gate_check.check_reviews(self.root)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("revisor igual ao construtor", result.detalhe)

    def test_check_reviews_fail_critical_open(self):
        self._write_file("docs/reviews/review1.md", "construtor: agent1\nrevisor: agent2\n\n### Finding\nSeveridade: Crítica\nStatus: ABERTO")
        result = gate_check.check_reviews(self.root)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("critical/high finding OPEN", result.detalhe)

    def test_check_status_evidence_pass(self):
        self._write_file("docs/STATUS.md", "| `make test` | PASS |\n| `python -m pytest` | PASS |\n")
        result = gate_check.check_status_evidence(self.root)
        self.assertEqual(result.status, "PASS")

    def test_check_status_evidence_fail_no_evidence(self):
        self._write_file("docs/STATUS.md", "Tudo passou\nProntos para deploy\n")
        result = gate_check.check_status_evidence(self.root)
        self.assertEqual(result.status, "FAIL")

    def test_check_status_evidence_skip_when_missing(self):
        result = gate_check.check_status_evidence(self.root)
        self.assertEqual(result.status, "SKIP")

    def test_tipo_of_reads_from_qualidade(self):
        self._write_file("QUALIDADE.md", "tipo: competicao\n")
        self.assertEqual(gate_check.tipo_of(self.root), "competicao")

    def test_check_tests_exist_finds_pytest(self):
        self._write_file("tests/test_module.py", "def test_x(): pass")
        result = gate_check.check_tests_exist(self.root)
        self.assertEqual(result.status, "PASS")

    def test_check_tests_exist_fails_when_none(self):
        result = gate_check.check_tests_exist(self.root)
        self.assertEqual(result.status, "FAIL")

    def test_check_competicao_requires_juiz_json(self):
        self._write_file("QUALIDADE.md", "tipo: competicao\nnivel: N3\n")
        results = gate_check.check_competicao(self.root)
        juiz_result = next(r for r in results if r.id == "JUIZ")
        self.assertEqual(juiz_result.status, "FAIL")
        self.assertIn("juiz.json ausente", juiz_result.detalhe)

    def test_check_competicao_requires_juiz_replica(self):
        self._write_file("QUALIDADE.md", "tipo: competicao\nnivel: N3\n")
        self._write_file("docs/juiz.json", '{"metric": "accuracy"}')
        results = gate_check.check_competicao(self.root)
        juiz_result = next(r for r in results if r.id == "JUIZ")
        self.assertEqual(juiz_result.status, "FAIL")
        self.assertIn("Replica_Juiz", juiz_result.detalhe)

    def test_check_competicao_juiz_replica_ok(self):
        self._write_file("QUALIDADE.md", "tipo: competicao\nnivel: N3\n")
        self._write_file("docs/juiz.json", '{"metric": "accuracy"}')
        import time
        replica = {"ok": True, "timestamp": time.time()}
        self._write_file("docs/juiz_replica.json", json.dumps(replica))
        results = gate_check.check_competicao(self.root)
        juiz_result = next(r for r in results if r.id == "JUIZ")
        self.assertEqual(juiz_result.status, "PASS")

    def test_check_competicao_ledger_check(self):
        self._write_file("QUALIDADE.md", "tipo: competicao\nnivel: N3\n")
        self._write_file("docs/juiz.json", '{"metric": "accuracy"}')
        import time
        replica = {"ok": True, "timestamp": time.time()}
        self._write_file("docs/juiz_replica.json", json.dumps(replica))
        self._write_file("ledger_real.json", '[{"modo": "real", "origem": "prod", "status": "ok"}]')
        results = gate_check.check_competicao(self.root)
        ledger_result = next(r for r in results if r.id == "LEDGER")
        self.assertEqual(ledger_result.status, "PASS")

    def test_check_retro_recent(self):
        self._write_file("QUALIDADE.md", "nivel: N3\n")
        retro_file = self._write_file("docs/retro/retro1.md", "# Retro\n\nDone")
        # Ensure mtime is current
        import os, time
        os.utime(retro_file, times=(time.time(), time.time()))
        result = gate_check.check_retro(self.root, "N3")
        self.assertEqual(result.status, "PASS")

    def test_run_make_test_target(self):
        self._write_file("Makefile", "test:\n\techo 'test'\n")
        results = gate_check.run_make(self.root, "N1")
        test_result = next(r for r in results if r.id == "MAKE-test")
        self.assertEqual(test_result.status, "PASS")

    def test_run_make_missing_target(self):
        self._write_file("Makefile", "build:\n\techo 'build'\n")
        results = gate_check.run_make(self.root, "N1")
        test_result = next(r for r in results if r.id == "MAKE-test")
        self.assertEqual(test_result.status, "FAIL")
        self.assertIn("alvo inexistente", test_result.detalhe)


if __name__ == "__main__":
    unittest.main()
