import tempfile
import unittest
from pathlib import Path

from scripts import gate_check


class GnoGateTests(unittest.TestCase):
    def test_full_gate_recognizes_native_realm_tests(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            realm = root / "realms" / "lotbook"
            realm.mkdir(parents=True)
            (realm / "lotbook_test.gno").write_text("package lotbook\n")
            self.assertEqual(gate_check.check_tests_exist(root).status, "PASS")

    def test_tdd_gate_rejects_realm_changes_without_native_tests(self):
        source = "realms/lotbook/lotbook.gno"
        test = "realms/lotbook/lotbook_test.gno"
        self.assertEqual(gate_check.tdd_rule([source], "N3", "test").status, "FAIL")
        self.assertEqual(gate_check.tdd_rule([source, test], "N3", "test").status, "PASS")
