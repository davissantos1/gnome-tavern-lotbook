#!/usr/bin/env python3
"""Unit tests for the bounded JSON-RPC client in parse_package_status.py.

The wire shape under test is the one documented for Gno's abci_query:

    POST {"jsonrpc":"2.0","id":1,"method":"abci_query",
          "params":{"path":"vm/qpkgmeta_json",
                    "data":"<base64 package path>"}}
    -> {"jsonrpc":"2.0","result":{"response":{"ResponseBase":
            {"Error":null,"Data":"<base64 JSON>",...}}},"id":1}

with the package metadata JSON carrying exact `path` and one of the accepted
statuses (`absent`, `live`, `inert`). Every test runs against a local stub
server; no public RPC is contacted.
"""
import base64
import json
import os
import socket
import subprocess
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "parse_package_status.py"
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import parse_package_status  # noqa: E402

PKGPATH = "gno.land/r/g1testaddr/lotbook"


def _b64_json(value):
    return base64.b64encode(json.dumps(value, separators=(",", ":")).encode("utf-8")).decode("ascii")


_MISSING = object()


def make_rpc_response(metadata, error=None, data=_MISSING, code=None, response_extra=None):
    """Build an abci_query JSON-RPC response in the documented shape."""
    response_base = {
        "Error": error,
        "Data": _b64_json(metadata) if data is _MISSING else data,
        "Events": None,
        "Log": "",
        "Info": "",
    }
    if code is not None:
        response_base["code"] = code
    response = {"ResponseBase": response_base}
    if response_extra:
        response.update(response_extra)
    return json.dumps({"jsonrpc": "2.0", "result": {"response": response}, "id": 1})


class _Handler(BaseHTTPRequestHandler):
    response_body = b""
    status_code = 200
    delay = 0.0
    last_request_body = None

    def do_POST(self):  # noqa: N802 - http.server API
        length = int(self.headers.get("Content-Length") or 0)
        _Handler.last_request_body = self.rfile.read(length) if length else b""
        if _Handler.delay:
            time.sleep(_Handler.delay)
        self.send_response(_Handler.status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(_Handler.response_body)))
        self.end_headers()
        try:
            self.wfile.write(_Handler.response_body)
        except BrokenPipeError:
            pass

    def log_message(self, fmt, *args):
        pass


class StubRPCServer:
    def __init__(self):
        self.server = HTTPServer(("127.0.0.1", 0), _Handler)
        self.url = "http://127.0.0.1:%d" % self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        _Handler.response_body = b""
        _Handler.status_code = 200
        _Handler.delay = 0.0
        _Handler.last_request_body = None
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def respond(self, body, status=200):
        if isinstance(body, str):
            body = body.encode("utf-8")
        _Handler.response_body = body
        _Handler.status_code = status

    @property
    def last_request(self):
        raw = _Handler.last_request_body
        return json.loads(raw.decode("utf-8")) if raw else None


def query(server, pkgpath=PKGPATH):
    return parse_package_status.query_package_meta(server.url, pkgpath)


