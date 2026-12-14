#!/usr/bin/env python3
"""Bounded JSON-RPC client for the vm/qpkgmeta_json ABCI query.

Wire shape, per Gno's RPC documentation and the gno.land VM handler:

    POST <rpc-url>/
    {"jsonrpc":"2.0","id":1,"method":"abci_query",
     "params":{"path":"vm/qpkgmeta_json","data":"<base64 package path>"}}

    {"jsonrpc":"2.0","id":1,"result":{"response":{"ResponseBase":
        {"Error":null,"Data":"<base64 JSON metadata>","Events":null,
         "Log":"","Info":""},"Height":"0"}}}

A failed query still returns HTTP 200 with no top-level `error`; the failure
sits at `result.response.ResponseBase.Error`, so that field is checked before
the data is trusted.

The client reads at most MAX_RESPONSE_BYTES + 1 bytes, applies a finite
request timeout, and validates HTTP status, JSON-RPC/ABCI errors and codes,
strict base64, strict UTF-8, strict JSON (duplicate keys rejected), the
metadata status enum, and the returned package path against the requested one.
Only the accepted status string is emitted.

Uses only the Python standard library.

Usage: python3 scripts/parse_package_status.py <rpc-url> <package-path>

The RPC URL must be the same value used in the deploy scripts
(https://rpc.gno.land:443 or https://rpc.onyx.testnets.gno.land:443).

Emits only the status string (absent, live, inert) on success.
Exits 1 on any validation failure or error.
"""
import base64
import http.client
import json
import re
import socket
import sys
import urllib.parse


# Maximum response size in bytes. The client reads at most MAX+1 bytes;
# if the response exceeds this bound it is rejected (fail-closed).
MAX_RESPONSE_BYTES = 65536

# Request timeout in seconds applied at the HTTP connection level.
REQUEST_TIMEOUT = 10

# Documented abci_query path that reports a package path's status.
QUERY_PATH = "vm/qpkgmeta_json"

# Statuses documented for vm/qpkgmeta_json responses.
ACCEPTED_STATUSES = frozenset({"absent", "live", "inert"})

_BASE64_RE = re.compile(r"[A-Za-z0-9+/]*={0,2}")


def reject_duplicate_keys(pairs):
    """JSON object pairs hook that raises ValueError on duplicate keys."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _parse_json_strict(raw_text):
    """Parse JSON rejecting duplicate keys. Raises ValueError on any defect."""
    return json.loads(raw_text, object_pairs_hook=reject_duplicate_keys)


def _b64decode_strict(raw_b64):
    """Strict standard-alphabet base64 decode; raises ValueError on any defect."""
    if not isinstance(raw_b64, str) or not raw_b64:
        raise ValueError("missing base64 data")
    if len(raw_b64) % 4 != 0 or not _BASE64_RE.fullmatch(raw_b64):
        raise ValueError("invalid base64 alphabet or padding")
    try:
        return base64.b64decode(raw_b64, validate=True)
    except (ValueError, TypeError) as exc:
        raise ValueError("invalid base64 encoding") from exc


def _abci_error_present(container):
    """True when an ABCI error or a nonzero code is present.

    The documented failure signal is a non-null `Error`. A `code`/`Code`
    field, when a node sends one, must be a zero integer to be accepted.
    """
    if container.get("Error") is not None:
        return True
    for key in ("code", "Code"):
        if key not in container:
            continue
        code = container[key]
        if isinstance(code, bool) or not isinstance(code, (int, str)):
            return True
        if isinstance(code, str) and not code.isdigit():
            return True
        if int(code) != 0:
            return True
    return False


def extract_status(rpc_text, pkgpath):
    """Validate a JSON-RPC/ABCI response and return its accepted status.

    Returns None (fail-closed) on any envelope, encoding, metadata or
    path-binding defect.
    """
    try:
        document = _parse_json_strict(rpc_text)
    except ValueError:
        return None
    if not isinstance(document, dict):
        return None
    if document.get("error") is not None:
        return None

    result = document.get("result")
    if not isinstance(result, dict):
        return None
    response = result.get("response")
    if not isinstance(response, dict):
        return None
    if _abci_error_present(response):
        return None

    response_base = response.get("ResponseBase")
    if not isinstance(response_base, dict):
        return None
    if _abci_error_present(response_base):
        return None

    try:
        decoded = _b64decode_strict(response_base.get("Data"))
    except ValueError:
        return None
    try:
        metadata_text = decoded.decode("utf-8")
    except UnicodeDecodeError:
        return None

    try:
        metadata = _parse_json_strict(metadata_text)
    except ValueError:
        return None
    if not isinstance(metadata, dict):
        return None

    status = metadata.get("status")
    if not isinstance(status, str) or status not in ACCEPTED_STATUSES:
        return None
    if metadata.get("path") != pkgpath:
        return None
    return status


def _build_request_body(pkgpath):
    """Build the documented abci_query JSON-RPC request body."""
    encoded = base64.b64encode(pkgpath.encode("utf-8")).decode("ascii")
    return json.dumps(
        {
            "jsonrpc": "2.0",
            "method": "abci_query",
            "params": {"path": QUERY_PATH, "data": encoded},
            "id": 1,
        },
        separators=(",", ":"),
    ).encode("utf-8")


def query_package_meta(rpc_url, pkgpath):
    """Query vm/qpkgmeta_json and return the accepted status, or None.

    The CLI is the only supported entry point for production checks; this
    function performs a real HTTP POST and has no test-mode or canned-response
    branch, so an inherited environment cannot replace the node's answer.
    """
    if not isinstance(pkgpath, str) or not pkgpath:
        return None
    if not isinstance(rpc_url, str):
        return None

    parsed = urllib.parse.urlparse(rpc_url)
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https") or not parsed.hostname:
        return None
    try:
        port = parsed.port or (443 if scheme == "https" else 80)
    except ValueError:
        return None
    request_path = parsed.path or "/"
    if parsed.query:
        request_path = f"{request_path}?{parsed.query}"

    body = _build_request_body(pkgpath)
    connection_class = (
        http.client.HTTPSConnection if scheme == "https" else http.client.HTTPConnection
    )
    connection = None
    try:
        connection = connection_class(parsed.hostname, port, timeout=REQUEST_TIMEOUT)
        connection.request(
            "POST",
            request_path,
            body=body,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        response = connection.getresponse()
        if response.status != 200:
            return None
        raw_bytes = response.read(MAX_RESPONSE_BYTES + 1)
        if len(raw_bytes) > MAX_RESPONSE_BYTES:
            return None
        try:
            raw_text = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            return None
    except (http.client.HTTPException, OSError, ValueError):
        return None
    finally:
        if connection is not None:
            try:
                connection.close()
            except OSError:
                pass

    return extract_status(raw_text, pkgpath)


def main():
    """Emit the accepted package status; exit 1 on any failure.

    Production mode only: the parser has no environment-controlled test path,
    so PARSE_PKG_META_TEST_MODE or canned-response variables inherited from a
    caller have no effect on the answer.
    """
    if len(sys.argv) != 3:
        print("Usage: parse_package_status.py <rpc-url> <package-path>", file=sys.stderr)
        sys.exit(1)

    status = query_package_meta(sys.argv[1], sys.argv[2])
    if status is None:
        print(
            "package metadata response is invalid, malformed, or oversize",
            file=sys.stderr,
        )
        sys.exit(1)

    print(status)


if __name__ == "__main__":
    main()
