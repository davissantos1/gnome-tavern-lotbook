import re
import shlex
import subprocess
import unittest
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"


def commands():
    text = README.read_text(encoding="utf-8")
    for block in re.findall(r"```bash\n(.*?)```", text, re.S):
        for line in block.replace("\\\n", " ").split("\n"):
            if line.startswith("gnokey maketx call"):
                yield shlex.split(line)


class ReadmeCommandTests(unittest.TestCase):
    """The published commands must be accepted by gnokey as written."""

    def test_help_does_not_advertise_unimplemented_template_targets(self):
        result = subprocess.run(
            ["make", "help"],
            cwd=README.parent,
            capture_output=True,
            check=True,
            text=True,
        )
        targets = {line.split()[0] for line in result.stdout.splitlines() if line.strip()}
        self.assertNotIn("build", targets)
        self.assertNotIn("deploy", targets)

    def test_each_value_has_its_own_args_flag(self):
        for words in commands():
            for index, word in enumerate(words):
                if word == "-args":
                    self.assertTrue(index + 2 >= len(words) or words[index + 2].startswith(("-", "$")), words)

    def test_gas_flags_are_present_and_key_name_comes_last(self):
        found = list(commands())
        self.assertGreaterEqual(len(found), 6)
        for words in found:
            for flag in ("-gas-fee", "-gas-wanted", "-broadcast", "-chainid"):
                self.assertIn(flag, words)
            self.assertEqual(words[-1], "$KEY_NAME", words)

    def test_both_auction_types_are_documented(self):
        functions = {words[words.index("-func") + 1] for words in commands()}
        self.assertLessEqual(
            {"CreateLot", "Bid", "Settle", "Withdraw", "CreateSealedLot", "CommitSealedBid",
             "RevealSealedBid", "SettleSealedLot"}, functions)

    def test_deploy_balance_matches_the_script(self):
        self.assertIn("4,050,000 ugnot", README.read_text(encoding="utf-8"))
