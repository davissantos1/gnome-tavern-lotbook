#!/usr/bin/env python3
"""Integration tests for the repository shell scripts.

Each test copies scripts/ into a throwaway git repository and stubs the
external binaries (gnokey, curl, openssl) so no network call, wallet secret
or chain transaction ever happens here.
"""
import os
import fcntl
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ["env.sh", "request_faucet.sh", "deploy_onyx.sh", "deploy_mainnet.sh", "gen_testnet_key.sh", "setup_gno_ci.sh", "setup_gitleaks_ci.sh", "parse_package_status.py"]
VALID_ADDR = "g1" + "a" * 38

STUB_TEMPLATE = """#!/bin/bash
printf '%s' "$(basename "$0")" >> "$STUB_LOG"
for a in "$@"; do printf ' %s' "$a" >> "$STUB_LOG"; done
printf '\\n' >> "$STUB_LOG"
"""

# Controlled local replacement for the package-status parser. It is injected
# through PATH so the deploy scripts keep their real production command line;
# the canned answer lives only in this stub, never in the scripts.
PYTHON_STUB = """#!/bin/bash
printf 'python3' >> "$STUB_LOG"; for a in "$@"; do printf ' %s' "$a" >> "$STUB_LOG"; done; printf '\\n' >> "$STUB_LOG"
if [[ "$1" == *parse_package_status.py ]]; then
  [[ -f "$1" ]] || { echo "missing parser script: $1" >&2; exit 2; }
  if [[ -n "${STUB_PKG_STDERR:-}" ]]; then printf '%s\\n' "$STUB_PKG_STDERR" >&2; fi
  count_file="$STUB_LOG.pkgstatus-count"
  count=0; [[ ! -f "$count_file" ]] || count="$(cat "$count_file")"
  count=$((count + 1)); printf '%s' "$count" > "$count_file"
  status="${STUB_PKG_STATUS:-}"
  if [[ -n "${STUB_PKG_STATUS_SEQUENCE:-}" ]]; then
    IFS='|' read -r -a statuses <<< "$STUB_PKG_STATUS_SEQUENCE"
    index=$((count - 1)); (( index < ${#statuses[@]} )) || index=$((${#statuses[@]} - 1))
    status="${statuses[$index]}"
  fi
  rc="${STUB_PKG_RC:-0}"
  if [[ -n "${STUB_PKG_RC_SEQUENCE:-}" ]]; then
    IFS='|' read -r -a rcs <<< "$STUB_PKG_RC_SEQUENCE"
    index=$((count - 1)); (( index < ${#rcs[@]} )) || index=$((${#rcs[@]} - 1))
    rc="${rcs[$index]}"
  fi
  [[ -z "$status" ]] || printf '%s\\n' "$status"
  exit "$rc"
fi
exec "$REAL_PYTHON" "$@"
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
        self.stub_stdin = self.root / "stub-stdin.log"
        self.stub_stdin.write_text("", encoding="utf-8")
        self.home = self.root / "home"
        self.home.mkdir()

        for name in ("gnokey", "curl", "openssl"):
            path = self.bin / name
            path.write_text(STUB_TEMPLATE, encoding="utf-8")
            path.chmod(path.stat().st_mode | stat.S_IXUSR)
        python_stub = self.bin / "python3"
        python_stub.write_text(PYTHON_STUB, encoding="utf-8")
        python_stub.chmod(python_stub.stat().st_mode | stat.S_IXUSR)

    def tearDown(self):
        self.tmp.cleanup()

    # -- helpers ---------------------------------------------------------
    def env(self, **extra):
        env = {
            "PATH": f"{self.bin}:{os.environ.get('PATH', '')}",
            "HOME": str(self.home),
            "STUB_LOG": str(self.stub_log),
            "STUB_STDIN": str(self.stub_stdin),
            "STUB_PKG_STATUS": "absent",
            "STUB_PKG_RC": "0",
            "REAL_PYTHON": sys.executable,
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

    def run_script(self, name, stdin="", script_args=(), **extra_env):
        return subprocess.run(
            ["bash", str(self.root / "scripts" / name), *script_args],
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
    def prepare_deploy(
        self,
        balance_output='height: 0\ndata: "5000000ugnot"',
        balance_rc=0,
        gas_price_output='height: 0\ndata: {"gas":"1000","price":"1ugnot"}',
        deposit_output='height: 0\ndata: "4000000ugnot"',
    ):
        self.write_secret("address", VALID_ADDR + "\n")
        self.write_secret("keypass", "fake-pass\n")
        (self.root / "secrets" / "gnokey").mkdir(exist_ok=True)
        gas_price_arg = shlex.quote(gas_price_output + "\n")
        deposit_arg = shlex.quote(deposit_output + "\n")
        self.stub(
            "gnokey",
            'printf "gnokey" >> "$STUB_LOG"; { for a in "$@"; do printf " %s" "$a"; done; printf "\\n"; } >> "$STUB_LOG"\n'
            'sequence_response() { local sequence="$1" count_file="$2" fallback="$3" rc_sequence="$4" fallback_rc="$5" count=0 index; '
            'SEQUENCE_RC="$fallback_rc"; '
            '[[ -z "$sequence" && -z "$rc_sequence" ]] && { printf "%b" "$fallback"; return; }; '
            '[[ ! -f "$count_file" ]] || count="$(cat "$count_file")"; count=$((count + 1)); '
            'printf "%s" "$count" > "$count_file"; IFS="|" read -r -a responses <<< "$sequence"; '
            'index=$((count - 1)); '
            'if (( ${#responses[@]} > 0 )); then (( index < ${#responses[@]} )) || index=$((${#responses[@]} - 1)); printf "%b" "${responses[$index]}"; else printf "%b" "$fallback"; fi; '
            'if [[ -n "$rc_sequence" ]]; then IFS="|" read -r -a rcs <<< "$rc_sequence"; (( index < ${#rcs[@]} )) || index=$((${#rcs[@]} - 1)); SEQUENCE_RC="${rcs[$index]}"; fi; }\n'
            'if [[ "$1" == "query" ]]; then\n'
            '  case "$2" in\n'
            f'    auth/gasprice) sequence_response "${{STUB_GAS_PRICE_SEQUENCE:-}}" "$STUB_LOG.gas-count" {gas_price_arg} "${{STUB_GAS_PRICE_RC_SEQUENCE:-}}" 0; exit "$SEQUENCE_RC" ;;\n'
            f'    params/vm:p:default_deposit) sequence_response "${{STUB_DEPOSIT_SEQUENCE:-}}" "$STUB_LOG.deposit-count" {deposit_arg} "${{STUB_DEPOSIT_RC_SEQUENCE:-}}" 0; exit "$SEQUENCE_RC" ;;\n'
            f'    bank/balances/*) sequence_response "${{STUB_BALANCE_SEQUENCE:-}}" "$STUB_LOG.balance-count" {shlex.quote(balance_output + chr(10))} "${{STUB_BALANCE_RC_SEQUENCE:-}}" {balance_rc}; exit "$SEQUENCE_RC" ;;\n'
            '  esac\n'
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

    def test_deploy_rejects_malformed_balance_response(self):
        for output in ('data: ""', "height: 0", 'height: 0\ndata: "5000000ugnot"\nLog: stale'):
            with self.subTest(output=output):
                self.stub_log.write_text("", encoding="utf-8")
                self.prepare_deploy(balance_output=output)
                r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
                self.assertEqual(r.returncode, 1)
                self.assertIn("consulta de saldo response is malformed", r.stderr)
                self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_deploy_cancels_on_empty_or_unconfirmed_balance(self):
        self.prepare_deploy(balance_output='height: 0\ndata: ""')
        r = self.run_script("deploy_onyx.sh")
        self.assertEqual(r.returncode, 1)
        self.assertIn("não confirmado", r.stderr)

    def test_deploy_queries_package_status_with_exact_path_and_rpc(self):
        self.prepare_deploy()
        r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        calls = [ln for ln in self.log_lines() if "parse_package_status.py" in ln]
        self.assertEqual(len(calls), 2, self.log_lines())
        self.assertIn("scripts/parse_package_status.py", calls[0])
        self.assertIn("https://rpc.onyx.testnets.gno.land:443", calls[0])
        self.assertIn(f"gno.land/r/{VALID_ADDR}/lotbook", calls[0])
        for call in calls[1:]:
            self.assertIn("https://rpc.onyx.testnets.gno.land:443", call)
            self.assertIn(f"gno.land/r/{VALID_ADDR}/lotbook", call)

    def test_deploy_refuses_non_absent_package_status(self):
        for status in ("live", "inert", "unknown", ""):
            with self.subTest(status=status):
                self.stub_log.write_text("", encoding="utf-8")
                self.prepare_deploy()
                r = self.run_script(
                    "deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n", STUB_PKG_STATUS=status
                )
                self.assertEqual(r.returncode, 1)
                self.assertIn(f"package path status is '{status}'", r.stderr)
                self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_deploy_cancels_when_package_status_query_fails(self):
        self.prepare_deploy()
        r = self.run_script(
            "deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n", STUB_PKG_STATUS="", STUB_PKG_RC="1"
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("consulta de status do pacote falhou", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_deploy_cancels_when_confirmed_balance_is_low(self):
        self.prepare_deploy(balance_output='height: 0\ndata: "1000ugnot"')
        r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("abaixo do mínimo", r.stderr)

    def test_deploy_rejects_rpc_balance_below_minimum(self):
        self.prepare_deploy(balance_output='height: 0\ndata: "1000000ugnot"')
        r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("saldo abaixo do mínimo", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_deploy_cancels_on_wrong_confirmation_phrase(self):
        self.prepare_deploy()
        r = self.run_script("deploy_onyx.sh", stdin="sim\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("confirmação não recebida", r.stderr)

    def test_deploy_refuses_when_another_process_holds_the_address_lock(self):
        self.prepare_deploy()
        lock_path = self.root / ".tmp" / f"deploy-onyx-{VALID_ADDR}.lock"
        lock_path.touch()
        with lock_path.open() as lock_file:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            r = self.run_script("deploy_onyx.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("another Lotbook Onyx deploy is active", r.stderr)
        self.assertEqual(self.log_lines(), [])

    def test_deploy_broadcasts_with_expected_flags(self):
        self.prepare_deploy()
        self.stub(
            "gnokey",
            '{ printf "gnokey"; for a in "$@"; do printf " %s" "$a"; done; printf "\\n"; } >> "$STUB_LOG"\n'
            'if [[ "$1" == "query" ]]; then\n'
            '  case "$2" in\n'
            '    auth/gasprice) printf \'%s\\n\' "height: 0"; printf \'%s\\n\' \'data: {"gas":"1000","price":"1ugnot"}\'; exit 0 ;;\n'
            '    params/vm:p:default_deposit) printf \'%s\\n\' "height: 0"; printf \'%s\\n\' \'data: "4000000ugnot"\'; exit 0 ;;\n'
            '  esac\n'
            '  printf \'%s\\n\' "height: 0"; printf \'%s\\n\' \'data: "5000000ugnot"\'; exit 0; fi\n'
            'if [[ "$1" == "maketx" ]]; then\n'
            '  cat >> "$STUB_STDIN"\n'
            '  pkgdir=""\n'
            '  prev=""\n'
            '  for a in "$@"; do [[ "$prev" == "-pkgdir" ]] && pkgdir="$a"; prev="$a"; done\n'
            '  printf "gnomod=%s\\n" "$(cat "$pkgdir/gnomod.toml")" >> "$STUB_LOG"\n'
            '  printf "staged=%s\\n" "$(ls "$pkgdir" | tr "\\n" " ")" >> "$STUB_LOG"\n'
            'fi\n',
        )
        (self.root / "realms" / "lotbook" / "lotbook_test.gno").write_text("package lotbook\n", encoding="utf-8")
        shutil.rmtree(self.root / ".tmp")  # a fresh clone has no .tmp directory
        r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = self.log_lines()
        maketx = [ln for ln in lines if ln.startswith("gnokey maketx addpkg")]
        self.assertEqual(len(maketx), 1, lines)
        cmd = maketx[0]
        for expected in (
            "-broadcast=true",
            f"-pkgpath gno.land/r/{VALID_ADDR}/lotbook",
            "-gas-fee 44000ugnot",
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
        self.assertEqual(self.stub_stdin.read_text(encoding="utf-8"), "fake-pass\n")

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

    # -- deploy_onyx.sh live gas/deposit limits (Muse Round 33 finding 4) --
    def _onyx_broadcast_lines(self):
        return [ln for ln in self.log_lines() if ln.startswith("gnokey maketx addpkg")]

    def test_deploy_onyx_queries_live_gas_price_and_deposit(self):
        self.prepare_deploy()
        r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        queries = [ln for ln in self.log_lines() if ln.startswith("gnokey query")]
        self.assertTrue(any("auth/gasprice" in ln for ln in queries), queries)
        self.assertTrue(any("params/vm:p:default_deposit" in ln for ln in queries), queries)

    def test_deploy_onyx_uses_live_deposit_cap_instead_of_local_constant(self):
        self.prepare_deploy(deposit_output='height: 0\ndata: "2700000ugnot"')
        r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("-max-deposit 2700000ugnot", self._onyx_broadcast_lines()[0])

    def test_deploy_onyx_rejects_invalid_live_gas_price(self):
        for output in (
            'height: 0\ndata: "1ugnot"',
            'height: 0\ndata: {"price":"1ugnot"}',
            'height: 0\ndata: {"gas":"0","price":"1ugnot"}',
            'height: 0\ndata: {"gas":"1000","price":"0ugnot"}',
            'height: 0\ndata: {"gas":"1000","price":"99999999999999999999ugnot"}',
        ):
            with self.subTest(output=output):
                self.stub_log.write_text("", encoding="utf-8")
                self.prepare_deploy(gas_price_output=output)
                r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
                self.assertEqual(r.returncode, 1)
                self.assertIn("gas-price", r.stderr)
                self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_rejects_invalid_live_deposit(self):
        for output in (
            'height: 0\ndata: ""',
            'height: 0\ndata: "0ugnot"',
            'height: 0\ndata: "2000000AGNOT"',
            'height: 0\ndata: "99999999999999999999ugnot"',
        ):
            with self.subTest(output=output):
                self.stub_log.write_text("", encoding="utf-8")
                self.prepare_deploy(deposit_output=output)
                r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
                self.assertEqual(r.returncode, 1)
                self.assertIn("storage-deposit", r.stderr)
                self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_rejects_live_gas_fee_above_ceiling(self):
        # 40M gas at 1000 ugnot per gas unit would cost ~44,000,000 ugnot of fees.
        self.prepare_deploy(gas_price_output='height: 0\ndata: {"gas":"1","price":"1000ugnot"}')
        r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("teto de segurança", r.stderr)
        self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_refuses_gas_price_that_changed_before_broadcast(self):
        self.prepare_deploy()
        counter = shlex.quote(f"{self.stub_log}.gas-price-count")
        gas_first = shlex.quote('height: 0\ndata: {"gas":"1000","price":"1ugnot"}\n')
        gas_second = shlex.quote('height: 0\ndata: {"gas":"1000","price":"2ugnot"}\n')
        deposit = shlex.quote('height: 0\ndata: "4000000ugnot"\n')
        self.stub(
            "gnokey",
            'printf "gnokey" >> "$STUB_LOG"; { for a in "$@"; do printf " %s" "$a"; done; printf "\\n"; } >> "$STUB_LOG"\n'
            'if [[ "$1" == "query" ]]; then\n'
            '  case "$2" in\n'
            f'    auth/gasprice) count_file={counter}; count=0; [[ ! -f "$count_file" ]] || count="$(cat "$count_file")"; count=$((count + 1)); printf "%s" "$count" > "$count_file"\n'
            f'      if (( count > 1 )); then printf \'%s\' {gas_second}; exit 0; fi\n'
            f'      printf \'%s\' {gas_first}; exit 0 ;;\n'
            f'    params/vm:p:default_deposit) printf \'%s\' {deposit}; exit 0 ;;\n'
            '  esac\n'
            '  printf \'%s\\n\' "height: 0"; printf \'%s\\n\' \'data: "5000000ugnot"\'; exit 0\n'
            'fi\n',
        )
        r = self.run_script("deploy_onyx.sh", stdin="DEPLOY LOTBOOK ONYX\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("preço de gas", r.stderr)
        self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_refuses_balance_drop_after_confirmation(self):
        self.prepare_deploy()
        r = self.run_script(
            "deploy_onyx.sh",
            stdin="DEPLOY LOTBOOK ONYX\n",
            STUB_BALANCE_SEQUENCE='height: 0\\ndata: "5000000ugnot"|height: 0\\ndata: "1000ugnot"',
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("saldo abaixo do mínimo", r.stderr)
        self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_refuses_live_deposit_increase_after_confirmation(self):
        self.prepare_deploy()
        r = self.run_script(
            "deploy_onyx.sh",
            stdin="DEPLOY LOTBOOK ONYX\n",
            STUB_DEPOSIT_SEQUENCE='height: 0\\ndata: "4000000ugnot"|height: 0\\ndata: "6000000ugnot"',
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("storage-deposit", r.stderr)
        self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_refuses_package_path_occupied_after_confirmation(self):
        self.prepare_deploy()
        r = self.run_script(
            "deploy_onyx.sh",
            stdin="DEPLOY LOTBOOK ONYX\n",
            STUB_PKG_STATUS_SEQUENCE="absent|live",
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("package path status is 'live'", r.stderr)
        self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_rejects_oversized_balance(self):
        self.prepare_deploy(balance_output='height: 0\ndata: "99999999999999999ugnot"')
        r = self.run_script("deploy_onyx.sh")
        self.assertEqual(r.returncode, 1)
        self.assertIn("saldo ugnot inválido", r.stderr)
        self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_refuses_fresh_query_failures(self):
        cases = (
            ("STUB_BALANCE_RC_SEQUENCE", "0|1", "consulta de saldo antes do broadcast falhou"),
            ("STUB_DEPOSIT_RC_SEQUENCE", "0|1", "consulta de storage-deposit antes do broadcast falhou"),
            ("STUB_GAS_PRICE_RC_SEQUENCE", "0|1", "consulta de gas-price antes do broadcast falhou"),
            ("STUB_PKG_RC_SEQUENCE", "0|1", "consulta de status do pacote falhou"),
        )
        for variable, sequence, message in cases:
            with self.subTest(variable=variable):
                self.stub_log.write_text("", encoding="utf-8")
                self.prepare_deploy()
                r = self.run_script(
                    "deploy_onyx.sh",
                    stdin="DEPLOY LOTBOOK ONYX\n",
                    **{variable: sequence},
                )
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertIn(message, r.stderr)
                self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_refuses_malformed_fresh_balance_and_deposit(self):
        cases = (
            ("STUB_BALANCE_SEQUENCE", 'height: 0\\ndata: ""|height: 0\\ndata: "not-a-balance"', "saldo ugnot não confirmado"),
            ("STUB_DEPOSIT_SEQUENCE", 'height: 0\\ndata: "4000000ugnot"|height: 0\\ndata: "0ugnot"', "depósito padrão inválido"),
            ("STUB_DEPOSIT_SEQUENCE", 'height: 0\\ndata: "4000000ugnot"|height: 0\\ndata: "99999999999999999ugnot"', "depósito padrão inválido"),
        )
        for variable, sequence, message in cases:
            with self.subTest(variable=variable, sequence=sequence):
                self.stub_log.write_text("", encoding="utf-8")
                self.prepare_deploy()
                r = self.run_script(
                    "deploy_onyx.sh",
                    stdin="DEPLOY LOTBOOK ONYX\n",
                    **{variable: sequence},
                )
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertIn(message, r.stderr)
                self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_deploy_onyx_refuses_malformed_fresh_gas_price(self):
        self.prepare_deploy()
        r = self.run_script(
            "deploy_onyx.sh",
            stdin="DEPLOY LOTBOOK ONYX\n",
            STUB_GAS_PRICE_SEQUENCE='height: 0\\ndata: {"gas":"1000","price":"1ugnot"}|height: 0\\ndata: {"gas":"1000"}',
        )
        self.assertEqual(r.returncode, 1)
        self.assertIn("could not parse live gas price", r.stderr)
        self.assertEqual(self._onyx_broadcast_lines(), [])

    def test_setup_gno_ci_reuses_exact_pinned_install_without_network_or_deletion(self):
        install_root = self.root / "gno-install"
        bin_dir = install_root / "bin"
        src_dir = install_root / "src"
        bin_dir.mkdir(parents=True)
        src_dir.mkdir()
        (src_dir / "go.mod").write_text("module gno\n", encoding="utf-8")
        sentinel = src_dir / "keep.txt"
        sentinel.write_text("preserve", encoding="utf-8")
        for name in ("gno", "gnokey", "gnodev"):
            path = bin_dir / name
            path.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            path.chmod(0o755)
        self.stub(
            "git",
            'if [[ "$1" == "-C" && "$3" == "rev-parse" ]]; then '
            'printf "%s\\n" "296f29ac3a70e2110bdc84c0975aa43625b31132"; exit 0; fi\n'
            'exit 99\n',
        )
        r = self.run_script("setup_gno_ci.sh", GNO_INSTALL_ROOT=str(install_root))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("already installed", r.stdout)
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "preserve")
        self.assertEqual(self.log_lines(), [])

    def test_setup_gno_ci_refuses_to_replace_an_existing_source_tree(self):
        install_root = self.root / "gno-install"
        src_dir = install_root / "src"
        src_dir.mkdir(parents=True)
        (src_dir / "keep.txt").write_text("preserve", encoding="utf-8")
        r = self.run_script("setup_gno_ci.sh", GNO_INSTALL_ROOT=str(install_root))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("refusing to replace", r.stderr)
        self.assertEqual((src_dir / "keep.txt").read_text(encoding="utf-8"), "preserve")
        self.assertEqual(self.log_lines(), [])

    def test_setup_gitleaks_reuses_pinned_binary_and_exports_ci_path(self):
        install_root = self.root / "gno-install"
        bin_dir = install_root / "bin"
        bin_dir.mkdir(parents=True)
        binary = bin_dir / "gitleaks"
        binary.write_text("#!/bin/sh\nprintf '%s\\n' '8.30.1'\n", encoding="utf-8")
        binary.chmod(0o755)
        github_path = self.root / "github-path"
        github_path.write_text("", encoding="utf-8")
        r = self.run_script(
            "setup_gitleaks_ci.sh",
            GNO_INSTALL_ROOT=str(install_root),
            GITHUB_PATH=str(github_path),
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("already installed", r.stdout)
        self.assertEqual(github_path.read_text(encoding="utf-8"), f"{bin_dir}\n")
        self.assertEqual(self.log_lines(), [])

    def test_setup_gitleaks_refuses_mismatched_existing_binary(self):
        install_root = self.root / "gno-install"
        bin_dir = install_root / "bin"
        bin_dir.mkdir(parents=True)
        binary = bin_dir / "gitleaks"
        binary.write_text("#!/bin/sh\nprintf '%s\\n' '0.0.0'\n", encoding="utf-8")
        binary.chmod(0o755)
        r = self.run_script("setup_gitleaks_ci.sh", GNO_INSTALL_ROOT=str(install_root))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("refusing to replace", r.stderr)
        self.assertIn("0.0.0", binary.read_text(encoding="utf-8"))
        self.assertEqual(self.log_lines(), [])

    def prepare_mainnet_deploy(
        self,
        balance="100000000ugnot",
        paths="",
        qpaths_response=None,
        simulation_response="OK!\nGAS WANTED: 40000000\nGAS USED:   30000000\nHEIGHT:     0\nSTORAGE FEE:    2700000ugnot\nTOTAL TX COST:  2744000ugnot\nTX HASH:     \n",
        gas_price_response='height: 0\ndata: {"gas":"1000","price":"1ugnot"}\n',
        deposit_response='height: 0\ndata: "100000000ugnot"\n',
    ):
        self.write_secret("address", VALID_ADDR + "\n")
        self.write_secret("keypass", "fake-pass\n")
        (self.root / "secrets" / "gnokey").mkdir(exist_ok=True)
        balance_output = shlex.quote(f'height: 0\ndata: "{balance}"\n')
        path_output = shlex.quote(
            qpaths_response if qpaths_response is not None else f'height: 0\ndata: "{paths}"\n'
        )
        simulation_output = shlex.quote(simulation_response)
        gas_price_output = shlex.quote(gas_price_response)
        deposit_output = shlex.quote(deposit_response)
        balance_count_file = shlex.quote(f"{self.stub_log}.balance-count")
        paths_count_file = shlex.quote(f"{self.stub_log}.paths-count")
        gas_price_count_file = shlex.quote(f"{self.stub_log}.gas-price-count")
        self.stub(
            "gnokey",
            'printf "gnokey" >> "$STUB_LOG"; for a in "$@"; do printf " %s" "$a" >> "$STUB_LOG"; done; printf "\\n" >> "$STUB_LOG"\n'
            'if [[ "$1" == "query" ]]; then\n'
            '  case "$2" in\n'
            f'    bank/balances/{VALID_ADDR})\n'
            f'      count_file={balance_count_file}; count=0; [[ ! -f "$count_file" ]] || count="$(cat "$count_file")"; count=$((count + 1)); printf "%s" "$count" > "$count_file"\n'
            '      if (( count > 1 )); then\n'
            '        if [[ "${FRESH_BALANCE_FAIL:-0}" == "1" ]]; then echo "fresh balance RPC failure" >&2; exit 7; fi\n'
            '        if [[ "${FRESH_BALANCE_RESPONSE+x}" == "x" ]]; then printf \'%s\' "$FRESH_BALANCE_RESPONSE"; exit 0; fi\n'
            '      fi\n'
            f'      printf \'%s\' {balance_output} ;;\n'
            f'    auth/gasprice) count_file={gas_price_count_file}; count=0; [[ ! -f "$count_file" ]] || count="$(cat "$count_file")"; count=$((count + 1)); printf "%s" "$count" > "$count_file";\n'
            '      if (( count > 1 )) && [[ "${FRESH_GAS_PRICE_RESPONSE+x}" == "x" ]]; then printf \'%s\' "$FRESH_GAS_PRICE_RESPONSE"; exit 0; fi;\n'
            '      printf \'%s\' ' + gas_price_output + ' ;;\n'
            '    params/vm:p:default_deposit) printf \'%s\' ' + deposit_output + ' ;;\n'
            f'    vm/qpaths\\?limit=100)\n'
            f'      count_file={paths_count_file}; count=0; [[ ! -f "$count_file" ]] || count="$(cat "$count_file")"; count=$((count + 1)); printf "%s" "$count" > "$count_file"\n'
            '      if (( count > 1 )); then\n'
            '        if [[ "${FRESH_PATH_FAIL:-0}" == "1" ]]; then echo "fresh package-path RPC failure" >&2; exit 8; fi\n'
            '        if [[ "${FRESH_PATH_RESPONSE+x}" == "x" ]]; then printf \'%s\' "$FRESH_PATH_RESPONSE"; exit 0; fi\n'
            '      fi\n'
            '      printf \'%s\' ' + path_output + ' ;;\n'
            '    *) exit 2 ;;\n'
            '  esac\n'
            'elif [[ "$1" == "maketx" ]]; then\n'
            '  cat >> "$STUB_STDIN"\n'
            '  if [[ " $* " == *" -simulate only "* ]]; then\n'
            '    printf \'%s\' ' + simulation_output + '\n'
            '  else if [[ "${BROADCAST_FAIL:-0}" == "1" ]]; then echo "broadcast RPC failure" >&2; exit 9; '
            'elif [[ "${BROADCAST_RESPONSE+x}" == "x" ]]; then printf \'%s\' "$BROADCAST_RESPONSE"; '
            'else printf \'OK!\\nTX HASH: AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=\\n\'; fi; fi\n'
            'fi\n',
        )

    def test_mainnet_deploy_defaults_to_simulation_only(self):
        self.prepare_mainnet_deploy()
        r = self.run_script("deploy_mainnet.sh")
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = self.log_lines()
        maketx = [line for line in lines if line.startswith("gnokey maketx addpkg")]
        self.assertEqual(len(maketx), 1, lines)
        self.assertIn("-broadcast=true", maketx[0])
        self.assertIn("-simulate only", maketx[0])
        self.assertIn("-chainid gnoland-1", maketx[0])
        self.assertIn("-remote https://rpc.gno.land:443", maketx[0])
        self.assertIn("DEPLOY LOTBOOK MAINNET PERMANENTLY", r.stdout)
        self.assertNotIn("fake-pass", self.stub_log.read_text(encoding="utf-8"))
        self.assertEqual(self.stub_stdin.read_text(encoding="utf-8"), "fake-pass\n")

    def test_mainnet_deploy_still_simulates_when_balance_is_unconfirmed(self):
        self.prepare_mainnet_deploy(balance="")
        r = self.run_script("deploy_mainnet.sh")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("simulation is read-only", r.stdout)
        self.assertEqual(
            sum(line.startswith("gnokey maketx addpkg") for line in self.log_lines()), 1
        )

    def test_mainnet_deploy_never_broadcasts_with_unconfirmed_balance(self):
        self.prepare_mainnet_deploy(balance="")
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("balance is empty or unconfirmed", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") and "-simulate only" not in line for line in self.log_lines()))

    def test_mainnet_deploy_requires_balance_and_separate_broadcast_confirmation(self):
        self.prepare_mainnet_deploy(balance="1000000ugnot")
        r = self.run_script("deploy_mainnet.sh", script_args=("--broadcast",))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("insufficient", r.stderr.lower())
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") and "-simulate only" not in line for line in self.log_lines()))

    def test_mainnet_deploy_refuses_an_already_used_permanent_path(self):
        self.prepare_mainnet_deploy(paths=f"gno.land/r/{VALID_ADDR}/lotbook")
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("already exists", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_rejects_inconsistent_simulation_cost(self):
        self.prepare_mainnet_deploy(
            simulation_response=(
                "OK!\nGAS WANTED: 40000000\nGAS USED: 30000000\nHEIGHT: 0\n"
                "STORAGE FEE: 2700000ugnot\nTOTAL TX COST: 1ugnot\nTX HASH:\n"
            )
        )
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("could not parse simulation", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") and "-simulate only" not in line for line in self.log_lines()))

    def test_mainnet_deploy_rejects_nonempty_simulation_hash(self):
        self.prepare_mainnet_deploy(simulation_response=(
            "OK!\nGAS WANTED: 40000000\nGAS USED: 30000000\nHEIGHT: 0\n"
            "STORAGE FEE: 2700000ugnot\nTOTAL TX COST: 2744000ugnot\nTX HASH: unexpected\n"
        ))
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("does not prove a read-only", r.stderr)

    def test_mainnet_deploy_rejects_malformed_package_path_response(self):
        self.prepare_mainnet_deploy(qpaths_response="not a gnokey response\n")
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("response is malformed", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_rejects_error_marker_in_query_response(self):
        self.prepare_mainnet_deploy(
            gas_price_response='height: 0\ndata: {"gas":"1000","price":"1ugnot"}\nLog: stale result\n'
        )
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("gas-price response is malformed", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_rejects_empty_query_response(self):
        self.prepare_mainnet_deploy(gas_price_response="")
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("gas-price response is malformed", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_queries_package_status_with_exact_path_and_rpc(self):
        self.prepare_mainnet_deploy()
        r = self.run_script("deploy_mainnet.sh")
        self.assertEqual(r.returncode, 0, r.stderr)
        calls = [ln for ln in self.log_lines() if "parse_package_status.py" in ln]
        self.assertEqual(len(calls), 1, self.log_lines())
        self.assertIn("scripts/parse_package_status.py", calls[0])
        self.assertIn("https://rpc.gno.land:443", calls[0])
        self.assertIn(f"gno.land/r/{VALID_ADDR}/lotbook", calls[0])

    def test_mainnet_deploy_refuses_non_absent_package_status(self):
        for status in ("live", "inert", "unknown", ""):
            with self.subTest(status=status):
                self.stub_log.write_text("", encoding="utf-8")
                self.prepare_mainnet_deploy()
                r = self.run_script("deploy_mainnet.sh", STUB_PKG_STATUS=status)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(f"package path status is '{status}' on mainnet", r.stderr)
                self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_cancels_when_package_status_query_fails(self):
        self.prepare_mainnet_deploy()
        r = self.run_script("deploy_mainnet.sh", STUB_PKG_STATUS="", STUB_PKG_RC="1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("package-status query failed", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_rejects_invalid_gas_price_before_simulation(self):
        self.prepare_mainnet_deploy(gas_price_response='height: 0\ndata: "unexpected"\n')
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("could not parse live mainnet gas-price unit", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_rejects_invalid_deposit_before_simulation(self):
        self.prepare_mainnet_deploy(deposit_response='height: 0\ndata: "unexpected"\n')
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("could not parse live mainnet storage-deposit limit", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_rejects_simulation_without_ok_marker(self):
        self.prepare_mainnet_deploy(
            simulation_response=(
                "GAS WANTED: 40000000\nGAS USED: 30000000\nHEIGHT:     0\n"
                "STORAGE FEE: 2700000ugnot\nTOTAL TX COST: 2744000ugnot\nTX HASH:     \n"
            )
        )
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("simulation output was incomplete", r.stderr)

    def test_mainnet_deploy_refuses_failed_fresh_balance_recheck(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            FRESH_BALANCE_FAIL="1",
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("balance query failed", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") and "-simulate only" not in line for line in self.log_lines()))

    def test_mainnet_deploy_refuses_balance_drop_during_fresh_recheck(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            FRESH_BALANCE_RESPONSE='height: 0\ndata: "2748399ugnot"\n',
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("below the required amount", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") and "-simulate only" not in line for line in self.log_lines()))

    def test_mainnet_deploy_refuses_failed_fresh_path_recheck(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            FRESH_PATH_RESPONSE=f'height: 0\ndata: "gno.land/r/{VALID_ADDR}/lotbook"\n',
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("package path appeared", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") and "-simulate only" not in line for line in self.log_lines()))

    def test_mainnet_deploy_refuses_changed_fresh_gas_price(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            FRESH_GAS_PRICE_RESPONSE='height: 0\ndata: {"gas":"1000","price":"2ugnot"}\n',
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("gas price changed", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") and "-simulate only" not in line for line in self.log_lines()))

    def test_mainnet_deploy_normalizes_leading_zeroes_in_gas_price(self):
        self.prepare_mainnet_deploy(gas_price_response='height: 0\ndata: {"gas":"01000","price":"01ugnot"}\n')
        r = self.run_script("deploy_mainnet.sh")
        self.assertEqual(r.returncode, 0, r.stderr)
        maketx = next(line for line in self.log_lines() if line.startswith("gnokey maketx addpkg"))
        self.assertIn("-gas-fee 44000ugnot", maketx)

    def test_mainnet_deploy_rejects_oversized_gas_price_number(self):
        self.prepare_mainnet_deploy(gas_price_response='height: 0\ndata: {"gas":"10000000000000000","price":"1ugnot"}\n')
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("invalid live mainnet gas-price unit", r.stderr)

    def test_mainnet_deploy_rejects_gas_fee_above_absolute_ceiling(self):
        self.prepare_mainnet_deploy(gas_price_response='height: 0\ndata: {"gas":"1000","price":"23ugnot"}\n')
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("safety ceiling", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_detects_package_path_with_crlf_and_trailing_space(self):
        self.prepare_mainnet_deploy(qpaths_response=f'height: 0\ndata: "gno.land/r/{VALID_ADDR}/lotbook" \r\n')
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("already exists", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") for line in self.log_lines()))

    def test_mainnet_deploy_refuses_when_another_process_holds_the_lock(self):
        self.prepare_mainnet_deploy()
        lock_path = self.root / ".tmp" / f"deploy-mainnet-{VALID_ADDR}.lock"
        lock_path.touch()
        with lock_path.open() as lock_file:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("another Lotbook mainnet deploy is active", r.stderr)
        self.assertEqual(self.log_lines(), [])

    def test_mainnet_deploy_broadcasts_only_after_phrase_and_verified_balance(self):
        self.prepare_mainnet_deploy()
        r = self.run_script("deploy_mainnet.sh", "DEPLOY LOTBOOK MAINNET PERMANENTLY\n", script_args=("--broadcast",))
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = self.log_lines()
        broadcasts = [line for line in lines if line.startswith("gnokey maketx addpkg") and "-simulate only" not in line]
        self.assertEqual(len(broadcasts), 1, lines)
        self.assertIn("-chainid gnoland-1", broadcasts[0])
        self.assertIn("-broadcast=true", broadcasts[0])
        self.assertIn("-max-deposit 2700000ugnot", broadcasts[0])
        self.assertIn("-gas-fee 44000ugnot", broadcasts[0])
        self.assertIn("TX HASH: AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=", r.stdout)

    def test_mainnet_deploy_broadcasts_at_exact_required_balance_boundary(self):
        self.prepare_mainnet_deploy(balance="2748400ugnot")
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        broadcasts = [line for line in self.log_lines() if line.startswith("gnokey maketx addpkg") and "-simulate only" not in line]
        self.assertEqual(len(broadcasts), 1, self.log_lines())

    def test_mainnet_deploy_rejects_wrong_phrase(self):
        self.prepare_mainnet_deploy()
        r = self.run_script("deploy_mainnet.sh", "NO\n", script_args=("--broadcast",))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("confirmation not received", r.stderr)
        self.assertFalse(any(line.startswith("gnokey maketx addpkg") and "-simulate only" not in line for line in self.log_lines()))

    def test_mainnet_deploy_requires_broadcast_transaction_hash(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            BROADCAST_RESPONSE="OK!\nTX HASH: \n",
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no transaction hash", r.stderr)

    def test_mainnet_deploy_rejects_broadcast_without_success_marker(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            BROADCAST_RESPONSE="TX HASH: AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=\n",
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("response was incomplete", r.stderr)

    def test_mainnet_deploy_rejects_malformed_broadcast_hash(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            BROADCAST_RESPONSE="OK!\nTX HASH: fake-hash\n",
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("base64 transaction hash was malformed", r.stderr)

    def test_mainnet_deploy_reports_failed_broadcast_rpc(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            BROADCAST_FAIL="1",
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("inspect the RPC receipt", r.stderr)

    def test_mainnet_deploy_rejects_oversized_deposit_and_balance_values_cleanly(self):
        self.prepare_mainnet_deploy(deposit_response='height: 0\ndata: "10000000000000000ugnot"\n')
        deposit_result = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(deposit_result.returncode, 0)
        self.assertIn("could not parse live mainnet storage-deposit limit", deposit_result.stderr)

        self.stub_log.unlink(missing_ok=True)
        Path(str(self.stub_log) + ".balance-count").unlink(missing_ok=True)
        Path(str(self.stub_log) + ".paths-count").unlink(missing_ok=True)
        Path(str(self.stub_log) + ".gas-price-count").unlink(missing_ok=True)
        self.prepare_mainnet_deploy()
        balance_result = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            FRESH_BALANCE_RESPONSE='height: 0\ndata: "10000000000000000ugnot"\n',
        )
        self.assertNotEqual(balance_result.returncode, 0)
        self.assertIn("fresh mainnet balance is empty or below", balance_result.stderr)

    def test_mainnet_deploy_rejects_malformed_fresh_gas_price(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            FRESH_GAS_PRICE_RESPONSE='height: 0\ndata: "unexpected"\n',
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("gas-price unit is malformed", r.stderr)

    def test_mainnet_deploy_rejects_zero_fresh_gas_price_unit(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            FRESH_GAS_PRICE_RESPONSE='height: 0\ndata: {"gas":"0","price":"1ugnot"}\n',
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("outside the allowed bounds", r.stderr)

    def test_mainnet_deploy_rejects_oversized_fresh_gas_price(self):
        self.prepare_mainnet_deploy()
        r = self.run_script(
            "deploy_mainnet.sh",
            "DEPLOY LOTBOOK MAINNET PERMANENTLY\n",
            script_args=("--broadcast",),
            FRESH_GAS_PRICE_RESPONSE='height: 0\ndata: {"gas":"1000","price":"10000000000000000ugnot"}\n',
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("gas price is invalid", r.stderr)

    def test_mainnet_deploy_rejects_storage_fee_above_simulation_deposit_cap(self):
        self.prepare_mainnet_deploy(
            deposit_response='height: 0\ndata: "1000000ugnot"\n',
        )
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("could not parse simulation storage fee", r.stderr)

    def test_mainnet_deploy_rejects_nonzero_simulation_height(self):
        self.prepare_mainnet_deploy(
            simulation_response=(
                "OK!\nGAS WANTED: 40000000\nGAS USED: 30000000\nHEIGHT: 1\n"
                "STORAGE FEE: 2700000ugnot\nTOTAL TX COST: 2744000ugnot\nTX HASH: \n"
            )
        )
        r = self.run_script("deploy_mainnet.sh")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("does not prove a read-only", r.stderr)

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
