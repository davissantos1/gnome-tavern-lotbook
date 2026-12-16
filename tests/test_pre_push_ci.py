import importlib.util, sys, unittest
from pathlib import Path
from unittest import mock
import os

spec = importlib.util.spec_from_file_location("pre_push_ci", Path(__file__).parent.parent / "scripts" / "pre_push_ci.py")
pp = importlib.util.module_from_spec(spec); sys.modules["pre_push_ci"] = pp; spec.loader.exec_module(pp)

GREEN, RED, PENDING, NONE = 0, 1, 2, 3


class Decide(unittest.TestCase):
    def test_status_queries_exact_sha_and_ship_branch(self):
        sha = "0123456789abcdef" * 2 + "01234567"
        branch = f"ci/{sha[:12]}"
        with mock.patch.object(pp.subprocess, "run", return_value=mock.Mock(returncode=0)) as run:
            self.assertEqual(pp._status(sha, branch), 0)
        args = run.call_args.args[0]
        self.assertEqual(args[-4:], ["--sha", sha, "--branch", branch])

    def test_feature_branches_are_free(self):
        self.assertEqual(pp.decide("refs/heads/ci/abc", "abc", lambda s, b: RED)[0], 0)
        self.assertEqual(pp.decide("refs/heads/feature/x", "abc", lambda s, b: RED)[0], 0)

    def test_main_needs_green(self):
        self.assertEqual(pp.decide("refs/heads/main", "abc", lambda s, b: GREEN)[0], 0)
        for code in (RED, PENDING, NONE):
            ok, msg = pp.decide("refs/heads/main", "abc", lambda s, b, c=code: c)
            self.assertEqual(ok, 1); self.assertIn("make ship", msg)

    def test_main_requires_green_ci_on_exact_ship_branch(self):
        sha = "0123456789abcdef" * 2 + "01234567"
        seen = []

        def status(candidate, branch):
            seen.append((candidate, branch))
            return GREEN if branch == f"ci/{sha[:12]}" else RED

        self.assertEqual(pp.decide("refs/heads/main", sha, status)[0], 0)
        self.assertEqual(seen, [(sha, f"ci/{sha[:12]}")])

    def test_master_is_protected_too(self):
        self.assertEqual(pp.decide("refs/heads/master", "abc", lambda s, b: RED)[0], 1)

    def test_delete_is_allowed(self):
        self.assertEqual(pp.decide("refs/heads/feature/x", "0" * 40, lambda s, b: RED)[0], 0)

    def test_protected_branch_deletion_is_denied(self):
        self.assertEqual(pp.decide("refs/heads/main", "0" * 40, lambda s, b: GREEN)[0], 1)
        self.assertEqual(pp.decide("refs/heads/master", "0" * 40, lambda s, b: GREEN)[0], 1)
        self.assertEqual(pp.decide("refs/heads/main", "0" * 40, lambda s, b: GREEN,
                                   override="emergency reason")[0], 1)

    def test_gh_unavailable_denies_main(self):
        self.assertEqual(pp.decide("refs/heads/main", "abc", lambda s, b: 4)[0], 1)

    def test_override_requires_reason(self):
        self.assertEqual(pp.decide("refs/heads/main", "abc", lambda s, b: RED, override="")[0], 1)
        self.assertEqual(pp.decide("refs/heads/main", "abc", lambda s, b: RED, override="   ")[0], 1)
        ok, msg = pp.decide("refs/heads/main", "abc", lambda s, b: RED, override="hotfix: CI itself is broken")
        self.assertEqual(ok, 0); self.assertIn("OVERRIDE", msg)

    def test_hook_main_uses_pre_commit_push_environment(self):
        env = {
            "PRE_COMMIT_REMOTE_BRANCH": "refs/heads/main",
            "PRE_COMMIT_TO_REF": "abc123",
        }
        with mock.patch.dict(os.environ, env), mock.patch.object(pp, "_status", return_value=RED) as status:
            self.assertEqual(pp.main(), 1)
        status.assert_called_once_with("abc123", "ci/abc123")


if __name__ == "__main__":
    unittest.main()
