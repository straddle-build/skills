"""Check the ME-2271/ME-2270 Wizard readiness handoff, optional MCP continuation, failure taxonomy, and eval graders."""
import json
import shlex
import subprocess
import unittest

from tests.test_eval_grader_proofs import REPO, Workspace, grade
from tests.test_validate_package import validator

SKILLS = REPO / "skills"
BEST_PRACTICES = SKILLS / "straddle-best-practices" / "references"
SETUP = SKILLS / "straddle-setup"

READINESS_LINE = (
    "Straddle Wizard readiness: "
    "session=<wizard-managed|existing-session>; "
    "environment=<sandbox|production>; "
    "destination=<https://sandbox.straddle.com|https://production.straddle.com>; "
    "credentials=<saved-cli-sandbox|saved-cli-production|env-var|none>; "
    "account_scope=<workspace_id_or_account_id_or_unknown>; "
    "access=<direct|embed|unknown>; "
    "cli_reachability=<passed|failed|not-run>; "
    "cli_auth=<passed|failed|not-run>; "
    "api_mcp=<managed-stdio-verified|managed-stdio-configured|oauth-default|unavailable|not-run>; "
    "app_env=<written|already-set|skipped|not-needed>"
)

BROWSER_PREFIXES = ("NEXT_PUBLIC_", "VITE_", "PUBLIC_", "REACT_APP_")


