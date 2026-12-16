import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import public_release_check as prc  # noqa: E402

LICENSE_TEXT = "MIT License\n\n" + ("Permission is hereby granted, free of charge. " * 8)


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )


class PublicReleaseCheckTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        _git(self.repo, "init", "-q")
        _git(self.repo, "config", "user.email", "test@example.invalid")
        _git(self.repo, "config", "user.name", "Test")
        (self.repo / "README.md").write_text("# demo\n")
        (self.repo / "LICENSE").write_text(LICENSE_TEXT)
        _git(self.repo, "add", "README.md", "LICENSE")
        _git(self.repo, "commit", "-q", "-m", "init")

    def tearDown(self):
        self._tmp.cleanup()

    def _problems(self) -> dict[str, str | None]:
        return dict(prc.run_checks(self.repo))

    def test_clean_repo_passes_all_checks(self):
        self.assertTrue(all(v is None for v in self._problems().values()), self._problems())

    def test_missing_license_fails(self):
        (self.repo / "LICENSE").unlink()
        self.assertIn("LICENSE", self._problems()["licenca OSI"] or "")

    def test_short_license_fails(self):
        (self.repo / "LICENSE").write_text("MIT")
        self.assertIsNotNone(self._problems()["licenca OSI"])

    def test_missing_readme_fails(self):
        (self.repo / "README.md").unlink()
        self.assertIsNotNone(self._problems()["README"])

    def test_tracked_keypass_fails(self):
        (self.repo / "keypass").write_text("x")
        _git(self.repo, "add", "-f", "keypass")
        _git(self.repo, "commit", "-q", "-m", "add")
        self.assertIn("keypass", self._problems()["sem arquivos sensiveis versionados"])

    def test_tracked_env_file_fails(self):
        (self.repo / ".env").write_text("A=1\n")
        _git(self.repo, "add", "-f", ".env")
        _git(self.repo, "commit", "-q", "-m", "add")
        self.assertIsNotNone(self._problems()["sem arquivos sensiveis versionados"])

    def test_remote_with_credentials_fails(self):
        _git(self.repo, "remote", "add", "origin", "https://user:token@example.invalid/r.git")
        self.assertIsNotNone(self._problems()["remoto sem credencial"])

    def test_clean_remote_passes(self):
        _git(self.repo, "remote", "add", "origin", "https://github.com/example/r.git")
        self.assertIsNone(self._problems()["remoto sem credencial"])

    def test_dirty_worktree_fails(self):
        (self.repo / "README.md").write_text("# changed\n")
        self.assertIn("suja", self._problems()["arvore limpa"])

    def test_private_key_block_fails(self):
        marker = "-----BEGIN " + "PRIVATE KEY-----"
        (self.repo / "note.txt").write_text(marker + "\nabc\n")
        _git(self.repo, "add", "note.txt")
        _git(self.repo, "commit", "-q", "-m", "add")
        problem = self._problems()["sem segredo no conteudo versionado"]
        self.assertIn("note.txt", problem or "")

    def test_secret_assignment_fails(self):
        key = "pass" + "word"
        value = "a" * 30
        (self.repo / "conf.py").write_text(f'{key} = "{value}"\n')
        _git(self.repo, "add", "conf.py")
        _git(self.repo, "commit", "-q", "-m", "add")
        self.assertIsNotNone(self._problems()["sem segredo no conteudo versionado"])

    def test_cli_exit_codes(self):
        self.assertEqual(prc.main(["--root", str(self.repo)]), 0)
        (self.repo / "LICENSE").unlink()
        self.assertEqual(prc.main(["--root", str(self.repo)]), 1)


if __name__ == "__main__":
    unittest.main()