class QueryPackageMetaTests(unittest.TestCase):
    def test_accepts_absent_live_inert(self):
        for status in ("absent", "live", "inert"):
            with self.subTest(status=status), StubRPCServer() as server:
                server.respond(make_rpc_response({"path": PKGPATH, "status": status}))
                self.assertEqual(query(server), status)

    def test_request_body_binds_exact_package_path(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "absent"}))
            self.assertEqual(query(server), "absent")
            body = server.last_request

        self.assertEqual(body["jsonrpc"], "2.0")
        self.assertEqual(body["method"], "abci_query")
        self.assertEqual(body["params"]["path"], "vm/qpkgmeta_json")
        self.assertEqual(
            base64.b64decode(body["params"]["data"], validate=True).decode("utf-8"),
            PKGPATH,
        )

    def test_request_body_changes_with_package_path(self):
        other = "gno.land/r/g1other/lotbook"
        bodies = {}
        for pkgpath in (PKGPATH, other):
            with StubRPCServer() as server:
                server.respond(make_rpc_response({"path": pkgpath, "status": "absent"}))
                self.assertEqual(query(server, pkgpath), "absent")
                bodies[pkgpath] = server.last_request["params"]["data"]
        self.assertNotEqual(bodies[PKGPATH], bodies[other])

    def test_rejects_metadata_path_mismatch(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": "gno.land/r/other/lotbook", "status": "absent"}))
            self.assertIsNone(query(server))

    def test_rejects_metadata_without_path(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"status": "absent"}))
            self.assertIsNone(query(server))

    def test_rejects_no_pkgpath(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "absent"}))
            self.assertIsNone(parse_package_status.query_package_meta(server.url, ""))

    def test_rejects_top_level_jsonrpc_error(self):
        with StubRPCServer() as server:
            server.respond(json.dumps({"jsonrpc": "2.0", "error": {"code": -32600, "message": "bad"}, "id": 1}))
            self.assertIsNone(query(server))

    def test_rejects_abci_error(self):
        with StubRPCServer() as server:
            server.respond(
                make_rpc_response(
                    {"path": PKGPATH, "status": "absent"},
                    error={"code": 1, "message": "ABCI error"},
                )
            )
            self.assertIsNone(query(server))

    def test_rejects_nonzero_lowercase_code(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "absent"}, code=2))
            self.assertIsNone(query(server))

    def test_rejects_nonzero_uppercase_code(self):
        with StubRPCServer() as server:
            response = json.loads(make_rpc_response({"path": PKGPATH, "status": "absent"}))
            response["result"]["response"]["ResponseBase"]["Code"] = 1
            server.respond(json.dumps(response))
            self.assertIsNone(query(server))

    def test_accepts_zero_code(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "live"}, code=0))
            self.assertEqual(query(server), "live")

    def test_rejects_missing_result(self):
        with StubRPCServer() as server:
            server.respond(json.dumps({"jsonrpc": "2.0", "id": 1}))
            self.assertIsNone(query(server))

    def test_rejects_missing_response(self):
        with StubRPCServer() as server:
            server.respond(json.dumps({"jsonrpc": "2.0", "result": {}, "id": 1}))
            self.assertIsNone(query(server))

    def test_rejects_missing_response_base(self):
        with StubRPCServer() as server:
            server.respond(json.dumps({"jsonrpc": "2.0", "result": {"response": {"Height": "0"}}, "id": 1}))
            self.assertIsNone(query(server))

    def test_rejects_missing_data(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "absent"}, data=None))
            self.assertIsNone(query(server))

    def test_rejects_invalid_base64(self):
        for payload in ("not base64!", "abc", "-_-_"):
            with self.subTest(payload=payload), StubRPCServer() as server:
                server.respond(make_rpc_response(None, data=payload))
                self.assertIsNone(query(server))

    def test_rejects_non_utf8_data(self):
        with StubRPCServer() as server:
            server.respond(
                make_rpc_response(None, data=base64.b64encode(b"\xff\xfe{}").decode("ascii"))
            )
            self.assertIsNone(query(server))

    def test_rejects_malformed_metadata_json(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response(None, data=_b64_json("not-json")))
            self.assertIsNone(query(server))

    def test_rejects_metadata_duplicate_keys(self):
        raw = b'{"path":"%s","status":"absent","status":"live"}' % PKGPATH.encode()
        with StubRPCServer() as server:
            server.respond(
                make_rpc_response(None, data=base64.b64encode(raw).decode("ascii"))
            )
            self.assertIsNone(query(server))

    def test_rejects_unknown_status(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "unknown"}))
            self.assertIsNone(query(server))

    def test_rejects_non_string_status(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": 1}))
            self.assertIsNone(query(server))

    def test_rejects_duplicate_envelope_keys(self):
        body = make_rpc_response({"path": PKGPATH, "status": "absent"})
        body = body[:-1] + ',"result":{"response":{"ResponseBase":{"Data":"e30=","Error":null}}}}'
        with StubRPCServer() as server:
            server.respond(body)
            self.assertIsNone(query(server))

    def test_rejects_malformed_envelope_json(self):
        with StubRPCServer() as server:
            server.respond("not valid json")
            self.assertIsNone(query(server))

    def test_rejects_non_object_envelope(self):
        with StubRPCServer() as server:
            server.respond("[]")
            self.assertIsNone(query(server))

    def test_rejects_http_error_status(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "absent"}), status=500)
            self.assertIsNone(query(server))

    def test_rejects_oversize_response(self):
        padding = "x" * parse_package_status.MAX_RESPONSE_BYTES
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "absent", "pad": padding}))
            self.assertIsNone(query(server))

    def test_connection_refused_fails_closed(self):
        self.assertIsNone(
            parse_package_status.query_package_meta("http://127.0.0.1:9", PKGPATH)
        )

    def test_timeout_closes_connection(self):
        connection = mock.MagicMock()
        connection.request.side_effect = socket.timeout("timed out")
        with mock.patch.object(parse_package_status.http.client, "HTTPConnection", return_value=connection):
            self.assertIsNone(
                parse_package_status.query_package_meta("http://rpc.example.test", PKGPATH)
            )
        connection.close.assert_called_once()

    def test_rejects_unsupported_scheme(self):
        self.assertIsNone(
            parse_package_status.query_package_meta("ftp://rpc.example.test", PKGPATH)
        )


