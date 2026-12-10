import contextlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.machinery import SourceFileLoader
import io
import json
from pathlib import Path
import shutil
import tempfile
import threading
import unittest

REPO = Path(__file__).resolve().parents[1]
checker = SourceFileLoader("check_mcp_drift", str(REPO / "scripts" / "check-mcp-drift")).load_module()

DOCS_TOOL = {
    "name": "search-documentation",
    "title": "Search documentation",
    "description": "Search the available documentation for pages related to a user's query.",
    "inputSchema": {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "properties": {"question": {"type": "string", "minLength": 1}},
        "required": ["question"],
    },
    "annotations": {
        "title": "Search documentation",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
}

API_READ_TOOL = {
    "name": "straddle_api_read",
    "description": "Execute a masked read-only Straddle GET API operation.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "operationId": {
                "type": "string",
                "enum": ["getCharge", "getCustomer"],
            },
        },
        "required": ["operationId"],
        "additionalProperties": False,
    },
    "annotations": {
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
    },
}

API_WRITE_TOOL = {
    "name": "straddle_api_write",
    "description": "Execute a Straddle Sandbox write operation.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "operationId": {
                "type": "string",
                "enum": ["createCharge", "createCustomer"],
            },
        },
        "required": ["operationId"],
        "additionalProperties": False,
    },
    "annotations": {
        "readOnlyHint": False,
        "destructiveHint": True,
    },
}


class LoopbackMcpServer:
    """In-process loopback HTTP server for testing MCP Streamable HTTP responses."""

    def __init__(self, routes):
        self.routes = routes
        self.requests = []
        server_ref = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                raw_body = self.rfile.read(length) if length else b""
                server_ref.requests.append({
                    "path": self.path,
                    "headers": {k.lower(): v for k, v in self.headers.items()},
                    "body": raw_body,
                })
                responder = server_ref.routes.get(self.path)
                if responder is None:
                    self.send_response(404)
                    self.end_headers()
                    return
                status, content_type, body = responder(self.headers, raw_body)
                payload = body.encode("utf-8") if isinstance(body, str) else body
                self.send_response(status)
                if content_type:
                    self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format, *args):
                return

        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)

    @property
    def base_url(self):
        host, port = self._httpd.server_address
        return f"http://{host}:{port}"

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb):
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=5)


def run_cli(argv, environ=None):
    stdout = io.StringIO()
    stderr = io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = checker.main(argv, environ={} if environ is None else environ)
    return code, stdout.getvalue(), stderr.getvalue()


class CheckMcpDriftTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.evals = self.root / "evals"

    def write_case(self, name, *, docs_tools=None, api_tools=None, extra_server=None):
        case_dir = self.evals / name
        case_dir.mkdir(parents=True, exist_ok=True)
        (case_dir / "prompt.md").write_text("---\nallowed_tools: [Read, Skill]\n---\n", encoding="utf-8")
        if docs_tools is not None:
            docs_dir = case_dir / "mocks" / "straddle-docs"
            docs_dir.mkdir(parents=True, exist_ok=True)
            (docs_dir / "_tools.json").write_text(json.dumps({"tools": docs_tools}, indent=2) + "\n", encoding="utf-8")
        if api_tools is not None:
            api_dir = case_dir / "mocks" / "straddle-api"
            api_dir.mkdir(parents=True, exist_ok=True)
            (api_dir / "_tools.json").write_text(json.dumps({"tools": api_tools}, indent=2) + "\n", encoding="utf-8")
        if extra_server is not None:
            server_name, tools = extra_server
            extra_dir = case_dir / "mocks" / server_name
            extra_dir.mkdir(parents=True, exist_ok=True)
            (extra_dir / "_tools.json").write_text(json.dumps({"tools": tools}, indent=2) + "\n", encoding="utf-8")

    def write_capture(self, filename, payload):
        path = self.root / filename
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        return path

    def test_repository_evals_match_recorded_docs_and_sandbox_api_captures(self):
        docs_capture = REPO / "evals" / "straddle-audit-charge-without-paykey-status" / "mocks" / "straddle-docs" / "_tools.json"
        api_capture = REPO / "evals" / "straddle-best-practices-mcp-create-customer" / "mocks" / "straddle-api" / "_tools.json"
        code, stdout, stderr = run_cli([
            "--root", str(REPO),
            "--docs-capture", str(docs_capture),
            "--api-capture", str(api_capture),
        ])
        self.assertEqual(code, 0, msg=f"stdout={stdout}\nstderr={stderr}")

    def test_loopback_sse_and_json_responses_with_headers_and_bearer_auth(self):
        self.write_case("straddle-a", docs_tools=[DOCS_TOOL], api_tools=[API_READ_TOOL])
        self.write_case("straddle-b", api_tools=[API_WRITE_TOOL])

        sse_body = (
            ": keep-alive comment\r\n"
            "\r\n"
            "event: message\r\n"
            'data: {"jsonrpc":"2.0","method":"notifications/progress","params":{"progress":1}}\r\n'
            "\r\n"
            "event: message\r\n"
            'data: {"jsonrpc":"2.0","id":1,\r\n'
            f'data: "result":{json.dumps({"tools": [DOCS_TOOL]})}}}\r\n'
            "\r\n"
        )
        api_body = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"tools": [API_READ_TOOL, API_WRITE_TOOL]},
        })
        secret = "sk_sandbox_live_test_token_987654321"

        def docs_handler(headers, body):
            return 200, "text/event-stream; charset=utf-8", sse_body

        def api_handler(headers, body):
            if headers.get("Authorization") != f"Bearer {secret}":
                return 401, "application/json", '{"error":"unauthorized"}'
            return 200, "application/json", api_body

        with LoopbackMcpServer({"/docs": docs_handler, "/mcp": api_handler}) as server:
            code, stdout, stderr = run_cli(
                [
                    "--root", str(self.root),
                    "--docs-url", f"{server.base_url}/docs",
                    "--api-url", f"{server.base_url}/mcp",
                ],
                environ={"STRADDLE_SANDBOX_KEY": secret},
            )
            self.assertEqual(code, 0, msg=f"stdout={stdout}\nstderr={stderr}")
            self.assertIn("3 _tools.json file(s) checked", stdout)
            self.assertNotIn(secret, stdout + stderr)

            self.assertEqual(len(server.requests), 2)
            docs_req, api_req = server.requests
            self.assertEqual(docs_req["path"], "/docs")
            self.assertEqual(docs_req["headers"]["user-agent"], checker.USER_AGENT)
            self.assertIn("text/event-stream", docs_req["headers"]["accept"])
            self.assertIn("application/json", docs_req["headers"]["accept"])
            self.assertNotIn("authorization", docs_req["headers"])
            self.assertEqual(json.loads(docs_req["body"]), {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})

            self.assertEqual(api_req["path"], "/mcp")
            self.assertEqual(api_req["headers"]["authorization"], f"Bearer {secret}")
            self.assertEqual(api_req["headers"]["user-agent"], checker.USER_AGENT)

    def test_straddle_api_key_fallback_and_sandbox_key_precedence(self):
        self.write_case("straddle-a", docs_tools=[DOCS_TOOL], api_tools=[API_READ_TOOL])
        seen_auth = []

        def docs_handler(headers, body):
            return 200, "application/json", json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"tools": [DOCS_TOOL]}})

        def api_handler(headers, body):
            seen_auth.append(headers.get("Authorization"))
            return 200, "application/json", json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"tools": [API_READ_TOOL]}})

        with LoopbackMcpServer({"/docs": docs_handler, "/mcp": api_handler}) as server:
            code, _, _ = run_cli(
                ["--root", str(self.root), "--docs-url", f"{server.base_url}/docs", "--api-url", f"{server.base_url}/mcp"],
                environ={"STRADDLE_API_KEY": "fallback_key"},
            )
            self.assertEqual(code, 0)
            code, _, _ = run_cli(
                ["--root", str(self.root), "--docs-url", f"{server.base_url}/docs", "--api-url", f"{server.base_url}/mcp"],
                environ={"STRADDLE_SANDBOX_KEY": "preferred_key", "STRADDLE_API_KEY": "fallback_key"},
            )
            self.assertEqual(code, 0)

        self.assertEqual(seen_auth, ["Bearer fallback_key", "Bearer preferred_key"])

    def test_missing_auth_key_fails_closed_before_network_requests(self):
        self.write_case("straddle-a", docs_tools=[DOCS_TOOL], api_tools=[API_READ_TOOL])

        with LoopbackMcpServer({"/docs": lambda h, b: (200, "application/json", "{}")}) as server:
            for env in ({}, {"STRADDLE_SANDBOX_KEY": "   ", "STRADDLE_API_KEY": ""}):
                code, stdout, stderr = run_cli(
                    ["--root", str(self.root), "--docs-url", f"{server.base_url}/docs", "--api-url", f"{server.base_url}/mcp"],
                    environ=env,
                )
                self.assertEqual(code, 1)
                self.assertEqual(stdout, "")
                self.assertIn("STRADDLE_SANDBOX_KEY", stderr)
            self.assertEqual(server.requests, [])

    def test_bearer_token_is_redacted_on_http_jsonrpc_and_malformed_errors(self):
        self.write_case("straddle-a", docs_tools=[DOCS_TOOL], api_tools=[API_READ_TOOL])
        secret = "sk_sandbox_super_secret_000111222"
        docs_capture = self.write_capture("docs.json", {"tools": [DOCS_TOOL]})

        error_cases = [
            ("http_401", 401, "text/plain", f"Unauthorized: Authorization: Bearer {secret} raw={secret}"),
            ("http_403", 403, "application/json", json.dumps({"error": f"Forbidden for {secret}"})),
            ("http_500", 500, "text/plain", f"Internal error leaking {secret}"),
            (
                "jsonrpc_error",
                200,
                "application/json",
                json.dumps({"jsonrpc": "2.0", "id": 1, "error": {"code": -32001, "message": f"bad key {secret}"}}),
            ),
            ("wrong_id", 200, "application/json", json.dumps({"id": secret, "result": {"tools": [API_READ_TOOL]}})),
            ("error_code", 200, "application/json", json.dumps({"error": {"code": secret, "message": "failure"}})),
            ("malformed_json", 200, "application/json", f"{{not-json {secret}"),
            ("malformed_sse", 200, "text/event-stream", f"event: message\ndata: {{bad-sse Bearer {secret}\n\n"),
        ]

        for label, status, content_type, body in error_cases:
            with self.subTest(label=label):
                with LoopbackMcpServer({"/mcp": lambda h, b, s=status, ct=content_type, bd=body: (s, ct, bd)}) as server:
                    code, stdout, stderr = run_cli(
                        [
                            "--root", str(self.root),
                            "--docs-capture", str(docs_capture),
                            "--api-url", f"{server.base_url}/mcp",
                        ],
                        environ={"STRADDLE_SANDBOX_KEY": secret},
                    )
                    self.assertEqual(code, 1)
                    self.assertTrue(stderr.strip())
                    self.assertNotIn(secret, stdout)
                    self.assertNotIn(secret, stderr)
                    self.assertIn("[REDACTED]", stderr)

    def test_invalid_live_responses_fail_closed(self):
        self.write_case("straddle-a", docs_tools=[DOCS_TOOL])
        bad_responses = [
            ("empty_tools", "application/json", json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"tools": []}})),
            ("partial_catalog", "application/json", json.dumps({"result": {"tools": [DOCS_TOOL], "nextCursor": "2"}})),
            (
                "duplicate_tools",
                "application/json",
                json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"tools": [DOCS_TOOL, DOCS_TOOL]}}),
            ),
            (
                "sse_no_response",
                "text/event-stream",
                ': keep-alive\n\nevent: message\ndata: {"jsonrpc":"2.0","method":"notifications/ping"}\n\n',
            ),
            (
                "wrong_jsonrpc_id",
                "application/json",
                json.dumps({"jsonrpc": "2.0", "id": 99, "result": {"tools": [DOCS_TOOL]}}),
            ),
            (
                "missing_input_schema",
                "application/json",
                json.dumps({
                    "jsonrpc": "2.0",
                    "id": 1,
                    "result": {"tools": [{"name": "search-documentation", "description": "desc"}]},
                }),
            ),
        ]

        for label, content_type, body in bad_responses:
            with self.subTest(label=label):
                with LoopbackMcpServer({"/docs": lambda h, b, ct=content_type, bd=body: (200, ct, bd)}) as server:
                    code, _, stderr = run_cli([
                        "--root", str(self.root),
                        "--docs-only",
                        "--docs-url", f"{server.base_url}/docs",
                    ])
                    self.assertEqual(code, 1)
                    self.assertIn("check-mcp-drift:", stderr)

    def test_detects_renamed_tool_and_newly_added_live_tool(self):
        retired = {
            "name": "execute-request",
            "description": "Retired execution tool.",
            "inputSchema": {"type": "object", "properties": {}},
        }
        self.write_case("straddle-a", docs_tools=[DOCS_TOOL], api_tools=[retired])
        docs_capture = self.write_capture("docs.json", {"tools": [DOCS_TOOL]})
        api_capture = self.write_capture("api.json", {"tools": [API_READ_TOOL, API_WRITE_TOOL]})

        code, stdout, stderr = run_cli([
            "--root", str(self.root),
            "--docs-capture", str(docs_capture),
            "--api-capture", str(api_capture),
        ])
        self.assertEqual(code, 1)
        self.assertIn("evals/straddle-a/mocks/straddle-api/_tools.json (straddle-api) [execute-request]", stdout)
        self.assertIn("removed or renamed", stdout)
        self.assertIn("evals/**/mocks/straddle-api/_tools.json (straddle-api) [straddle_api_read]", stdout)
        self.assertIn("evals/**/mocks/straddle-api/_tools.json (straddle-api) [straddle_api_write]", stdout)
        self.assertIn("run scripts/check-eval-fixtures", stderr)

    def test_detects_description_schema_and_annotation_drift(self):
        drifted_api = json.loads(json.dumps(API_READ_TOOL))
        drifted_api["description"] = "Stale description."
        drifted_api["inputSchema"]["properties"]["operationId"]["enum"] = ["getCharge", "oldOp"]
        drifted_api["annotations"]["readOnlyHint"] = False

        drifted_docs = json.loads(json.dumps(DOCS_TOOL))
        del drifted_docs["title"]

        self.write_case("straddle-a", docs_tools=[drifted_docs], api_tools=[drifted_api])
        docs_capture = self.write_capture("docs.json", {"tools": [DOCS_TOOL]})
        api_capture = self.write_capture("api.json", {"tools": [API_READ_TOOL]})

        code, stdout, stderr = run_cli([
            "--root", str(self.root),
            "--docs-capture", str(docs_capture),
            "--api-capture", str(api_capture),
        ])
        self.assertEqual(code, 1)
        self.assertIn("missing field 'title'", stdout)
        self.assertIn("'description' changed", stdout)
        self.assertIn("'inputSchema.properties.operationId.enum' changed: removed ['oldOp'], added ['getCustomer']", stdout)
        self.assertIn("'annotations.readOnlyHint' changed", stdout)
        self.assertIn("4 drift issue(s)", stderr)

    def test_schema_enum_distinguishes_booleans_from_numbers(self):
        def docs_tool(value):
            return dict(DOCS_TOOL, inputSchema={"type": "object", "properties": {"flag": {"enum": [value]}}})

        self.write_case("straddle-a", docs_tools=[docs_tool(True)])
        docs_capture = self.write_capture("docs.json", {"tools": [docs_tool(1)]})
        code, stdout, _ = run_cli(["--root", str(self.root), "--docs-only", "--docs-capture", str(docs_capture)])
        self.assertEqual(code, 1)
        self.assertIn("inputSchema.properties.flag.enum[0]", stdout)

    def test_live_docs_exposing_api_tools_fails_even_with_contaminated_fixtures(self):
        tools = [DOCS_TOOL, API_READ_TOOL, API_WRITE_TOOL, dict(API_READ_TOOL, name="search")]
        self.write_case("straddle-setup-docs-mcp-contaminated", docs_tools=tools)
        with LoopbackMcpServer({"/docs": lambda h, b: (200, "application/json", json.dumps({"tools": tools}))}) as server:
            code, stdout, _ = run_cli(["--root", str(self.root), "--docs-only", "--docs-url", f"{server.base_url}/docs"])
        self.assertEqual(code, 1)
        for name in ("straddle_api_read", "straddle_api_write", "search"):
            self.assertIn(f"[{name}]: live straddle-docs exposes new tool", stdout)

    def test_contaminated_docs_allowlist_passes_when_matching_and_catches_drift(self):
        self.write_case(
            "straddle-setup-docs-mcp-contaminated",
            docs_tools=[DOCS_TOOL, API_READ_TOOL, API_WRITE_TOOL],
            api_tools=[API_READ_TOOL, API_WRITE_TOOL],
        )
        docs_capture = self.write_capture("docs.json", {"tools": [DOCS_TOOL]})
        api_capture = self.write_capture("api.json", {"tools": [API_READ_TOOL, API_WRITE_TOOL]})

        code, stdout, stderr = run_cli([
            "--root", str(self.root),
            "--docs-capture", str(docs_capture),
            "--api-capture", str(api_capture),
        ])
        self.assertEqual(code, 0, msg=f"stdout={stdout}\nstderr={stderr}")

        code, stdout, stderr = run_cli([
            "--root", str(self.root),
            "--docs-only",
            "--docs-capture", str(docs_capture),
        ])
        self.assertEqual(code, 0, msg=f"stdout={stdout}\nstderr={stderr}")

        drifted_api = json.loads(json.dumps(API_READ_TOOL))
        drifted_api["description"] = "Changed on live API"
        drifted_capture = self.write_capture("api-drifted.json", {"tools": [drifted_api, API_WRITE_TOOL]})
        code, stdout, _ = run_cli([
            "--root", str(self.root),
            "--docs-capture", str(docs_capture),
            "--api-capture", str(drifted_capture),
        ])
        self.assertEqual(code, 1)
        self.assertIn("contaminated straddle-api tool drifted", stdout)

    def test_allowlisted_contaminated_case_rejects_unallowlisted_tool_and_recorded_duplicates(self):
        extra_tool = {
            "name": "straddle_get_account_context",
            "description": "Inspect account context.",
            "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        }
        self.write_case(
            "straddle-setup-docs-mcp-contaminated",
            docs_tools=[DOCS_TOOL, API_READ_TOOL, extra_tool],
            api_tools=[API_READ_TOOL, extra_tool],
        )
        docs_capture = self.write_capture("docs.json", {"tools": [DOCS_TOOL]})
        api_capture = self.write_capture("api.json", {"tools": [API_READ_TOOL, extra_tool]})

        code, stdout, _ = run_cli([
            "--root", str(self.root),
            "--docs-capture", str(docs_capture),
            "--api-capture", str(api_capture),
        ])
        self.assertEqual(code, 1)
        self.assertIn("[straddle_get_account_context]: recorded tool is not exposed by live straddle-docs", stdout)

        self.write_case("straddle-dup", docs_tools=[DOCS_TOOL, DOCS_TOOL])
        code, stdout, _ = run_cli([
            "--root", str(self.root),
            "--docs-only",
            "--docs-capture", str(docs_capture),
        ])
        self.assertEqual(code, 1)
        self.assertIn("duplicate tool name 'search-documentation'", stdout)

    def test_unexpected_contamination_on_normal_docs_case_fails(self):
        self.write_case(
            "straddle-normal-case",
            docs_tools=[DOCS_TOOL, API_READ_TOOL],
            api_tools=[API_READ_TOOL],
        )
        docs_capture = self.write_capture("docs.json", {"tools": [DOCS_TOOL]})
        api_capture = self.write_capture("api.json", {"tools": [API_READ_TOOL]})

        code, stdout, _ = run_cli([
            "--root", str(self.root),
            "--docs-capture", str(docs_capture),
            "--api-capture", str(api_capture),
        ])
        self.assertEqual(code, 1)
        self.assertIn("evals/straddle-normal-case/mocks/straddle-docs/_tools.json (straddle-docs) [straddle_api_read]", stdout)

        code, stdout, _ = run_cli([
            "--root", str(self.root),
            "--docs-only",
            "--docs-capture", str(docs_capture),
        ])
        self.assertEqual(code, 1)
        self.assertIn("straddle_api_read", stdout)

    def test_unknown_server_directory_and_empty_evals_root_fail_closed(self):
        docs_capture = self.write_capture("docs.json", {"tools": [DOCS_TOOL]})
        code, _, stderr = run_cli(["--root", str(self.root), "--docs-only", "--docs-capture", str(docs_capture)])
        self.assertEqual(code, 1)
        self.assertIn("no eval cases", stderr)

        self.write_case("straddle-a", docs_tools=[DOCS_TOOL], extra_server=("straddle-typo", [DOCS_TOOL]))
        code, stdout, _ = run_cli(["--root", str(self.root), "--docs-only", "--docs-capture", str(docs_capture)])
        self.assertEqual(code, 1)
        self.assertIn("unknown MCP server directory 'straddle-typo'", stdout)

    def test_cli_rejects_conflicting_flags_and_non_http_urls(self):
        self.write_case("straddle-a", docs_tools=[DOCS_TOOL])
        docs_capture = self.write_capture("docs.json", {"tools": [DOCS_TOOL]})
        for bad_argv in (
            ["--root", str(self.root), "--docs-only", "--api-capture", str(docs_capture)],
            ["--root", str(self.root), "--docs-only", "--docs-url", "file:///etc/passwd"],
            ["--root", str(self.root), "--docs-only", "--timeout", "0"],
        ):
            with self.subTest(argv=bad_argv):
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as ctx:
                    checker.main(bad_argv, environ={})
                self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
