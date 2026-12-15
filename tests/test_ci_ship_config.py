import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class ContinuousIntegrationConfigTests(unittest.TestCase):
    def test_ci_workflows_run_on_temporary_ship_branches(self):
        for path in (ROOT / ".github/workflows/ci.yml", ROOT / ".github/workflows/security.yml"):
            with self.subTest(path=path.name):
                workflow = path.read_text(encoding="utf-8")
                self.assertIn("branches: [main, 'ci/**']", workflow)

    def test_makefile_exposes_ci_status_and_ship(self):
        makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
        self.assertIn("ci-status:", makefile)
        self.assertIn("ship:", makefile)
        self.assertIn("ci: lint test security mutation", makefile)

    def test_github_ci_runs_the_local_ci_target(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("run: make ci", workflow)

    def test_ship_waits_for_ci_branch_before_updating_main(self):
        script = (ROOT / "scripts/ship.sh").read_text(encoding="utf-8")
        ci_push = script.index('"$SHA:refs/heads/$BR"')
        wait = script.index('--sha "$SHA" --branch "$BR" --wait')
        main_push = script.index('"$SHA:refs/heads/$BASE"')
        self.assertLess(ci_push, wait)
        self.assertLess(wait, main_push)

    def test_post_main_ci_is_bound_to_candidate_sha_and_branch(self):
        script = (ROOT / "scripts/ship.sh").read_text(encoding="utf-8")
        self.assertIn('scripts/ci_status.py --sha "$SHA" --branch "$BASE" --wait', script)

    def test_ship_never_pushes_mutable_head_refs(self):
        script = (ROOT / "scripts/ship.sh").read_text(encoding="utf-8")
        pushes = [line for line in script.splitlines() if line.strip().startswith("git push")]
        self.assertTrue(pushes)
        self.assertTrue(all("$SHA" in line for line in pushes if "refs/heads/" in line))
        self.assertFalse(any("HEAD:refs/" in line for line in pushes))


if __name__ == "__main__":
    unittest.main()
