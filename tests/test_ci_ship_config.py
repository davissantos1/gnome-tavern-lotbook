import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent

# Contexts GitHub accepts in `jobs.<job_id>.env`
# (https://docs.github.com/en/actions/reference/accessing-contextual-information-about-workflow-runs#context-availability).
# `runner`, `steps` and `job` only exist for step-level keys; using one here
# invalidates the whole workflow file, so GitHub creates a run with zero jobs and
# reports "workflow file issue" (observed on ci/933da81, run 49695951018).
JOB_ENV_CONTEXTS = frozenset({"github", "needs", "strategy", "matrix", "vars", "secrets", "inputs"})


def _recipe(makefile_text, target):
    """Return the recipe body of one Makefile target (lines until the next blank/target)."""
    lines = makefile_text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(f"{target}:"))
    body = [lines[start]]
    for line in lines[start + 1:]:
        if line.startswith("\t") or (line and not line.startswith(" ")):
            if not line.startswith("\t"):
                break
            body.append(line)
        elif not line.strip():
            break
    return "\n".join(body)


def _job_level_env(path):
    """Return {variable: raw value} for `jobs.<id>.env`, skipping step-level env."""
    values = {}
    in_jobs = False
    in_env = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        if indent == 0:
            in_jobs = raw.strip() == "jobs:"
            in_env = False
            continue
        if not in_jobs:
            continue
        if indent == 4:
            in_env = raw.strip() == "env:"
            continue
        if in_env and indent == 6:
            key, _, value = raw.strip().partition(":")
            values[key.strip()] = value.strip()
    return values

import sys
sys.path.insert(0, str(ROOT / "scripts"))
from scripts import gate_check


class ContinuousIntegrationConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "scripts").mkdir()
        (self.root / "scripts" / "ci_status.py").write_text("print('CI green')\n", encoding="utf-8")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_ci_workflows_run_on_temporary_ship_branches(self):
        for path in (ROOT / ".github/workflows/ci.yml", ROOT / ".github/workflows/security.yml"):
            with self.subTest(path=path.name):
                workflow = path.read_text(encoding="utf-8")
                self.assertIn("branches: [main, 'ci/**']", workflow)

    def test_makefile_exposes_ci_status_ship_and_complete_ci_target(self):
        makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
        self.assertIn("ci-status:", makefile)
        self.assertIn("ship:", makefile)
        self.assertIn("ci: lint test security ", makefile)
        self.assertIn("timeout --signal=TERM --kill-after=30s 3600s $(MAKE) mutation", makefile)

    def test_ci_workflow_runs_the_ci_quality_gate_without_duplicate_make_ci(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("run: python3 scripts/gate_check.py --ci --run", workflow)
        self.assertNotIn("run: make ci", workflow)

    def test_full_ci_gate_runs_for_all_pushes_and_pull_requests(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("  push:\n    branches: [main, 'ci/**']", workflow)
        self.assertIn("  pull_request:", workflow)
        gate_step = workflow[workflow.index("      - name: Quality gate"):]
        self.assertNotIn("        if:", gate_step)
        self.assertNotIn("CI_QUALITY_GATE", workflow)

    def test_checkout_does_not_persist_its_token_for_test_code(self):
        for path in (ROOT / ".github/workflows/ci.yml", ROOT / ".github/workflows/security.yml"):
            with self.subTest(path=path.name):
                workflow = path.read_text(encoding="utf-8")
                steps = workflow.split("      - ")
                checkouts = [step for step in steps if "uses: actions/checkout@" in step]
                self.assertTrue(checkouts)
                for checkout in checkouts:
                    self.assertIn("persist-credentials: false", checkout)

    def test_github_ci_can_read_actions_runs_without_write_permissions(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("actions: read", workflow)
        gate_start = workflow.index("      - name: Quality gate")
        gate_step = workflow[gate_start:]
        self.assertIn("GH_TOKEN: ${{ github.token }}", gate_step)
        self.assertNotIn("GH_TOKEN:", workflow[:gate_start])
        self.assertNotIn("actions: write", workflow)

    def test_job_level_env_uses_only_contexts_github_allows(self):
        for path in (ROOT / ".github/workflows/ci.yml", ROOT / ".github/workflows/security.yml"):
            with self.subTest(path=path.name):
                for variable, value in _job_level_env(path).items():
                    for context in re.findall(r"\$\{\{\s*([A-Za-z_][A-Za-z0-9_-]*)", value):
                        self.assertIn(context, JOB_ENV_CONTEXTS, f"{path.name}: jobs.*.env.{variable} uses {context}")

    def test_gno_toolchain_root_reaches_the_setup_and_gate_steps(self):
        workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        gate_start = workflow.index("      - name: Quality gate")
        setup_step = workflow[workflow.index("      - name: Setup\n"):gate_start]
        gate_step = workflow[gate_start:]
        for name, step in (("Setup", setup_step), ("Quality gate", gate_step)):
            with self.subTest(step=name):
                self.assertIn("GNO_INSTALL_ROOT: ${{ runner.temp }}/gno-toolchain", step)

    def test_setup_target_installs_every_tool_the_security_target_runs(self):
        # The hosted runner only has what `make setup` installs. On ci/fc7abf239ce5
        # (run 49700491398) the Quality gate failed with "semgrep: No such file or
        # directory" because `make security` needed a binary no setup step provided.
        makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
        setup_recipe = _recipe(makefile, "setup")
        security_recipe = _recipe(makefile, "security")
        secrets_recipe = _recipe(makefile, "secrets")
        self.assertIn("secrets", security_recipe.splitlines()[0])
        for tool, installer, recipes in (
            ("gitleaks", "setup_gitleaks_ci.sh", (secrets_recipe,)),
            ("semgrep", "setup_semgrep_ci.sh", (security_recipe,)),
        ):
            with self.subTest(tool=tool):
                self.assertTrue(any(tool in recipe for recipe in recipes), f"{tool} not run by make security")
                self.assertIn(installer, setup_recipe)
                installer_path = ROOT / "scripts" / installer
                self.assertTrue(installer_path.is_file(), f"{installer} missing")
                self.assertTrue(os.access(installer_path, os.X_OK), f"{installer} not executable")
                lint_recipe = _recipe(makefile, "lint")
                self.assertIn(f"bash -n scripts/{installer}", lint_recipe)

    def test_semgrep_installer_pins_an_exact_version_and_isolates_the_venv(self):
        script = (ROOT / "scripts/setup_semgrep_ci.sh").read_text(encoding="utf-8")
        pinned = re.search(r'^readonly VERSION="(\d+\.\d+\.\d+)"$', script, re.MULTILINE)
        self.assertIsNotNone(pinned, "installer must pin an exact Semgrep version")
        self.assertIn("--require-hashes", script)
        self.assertIn('"$VENV"', script)
        self.assertIn("SEMGREP_SEND_METRICS", script)
        self.assertNotIn("pip install semgrep", script)
        lock = (ROOT / "scripts/semgrep_lock_ci.txt").read_text(encoding="utf-8")
        pinned_lines = [line for line in lock.splitlines() if line and not line.startswith("#")]
        self.assertTrue(pinned_lines, "hash lock must pin at least Semgrep")
        for line in pinned_lines:
            with self.subTest(line=line):
                self.assertRegex(line, r"^[A-Za-z0-9._-]+==[^ ]+ --hash=sha256:[0-9a-f]{64}$")
        self.assertTrue(
            any(line.startswith(f"semgrep=={pinned.group(1)} ") for line in pinned_lines),
            "the lock must pin the same Semgrep version the installer verifies",
        )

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

    def _call_remote_ci(self, env, head, workflow_self=False, status=0):
        calls = []

        def fake_sh(args, cwd, timeout=900, env=None):
            calls.append(args)
            if args[:3] == ["git", "rev-parse", "HEAD"]:
                return 0, head
            return status, "CI green" if status == 0 else "CI unavailable"

        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(gate_check, "sh", side_effect=fake_sh):
            result = gate_check.check_remote_ci(self.root, workflow_self=workflow_self)
        return result, calls

    def _actions_env(self, event, ref, sha):
        return {
            "GITHUB_ACTIONS": "true",
            "GITHUB_EVENT_NAME": event,
            "GITHUB_REF": ref,
            "GITHUB_SHA": sha,
            "GITHUB_RUN_ID": "123456",
            "GITHUB_REPOSITORY": "owner/repo",
        }

    def test_workflow_self_ci_branch_uses_current_run_without_recursive_ci_query(self):
        sha = "a" * 40
        env = self._actions_env("push", f"refs/heads/ci/{sha[:12]}", sha)
        result, calls = self._call_remote_ci(env, sha, workflow_self=True)
        self.assertEqual(result.status, "PASS")
        self.assertIn("current ci/<sha> Actions run", result.detalhe)
        self.assertFalse(any("ci_status.py" in " ".join(call) for call in calls))

    def test_workflow_self_pull_request_uses_current_run_without_ci_query(self):
        sha = "b" * 40
        env = self._actions_env("pull_request", "refs/pull/17/merge", sha)
        result, calls = self._call_remote_ci(env, sha, workflow_self=True)
        self.assertEqual(result.status, "PASS")
        self.assertIn("current pull_request Actions run", result.detalhe)
        self.assertFalse(any("ci_status.py" in " ".join(call) for call in calls))

    def test_workflow_self_main_push_checks_exact_sha_on_ci_branch(self):
        sha = "c" * 40
        env = self._actions_env("push", "refs/heads/main", sha)
        result, calls = self._call_remote_ci(env, sha, workflow_self=True)
        self.assertEqual(result.status, "PASS")
        status_call = next(call for call in calls if "ci_status.py" in " ".join(call))
        self.assertIn("--sha", status_call)
        self.assertIn(sha, status_call)
        self.assertIn("--branch", status_call)
        self.assertIn(f"ci/{sha[:12]}", status_call)

    def test_workflow_self_is_rejected_outside_actions_context(self):
        sha = "d" * 40
        result, calls = self._call_remote_ci({}, sha, workflow_self=True)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("valid GitHub Actions", result.detalhe)
        self.assertEqual(calls, [])

    def test_workflow_self_rejects_head_mismatch(self):
        env_sha = "e" * 40
        result, calls = self._call_remote_ci(self._actions_env("push", f"refs/heads/ci/{env_sha[:12]}", env_sha), "f" * 40, workflow_self=True)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("does not match GITHUB_SHA", result.detalhe)
        self.assertFalse(any("ci_status.py" in " ".join(call) for call in calls))

    def test_workflow_self_rejects_nonmatching_ci_branch(self):
        sha = "1" * 40
        env = self._actions_env("push", "refs/heads/ci/222222222222", sha)
        result, calls = self._call_remote_ci(env, sha, workflow_self=True)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("exact-sha-prefix", result.detalhe)
        self.assertFalse(any("ci_status.py" in " ".join(call) for call in calls))

    def test_local_full_ci_check_queries_main_even_when_github_env_exists(self):
        sha = "2" * 40
        env = self._actions_env("push", "refs/heads/feature", sha)
        result, calls = self._call_remote_ci(env, sha, workflow_self=False)
        self.assertEqual(result.status, "PASS")
        status_call = next(call for call in calls if "ci_status.py" in " ".join(call))
        self.assertEqual(status_call[-2:], ["--branch", "main"])
        self.assertNotIn("--sha", status_call)

    def test_local_full_ci_check_fails_closed_when_remote_run_is_missing(self):
        sha = "3" * 40
        result, calls = self._call_remote_ci({}, sha, workflow_self=False, status=3)
        self.assertEqual(result.status, "FAIL")
        self.assertTrue(any("ci_status.py" in " ".join(call) for call in calls))

    def test_ci_collection_runs_all_local_targets_and_uses_release_deferral_only(self):
        (self.root / "QUALIDADE.md").write_text("nivel: N3\n", encoding="utf-8")
        (self.root / ".git").mkdir()
        pass_result = gate_check.Result("PASS", "mock", "PASS")
        with (
            mock.patch.object(gate_check, "level_of", return_value="N3"),
            mock.patch.object(gate_check, "is_subproject", return_value=False),
            mock.patch.object(gate_check, "check_git", return_value=[]),
            mock.patch.object(gate_check, "check_remote_ci", return_value=pass_result) as remote_ci,
            mock.patch.object(gate_check, "check_files", return_value=[]),
            mock.patch.object(gate_check, "check_secrets", return_value=pass_result),
            mock.patch.object(gate_check, "check_tests_exist", return_value=pass_result),
            mock.patch.object(gate_check, "check_placeholders", return_value=[]),
            mock.patch.object(gate_check, "check_retro", return_value=pass_result),
            mock.patch.object(gate_check, "check_reviews", return_value=pass_result) as reviews,
            mock.patch.object(gate_check, "check_status_evidence", return_value=pass_result),
            mock.patch.object(gate_check, "tipo_of", return_value="software"),
            mock.patch.object(gate_check, "run_make", return_value=[pass_result]) as run_make,
        ):
            level, results = gate_check.collect(self.root, "ci", run=False)

        self.assertEqual(level, "N3")
        self.assertEqual(results[-1], pass_result)
        remote_ci.assert_called_once_with(self.root, workflow_self=True, required=True)
        reviews.assert_called_once_with(self.root, defer_release_gates=True)
        run_make.assert_called_once_with(self.root, "N3")

    def _write_review(self, finding):
        review_dir = self.root / "docs" / "reviews"
        review_dir.mkdir(parents=True, exist_ok=True)
        (review_dir / "review.md").write_text(
            "construtor: agent1\nrevisor: agent2\n\n### Finding\n" + finding,
            encoding="utf-8",
        )

    def test_release_finding_is_deferred_only_in_ci_mode(self):
        review_dir = self.root / "docs" / "reviews"
        review_dir.mkdir(parents=True, exist_ok=True)
        source = ROOT / "docs" / "reviews" / "2026-11-24_pre-envio-24-11_agy.md"
        (review_dir / source.name).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        result = gate_check.check_reviews(self.root, defer_release_gates=True)
        self.assertEqual(result.status, "PASS")
        self.assertIn("release", result.detalhe)

    def test_duplicate_release_finding_is_not_deferred(self):
        review_dir = self.root / "docs" / "reviews"
        review_dir.mkdir(parents=True, exist_ok=True)
        source = ROOT / "docs" / "reviews" / "2026-11-24_pre-envio-24-11_agy.md"
        duplicate = source.read_text(encoding="utf-8") + (
            "\n### [REV-08] Duplicated finding\n"
            "Severity: Critical\nStatus: OPEN\nGate: release\n"
        )
        (review_dir / source.name).write_text(duplicate, encoding="utf-8")
        result = gate_check.check_reviews(self.root, defer_release_gates=True)
        self.assertEqual(result.status, "FAIL")

    def test_untagged_critical_open_finding_still_fails_in_ci_mode(self):
        self._write_review("Severidade: Crítica\nStatus: ABERTO\n")
        result = gate_check.check_reviews(self.root, defer_release_gates=True)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("critical/high finding OPEN", result.detalhe)

    def test_only_allowlisted_release_finding_can_be_deferred(self):
        review_dir = self.root / "docs" / "reviews"
        review_dir.mkdir(parents=True, exist_ok=True)
        (review_dir / "review.md").write_text(
            "construtor: agent1\nrevisor: agent2\n\n"
            "### [BUG-01] Production defect\n"
            "Severity: Critical\nStatus: OPEN\nGate: release\n",
            encoding="utf-8",
        )
        result = gate_check.check_reviews(self.root, defer_release_gates=True)
        self.assertEqual(result.status, "FAIL")

    def test_english_critical_open_finding_fails_in_both_modes(self):
        self._write_review("Severity: Critical\nStatus: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_bullet_prefixed_english_critical_open_finding_fails_in_both_modes(self):
        self._write_review("- Severity: Critical\n- Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_numbered_severity_and_unicode_bullet_status_fail_in_both_modes(self):
        self._write_review("1. Severity: Critical\n• Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_combined_numbered_and_unicode_prefixes_fail_in_both_modes(self):
        self._write_review("- 1. Severity : Critical\n> • 2) Status : OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_blockquoted_critical_open_finding_fails_in_both_modes(self):
        self._write_review("> Severity: Critical\n> Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_markdown_emphasis_critical_open_finding_fails_in_both_modes(self):
        self._write_review("**Severity**: Critical\n`Status`: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_same_line_critical_open_fields_fail_in_both_modes(self):
        self._write_review("Severity: Critical, Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_ascii_letter_and_parenthesized_list_prefixes_fail_closed(self):
        self._write_review("a) Severity: Critical\n(1) Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_exotic_unicode_and_bracketed_list_prefixes_fail_closed(self):
        self._write_review("○ Severity: Critical\n[a] Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_zero_width_prefix_does_not_hide_critical_open_finding(self):
        self._write_review("\u200bSeverity: Critical\n\u200bStatus: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_unclosed_fence_fails_closed(self):
        self._write_review("```text\nSeverity: Critical\nStatus: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_fenced_example_is_ignored_but_real_finding_after_it_fails(self):
        self._write_review("```text\nSeverity: Critical\nStatus: OPEN\n```\n\nSeverity: Critical\nStatus: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")

    def test_markdown_parenthesized_letter_and_bracketed_number_prefixes_fail(self):
        self._write_review("(a) Severity: Critical\n[1] Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")

    def test_interleaved_quote_and_list_prefixes_fail_in_both_modes(self):
        self._write_review("- > Severity: Critical\n1. > Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_h2_and_h7_label_prefixes_fail_in_both_modes(self):
        self._write_review("## Severity: Critical\n####### Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_additional_unicode_bullets_fail_in_both_modes(self):
        self._write_review("· Severity: Critical\n» Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_asterisk_and_underscore_bullets_fail_in_both_modes(self):
        self._write_review("* Severity: Critical\n_ Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_emphasis_wrapped_combined_prefixes_fail_in_both_modes(self):
        self._write_review("* 1. **Severity**: Critical\n* (1) `Status`: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_emoji_and_dingbat_prefixes_fail_in_both_modes(self):
        self._write_review("🔹 Severity: Critical\n❖ Status: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_fullwidth_critical_open_labels_fail_in_both_modes(self):
        self._write_review("Ｓeverity: Critical\nＳtatus: OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_whitespace_before_severity_and_status_colons_fails_closed(self):
        self._write_review("Severity : Critical\nStatus : OPEN\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "FAIL")
        self.assertEqual(gate_check.check_reviews(self.root, defer_release_gates=True).status, "FAIL")

    def test_h4_critical_finding_is_reported_as_its_own_finding(self):
        review_dir = self.root / "docs" / "reviews"
        review_dir.mkdir(parents=True, exist_ok=True)
        (review_dir / "review.md").write_text(
            "construtor: agent1\nrevisor: agent2\n\n"
            "### Summary\nNo critical finding here.\n\n"
            "#### [BUG-01] Hidden critical finding\n"
            "Severity: Critical\nStatus: OPEN\n",
            encoding="utf-8",
        )
        result = gate_check.check_reviews(self.root)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("[BUG-01]", result.detalhe)

    def test_critical_open_finding_in_review_preamble_fails(self):
        review_dir = self.root / "docs" / "reviews"
        review_dir.mkdir(parents=True, exist_ok=True)
        (review_dir / "review.md").write_text(
            "construtor: agent1\nrevisor: agent2\n"
            "Severity: Critical\nStatus: OPEN\n\n"
            "### [BUG-01] Follow-up\nSeverity: Low\nStatus: OPEN\n",
            encoding="utf-8",
        )
        result = gate_check.check_reviews(self.root, defer_release_gates=True)
        self.assertEqual(result.status, "FAIL")

    def test_severity_examples_in_review_prose_are_not_findings(self):
        self._write_review("Example format: Severity: Critical / Status: OPEN.\n")
        self.assertEqual(gate_check.check_reviews(self.root).status, "PASS")

    def test_child_processes_do_not_inherit_github_tokens(self):
        observed_envs = []

        def fake_run(args, **kwargs):
            observed_envs.append(kwargs["env"])
            return mock.Mock(returncode=0, stdout="", stderr="")

        with mock.patch.dict(os.environ, {"GH_TOKEN": "gh-test", "GITHUB_TOKEN": "github-test"}), \
                mock.patch.object(gate_check.subprocess, "run", side_effect=fake_run):
            result = gate_check.sh(["true"], self.root)
            self.assertEqual(result[0], 0)
            gate_check.run_make(self.root, "N3")

        self.assertTrue(observed_envs)
        for child_env in observed_envs:
            self.assertNotIn("GH_TOKEN", child_env)
            self.assertNotIn("GITHUB_TOKEN", child_env)


if __name__ == "__main__":
    unittest.main()