class CliTests(unittest.TestCase):
    def setUp(self):
        self._env_backup = dict(os.environ)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env_backup)

    def run_cli(self, args, env=None):
        clean = {k: v for k, v in os.environ.items() if not k.startswith("PARSE_PKG_")}
        if env:
            clean.update(env)
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            timeout=30,
            env=clean,
        )

    def test_usage_error_without_arguments(self):
        for args in ([], ["http://127.0.0.1:9"]):
            with self.subTest(args=args):
                result = self.run_cli(args)
                self.assertEqual(result.returncode, 1)
                self.assertIn("Usage:", result.stderr)

    def test_rejects_extra_arguments(self):
        result = self.run_cli(["http://127.0.0.1:9", PKGPATH, "extra"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("Usage:", result.stderr)

    def test_prints_accepted_status(self):
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "inert"}))
            result = self.run_cli([server.url, PKGPATH])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "inert")

    def test_exits_nonzero_on_invalid_response(self):
        with StubRPCServer() as server:
            server.respond("not valid json")
            result = self.run_cli([server.url, PKGPATH])
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.strip(), "")
        self.assertIn("invalid", result.stderr.lower())

    def test_inherited_test_mode_environment_cannot_bypass_production(self):
        # Even with the old canned-response variables set, the CLI must query
        # the given endpoint and report what the node says.
        with StubRPCServer() as server:
            server.respond(make_rpc_response({"path": PKGPATH, "status": "live"}))
            result = self.run_cli(
                [server.url, PKGPATH],
                env={
                    "PARSE_PKG_META_TEST_MODE": "1",
                    "PARSE_PKG_META_RESPONSE": "height: 0\ndata: {\"status\":\"absent\"}",
                    "PARSE_PKG_META_RESPONSE_1": "height: 0\ndata: {\"status\":\"absent\"}",
                    "PARSE_PKG_META_MOCK_RPC": "http://127.0.0.1:9",
                },
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "live")

    def test_inherited_canned_response_cannot_mask_invalid_node_output(self):
        with StubRPCServer() as server:
            server.respond("not valid json")
            result = self.run_cli(
                [server.url, PKGPATH],
                env={
                    "PARSE_PKG_META_TEST_MODE": "1",
                    "PARSE_PKG_META_RESPONSE": "height: 0\ndata: {\"status\":\"absent\"}",
                },
            )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()
