import importlib.util
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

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

    def test_uses_the_configured_gno_toolchain_before_user_default(self):
        env = tool.mutation_environment(
            {
                "GNO_INSTALL_ROOT": "/opt/gno-v1.8.1",
                "GNOROOT": "/opt/gno-v1.8.1/src",
                "PATH": "/usr/bin",
            }
        )
        self.assertEqual(env["PATH"], "/opt/gno-v1.8.1/bin:/usr/bin")
        self.assertEqual(env["GNOROOT"], "/opt/gno-v1.8.1/src")

    def test_timeout_is_inconclusive_not_killed(self):
        timeout = tool.subprocess.TimeoutExpired(cmd=["gno", "test"], timeout=60)
        with patch.object(tool.subprocess, "run", side_effect=timeout):
            self.assertEqual(tool.run_suite(Path(".")), "timeout")

    def test_only_test_failures_count_as_killed(self):
        failed_test = SimpleNamespace(returncode=1, stdout="FAIL\n", stderr="")
        with patch.object(tool.subprocess, "run", return_value=failed_test):
            self.assertEqual(tool.run_suite(Path(".")), "killed")

    def test_unclassified_runner_failure_fails_closed(self):
        runner_error = SimpleNamespace(returncode=1, stdout="", stderr="runner unavailable")
        with patch.object(tool.subprocess, "run", return_value=runner_error):
            self.assertEqual(tool.run_suite(Path(".")), "error")

    def test_mutation_score_is_zero_when_no_valid_mutants_exist(self):
        self.assertEqual(tool.mutation_score(0, 0), 0.0)

    def test_mutation_score_uses_only_killed_and_survived_mutants(self):
        self.assertEqual(tool.mutation_score(3, 1), 75.0)


if __name__ == "__main__":
    unittest.main()
