#!/usr/bin/env python3
"""Integration tests for the repository shell scripts.

Each test copies scripts/ into a throwaway git repository and stubs the
external binaries (gnokey, curl, openssl) so no network call, wallet secret
or chain transaction ever happens here.
"""
import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ["env.sh", "request_faucet.sh", "deploy_onyx.sh", "gen_testnet_key.sh"]
VALID_ADDR = "g1" + "a" * 38

STUB_TEMPLATE = """#!/bin/bash
printf '%s' "$(basename "$0")" >> "$STUB_LOG"
for a in "$@"; do printf ' %s' "$a" >> "$STUB_LOG"; done
printf '\\n' >> "$STUB_LOG"
"""


class ShellScriptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "scripts").mkdir()
        for name in SCRIPTS:
            shutil.copy2(REPO_ROOT / "scripts" / name, self.root / "scripts" / name)
        (self.root / "realms" / "lotbook").mkdir(parents=True)
        (self.root / "realms" / "lotbook" / "lotbook.gno").write_text("package lotbook\n", encoding="utf-8")
        (self.root / "secrets").mkdir()
        (self.root / ".tmp").mkdir()
        (self.root / ".gitignore").write_text("secrets/\n.tmp/\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)

        self.bin = self.root / "stubbin"
        self.bin.mkdir()
        self.stub_log = self.root / "stub.log"
        self.stub_log.write_text("", encoding="utf-8")
        self.home = self.root / "home"
        self.home.mkdir()

        for name in ("gnokey", "curl", "openssl"):
            path = self.bin / name
            path.write_text(STUB_TEMPLATE, encoding="utf-8")
            path.chmod(path.stat().st_mode | stat.S_IXUSR)

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ---------------------------------------------------------
    def env(self, **extra):
        env = {
            "PATH": f"{self.bin}:{os.environ.get('PATH', '')}",
            "HOME": str(self.home),
            "STUB_LOG": str(self.stub_log),
        }
        env.update(extra)
        return env

    def write_secret(self, name, content, mode=0o600):
        p = self.root / "secrets" / name
        p.write_text(content, encoding="utf-8")
        p.chmod(mode)
        return p

    def stub(self, name, body):
        path = self.bin / name
        path.write_text("#!/bin/bash\n" + body, encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IXUSR)

    def run_script(self, name, stdin="", **extra_env):
        return subprocess.run(
            ["bash", str(self.root / "scripts" / name)],
            cwd=self.root,
            input=stdin,
            capture_output=True,
            text=True,
            timeout=60,
            env=self.env(**extra_env),
        )

    def log_lines(self):
        return [ln for ln in self.stub_log.read_text(encoding="utf-8").splitlines() if ln]

    # -- request_faucet.sh ----------------------------------------------
    def test_faucet_requires_existing_address(self):
        r = self.run_script("request_faucet.sh")
        self.assertEqual(r.returncode, 1)
        self.assertIn("rode antes", r.stderr)
        self.assertEqual(self.log_lines(), [])

    def test_faucet_rejects_malformed_address(self):
        self.write_secret("address", "not-an-address\n")
        r = self.run_script("request_faucet.sh")
        self.assertEqual(r.returncode, 1)
        self.assertIn("endereço público inválido", r.stderr)
        self.assertEqual(self.log_lines(), [])

    def test_faucet_posts_drip_for_valid_address(self):
        self.write_secret("address", VALID_ADDR + "\n")
        r = self.run_script("request_faucet.sh")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = self.log_lines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("curl "))
        self.assertIn("https://faucet.onyx.testnets.gno.land/", lines[0])
        self.assertIn('"method":"drip"', lines[0])
        self.assertIn(VALID_ADDR, lines[0])

    # -- deploy_onyx.sh --------------------------------------------------
    def prepare_deploy(self, balance_output="5000000ugnot", balance_rc=0):
        self.write_secret("address", VALID_ADDR + "\n")
        self.write_secret("keypass", "fake-pass\n")
        (self.root / "secrets" / "gnokey").mkdir(exist_ok=True)
        self.stub(
            "gnokey",
            'if [[ "$1" == "query" ]]; then\n'
            f"  printf '%s\\n' '{balance_output}'\n"
            f"  exit {balance_rc}\n"
            "fi\n",
        )

    def test_deploy_requires_address_and_password_files(self):
        r = self.run_script("deploy_onyx.sh")
        self.assertEqual(r.returncode, 1)
        self.assertIn("arquivo local ausente", r.stderr)
        self.assertEqual(self.log_lines(), [])

    def test_deploy_refuses_unignored_secrets(self):
        self.prepare_deploy(balance_output="1000ugnot\nheight: 0", balance_rc=1)
        (self.root / ".gitignore").write_text("", encoding="utf-8")
        r = self.run_script("deploy_onyx.sh")
        self.assertEqual(r.returncode, 1)
        self.assertIn("bloqueado", r.stderr)

    def test_deploy_cancels_when_balance_query_fails(self):
        self.prepare_deploy(balance_output="boom", balance_rc=1)
        r = self.run_script("deploy_onyx.sh")
        self.assertEqual(r.returncode, 1)
        self.assertIn("consulta de saldo falhou", r.stderr)

    def test_deploy_cancels_on_empty_or_unconfirmed_balance(self):
        for output in ('data: ""', "height: 0"):
            with self.subTest(output=output):
                self.stub_log.write_text("", encoding="utf-8")
                self.prepare_deploy(balance_output=output)
                r = self.run_script("deploy_onyx.sh")
                self.assertEqual(r.returncode, 1)
                self.assertIn("não confirmado", r.stderr)

    def test_deploy_cancels_when_confirmed_balance_is_low(self):
        self.prepare_deploy()
        r = self.run_script("deploy_onyx.sh", stdin="1000\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("abaixo do mínimo", r.stderr)

    def test_deploy_cancels_on_wrong_confirmation_phrase(self):
        self.prepare_deploy()
        r = self.run_script("deploy_onyx.sh", stdin="4050000\nsim\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("confirmação não recebida", r.stderr)

    def test_deploy_broadcasts_with_expected_flags(self):
        self.prepare_deploy()
        self.stub(
            "gnokey",
            '{ printf "gnokey"; for a in "$@"; do printf " %s" "$a"; done; printf "\\n"; } >> "$STUB_LOG"\n'
            'if [[ "$1" == "query" ]]; then printf \'%s\\n\' "5000000ugnot"; exit 0; fi\n'
            'if [[ "$1" == "maketx" ]]; then\n'
            '  cat > /dev/null\n'
            '  pkgdir=""\n'
            '  prev=""\n'
            '  for a in "$@"; do [[ "$prev" == "-pkgdir" ]] && pkgdir="$a"; prev="$a"; done\n'
            '  printf "gnomod=%s\\n" "$(cat "$pkgdir/gnomod.toml")" >> "$STUB_LOG"\n'
            '  printf "staged=%s\\n" "$(ls "$pkgdir" | tr "\\n" " ")" >> "$STUB_LOG"\n'
            'fi\n',
        )
        (self.root / "realms" / "lotbook" / "lotbook_test.gno").write_text("package lotbook\n", encoding="utf-8")
        shutil.rmtree(self.root / ".tmp")  # a fresh clone has no .tmp directory
        r = self.run_script("deploy_onyx.sh", stdin="4050000\nDEPLOY LOTBOOK ONYX\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = self.log_lines()
        maketx = [ln for ln in lines if ln.startswith("gnokey maketx addpkg")]
        self.assertEqual(len(maketx), 1, lines)
        cmd = maketx[0]
        for expected in (
            f"-pkgpath gno.land/r/{VALID_ADDR}/lotbook",
            "-gas-fee 50000ugnot",
            "-gas-wanted 40000000",
            "-max-deposit 4000000ugnot",
            "-chainid onyx-1",
            "-insecure-password-stdin",
            "lotbook-onyx",
        ):
            self.assertIn(expected, cmd)
        gnomod = [ln for ln in lines if ln.startswith("gnomod=")]
        self.assertEqual(len(gnomod), 1)
        self.assertIn(f'module = "gno.land/r/{VALID_ADDR}/lotbook"', gnomod[0])
        self.assertIn("staged=gnomod.toml lotbook.gno ", lines)
        self.assertNotIn("fake-pass", self.stub_log.read_text(encoding="utf-8"))

    def test_deploy_accepts_the_real_balance_output(self):
        # gnokey prints "height: 0" on successful queries too (seen on Onyx 2026-12-10).
        self.prepare_deploy(balance_output='height: 0\ndata: "100000000ugnot"')
        r = self.run_script("deploy_onyx.sh", stdin="4050000\nsim\n")
        self.assertIn("confirmação não recebida", r.stderr)
        self.assertNotIn("não confirmado", r.stderr)

    def test_deploy_points_to_the_onyx_web_page(self):
        text = (REPO_ROOT / "scripts" / "deploy_onyx.sh").read_text(encoding="utf-8")
        self.assertIn("https://onyx.testnets.gno.land/r/", text)
        self.assertNotIn("latest.testnets.gno.land", text)

    # -- gen_testnet_key.sh ---------------------------------------------
    def test_gen_key_reuses_existing_key(self):
        self.stub(
            "gnokey",
            'if [[ "$1" == "list" ]]; then printf \'%s\\n\' "lotbook-onyx ' + VALID_ADDR + '"; fi\n',
        )
        r = self.run_script("gen_testnet_key.sh")
        self.assertEqual(r.returncode, 0, r.stderr)
        addr = (self.root / "secrets" / "address").read_text(encoding="utf-8").strip()
        self.assertEqual(addr, VALID_ADDR)
        self.assertEqual(stat.S_IMODE((self.root / "secrets" / "address").stat().st_mode), 0o600)
        self.assertFalse(any(ln.startswith("gnokey add") for ln in self.log_lines()))

    def test_gen_key_creates_password_and_address_and_drops_raw_log(self):
        marker = self.root / "key-created"
        add_log = self.root / "secrets" / "gnokey-add.log"
        self.stub(
            "openssl",
            'printf \'%s\\n\' "' + "b" * 48 + '"\n',
        )
        # The script redirects gnokey output to secrets/gnokey-add.log.
        self.stub(
            "gnokey",
            'if [[ "$1" == "add" ]]; then cat > /dev/null; '
            f'touch "{marker}"; '
            f'printf \'%s\\n\' "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu" > "{add_log}"; exit 0; fi\n'
            'if [[ "$1" == "list" ]]; then '
            f'[[ -f "{marker}" ]] && printf \'%s\\n\' "lotbook-onyx ' + VALID_ADDR + '"; exit 0; fi\n',
        )
        r = self.run_script("gen_testnet_key.sh")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(VALID_ADDR, r.stdout)
        for name in ("keypass", "address"):
            path = self.root / "secrets" / name
            self.assertTrue(path.exists(), name)
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600, name)
        self.assertFalse((self.root / "secrets" / "gnokey-add.log").exists())
        mnemonic = (self.root / "secrets" / "mnemonic").read_text(encoding="utf-8").strip()
        self.assertEqual(len(mnemonic.split()), 12)
        self.assertNotIn("alpha beta", self.stub_log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
