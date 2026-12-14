#!/usr/bin/env python3
"""End-to-end check on a throwaway local gnodev node: real transactions, no testnet.

Deploys the realm with the exact limits of deploy_onyx.sh, runs one English and one
sealed auction, and checks balances, refunds and rendered links.
"""
import hashlib
import http.client
import os
import re
import secrets
import shutil
import signal
import socket
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RPC = "127.0.0.1:26657"
FUNDS = 10_000_000_000


def tool_environment(source=None):
    """Build a tool environment with explicit defaults for missing values."""
    env = dict(os.environ if source is None else source)
    tool_root = Path(env.get("GNO_INSTALL_ROOT") or (Path.home() / ".gno"))
    env["PATH"] = f"{tool_root / 'bin'}:{env.get('PATH') or os.defpath}"
    if not env.get("GNOROOT", "").strip():
        env["GNOROOT"] = str(tool_root / "src")
    return env


ENV = tool_environment()


def bech32_address(payload):
    charset = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
    accumulator, bits, data = 0, 0, []
    for byte in payload:
        accumulator = (accumulator << 8) | byte
        bits += 8
        while bits >= 5:
            bits -= 5
            data.append((accumulator >> bits) & 31)
    if bits:
        data.append((accumulator << (5 - bits)) & 31)
    check = 1
    for value in [3, 0, 7, *data, 0, 0, 0, 0, 0, 0]:  # [3, 0, 7] expands the "g" prefix
        top = check >> 25
        check = ((check & 0x1FFFFFF) << 5) ^ value
        for i, generator in enumerate((0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)):
            check ^= generator if (top >> i) & 1 else 0
    checksum = [((check ^ 1) >> 5 * (5 - i)) & 31 for i in range(6)]
    return "g1" + "".join(charset[value] for value in data + checksum)


def package_address(pkg):
    """Same derivation as the chain: first 20 bytes of sha256("pkgPath:" + path)."""
    return bech32_address(hashlib.sha256(f"pkgPath:{pkg}".encode()).digest()[:20])


# Local smoke budget. The Onyx deploy script derives its gas fee and deposit
# cap from the live Onyx RPC, so this local gnodev smoke cannot reuse them:
# these values replay the 2026-12-10 local measurement (about 28.5M gas and
# 2.7M ugnot of storage) with the same 1ugnot/1000 gas rate and a 10% margin.
LOCAL_SMOKE_GAS_FEE = 50000
LOCAL_SMOKE_MAX_DEPOSIT = 4000000


def deploy_limit(name):
    text = (ROOT / "scripts" / "deploy_onyx.sh").read_text(encoding="utf-8")
    return re.search(rf"^readonly {name}=(\d+)$", text, re.M).group(1)


def contract_duration(constant_name):
    source = (ROOT / "realms" / "lotbook" / "lotbook.gno").read_text(encoding="utf-8")
    match = re.search(rf"^const {re.escape(constant_name)} int64 = (\d+)$", source, re.M)
    if not match:
        raise ValueError(f"{constant_name} is missing from lotbook.gno")
    return int(match.group(1))


def minimum_sealed_reveal_duration():
    return contract_duration("minimumSealedRevealDurationSec")


def sealed_auction_durations():
    return 25, minimum_sealed_reveal_duration()


def anti_snipe_extension_duration():
    return contract_duration("antiSnipeExtensionSec")


def english_settlement_wait_sec():
    return anti_snipe_extension_duration() + 30


