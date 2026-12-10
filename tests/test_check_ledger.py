#!/usr/bin/env python3
"""Tests for check_ledger.py"""
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from scripts import check_ledger


class CheckLedgerTests(unittest.TestCase):
    def test_load_json_list(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('[{"modo": "real", "origem": "prod", "status": "ok"}]')
            f.flush()
            entries = check_ledger.load(Path(f.name), "")
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["modo"], "real")
            Path(f.name).unlink()

    def test_load_json_object_with_entries_key(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"entries": [{"modo": "real", "origem": "prod", "status": "ok"}]}')
            f.flush()
            entries = check_ledger.load(Path(f.name), "entries")
            self.assertEqual(len(entries), 1)
            Path(f.name).unlink()

    def test_load_json_object_with_custom_list_key(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"envios": [{"modo": "real", "origem": "prod", "status": "ok"}]}')
            f.flush()
            entries = check_ledger.load(Path(f.name), "envios")
            self.assertEqual(len(entries), 1)
            Path(f.name).unlink()

    def test_load_jsonl(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.jsonl', delete=False) as f:
            f.write('{"modo": "real", "origem": "prod", "status": "ok"}\n')
            f.write('{"modo": "dry", "origem": "test", "status": "ok"}\n')
            f.flush()
            entries = check_ledger.load(Path(f.name), "")
            self.assertEqual(len(entries), 2)
            Path(f.name).unlink()

    def test_violations_detects_fixture_in_origem(self):
        entries = [{"modo": "real", "origem": "fixture_data", "status": "ok"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0][1], "fixture")

    def test_violations_detects_dry_in_status(self):
        entries = [{"modo": "real", "origem": "prod", "status": "dry_run"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0][1], "dry")

    def test_violations_detects_simul_in_origem(self):
        entries = [{"modo": "real", "origem": "simulation", "status": "ok"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0][1], "simul")

    def test_violations_detects_mock_in_status(self):
        entries = [{"modo": "real", "origem": "prod", "status": "mocked"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0][1], "mock")

    def test_violations_detects_teste_in_origem(self):
        entries = [{"modo": "real", "origem": "teste_interno", "status": "ok"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0][1], "teste")

    def test_violations_detects_test_in_origem(self):
        entries = [{"modo": "real", "origem": "test_data", "status": "ok"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0][1], "test")

    def test_violations_detects_sample_in_status(self):
        entries = [{"modo": "real", "origem": "prod", "status": "sample"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0][1], "sample")

    def test_violations_detects_exemplo_in_origem(self):
        entries = [{"modo": "real", "origem": "exemplo_qualquer", "status": "ok"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0][1], "exemplo")

    def test_violations_skips_non_real_modo(self):
        entries = [{"modo": "dry", "origem": "fixture", "status": "ok"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 0)

    def test_violations_skips_non_dict_entries(self):
        entries = ["not a dict", {"modo": "real", "origem": "prod", "status": "ok"}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 0)

    def test_violations_custom_fields(self):
        entries = [{"mode": "real", "origin": "fixture", "state": "ok"}]
        v = check_ledger.violations(entries, "mode", "origin", "state")
        self.assertEqual(len(v), 1)

    def test_violations_missing_fields(self):
        entries = [{}]
        v = check_ledger.violations(entries, "modo", "origem", "status")
        self.assertEqual(len(v), 0)

    def test_main_returns_0_on_clean_ledger(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('[{"modo": "real", "origem": "prod", "status": "ok"}]')
            f.flush()
            rc = check_ledger.main([f.name])
            self.assertEqual(rc, 0)
            Path(f.name).unlink()

    def test_main_returns_1_on_violation(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('[{"modo": "real", "origem": "fixture", "status": "ok"}]')
            f.flush()
            rc = check_ledger.main([f.name])
            self.assertEqual(rc, 1)
            Path(f.name).unlink()

    def test_main_returns_2_on_invalid_file(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('invalid json')
            f.flush()
            rc = check_ledger.main([f.name])
            self.assertEqual(rc, 2)
            Path(f.name).unlink()

    def test_real_modo_variants(self):
        for modo in ["real", "live", "producao", "produção", "prod"]:
            entries = [{"modo": modo, "origem": "prod", "status": "ok"}]
            v = check_ledger.violations(entries, "modo", "origem", "status")
            self.assertEqual(len(v), 0, f"modo {modo} should be recognized as REAL")


if __name__ == "__main__":
    unittest.main()