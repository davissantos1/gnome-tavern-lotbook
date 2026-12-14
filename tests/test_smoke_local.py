import importlib.util
import errno
import unittest
from unittest.mock import patch
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "smoke_local.py"
spec = importlib.util.spec_from_file_location("smoke_local", SCRIPT)
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)


class SmokeHelperTests(unittest.TestCase):
    def test_port_check_probes_both_smoke_ports(self):
        binds = []

        class ProbeSocket:
            def bind(self, address):
                binds.append(address)

            def close(self):
                pass

        with patch.object(smoke.socket, "socket", return_value=ProbeSocket()):
            smoke.check_ports_available()

        self.assertEqual(binds, [("127.0.0.1", 26657), ("127.0.0.1", 8888)])

    def test_port_check_names_the_busy_port(self):
        class BusySocket:
            def bind(self, _address):
                raise OSError(errno.EADDRINUSE, "Address already in use")

            def close(self):
                pass

        with patch.object(smoke.socket, "socket", return_value=BusySocket()):
            with self.assertRaisesRegex(SystemExit, "port 26657 is already in use"):
                smoke.check_ports_available()

    def test_package_address_matches_the_chain(self):
        # Printed by chain.PackageAddress under gno 1.8.0.
        self.assertEqual(smoke.package_address("gno.land/r/dev/lotbook"), "g1xf28gl0sdk269gkj2myw2tepsnf9u9jzwkyq89")

    def test_sealed_smoke_reveal_window_meets_the_contract_minimum(self):
        commit_duration_sec, reveal_duration_sec = smoke.sealed_auction_durations()

        self.assertGreater(commit_duration_sec, 0)
        self.assertGreaterEqual(reveal_duration_sec, smoke.minimum_sealed_reveal_duration())

    def test_english_smoke_wait_includes_ant_snipe_extension_and_margin(self):
        wait_sec = smoke.english_settlement_wait_sec()
        extension_sec = smoke.anti_snipe_extension_duration()

        self.assertGreaterEqual(wait_sec, extension_sec + 30)

    def test_deploy_limits_are_read_from_the_deploy_script(self):
        self.assertGreater(int(smoke.deploy_limit("GAS_WANTED")), 0)

    def test_tool_environment_uses_configured_gno_install_root(self):
        env = smoke.tool_environment({"GNO_INSTALL_ROOT": "/tmp/gno-toolchain", "PATH": "/usr/bin"})

        self.assertEqual(env["PATH"], "/tmp/gno-toolchain/bin:/usr/bin")
        self.assertEqual(env["GNOROOT"], "/tmp/gno-toolchain/src")

    def test_tool_environment_preserves_explicit_gnoroot(self):
        env = smoke.tool_environment({
            "GNO_INSTALL_ROOT": "/tmp/gno-toolchain",
            "GNOROOT": "/custom/gnoroot",
            "PATH": "/usr/bin",
        })

        self.assertEqual(env["GNOROOT"], "/custom/gnoroot")

    def test_tool_environment_defaults_missing_path_and_empty_gnoroot(self):
        env = smoke.tool_environment({
            "GNO_INSTALL_ROOT": "/tmp/gno-toolchain",
            "GNOROOT": "",
        })

        self.assertEqual(env["PATH"], f"/tmp/gno-toolchain/bin:{smoke.os.defpath}")
        self.assertEqual(env["GNOROOT"], "/tmp/gno-toolchain/src")

    def test_local_smoke_keeps_its_own_budget(self):
        # The deploy script now asks the live Onyx RPC for the gas fee and the
        # deposit cap, so the local gnodev smoke must not read those from it.
        self.assertGreater(smoke.LOCAL_SMOKE_GAS_FEE, 0)
        self.assertGreater(smoke.LOCAL_SMOKE_MAX_DEPOSIT, 0)
        deploy = (SCRIPT.parent / "deploy_onyx.sh").read_text(encoding="utf-8")
        self.assertNotIn("GAS_FEE_UGNOT", deploy)
        self.assertNotIn("MAX_DEPOSIT_UGNOT", deploy)
