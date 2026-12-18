"""Check the ME-2271 Wizard readiness handoff contract, selective recheck rules, managed MCP rules, and new eval graders."""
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


if __name__ == "__main__":
    unittest.main()
