import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "mutate_realm.py"
spec = importlib.util.spec_from_file_location("mutate_realm", SCRIPT)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class MutantGeneratorTests(unittest.TestCase):
    def lines(self, source):
        return [mutated.split("\n")[number - 1].strip() for number, _, mutated in tool.mutants(source)]

    def test_flips_boundaries_and_removes_guards(self):
        found = self.lines('if a >= b {\n\tpanic("low")\n}\n')
        self.assertIn("if a > b {", found)
        self.assertIn("", found)

    def test_ignores_comments_and_string_literals(self):
        self.assertEqual(self.lines('// a >= b\ns := "x >= y"\n'), [])

    def test_drops_state_changes(self):
        self.assertIn("", self.lines("\taddPending(caller, amount)\n"))
        self.assertIn("", self.lines("\tlot.Status = statusSettled\n"))
