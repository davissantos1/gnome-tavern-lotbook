import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "smoke_local.py"
spec = importlib.util.spec_from_file_location("smoke_local", SCRIPT)
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)


class SmokeHelperTests(unittest.TestCase):
    def test_package_address_matches_the_chain(self):
        # Printed by chain.PackageAddress under gno 1.8.0.
        self.assertEqual(smoke.package_address("gno.land/r/dev/lotbook"), "g1xf28gl0sdk269gkj2myw2tepsnf9u9jzwkyq89")

    def test_deploy_limits_are_read_from_the_deploy_script(self):
        for name in ("GAS_FEE_UGNOT", "GAS_WANTED", "MAX_DEPOSIT_UGNOT"):
            self.assertGreater(int(smoke.deploy_limit(name)), 0)
