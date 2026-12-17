import http.server
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "validate-package"
FIXTURES = REPO / "tests" / "fixtures" / "policy"
# Stored as <skill-name>.md, not SKILL.md, so recursive skill installers never list them as skills.
SKILL_FIXTURES = REPO / "tests" / "fixtures" / "skill-frontmatter"
validator = SourceFileLoader("validate_package", str(SCRIPT)).load_module()

PACKAGE_FILES = ("plugin.json", "mcp.json", ".claude-plugin", ".codex-plugin", ".cursor-plugin", "assets")
KNOWN_GATES = [(f"skills/{skill}", "skill", "required skill is missing")
               for skill in sorted(validator.REQUIRED_SKILLS)]


def offline(url):
    raise AssertionError(f"unexpected network request to {url}")


def lint(path, **kwargs):
    kwargs.setdefault("remote", offline)
    return sorted((d.line, d.rule) for d in validator.lint_file(path, path.name, **kwargs))


def run_cli(*args, cwd=REPO):
    result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True)
    return result.returncode, result.stdout.splitlines()


def materialize_skill(test, stored):
    """Copy a stored fixture to <temp>/<skill-name>/SKILL.md and return (temp root, SKILL.md path)."""
    root = Path(tempfile.mkdtemp())
    test.addCleanup(shutil.rmtree, root)
    skill = root / Path(stored).stem / "SKILL.md"
    skill.parent.mkdir()
    shutil.copy(SKILL_FIXTURES / stored, skill)
    return root, skill