class Chain:
    def __init__(self, home):
        self.home = home
        self.password = secrets.token_urlsafe(16)
        self.address = {}

    def gnokey(self, *args, stdin=""):
        result = subprocess.run(["gnokey", *args], input=stdin, env=ENV, capture_output=True, text=True, timeout=120)
        return result.stdout + result.stderr

    def add_key(self, name):
        self.gnokey("add", name, "-home", self.home, "-insecure-password-stdin",
                    stdin=f"{self.password}\n{self.password}\n")
        listing = self.gnokey("list", "-home", self.home)
        self.address[name] = re.search(rf" {name} .*?(g1[0-9a-z]{{38}})", listing).group(1)

    def broadcast(self, who, kind, *args, fee="1000000", gas="40000000", deposit="100000000"):
        output = self.gnokey(
            "maketx", kind, *args, "-gas-fee", f"{fee}ugnot", "-gas-wanted", gas,
            "-max-deposit", f"{deposit}ugnot", "-broadcast", "-chainid", "dev", "-remote", RPC,
            "-home", self.home, "-insecure-password-stdin", who, stdin=f"{self.password}\n")
        if "TX HASH:" not in output or "--= Error =--" in output:
            raise SystemExit(f"{kind} by {who} failed:\n{output[:1500]}")
        return int(re.search(r"GAS USED:\s+(\d+)", output).group(1))

    def call(self, who, pkg, func, *args, send=None):
        flags = ["-pkgpath", pkg, "-func", func]
        for value in args:
            flags += ["-args", str(value)]
        if send:
            flags += ["-send", f"{send}ugnot"]
        return self.broadcast(who, "call", *flags)

    def evaluate(self, expression):
        return self.gnokey("query", "vm/qeval", "-data", expression, "-remote", RPC)

    def number(self, expression):
        return int(re.search(r"\((-?\d+) int(64)?\)", self.evaluate(expression)).group(1))


def fetch(path):
    """GET from the local gnoweb only; the host is fixed."""
    connection = http.client.HTTPConnection("127.0.0.1", 8888, timeout=30)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        if response.status != 200:
            raise OSError(f"GET {path}: HTTP {response.status}")
        return response.read().decode()
    finally:
        connection.close()


def expect(label, actual, wanted):
    if actual != wanted:
        raise SystemExit(f"FAIL {label}: got {actual!r}, wanted {wanted!r}")
    print(f"ok   {label}")


def wait_for_node():
    for _ in range(60):
        try:
            fetch("/r/dev/empty")  # "/" answers with a redirect
            return
        except OSError:
            time.sleep(2)
    raise SystemExit("local node did not start")


def check_ports_available():
    """Fail before startup if a stale process already owns either local port."""
    for port in (26657, 8888):
        probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            probe.bind(("127.0.0.1", port))
        except OSError as exc:
            raise SystemExit(
                f"port {port} is already in use; stop the stale smoke process and retry"
            ) from exc
        finally:
            probe.close()


