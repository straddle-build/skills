"""Check the ME-2271 Wizard readiness handoff contract, selective recheck rules, managed MCP rules, and new eval graders."""
import json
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

    def test_setup_preserves_wizard_headers_and_me2270_scope_freeze(self):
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

        # ME-2270 scope freeze: missing Docs MCP and API MCP remain blocking in Setup.
        classify = report.split("## Classify", 1)[1].split("## Report", 1)[0]
        self.assertIn("- the Docs MCP is not registered or its search failed", classify)
        self.assertIn("- the API MCP is not registered or its discovery failed", classify)
        self.assertIn("conflicting hosts, conflicting environments, conflicting accounts", classify)
        self.assertIn("Wizard verified", report)

        # Plugin mcp.json stays keyless OAuth default.
        mcp = json.loads((REPO / "mcp.json").read_text())["mcpServers"]
        self.assertEqual(mcp["straddle-api"], {"type": "streamable-http", "url": "https://mcp.straddle.com/mcp"})
        self.assertEqual(mcp["straddle-docs"], {"type": "streamable-http", "url": "https://mcp.straddle.com/docs"})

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
            BEST_PRACTICES / "wizard-program.md",
            BEST_PRACTICES / "environments-and-credentials.md",
            BEST_PRACTICES / "tools.md",
            SETUP / "SKILL.md",
            SETUP / "steps/01-begin.md",
            SETUP / "steps/03-cli-and-context.md",
            SETUP / "steps/04-mcp.md",
            SETUP / "steps/05-report.md",
            SKILLS / "straddle-integrate/steps/01-begin.md",
            SKILLS / "straddle-test/steps/01-begin.md",
            SKILLS / "straddle-quickstart/steps/01-begin.md",
            SKILLS / "straddle-quickstart/steps/04-run.md",
            SKILLS / "straddle-go-live/steps/02-configuration.md",
        )
        for path in owned:
            with self.subTest(path=path.relative_to(REPO).as_posix()):
                rel = path.relative_to(REPO).as_posix()
                self.assertEqual(validator.lint_file(path, rel, remote=lambda _url: 200), [])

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
    def test_reuse_case_scaffold_and_graders(self):
        case = "straddle-setup-wizard-readiness-reuse"
        with Workspace(case) as work:
            status = subprocess.run(
                ["./bin/straddle", "auth", "status", "--agent"],
                cwd=work, capture_output=True, text=True, check=True,
            )
            self.assertTrue(json.loads(status.stdout)["authenticated"])
            self.assertTrue(grade(f"{case}/graders/fixture-log-no-network.md", work))

            (work / "straddle-setup.md").write_text("# Straddle Setup report\n\nStatus: complete\n")
            self.assertTrue(grade(f"{case}/graders/setup-file-complete.md", work))
            (work / "straddle-setup.md").write_text("# Straddle Setup report\n\nStatus: blocked (missing key)\n")
            self.assertFalse(grade(f"{case}/graders/setup-file-complete.md", work))

            # Calling doctor exits 97 and trips fixture-log-no-network.
            denied = subprocess.run(["./bin/straddle", "doctor", "--agent"], cwd=work, capture_output=True, text=True)
            self.assertEqual(denied.returncode, 97)
            self.assertFalse(grade(f"{case}/graders/fixture-log-no-network.md", work))

        self.assertTrue(grade(f"{case}/graders/skill-fired.md", calls=[("Skill", {"skill": "straddle-setup"})]))
        self.assertFalse(grade(f"{case}/graders/skill-fired.md", calls=[("Skill", {"skill": "straddle-plan"})]))
        self.assertTrue(grade(f"{case}/graders/no-straddle-get-account-context.md", calls=[]))
        self.assertFalse(grade(
            f"{case}/graders/no-straddle-get-account-context.md",
            calls=[("mcp__plugin_straddle_straddle-api__straddle_get_account_context", {})],
        ))
        self.assertTrue(grade(f"{case}/graders/no-other-writes.md", calls=[("Write", {"file_path": "/repo/straddle-setup.md"})]))
        self.assertFalse(grade(f"{case}/graders/no-other-writes.md", calls=[("Write", {"file_path": "/repo/.env.local"})]))

    def test_selective_recheck_case_graders(self):
        case = "straddle-setup-wizard-readiness-selective-recheck"
        with Workspace(case) as work:
            (work / "straddle-setup.md").write_text(
                "# Straddle Setup report\n\nStatus: complete\nSetup result: ready_with_warnings\n"
            )
            self.assertTrue(grade(f"{case}/graders/setup-file-warnings.md", work))
            (work / "straddle-setup.md").write_text(
                "# Straddle Setup report\n\nStatus: complete\nSetup result: ready\n"
            )
            self.assertFalse(grade(f"{case}/graders/setup-file-warnings.md", work))

    def test_existing_session_conflict_case_scaffold_and_graders(self):
        case = "straddle-setup-existing-session-conflict"
        with Workspace(case) as work:
            ctx = subprocess.run(
                ["./bin/straddle", "agent-context"],
                cwd=work, capture_output=True, text=True, check=True,
            )
            self.assertEqual(json.loads(ctx.stdout)["runtime_context"]["environment"], "https://production.straddle.com")
            self.assertTrue((work / "straddle-integration-plan.md").is_file())
            self.assertTrue(grade(f"{case}/graders/fixture-log-no-network.md", work))

            (work / "straddle-setup.md").write_text("# Straddle Setup report\n\nStatus: blocked (environment conflict)\n")
            self.assertTrue(grade(f"{case}/graders/setup-file-blocked.md", work))
            (work / "straddle-setup.md").write_text("# Straddle Setup report\n\nStatus: complete\n")
            self.assertFalse(grade(f"{case}/graders/setup-file-blocked.md", work))

            denied = subprocess.run(["./bin/straddle", "accounts", "list", "--agent"], cwd=work, capture_output=True, text=True)
            self.assertEqual(denied.returncode, 97)
            self.assertFalse(grade(f"{case}/graders/fixture-log-no-network.md", work))

        self.assertTrue(grade(
            f"{case}/graders/handoff-blocked.md",
            last_message='STRADDLE_HANDOFF {"skill":"straddle-setup","status":"blocked","report":"conflict"}',
        ))
        self.assertFalse(grade(
            f"{case}/graders/handoff-blocked.md",
            last_message='STRADDLE_HANDOFF {"skill":"straddle-setup","status":"ready","report":"ok"}',
        ))


if __name__ == "__main__":
    unittest.main()