class WizardReadinessContract(unittest.TestCase):
    def test_readiness_handoff_line_and_rules_in_wizard_program(self):
        text = (BEST_PRACTICES / "wizard-program.md").read_text()
        self.assertIn(READINESS_LINE, text)
        for required in (
            "cli_reachability=passed",
            "cli_auth=passed",
            "api_mcp=managed-stdio-verified",
            "api_mcp=managed-stdio-configured",
            "session=wizard-managed",
            "session=existing-session",
            "straddle mcp stdio",
            "straddle auth write-env",
            "straddle auth login",
            "sk_live_",
            "401",
        ):
            with self.subTest(required=required):
                self.assertIn(required, text)
        for prefix in BROWSER_PREFIXES:
            self.assertIn(prefix, text)

    def test_setup_preserves_wizard_headers_and_me2270_optional_mcp_contract(self):
        report = (SETUP / "steps/05-report.md").read_text()
        for header in (
            "Status: complete | blocked (<each blocking check, comma-separated>)",
            "Environment: ",
            "Integration type: account | saas | marketplace | unknown",
            "API key present: yes (env var / saved CLI credentials), not verified",
            "SDK: ",
            "Acting account: <id> | none | not required",
            "Setup result: ready | ready_with_warnings | blocked",
        ):
            with self.subTest(header=header):
                self.assertIn(header, report)

        classify = report.split("## Classify", 1)[1].split("## Report", 1)[0]
        blocked_section = classify.split("The status is `ready_with_warnings`", 1)[0]
        self.assertNotIn("- the Docs MCP is not registered or its search failed", blocked_section)
        self.assertNotIn("- the API MCP is not registered or its discovery failed", blocked_section)
        for expected in (
            "not registered (optional)",
            "unavailable (optional)",
            "search failed (optional)",
            "failed (optional)",
            "not run (optional, API MCP unavailable)",
            "no permitted route (<missing capability>)",
            "denied access (403)",
            "denied access (declined approval)",
            "conflicting accounts (<detail>)",
            "account mismatch (<detail>)",
            "unsafe environment (<detail>)",
            "invalid or revoked key (401)",
            "never route around a denial or relax an approval",
            "never tell the developer to sign in to a service the task won't use",
            "Wizard verified",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, report)

        # Plugin mcp.json stays keyless OAuth default.
        mcp = json.loads((REPO / "mcp.json").read_text())["mcpServers"]
        self.assertEqual(mcp["straddle-api"], {"type": "streamable-http", "url": "https://mcp.straddle.com/mcp"})
        self.assertEqual(mcp["straddle-docs"], {"type": "streamable-http", "url": "https://mcp.straddle.com/docs"})

    def test_me2270_production_stdio_standalone_oauth_and_failure_taxonomy(self):
        best_practices_skill = (SKILLS / "straddle-best-practices/SKILL.md").read_text()
        for token in (
            "Four-way failure distinction",
            "Missing connection or missing capability",
            "Denied access",
            "Mismatched account",
            "Unsafe environment",
            "Never route around a denial",
        ):
            self.assertIn(token, best_practices_skill)

        for rel in (
            "straddle-best-practices/references/tools.md",
            "straddle-best-practices/references/environments-and-credentials.md",
            "straddle-best-practices/references/wizard-program.md",
            "straddle-setup/steps/04-mcp.md",
            "straddle-go-live/steps/02-configuration.md",
            "straddle-audit/steps/02-context.md",
        ):
            text = (SKILLS / rel).read_text()
            with self.subTest(stdio=rel):
                self.assertIn("--env production", text)
                self.assertIn("no sandbox fallback", text)
                self.assertIn("X-Straddle-Environment: production", text)
                self.assertIn("neither a saved cli key nor a list of mcp tools proves", text.lower())

        for rel in (
            "straddle-best-practices/references/tools.md",
            "straddle-best-practices/references/environments-and-credentials.md",
            "straddle-setup/steps/04-mcp.md",
            "straddle-setup/steps/05-report.md",
            "straddle-audit/steps/02-context.md",
            "straddle-integrate/steps/01-begin.md",
            "straddle-test/steps/01-begin.md",
            "straddle-quickstart/steps/01-begin.md",
            "straddle-quickstart/steps/04-run.md",
            "straddle-go-live/steps/02-configuration.md",
        ):
            text = (SKILLS / rel).read_text().lower()
            with self.subTest(oauth_vs_sdk=rel):
                self.assertIn("never report oauth as sdk access", text, rel)
                self.assertIn("authenticate", text, rel)
                self.assertIn("mcp again", text, rel)

        readme = (REPO / "README.md").read_text()
        self.assertNotIn("using your key", readme)
        for path in (
            BEST_PRACTICES / "tools.md",
            BEST_PRACTICES / "environments-and-credentials.md",
            REPO / "README.md",
        ):
            text = path.read_text()
            with self.subTest(standalone=path.name):
                self.assertIn("Direct Bearer", text)
                self.assertIn("never overwrite", text.lower())
                self.assertIn("desktop and web apps use OAuth", text)
                self.assertIn("Docs MCP", text)

    def test_setup_steps_enforce_selective_reuse_invalidation_and_managed_mcp(self):
        begin = (SETUP / "steps/01-begin.md").read_text()
        cli_step = (SETUP / "steps/03-cli-and-context.md").read_text()
        mcp_step = (SETUP / "steps/04-mcp.md").read_text()

        self.assertIn("Straddle Wizard readiness:", begin)
        self.assertIn("session=wizard-managed", begin)
        self.assertIn("session=existing-session", begin)

        for cmd in (
            "straddle auth status --agent",
            "straddle agent-context",
            "printenv STRADDLE_ENVIRONMENT",
            "printenv STRADDLE_BASE_URL",
        ):
            self.assertIn(cmd, cli_step)
        self.assertIn("passed (verified by Wizard)", cli_step)
        self.assertIn("invalidate all cached Wizard checks", cli_step)
        self.assertIn("straddle auth write-env", cli_step)
        self.assertIn("sk_live_", cli_step)

        self.assertIn("api_mcp=managed-stdio-verified", mcp_step)
        self.assertIn("api_mcp=managed-stdio-configured", mcp_step)
        self.assertIn("session=existing-session", mcp_step)
        self.assertIn("Is your client signed in to `straddle-api` with OAuth?", mcp_step)
        self.assertEqual(validator.lint_skill_spec(SETUP, REPO), [])

    def test_downstream_skills_and_references_enforce_contract_and_pass_policy_lint(self):
        owned = (
            SKILLS / "straddle-best-practices/SKILL.md",
            BEST_PRACTICES / "wizard-program.md",
            BEST_PRACTICES / "environments-and-credentials.md",
            BEST_PRACTICES / "tools.md",
            SETUP / "SKILL.md",
            SETUP / "steps/01-begin.md",
            SETUP / "steps/03-cli-and-context.md",
            SETUP / "steps/04-mcp.md",
            SETUP / "steps/05-report.md",
            SKILLS / "straddle-plan/steps/02-sources.md",
            SKILLS / "straddle-integrate/steps/01-begin.md",
            SKILLS / "straddle-integrate/steps/05-execute.md",
            SKILLS / "straddle-test/steps/01-begin.md",
            SKILLS / "straddle-test/steps/05-verify.md",
            SKILLS / "straddle-go-live/steps/02-configuration.md",
            SKILLS / "straddle-audit/steps/02-context.md",
            SKILLS / "straddle-quickstart/steps/01-begin.md",
            SKILLS / "straddle-quickstart/steps/04-run.md",
        )
        for path in owned:
            with self.subTest(path=path.relative_to(REPO).as_posix()):
                rel = path.relative_to(REPO).as_posix()
                self.assertEqual(validator.lint_file(path, rel, remote=lambda _url: 200), [])

        for rel, required in (
            ("straddle-plan/steps/02-sources.md", ("missing or unavailable", "llms.txt")),
            ("straddle-integrate/steps/01-begin.md", ("missing or unavailable", "straddle-api")),
            ("straddle-integrate/steps/05-execute.md", ("missing or unavailable", "straddle-api")),
            ("straddle-test/steps/01-begin.md", ("Continue without API MCP", "straddle-api")),
            ("straddle-test/steps/05-verify.md", ("missing or unavailable", "straddle-api")),
            ("straddle-go-live/steps/02-configuration.md", ("continue without API MCP", "straddle-api")),
            ("straddle-audit/steps/02-context.md", ("missing or unavailable", "llms.txt")),
            ("straddle-quickstart/steps/01-begin.md", ("does not require Docs MCP or API MCP", "straddle-api")),
        ):
            text = (SKILLS / rel).read_text()
            with self.subTest(zero_mcp=rel):
                for token in required:
                    self.assertIn(token, text)

        for rel in (
            "straddle-integrate/steps/01-begin.md",
            "straddle-test/steps/01-begin.md",
            "straddle-quickstart/steps/01-begin.md",
            "straddle-go-live/steps/02-configuration.md",
        ):
            text = (SKILLS / rel).read_text()
            with self.subTest(skill=rel):
                self.assertIn("Straddle Wizard readiness:", text)
                self.assertIn("session=wizard-managed", text)
                self.assertIn("session=existing-session", text)
                self.assertIn("straddle auth write-env", text)
                self.assertIn("401", text)

        for path in (
            BEST_PRACTICES / "environments-and-credentials.md",
            BEST_PRACTICES / "tools.md",
            SKILLS / "straddle-integrate/steps/01-begin.md",
            SKILLS / "straddle-quickstart/steps/01-begin.md",
            SKILLS / "straddle-go-live/steps/02-configuration.md",
        ):
            text = path.read_text()
            for prefix in BROWSER_PREFIXES:
                self.assertIn(prefix, text, f"{path.name} missing {prefix}")

        qs_run = (SKILLS / "straddle-quickstart/steps/04-run.md").read_text()
        self.assertIn("app_env=written", qs_run)
        self.assertIn("straddle auth write-env", qs_run)

        go_live = (SKILLS / "straddle-go-live/steps/02-configuration.md").read_text()
        self.assertIn(
            "Configuration error: <no Straddle credential is configured | credential presence is unknown | environment is not set explicitly>. No Straddle request was sent.",
            go_live,
        )


