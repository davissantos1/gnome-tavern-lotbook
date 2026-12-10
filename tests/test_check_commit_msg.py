#!/usr/bin/env python3
"""Tests for check_commit_msg.py"""
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from scripts import check_commit_msg


class CheckCommitMsgTests(unittest.TestCase):
    def test_validate_valid_feat_commit(self):
        msg = "feat(auth): add login endpoint"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_fix_commit(self):
        msg = "fix(api): handle 404 error correctly"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_docs_commit(self):
        msg = "docs(readme): update installation guide"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_style_commit(self):
        msg = "style: format code with black"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_refactor_commit(self):
        msg = "refactor(core): simplify validation logic"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_perf_commit(self):
        msg = "perf(db): add index to users table"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_test_commit(self):
        msg = "test(unit): add coverage for auth module"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_build_commit(self):
        msg = "build(deps): upgrade pytest to 8.0"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_ci_commit(self):
        msg = "ci(github): add mutation testing workflow"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_chore_commit(self):
        msg = "chore: update .gitignore"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_invalid_type(self):
        msg = "invalid(scope): description"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(len(errors), 1)
        self.assertIn("tipo em", errors[0])

    def test_validate_empty_message(self):
        msg = ""
        errors = check_commit_msg.validate(msg)
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0], "mensagem vazia")

    def test_validate_whitespace_only(self):
        msg = "   \n\n"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0], "mensagem vazia")

    def test_validate_header_too_long(self):
        msg = "feat: " + "a" * 70  # 72 char limit
        errors = check_commit_msg.validate(msg)
        self.assertEqual(len(errors), 1)
        self.assertIn("caracteres", errors[0])

    def test_validate_header_at_limit(self):
        msg = "feat: " + "a" * 66  # exactly 72 chars
        errors = check_commit_msg.validate(msg)
        # Should pass since it's at the limit
        self.assertEqual(errors, [])

    def test_validate_description_ends_with_dot(self):
        msg = "feat: add new feature."
        errors = check_commit_msg.validate(msg)
        self.assertEqual(len(errors), 1)
        self.assertIn("ponto", errors[0])

    def test_validate_blank_message_does_not_crash_on_trailing_pop(self):
        """Regression: a message of only blank lines must report 'mensagem vazia'."""
        for msg in ("\n\n", "   \n  \n"):
            errors = check_commit_msg.validate(msg)
            self.assertEqual(errors, ["mensagem vazia"])

    def test_validate_second_line_not_blank(self):
        msg = "feat: add feature\nbody without blank line"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(len(errors), 1)
        self.assertIn("em branco", errors[0])

    def test_validate_merge_commit_exempt(self):
        msg = "Merge branch 'feature' into main"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_revert_commit_exempt(self):
        msg = 'Revert "feat: add feature"'
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_fixup_commit_exempt(self):
        msg = "fixup! feat: add feature"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_squash_commit_exempt(self):
        msg = "squash! feat: add feature"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_amend_commit_exempt(self):
        msg = "amend! feat: add feature"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_valid_with_body(self):
        msg = "feat(auth): add login\n\nAdds OAuth2 support and JWT tokens."
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_multiple_types(self):
        for tipo in check_commit_msg.TIPOS:
            msg = f"{tipo}(scope): valid description"
            errors = check_commit_msg.validate(msg)
            self.assertEqual(errors, [], f"Type {tipo} should be valid")

    def test_validate_scope_with_special_chars(self):
        msg = "feat(api/v2): add endpoint"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_scope_with_underscore(self):
        msg = "feat(api_v2): add endpoint"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_scope_with_hyphen(self):
        msg = "feat(api-v2): add endpoint"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_scope_with_dot(self):
        msg = "feat(api.v2): add endpoint"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_no_scope(self):
        msg = "feat: add feature"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_breaking_change(self):
        msg = "feat(api)!: breaking change"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_main_returns_0_on_valid(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("feat: add feature")
            f.flush()
            rc = check_commit_msg.main([f.name])
            self.assertEqual(rc, 0)
            Path(f.name).unlink()

    def test_main_returns_1_on_invalid(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("invalid: message")
            f.flush()
            rc = check_commit_msg.main([f.name])
            self.assertEqual(rc, 1)
            Path(f.name).unlink()

    def test_main_returns_2_on_no_args(self):
        rc = check_commit_msg.main([])
        self.assertEqual(rc, 2)

    def test_validate_comment_lines_ignored(self):
        msg = "# This is a comment\nfeat: add feature"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_validate_trailing_whitespace_in_header(self):
        msg = "feat: add feature  "
        errors = check_commit_msg.validate(msg)
        # Trailing whitespace is stripped by splitlines(), so this is actually valid
        self.assertEqual(errors, [])

    def test_validate_footer_after_blank_line(self):
        msg = "feat: add feature\n\nSigned-off-by: Author <author@example.com>"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_header_regex_matches_breaking_change(self):
        msg = "feat(api)!: breaking change"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(errors, [])

    def test_header_regex_does_not_match_invalid_chars_in_scope(self):
        msg = "feat(@invalid): description"
        errors = check_commit_msg.validate(msg)
        self.assertEqual(len(errors), 1)
        self.assertIn("tipo em", errors[0])


if __name__ == "__main__":
    unittest.main()