class PolicyLintTest(unittest.TestCase):
    def test_positive_fixtures_pass(self):
        for path in sorted((FIXTURES / "pass").rglob("*.md")):
            with self.subTest(path=path.name):
                self.assertEqual(lint(path), [])

    def test_negative_fixtures_report_rule_and_line(self):
        expected = {
            "resource-polling.md": [(3, "resource-polling"), (7, "resource-polling"), (16, "resource-polling"),
                                    (20, "resource-polling"), (23, "resource-polling"), (26, "resource-polling"),
                                    (29, "resource-polling"), (31, "resource-polling"), (33, "resource-polling")],
            "excluded-operations.md": [(3, "excluded-operation"), (5, "excluded-operation"),
                                       (10, "excluded-operation"), (16, "excluded-operation")],
            "cross-rule-framing.md": [(5, "credentials"), (10, "credentials"), (16, "credentials"), (19, "credentials"),
                                      (23, "credentials")],
            "credentials.md": [(3, "credentials"), (5, "credentials"), (7, "credentials"), (10, "credentials"),
                               (14, "credentials"), (15, "credentials"),
                               (19, "credentials"), (20, "credentials")],
            "links.md": [(3, "links"), (3, "links"), (5, "links")],
            "negative-framing-ends.md": [(9, "resource-polling")],
            "table-rows.md": [(5, "resource-polling"), (6, "excluded-operation")],
        }
        actual = {path.name: lint(path) for path in (FIXTURES / "fail").rglob("*.md")}
        self.assertEqual(actual, expected)

    def test_cli_exits_nonzero_on_negative_fixtures_and_zero_on_positive(self):
        code, lines = run_cli("--offline", str(FIXTURES / "fail" / "resource-polling.md"))
        self.assertEqual(code, 1)
        self.assertIn("tests/fixtures/policy/fail/resource-polling.md:7: resource-polling: code repeatedly reads an "
                      "ordinary API resource with a delay; use a webhook, FIFO or polling endpoint for status changes",
                      lines)
        code, lines = run_cli("--offline", *map(str, sorted((FIXTURES / "pass").rglob("*.md"))))
        self.assertEqual((code, lines), (0, []))

    def test_skill_frontmatter_is_checked_on_materialized_skill_files(self):
        _, valid = materialize_skill(self, "straddle-example.md")
        self.assertEqual(lint(valid), [])
        self.assertEqual(run_cli("--offline", str(valid)), (0, []))
        root, invalid = materialize_skill(self, "straddle-mismatch.md")
        found = validator.lint_file(invalid, "straddle-mismatch/SKILL.md", remote=offline)
        self.assertEqual(sorted((d.path, d.line, d.rule) for d in found),
                         [("straddle-mismatch/SKILL.md", 1, "frontmatter")] * 2)
        code, lines = run_cli("--offline", str(invalid), cwd=root)
        self.assertEqual(code, 1)
        self.assertEqual([line.split(": ")[:2] for line in lines],
                         [["straddle-mismatch/SKILL.md:1", "frontmatter"]] * 2)

    def test_skill_frontmatter_must_be_valid_yaml_for_strict_parsers(self):
        # The skills installer parses frontmatter as strict YAML and silently skips a skill it can't parse.
        _, invalid = materialize_skill(self, "straddle-colon.md")
        found = validator.lint_file(invalid, "straddle-colon/SKILL.md", remote=offline)
        self.assertEqual([(d.line, d.rule) for d in found], [(3, "frontmatter")])
        self.assertIn("description contains ': '", found[0].message)
        for stored in ("straddle-example.md",):
            _, valid = materialize_skill(self, stored)
            self.assertEqual(lint(valid), [])

    def test_shipped_skills_have_strict_yaml_frontmatter(self):
        for skill in sorted((REPO / "skills").glob("*/SKILL.md")):
            lines, _ = validator.split_frontmatter(skill.read_text())
            self.assertIsNone(validator.parse_frontmatter(lines)[1], skill)

    def test_webhook_guidance_passes_the_policy_lint(self):
        guide = REPO / "skills" / "straddle-best-practices" / "references" / "receiving-webhooks.md"
        self.assertEqual(lint(guide, remote=lambda url: 200), [])

    def test_remote_links_must_return_200_after_redirects(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_HEAD(self):
                self.handle_request(head=True)

            def do_GET(self):
                self.handle_request(head=False)

            def handle_request(self, head):
                routes = {"/ok": (200, None), "/moved": (301, "/ok"), "/missing": (404, None),
                          "/head-refused": (405 if head else 200, None)}
                status, location = routes.get(self.path, (404, None))
                self.send_response(status)
                if location:
                    self.send_header("Location", location)
                self.end_headers()

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f"http://127.0.0.1:{server.server_port}"
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "links.md"
            page.write_text(f"# Links\n\n[ok]({base}/ok) and [moved]({base}/moved).\n\n"
                            f"[missing]({base}/missing) and [refused head]({base}/head-refused).\n")
            found = validator.lint_file(page, "links.md", checked_hosts=("127.0.0.1",), allowlist=(),
                                        remote=validator.fetch_status)
        self.assertEqual([(d.path, d.line, d.rule) for d in found],
                         [("links.md", 5, "links")])


class SkillSpecTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.skill = self.root / "skills" / "straddle-example"
        self.skill.mkdir(parents=True)
        self.page = self.skill / "SKILL.md"
        self.description = "Build a checkout. Use when trying Straddle. Not for production."
        self.header = (f'---\nname: straddle-example\ndescription: "{self.description}"\n'
                       'metadata:\n  version: "0.1.0"\n---\n')
        self.body = "# Checkout\n\n## Gotchas\n\n- Verify the webhook signature before processing an event.\n"

    def rules(self, header=None, body=None):
        self.page.write_text((self.header if header is None else header) + (self.body if body is None else body))
        return {d.rule for d in validator.lint_skill_spec(self.skill, self.root)}

    def test_version_is_a_quoted_release_or_prerelease(self):
        for version in ('"01.0.0"', '"1.0.0-rc..1"', '"1.0.0-01"'):
            with self.subTest(version=version):
                self.assertEqual(self.rules(self.header.replace('"0.1.0"', version)), {"skill-frontmatter"})
        self.assertEqual(self.rules(self.header.replace('"0.1.0"', "'1.0.0-rc.1'")), set())

    def test_every_shipped_skill_conforms(self):
        for skill in (REPO / "skills").iterdir():
            if skill.is_dir():
                with self.subTest(skill=skill.name):
                    self.assertEqual(validator.lint_skill_spec(skill, REPO), [])

    def test_package_mode_alone_checks_skill_structure(self):
        self.page.write_text(self.header + "# Checkout\n")
        self.assertEqual(run_cli("--offline", self.page), (0, []))
        code, lines = run_cli("--offline", cwd=self.root)
        self.assertEqual(code, 1)
        self.assertTrue(any("skills/straddle-example/SKILL.md:1: skill-gotchas:" in line for line in lines))

    def test_frontmatter_rejects_unportable_fields_and_values(self):
        for old, new in (
            ("name:", "model: example\nname:"),
            ("name:", "name: another\nname:"),
            ("straddle-example", "another"),
            (self.description, ""),
            (self.description, self.description + "a" * 1024),
            ("metadata:", 'compatibility: ""\nmetadata:'),
            ("metadata:", f'compatibility: {"x" * 501}\nmetadata:'),
            ('"0.1.0"', "0.1.0"),
            ('"0.1.0"', '"latest"'),
            ('"0.1.0"', '"0.1.0"\n  version: "1.0.0"'),
            ("metadata:", "metadata:\n  active: true"),
            ("metadata:", "metadata:\n  retries: 1"),
            ("metadata:", "metadata:\n  3: example"),
            ("metadata:", "metadata:\n  items: [one, two]"),
        ):
            with self.subTest(value=new):
                self.assertIn("skill-frontmatter", self.rules(self.header.replace(old, new)))
        extra = ('license: MIT\nallowed-tools: Read Grep\ncompatibility: ' + 'x' * 500 +
                 '\nmetadata:\n  author: team\n  active: "true"')
        self.assertEqual(self.rules(self.header.replace("metadata:", extra)), set())

    def test_name_must_be_a_lowercase_slug_even_if_it_matches_its_folder(self):
        for name in ("a--b", "-leading", "trailing-", "UPPER", "x" * 65):
            with self.subTest(name=name):
                self.skill = self.skill.rename(self.skill.with_name(name))
                self.page = self.skill / "SKILL.md"
                self.assertIn("skill-frontmatter", self.rules(self.header.replace("straddle-example", name)))

    def test_description_needs_an_action_trigger_and_boundary(self):
        for description in ("Checkout example. Use when trying Straddle. Not for production.",
                            "Build a checkout. Not for production.", "Build a checkout. Use for Straddle."):
            with self.subTest(description=description):
                self.assertEqual(self.rules(self.header.replace(self.description, description)), {"skill-description"})

    def test_size_includes_frontmatter(self):
        padding = "\n" * (500 - len((self.header + self.body).splitlines()))
        self.assertEqual(self.rules(body=self.body + padding), set())
        self.assertEqual(self.rules(body=self.body + padding + "\n"), {"skill-size"})

    def test_size_limits_words_even_under_the_line_limit(self):
        words = 5000 - len((self.header + self.body).split())
        self.assertEqual(self.rules(body=self.body + "word " * words + "\n"), set())
        self.assertEqual(self.rules(body=self.body + "word " * (words + 1) + "\n"), {"skill-size"})

    def test_gotchas_must_have_a_visible_bullet_in_the_section(self):
        for body in ("```\n## Gotchas\n- example\n```\n", "## Gotchas\n-   \n## Steps\n- Begin\n",
                     "## Gotchas\n~~~\n- example\n~~~\n"):
            with self.subTest(body=body):
                self.assertEqual(self.rules(body=body), {"skill-gotchas"})

    def test_link_to_an_index_does_not_cover_its_children(self):
        guide = self.skill / "references" / "providers" / "bank.md"
        guide.parent.mkdir(parents=True)
        (guide.parent.parent / "index.md").write_text("[Bank](providers/bank.md)\n")
        guide.write_text("# Bank\n")
        body = self.body + "\n[Providers](references/index.md)\n"
        link = "[Bank](references/providers/bank.md#bank)"
        self.assertEqual(self.rules(body=body + f"\n`{link}`\n"), {"skill-links"})
        self.assertEqual(self.rules(body=body + f"\n{link}\n"), set())

    def test_steps_need_consecutive_names_fields_and_an_exact_marker(self):
        steps = self.skill / "steps"
        steps.mkdir()
        self.assertEqual(self.rules(), {"skill-steps"})
        fields = "- **Needs:** input\n- **Tools:** Read\n- **Next:** stop\n"
        for stem in ("begin", "01-Begin", "02-begin", "01-begin"):
            path = steps / f"{stem}.md"
            body = self.body + f"\n[Begin](steps/{path.name})\n"
            marker = f'STRADDLE_PROGRESS {{"skill":"straddle-example","step":"{stem}"}}'
            text = fields + f"\n```text\n{marker}\n```\n"
            path.write_text(text)
            if stem != "01-begin":
                self.assertEqual(self.rules(body=body), {"skill-steps"})
                path.unlink()
                continue
            self.assertEqual(self.rules(body=body), set())
            for missing in ("**Needs:**", "**Tools:**", "**Next:**", stem, "straddle-example", marker):
                with self.subTest(missing=missing):
                    path.write_text(text.replace(missing, "wrong"))
                    self.assertEqual(self.rules(body=body), {"skill-steps"})

    def test_scripts_require_executable_shebang_and_no_interactive_input(self):
        script = self.skill / "scripts" / "review"
        script.parent.mkdir()
        body = self.body + "\n[Review](scripts/review)\n"
        script.write_text("#!/bin/sh\necho ok\n")
        script.chmod(0o644)
        self.assertEqual(self.rules(body=body), {"skill-scripts"})
        script.chmod(0o755)
        self.assertEqual(self.rules(body=body), set())
        script.write_text("echo ok\n")
        self.assertEqual(self.rules(body=body), {"skill-scripts"})
        for line in ("read -p 'Name?' name", "read -rp 'Next?' next", "read x </dev/tty", "input('Name?')",
                     "getpass.getpass()", "require('node:readline')", "process.stdin.on('data', prompt)"):
            with self.subTest(line=line):
                script.write_text("#!/usr/bin/env sh\n" + line + "\n")
                self.assertEqual(self.rules(body=body), {"skill-scripts"})


class PackageTest(unittest.TestCase):
    def setUp(self):
        self.remote = lambda url: 200
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        for name in PACKAGE_FILES:
            source = REPO / name
            (shutil.copytree if source.is_dir() else shutil.copy)(source, self.root / name)

    def check(self):
        package = validator.Package(self.root, self.remote)
        package.check()
        return sorted((d.path, d.rule, d.message) for d in package.diagnostics)

    def edit_json(self, rel, change):
        path = self.root / rel
        value = json.loads(path.read_text())
        change(value)
        path.write_text(json.dumps(value))

    def new_gates(self):
        return [d for d in self.check() if d not in KNOWN_GATES]

    def test_committed_package_reports_only_known_gates(self):
        self.assertEqual(self.check(), sorted(KNOWN_GATES))

    def test_plugin_requires_schema(self):
        self.edit_json("plugin.json", lambda v: v.pop("$schema", None))
        self.assertEqual(self.new_gates(), [("plugin.json", "agent-plugins", "$.$schema is required")])

    def test_plugin_rejects_mcp_schema(self):
        self.edit_json("plugin.json", lambda v: v.update(
            {"$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"}))
        self.assertEqual(self.new_gates(), [
            ("plugin.json", "agent-plugins",
             '$.$schema must be "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"'),
        ])

    def test_hosted_mcp_manifests_reject_hardcoded_api_key_auth(self):
        self.edit_json("mcp.json", lambda v: v["mcpServers"]["straddle-api"].update(
            headers={"Authorization": "Bearer ${STRADDLE_API_KEY}"}))
        self.edit_json(".codex-plugin/plugin.json", lambda v: v["mcpServers"]["straddle-api"].update(
            bearer_token_env_var="STRADDLE_API_KEY"))
        self.assertEqual([(path, rule) for path, rule, _ in self.new_gates()], [
            (".codex-plugin/plugin.json", "package"),
            (".cursor-plugin/plugin.json", "cursor"),
            ("mcp.json", "mcp"),
        ])

    def test_cursor_optional_variables_still_validated_when_present(self):
        self.edit_json(".cursor-plugin/plugin.json", lambda v: v.update(
            variables={"type": "object", "properties": {"CUSTOM": {"type": "string", "additionalProperties": False}}}))
        self.assertEqual(self.new_gates(), [
            (".cursor-plugin/plugin.json", "cursor",
             "variables uses unsupported JSON Schema keyword 'additionalProperties'"),
        ])

    def test_cursor_rejects_null_variables(self):
        self.edit_json(".cursor-plugin/plugin.json", lambda v: v.update(variables=None))
        self.assertEqual(self.new_gates(), [
            (".cursor-plugin/plugin.json", "cursor", 'variables must be {"type": "object", "properties": {...}}'),
        ])

    def test_invalid_plugin_name_and_version_drift(self):
        self.edit_json("plugin.json", lambda v: v.update(name="Straddle_Kit", version="0.1.0"))
        for rel in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
            self.edit_json(rel, lambda v: v.update(version="0.1.0"))
        self.edit_json(".claude-plugin/marketplace.json", lambda v: v["metadata"].update(version="0.1.0"))
        self.edit_json(".claude-plugin/marketplace.json", lambda v: v["plugins"][0].update(version="0.1.0"))
        self.edit_json(".cursor-plugin/plugin.json", lambda v: v.update(name="Straddle_Kit", version="0.2.0"))
        self.assertEqual(self.new_gates(), [
            (".claude-plugin/marketplace.json", "package", "must list plugin 'Straddle_Kit' exactly once"),
            (".claude-plugin/plugin.json", "package", "name must match plugin.json name 'Straddle_Kit'"),
            (".codex-plugin/plugin.json", "package", "name must match plugin.json name 'Straddle_Kit'"),
            (".cursor-plugin/plugin.json", "version", "version must match plugin.json version '0.1.0'"),
            ("plugin.json", "agent-plugins",
             "$.name does not match ^(?!.*(?:--|\\.\\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$"),
        ])

    def test_codex_legal_urls_are_required_and_must_resolve(self):
        privacy = "https://legal.straddle.com/legal/legal/privacy-policy"
        self.remote = lambda url: 404 if url == privacy else 200
        self.assertEqual(self.new_gates(), [(".codex-plugin/plugin.json", "links",
                                             f"interface.privacyPolicyURL {privacy} returned 404, expected 200")])
        self.edit_json(".codex-plugin/plugin.json", lambda v: v["interface"].pop("termsOfServiceURL"))
        self.assertIn((".codex-plugin/plugin.json", "codex", "interface.termsOfServiceURL is required"), self.check())

    def test_codex_icon_must_be_square_png(self):
        shutil.copy(REPO / "assets" / "logo.png", self.root / "assets" / "wide.png")
        data = bytearray((self.root / "assets" / "wide.png").read_bytes())
        data[16:20] = (1024).to_bytes(4, "big")
        (self.root / "assets" / "wide.png").write_bytes(bytes(data))
        self.edit_json(".codex-plugin/plugin.json", lambda v: v["interface"].update(composerIcon="./assets/wide.png"))
        self.assertEqual(self.new_gates(), [(".codex-plugin/plugin.json", "asset",
                                             "interface.composerIcon file ./assets/wide.png must be square, found "
                                             "1024x512")])

    def test_eval_cases_are_discovered_per_skill(self):
        skill = self.root / "skills" / "straddle-setup"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: straddle-setup\ndescription: d\nmetadata:\n  version: 0.1.0\n---\n")
        self.assertIn(("skills/straddle-setup", "eval", "no eval case named straddle-setup-* under evals/"),
                      self.check())
        case = self.root / "evals" / "straddle-setup-reports-missing-key"
        (case / "mocks" / "straddle-admin").mkdir(parents=True)
        (case / "prompt.md").write_text("Check my Straddle setup.\n")
        (case / "mocks" / "straddle-admin" / "tool.md").write_text("ok\n")
        (self.root / "evals" / "mocks" / "straddle-api").mkdir(parents=True)
        self.assertEqual([d for d in self.new_gates() if d[0] != "skills/straddle-setup" or d[1] != "skill"], [
            ("evals/straddle-setup-reports-missing-key", "eval", "case has no graders/*.md"),
            ("evals/straddle-setup-reports-missing-key/mocks/straddle-admin", "eval",
             "mock server must be one of ['straddle-api', 'straddle-docs']"),
        ])

    def test_skill_that_adds_charge_polling_fails_with_file_and_line(self):
        shutil.copytree(REPO / "scripts", self.root / "scripts")
        skill = self.root / "skills" / "straddle-setup"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "---\nname: straddle-setup\ndescription: Check setup.\nmetadata:\n  version: 0.1.0\n---\n\n# Setup\n\n"
            "```ts\nfor (;;) {\n  const charge = await client.charges.get(id);\n  await sleep(2000);\n}\n```\n")
        code, lines = run_cli("--offline", cwd=self.root)
        self.assertEqual(code, 1)
        self.assertIn("skills/straddle-setup/SKILL.md:12: resource-polling: code repeatedly reads an ordinary API "
                      "resource with a delay; use a webhook, FIFO or polling endpoint for status changes", lines)

    def test_excluded_operation_catches_live_execute_tool_in_prose_and_code(self):
        path = self.root / "live-execute.md"
        path.write_text(
            "# Test\n\n"
            "Never use `execute` to create a charge.\n\n"
            "Use `execute` to create a charge.\n\n"
            "```json\n{\"name\": \"execute\", \"arguments\": {\"method\": \"POST\", \"path\": \"/v1/charges\"}}\n```\n"
        )
        self.assertEqual(lint(path), [(5, "excluded-operation"), (8, "excluded-operation")])

    def test_excluded_operation_catches_v1_mcp_tools_in_prose_and_code(self):
        path = self.root / "v1-mcp-tools.md"
        path.write_text(
            "# Test\n\n"
            "Never use `straddle_api_write` to create a charge.\n\n"
            "Use `straddle_api_write` to create a charge.\n\n"
            "Use `straddle_api_read` with `getUnmaskedCustomer`.\n\n"
            "```json\n{\"name\": \"straddle_api_write\", \"arguments\": {\"method\": \"POST\", \"path\": \"/v1/charges\"}}\n```\n"
        )
        self.assertEqual(
            lint(path),
            [(5, "excluded-operation"), (7, "excluded-operation"), (10, "excluded-operation")],
        )


if __name__ == "__main__":
    unittest.main()