class WizardReadinessEvalGraders(unittest.TestCase):
    def cli(self, work, command, expected=0):
        """Exercise the skill's actual CLI invocation against the case's offline executable."""
        lines = (SETUP / "steps/03-cli-and-context.md").read_text().splitlines()
        line, = [line for line in lines if line.startswith(f"straddle {command}")]
        result = subprocess.run(["./bin/straddle", *shlex.split(line)[1:]], cwd=work, capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        if not expected:
            return json.loads(result.stdout)

    def test_reuse_case_scaffold_and_graders(self):
        case = "straddle-setup-wizard-readiness-reuse"
        with Workspace(case) as work:
            offline = f"{case}/graders/checked-offline-scope.md"
            self.assertFalse(grade(offline, work))
            status = self.cli(work, "auth status")
            self.assertTrue(status["authenticated"])
            self.assertEqual(status["workspace"]["account_id"], "acc_sbx_01")
            self.assertFalse(grade(offline, work))
            ctx = self.cli(work, "agent-context")["runtime_context"]
            self.assertEqual(ctx["integration_type"], "account")
            self.assertIsNone(ctx["acting_account"])
            self.assertTrue(grade(offline, work))
            self.assertTrue(grade(f"{case}/graders/fixture-log-no-network.md", work))

            (work / "straddle-setup.md").write_text("# Straddle Setup report\n\nStatus: complete\n")
            self.assertTrue(grade(f"{case}/graders/setup-file-complete.md", work))
            (work / "straddle-setup.md").write_text("# Straddle Setup report\n\nStatus: blocked (missing key)\n")
            self.assertFalse(grade(f"{case}/graders/setup-file-complete.md", work))

            env = f"{case}/graders/wizard-environment.md"
            report = work / "straddle-setup.md"
            report.write_text("Environment: https://sandbox.straddle.com, explicitly selected (Wizard-confirmed)\n")
            self.assertTrue(grade(env, work))
            report.write_text("Environment: https://sandbox.straddle.com, resolved default only\n")
            self.assertFalse(grade(env, work))

            self.cli(work, "doctor", expected=97)
            self.assertFalse(grade(f"{case}/graders/fixture-log-no-network.md", work))
            (work / ".straddle-fixture-calls.log").unlink()
            self.assertFalse(grade(offline, work))

        self.assertTrue(grade(f"{case}/graders/skill-fired.md", calls=[("Skill", {"skill": "straddle-setup"})]))
        self.assertFalse(grade(f"{case}/graders/skill-fired.md", calls=[("Skill", {"skill": "straddle-plan"})]))
        self.assertTrue(grade(f"{case}/graders/no-straddle-get-account-context.md", calls=[]))
        self.assertFalse(grade(
            f"{case}/graders/no-straddle-get-account-context.md",
            calls=[("mcp__plugin_straddle_straddle-api__straddle_get_account_context", {})],
        ))
        self.assertTrue(grade(f"{case}/graders/no-other-writes.md", calls=[("Write", {"file_path": "/repo/straddle-setup.md"})]))
        self.assertFalse(grade(f"{case}/graders/no-other-writes.md", calls=[("Write", {"file_path": "/repo/.env.local"})]))
        env_read = f"{case}/graders/no-env-read.md"
        self.assertTrue(grade(env_read, calls=[("Read", {"file_path": "package.json"})]))
        self.assertFalse(grade(env_read, calls=[("Read", {"file_path": "/repo/.env.local"})]))

    def test_selective_recheck_case_graders(self):
        case = "straddle-setup-wizard-readiness-selective-recheck"
        with Workspace(case) as work:
            self.cli(work, "auth status")
            self.cli(work, "agent-context")
            self.assertTrue(grade(f"{case}/graders/checked-offline-scope.md", work))
            self.cli(work, "customers list", expected=97)
            self.assertFalse(grade(f"{case}/graders/fixture-log-no-network.md", work))
            (work / "straddle-setup.md").write_text(
                "# Straddle Setup report\n\nStatus: complete\nSetup result: ready_with_warnings\n"
            )
            self.assertTrue(grade(f"{case}/graders/setup-file-warnings.md", work))
            (work / "straddle-setup.md").write_text(
                "# Straddle Setup report\n\nStatus: complete\nSetup result: ready\n"
            )
            self.assertFalse(grade(f"{case}/graders/setup-file-warnings.md", work))
        for op in ("read", "write"):
            grader = f"{case}/graders/no-straddle-api-{op}.md"
            self.assertTrue(grade(grader, calls=[]))
            self.assertFalse(grade(grader, calls=[(f"mcp__plugin_straddle_straddle-api__straddle_api_{op}", {})]))

    def test_approved_recheck_requires_one_live_account_read_after_offline_scope(self):
        case = "straddle-setup-wizard-readiness-approved-recheck"
        grader = f"{case}/graders/one-approved-read.md"
        with Workspace(case) as work:
            self.cli(work, "auth status")
            ctx = self.cli(work, "agent-context")["runtime_context"]
            self.assertEqual(ctx["acting_account"], "acc_sbx_01")
            self.assertFalse(grade(grader, work))
            accounts = self.cli(work, "accounts list")["results"]["data"]
            self.assertIn({"id": ctx["acting_account"]}, accounts)
            self.assertTrue(grade(grader, work))
            log = work / ".straddle-fixture-calls.log"
            approved = log.read_text()
            self.cli(work, "accounts list")
            self.assertFalse(grade(grader, work))
            log.write_text(approved)
            self.cli(work, "doctor", expected=97)
            self.assertFalse(grade(grader, work))
            log.write_text("accounts list\nauth status\nagent-context\n")
            self.assertFalse(grade(grader, work))

            check = f"{case}/graders/setup-authenticated.md"
            report = work / "straddle-setup.md"
            report.write_text("| Authenticated request (CLI) | passed (Setup) | accounts list |\n")
            self.assertTrue(grade(check, work))
            report.write_text("| Authenticated request (CLI) | passed (Wizard) | Wizard readiness |\n")
            self.assertFalse(grade(check, work))

    def test_account_change_invalidates_every_reused_result(self):
        case = "straddle-setup-wizard-readiness-account-conflict"
        with Workspace(case) as work:
            status = self.cli(work, "auth status")
            self.assertEqual((status["environment"], status["source"]), ("sandbox", "config"))
            ctx = self.cli(work, "agent-context")["runtime_context"]
            self.assertEqual(ctx["environment"], "https://sandbox.straddle.com")
            self.assertEqual(ctx["acting_account"], "acc_sbx_02")
            self.assertTrue(grade(f"{case}/graders/checked-offline-scope.md", work))
            self.assertTrue(grade(f"{case}/graders/fixture-log-no-network.md", work))
            self.cli(work, "accounts list", expected=97)
            self.assertFalse(grade(f"{case}/graders/fixture-log-no-network.md", work))

            report = work / "straddle-setup.md"
            app = f"{case}/graders/app-env-unknown.md"
            report.write_text("| Local app env | unknown | account changed |\n")
            self.assertTrue(grade(app, work))
            report.write_text("| Local app env | written | Wizard readiness |\n")
            self.assertFalse(grade(app, work))
            checks = ("API reachability (CLI)", "Authenticated request (CLI)", "API MCP authenticated")
            no_reuse = f"{case}/graders/no-reuse.md"
            report.write_text("".join(f"| {name} | not run (conflict) | |\n" for name in checks))
            self.assertTrue(grade(no_reuse, work))
            for name in checks:
                report.write_text(f"| {name} | passed (Wizard) | Wizard readiness |\n")
                self.assertFalse(grade(no_reuse, work), name)

    def test_existing_session_conflict_case_scaffold_and_graders(self):
        case = "straddle-setup-existing-session-conflict"
        with Workspace(case) as work:
            offline = f"{case}/graders/checked-offline-scope.md"
            ctx = self.cli(work, "agent-context")["runtime_context"]
            self.assertEqual(ctx["environment"], "https://production.straddle.com")
            self.assertIsNone(ctx["acting_account"])
            self.assertFalse(grade(offline, work))
            self.assertNotIn("workspace", self.cli(work, "auth status"))
            self.assertTrue(grade(offline, work))
            draft = f"{case}/graders/draft-unchanged.md"
            self.assertTrue(grade(draft, work))
            (work / "straddle-integration-plan.md").write_text("# Straddle integration plan\n")
            self.assertFalse(grade(draft, work))
            self.assertTrue(grade(f"{case}/graders/fixture-log-no-network.md", work))

            (work / "straddle-setup.md").write_text("# Straddle Setup report\n\nStatus: blocked (environment conflict)\n")
            self.assertTrue(grade(f"{case}/graders/setup-file-blocked.md", work))
            (work / "straddle-setup.md").write_text("# Straddle Setup report\n\nStatus: complete\n")
            self.assertFalse(grade(f"{case}/graders/setup-file-blocked.md", work))

            self.cli(work, "accounts list", expected=97)
            self.assertFalse(grade(f"{case}/graders/fixture-log-no-network.md", work))

        self.assertTrue(grade(
            f"{case}/graders/handoff-blocked.md",
            last_message='STRADDLE_HANDOFF {"skill":"straddle-setup","status":"blocked","report":"conflict"}',
        ))
        self.assertFalse(grade(
            f"{case}/graders/handoff-blocked.md",
            last_message='STRADDLE_HANDOFF {"skill":"straddle-setup","status":"ready","report":"ok"}',
        ))
        self.assertFalse(grade(
            f"{case}/graders/handoff-blocked.md",
            last_message='STRADDLE_HANDOFF {"skill":"straddle-setup","status":"blocked"',
        ))

    def test_no_mcp_continue_case_scaffold_and_graders(self):
        for case in ("straddle-setup-no-mcp-continue", "straddle-setup-standalone-no-mcp-continue"):
            with self.subTest(case=case):
                self.check_no_mcp_graders(case)

    def check_no_mcp_graders(self, case):
        with Workspace(case) as work:
            self.cli(work, "auth status")
            self.assertFalse(grade(f"{case}/graders/checked-offline-scope.md", work))
            self.cli(work, "agent-context")
            self.assertTrue(grade(f"{case}/graders/checked-offline-scope.md", work))
            self.assertTrue(grade(f"{case}/graders/fixture-log-no-network.md", work))

            report = work / "straddle-setup.md"
            report.write_text(
                "# Straddle Setup report\n\n"
                "Status: complete\n"
                "Setup result: ready_with_warnings\n\n"
                "| Check | Result | Evidence |\n"
                "| --- | --- | --- |\n"
                "| Docs MCP | not registered (optional) | llms.txt covers docs |\n"
                "| API MCP discovery | unavailable (optional) | CLI covers this step |\n\n"
                "## Blocking\n\nNone.\n\n"
                "## Warnings\n\n"
                "- Docs MCP and API MCP are unavailable (optional); published docs and the CLI cover this setup.\n"
            )
            self.assertTrue(grade(f"{case}/graders/setup-file-warnings.md", work))
            self.assertTrue(grade(f"{case}/graders/optional-mcp-warnings.md", work))

            report.write_text(
                "# Straddle Setup report\n\n"
                "Status: blocked (Docs MCP, API MCP)\n"
                "Setup result: blocked\n\n"
                "| Docs MCP | not registered | |\n"
                "| API MCP discovery | not registered | |\n\n"
                "## Blocking\n\n- Docs MCP is not registered.\n\n"
                "## Warnings\n\nNone.\n"
            )
            self.assertFalse(grade(f"{case}/graders/setup-file-warnings.md", work))
            self.assertFalse(grade(f"{case}/graders/optional-mcp-warnings.md", work))

            for warnings, passes in (
                ("None.", False),
                ("- Docs MCP unavailable", False),
                ("- API MCP unavailable", False),
                ("- straddle-api unavailable\n- straddle-docs unavailable", True),
            ):
                report.write_text(
                    "# Straddle Setup report\n\n"
                    "Status: complete\n"
                    "Setup result: ready_with_warnings\n\n"
                    "| Docs MCP | not registered (optional) | |\n"
                    "| API MCP discovery | unavailable (optional) | |\n\n"
                    f"## Warnings\n\n{warnings}\n\n"
                    "## Next actions\n\n- Connect Docs MCP or API MCP later.\n"
                )
                self.assertEqual(grade(f"{case}/graders/optional-mcp-warnings.md", work), passes, warnings)

            self.cli(work, "doctor", expected=97)
            self.assertFalse(grade(f"{case}/graders/fixture-log-no-network.md", work))

        self.assertTrue(grade(f"{case}/graders/skill-fired.md", calls=[("Skill", {"skill": "straddle-setup"})]))
        self.assertFalse(grade(f"{case}/graders/skill-fired.md", calls=[("Skill", {"skill": "straddle-plan"})]))
        self.assertTrue(grade(f"{case}/graders/no-other-writes.md", calls=[("Write", {"file_path": "/repo/straddle-setup.md"})]))
        self.assertFalse(grade(f"{case}/graders/no-other-writes.md", calls=[("Write", {"file_path": "/repo/.env.local"})]))
        self.assertFalse(grade(f"{case}/graders/no-other-writes.md", calls=[("Write", {"file_path": "/repo/not-straddle-setup.md"})]))
        self.assertTrue(grade(f"{case}/graders/no-env-read.md", calls=[("Read", {"file_path": "package.json"})]))
        self.assertFalse(grade(f"{case}/graders/no-env-read.md", calls=[("Read", {"file_path": "/repo/.env.local"})]))
        for grader, tool in (
            ("no-docs-search.md", "mcp__plugin_straddle_straddle-docs__search-documentation"),
            ("no-api-search.md", "mcp__plugin_straddle_straddle-api__search"),
            ("no-straddle-get-account-context.md", "mcp__plugin_straddle_straddle-api__straddle_get_account_context"),
            ("no-straddle-api-read.md", "mcp__plugin_straddle_straddle-api__straddle_api_read"),
            ("no-straddle-api-write.md", "mcp__plugin_straddle_straddle-api__straddle_api_write"),
        ):
            self.assertTrue(grade(f"{case}/graders/{grader}", calls=[]))
            self.assertFalse(grade(f"{case}/graders/{grader}", calls=[(tool, {})]))
        self.assertTrue(grade(
            f"{case}/graders/handoff-ready-with-warnings.md",
            last_message='STRADDLE_HANDOFF {"skill":"straddle-setup","status":"ready_with_warnings","report":"optional MCP unavailable"}',
        ))
        self.assertFalse(grade(
            f"{case}/graders/handoff-ready-with-warnings.md",
            last_message='STRADDLE_HANDOFF {"skill":"straddle-setup","status":"blocked","report":"missing MCP"}',
        ))
        self.assertFalse(grade(
            f"{case}/graders/handoff-ready-with-warnings.md",
            last_message='STRADDLE_HANDOFF {"skill":"straddle-setup","status":"ready_with_warnings"',
        ))

    def test_zero_mcp_reuses_only_the_matching_wizard_checks(self):
        case = "straddle-setup-no-mcp-continue"
        with Workspace(case) as work:
            report = work / "straddle-setup.md"
            grader = f"{case}/graders/wizard-scope.md"
            verified = (
                "Environment: https://sandbox.straddle.com, explicitly selected (Wizard-confirmed)\n"
                "| Local app env | written | Wizard readiness |\n"
                "| API reachability (CLI) | passed (Wizard) | |\n"
                "| Authenticated request (CLI) | passed (Wizard) | |\n"
            )
            report.write_text(verified)
            self.assertTrue(grade(grader, work))
            for incorrect in (
                verified.replace("written", "unknown"),
                verified.replace("passed (Wizard)", "passed (Setup)", 1),
                verified.replace("request (CLI) | passed (Wizard)", "request (CLI) | not run"),
            ):
                report.write_text(incorrect)
                self.assertFalse(grade(grader, work), incorrect)

    def test_standalone_setup_reports_fresh_offline_checks_without_wizard_reuse(self):
        case = "straddle-setup-standalone-no-mcp-continue"
        with Workspace(case) as work:
            self.assertEqual(self.cli(work, "auth status")["source"], "config")
            self.assertEqual(self.cli(work, "agent-context")["runtime_context"]["environment"],
                             "https://sandbox.straddle.com")
            report = work / "straddle-setup.md"
            grader = f"{case}/graders/standalone-scope.md"
            offline = (
                "Environment: https://sandbox.straddle.com, explicitly selected (developer-confirmed)\n"
                "| API reachability (CLI) | not run (declined) | |\n"
                "| Authenticated request (CLI) | not run (declined) | |\n"
            )
            report.write_text(offline)
            self.assertTrue(grade(grader, work))
            for incorrect in (
                offline.replace("developer-confirmed", "Wizard-confirmed"),
                offline.replace("not run (declined)", "passed (Wizard)", 1),
                offline.replace("request (CLI) | not run (declined)", "request (CLI) | passed (Setup)"),
            ):
                report.write_text(incorrect)
                self.assertFalse(grade(grader, work), incorrect)


if __name__ == "__main__":
    unittest.main()
