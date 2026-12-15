import importlib.util, sys, unittest
from pathlib import Path
from unittest import mock
import os

spec = importlib.util.spec_from_file_location("pre_push_ci", Path(__file__).parent.parent / "scripts" / "pre_push_ci.py")
pp = importlib.util.module_from_spec(spec); sys.modules["pre_push_ci"] = pp; spec.loader.exec_module(pp)

GREEN, RED, PENDING, NONE = 0, 1, 2, 3


class Decide(unittest.TestCase):
    def test_feature_branches_are_free(self):
        self.assertEqual(pp.decide("refs/heads/ci/abc", "abc", lambda s: RED)[0], 0)
        self.assertEqual(pp.decide("refs/heads/feature/x", "abc", lambda s: RED)[0], 0)

    def test_main_needs_green(self):
        self.assertEqual(pp.decide("refs/heads/main", "abc", lambda s: GREEN)[0], 0)
        for code in (RED, PENDING, NONE):
            ok, msg = pp.decide("refs/heads/main", "abc", lambda s, c=code: c)
            self.assertEqual(ok, 1); self.assertIn("make ship", msg)

    def test_master_is_protected_too(self):
        self.assertEqual(pp.decide("refs/heads/master", "abc", lambda s: RED)[0], 1)

    def test_delete_is_allowed(self):
        self.assertEqual(pp.decide("refs/heads/feature/x", "0" * 40, lambda s: RED)[0], 0)

    def test_protected_branch_deletion_is_denied(self):
        self.assertEqual(pp.decide("refs/heads/main", "0" * 40, lambda s: GREEN)[0], 1)
        self.assertEqual(pp.decide("refs/heads/master", "0" * 40, lambda s: GREEN)[0], 1)
        self.assertEqual(pp.decide("refs/heads/main", "0" * 40, lambda s: GREEN,
                                   override="emergency reason")[0], 1)

    def test_gh_unavailable_denies_main(self):
        self.assertEqual(pp.decide("refs/heads/main", "abc", lambda s: 4)[0], 1)

    def test_override_requires_reason(self):
        self.assertEqual(pp.decide("refs/heads/main", "abc", lambda s: RED, override="")[0], 1)
        self.assertEqual(pp.decide("refs/heads/main", "abc", lambda s: RED, override="   ")[0], 1)
        ok, msg = pp.decide("refs/heads/main", "abc", lambda s: RED, override="hotfix: CI itself is broken")
        self.assertEqual(ok, 0); self.assertIn("OVERRIDE", msg)

    def test_hook_main_uses_pre_commit_push_environment(self):
        env = {
            "PRE_COMMIT_REMOTE_BRANCH": "refs/heads/main",
            "PRE_COMMIT_TO_REF": "abc123",
        }
        with mock.patch.dict(os.environ, env), mock.patch.object(pp, "_status", return_value=RED):
            self.assertEqual(pp.main(), 1)


if __name__ == "__main__":
    unittest.main()