def run(chain, pkg):
    gas = chain.broadcast(
        "seller", "addpkg", "-pkgpath", pkg, "-pkgdir", str(Path(chain.home) / "pkg"),
        fee=LOCAL_SMOKE_GAS_FEE, gas=deploy_limit("GAS_WANTED"), deposit=LOCAL_SMOKE_MAX_DEPOSIT)
    print(f"ok   addpkg within the deploy script limits (gas used {gas})")

    pending = lambda name: chain.number(f'{pkg}.PendingOf("{chain.address[name]}")')
    chain.call("seller", pkg, "CreateLot", "Field camera", "demo", 1000, 10, 3600)
    commit_duration_sec, reveal_duration_sec = sealed_auction_durations()
    chain.call("seller", pkg, "CreateSealedLot", "Sealed lot", "demo", 50, 100,
               commit_duration_sec, reveal_duration_sec)
    opened = time.time()
    commitment = {
        name: re.search(r'\("([0-9a-f]{64})" string\)', chain.evaluate(
            f'{pkg}.SealedBidCommitment(2, "{chain.address[name]}", {amount}, "salt-{name}")')).group(1)
        for name, amount in (("alice", 80), ("bob", 60))
    }
    for name in ("alice", "bob"):
        chain.call(name, pkg, "CommitSealedBid", 2, commitment[name], send=100)

    def held():
        output = chain.gnokey("query", f"bank/balances/{chain.address['realm']}", "-remote", RPC)
        found = re.search(r'data: "(?:(\d+)ugnot)?"', output)
        if not found:
            raise SystemExit(f"balance query failed:\n{output}")
        return int(found.group(1) or 0)

    expect("realm escrows both sealed deposits", held(), 200)
    path = pkg.removeprefix("gno.land")
    catalog = fetch(path)
    expect("catalog link stays in the realm", f'href="{path}:lot/1"' in catalog, True)
    expect("lot page opens through that link", "Field camera" in fetch(f"{path}:lot/1"), True)

    time.sleep(max(0, commit_duration_sec + 2 - (time.time() - opened)))
    chain.call("bob", pkg, "RevealSealedBid", 2, 60, "salt-bob")
    chain.call("alice", pkg, "RevealSealedBid", 2, 80, "salt-alice")
    expect("displaced sealed leader is refunded at reveal", pending("bob"), 100)
    settle_at = commit_duration_sec + reveal_duration_sec + 2
    time.sleep(max(0, settle_at - (time.time() - opened)))
    chain.call("seller", pkg, "SettleSealedLot", 2)
    expect("sealed winner gets the change", pending("alice"), 20)
    chain.call("bob", pkg, "Withdraw")
    expect("withdraw clears the sealed refund", pending("bob"), 0)

    chain.call("seller", pkg, "CreateLot", "Second camera", "demo", 1000, 10, 90)
    chain.call("alice", pkg, "Bid", 3, send=1000)
    chain.call("bob", pkg, "Bid", 3, send=2000)
    bid_at = time.time()
    expect("outbid English bidder is credited", pending("alice"), 1020)
    chain.call("alice", pkg, "Withdraw")
    expect("withdraw clears the English refund", pending("alice"), 0)
    time.sleep(max(0, english_settlement_wait_sec() - (time.time() - bid_at)))
    chain.call("seller", pkg, "Settle", 3)
    expect("English lot settled", "settled" in fetch(f"{path}:lot/3"), True)
    expect("realm holds nothing after all payouts", held(), 0)


def main():
    check_ports_available()
    with tempfile.TemporaryDirectory(prefix="lotbook-smoke-") as home:
        chain = Chain(home)
        for name in ("seller", "alice", "bob"):
            chain.add_key(name)
        pkg = f"gno.land/r/{chain.address['seller']}/lotbook"
        chain.address["realm"] = package_address(pkg)
        package = Path(home) / "pkg"
        package.mkdir()
        for source in (ROOT / "realms" / "lotbook").glob("*.gno"):
            if not source.name.endswith("_test.gno"):  # same file set as deploy_onyx.sh
                shutil.copy(source, package)
        (package / "gnomod.toml").write_text(f'module = "{pkg}"\ngno = "0.9"\n', encoding="utf-8")
        empty = Path(home) / "workspace"
        empty.mkdir()
        (empty / "gnomod.toml").write_text('module = "gno.land/r/dev/empty"\ngno = "0.9"\n', encoding="utf-8")
        (empty / "empty.gno").write_text(
            'package empty\n\nfunc Render(_ string) string { return "" }\n', encoding="utf-8")
        accounts = []
        for name in ("seller", "alice", "bob"):
            accounts += ["-add-account", f"{chain.address[name]}={FUNDS}ugnot"]
        with open(Path(home) / "node.log", "w", encoding="utf-8") as log:
            node = subprocess.Popen(["gnodev", "local", "-no-watch", "-interactive=false", "-empty-blocks", "-home", home, *accounts],
                                    cwd=empty, env=ENV, stdout=log, stderr=log, start_new_session=True)
            try:
                try:
                    wait_for_node()
                except SystemExit:
                    print((Path(home) / "node.log").read_text(encoding="utf-8")[-2000:])
                    raise
                run(chain, pkg)
            finally:
                os.killpg(node.pid, signal.SIGTERM)
                node.wait(timeout=30)
    print("SMOKE PASSED")


if __name__ == "__main__":
    main()
