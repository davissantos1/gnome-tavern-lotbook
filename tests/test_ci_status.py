import importlib.util, sys, unittest
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location("ci_status", Path(__file__).parent.parent / "scripts" / "ci_status.py")
ci = importlib.util.module_from_spec(spec); sys.modules["ci_status"] = ci; spec.loader.exec_module(ci)


def run(wf, status="completed", conclusion="success"):
    return {"workflowName": wf, "status": status, "conclusion": conclusion, "databaseId": 1}


class Evaluate(unittest.TestCase):
    def test_all_green(self):
        self.assertEqual(ci.evaluate([run("CI"), run("Security")]).state, "green")

    def test_failure_is_red(self):
        r = ci.evaluate([run("CI"), run("Security", conclusion="failure")])
        self.assertEqual(r.state, "red"); self.assertEqual(r.failed, ["Security"])

    def test_cancelled_timed_out_and_startup_failure_are_red(self):
        for c in ("cancelled", "timed_out", "startup_failure", "action_required"):
            self.assertEqual(ci.evaluate([run("CI", conclusion=c)]).state, "red", c)

    def test_in_progress_is_pending(self):
        self.assertEqual(ci.evaluate([run("CI", status="in_progress", conclusion="")]).state, "pending")

    def test_red_wins_over_pending(self):
        self.assertEqual(ci.evaluate([run("A", status="queued", conclusion=""), run("B", conclusion="failure")]).state, "red")

    def test_no_runs_is_none(self):
        self.assertEqual(ci.evaluate([]).state, "none")

    def test_skipped_and_neutral_are_not_green(self):
        for conclusion in ("skipped", "neutral"):
            with self.subTest(conclusion=conclusion):
                self.assertEqual(ci.evaluate([run("CI", conclusion=conclusion)]).state, "red")

    def test_unknown_or_empty_completed_conclusions_are_not_green(self):
        for conclusion in ("", None, "future_status"):
            with self.subTest(conclusion=conclusion):
                self.assertNotEqual(ci.evaluate([run("CI", conclusion=conclusion)]).state, "green")

    def test_only_latest_run_per_workflow_counts(self):
        old_fail = {**run("CI", conclusion="failure"), "databaseId": 1}
        new_ok = {**run("CI"), "databaseId": 2}
        self.assertEqual(ci.evaluate([old_fail, new_ok]).state, "green")


class Decide(unittest.TestCase):
    def test_exit_codes(self):
        self.assertEqual(ci.exit_code(ci.Verdict("green", [])), 0)
        self.assertEqual(ci.exit_code(ci.Verdict("red", ["CI"])), 1)
        self.assertEqual(ci.exit_code(ci.Verdict("pending", [])), 2)
        self.assertEqual(ci.exit_code(ci.Verdict("none", [])), 3)

    def test_wait_stops_when_not_pending(self):
        seq = iter([[run("CI", status="queued", conclusion="")], [run("CI")]])
        v = ci.wait_for(lambda: next(seq), timeout=5, interval=0, sleep=lambda s: None)
        self.assertEqual(v.state, "green")

    def test_wait_times_out_as_pending(self):
        t = iter(range(0, 100, 10))
        v = ci.wait_for(lambda: [run("CI", status="queued", conclusion="")], timeout=25, interval=1,
                        sleep=lambda s: None, clock=lambda: next(t))
        self.assertEqual(v.state, "pending")

    def test_sha_and_branch_filters_are_both_passed_to_gh(self):
        runs = [{**run("CI"), "headSha": "expected", "headBranch": "main"}]
        with mock.patch.object(ci, "_gh", return_value=__import__("json").dumps(runs)) as gh:
            self.assertEqual(ci.runs_for("expected", "main"), runs)
        gh.assert_called_once_with(
            "run", "list", "--limit", "30", "--json",
            "workflowName,status,conclusion,databaseId,headSha,headBranch,url",
            "--commit", "expected", "--branch", "main",
        )

    def test_old_green_main_run_cannot_substitute_for_candidate_sha(self):
        old_run = {**run("CI"), "headSha": "old"}
        with mock.patch.object(ci, "_gh", return_value=__import__("json").dumps([old_run])):
            self.assertEqual(ci.runs_for("candidate", "main"), [])

    def test_other_branch_run_cannot_substitute_for_ship_branch(self):
        prior = {**run("CI"), "headSha": "candidate", "headBranch": "pull/17"}
        with mock.patch.object(ci, "_gh", return_value=__import__("json").dumps([prior])):
            self.assertEqual(ci.runs_for("candidate", "ci/candidate"), [])

    def test_sha_and_branch_require_exact_matching_run(self):
        runs = [
            {**run("CI"), "headSha": "candidate", "headBranch": "pull/17"},
            {**run("Security"), "headSha": "candidate", "headBranch": "ci/candidate"},
        ]
        with mock.patch.object(ci, "_gh", return_value=__import__("json").dumps(runs)):
            self.assertEqual(ci.runs_for("candidate", "ci/candidate"), [runs[1]])


if __name__ == "__main__":
    unittest.main()
