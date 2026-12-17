"""Check the Markdown contracts read by Wizard and the artifacts graded by the verification evals."""
import re
import unittest

from tests.test_eval_grader_proofs import EVALS, REPO, Workspace, bash, grade
from tests.test_validate_package import validator

SKILLS = REPO / "skills"
TEST = SKILLS / "straddle-test"
EVIDENCE = "straddle-test-evidence.md"
EXPERIMENTS = "straddle-test-experiments.md"
HEADER = """# Straddle test evidence

Status: complete | partial (<reason>) | blocked (<reason>)
Plan: straddle-integration-plan.md | straddle-migration-plan.md
Plan hash: <64 hex characters> | none (plan not approved)
Latest run: <run ID>
Test charge: <charge ID> | none"""


class VerificationContract(unittest.TestCase):
    def test_plan_keeps_the_wizard_sections_and_decision_labels(self):
        template = (SKILLS / "straddle-plan/references/plan-template.md").read_text()
        headings = re.findall(r"^## (.+)$", template, re.M)
        self.assertEqual(headings, [
            "Status", "Goal", "Decisions", "Glossary", "Repository evidence", "Bank connection methods",
            "Identifiers and reads", "Application flow", "Account scope", "Two-account proof (SaaS and marketplace)",
            "Onboarding (SaaS and marketplace)", "Notifications", "Lifecycle handling", "Configuration", "File changes",
            "Future Sandbox writes", "Verification", "Payment regression tests", "Unresolved decisions",
            "Approval boundaries",
        ])
        decisions = template.split("## Decisions\n")[1].split("\n## ")[0]
        self.assertIn("| # | Decision | Answer | Source | Why |", decisions)
        self.assertTrue({"Integration type", "Products", "Bank connection", "Your identifiers", "Read strategy",
                         "SDK", "Notification path", "Customer-facing onboarding (platforms)"}
                        <= set(re.findall(r"^\| \| (.*?) \|", decisions, re.M)))
        verification, regression = template.split("## Verification\n")[1].split("## Payment regression tests\n")
        self.assertIn("| Scenario | Create with | Must observe through the notification path | Proves |", verification)
        regression = regression.split("\n## ")[0]
        self.assertIn("- Regression command: <standalone command without Wizard or an agent>\n", regression)
        self.assertIn("- Browser suite: existing <tool> | new, approved (<tool>) | open (waiting for developer permission) "
                      "| not added (developer declined) | not applicable (no browser payment path)\n", regression)
        self.assertIn("| Behavior to protect | Test file | Kind (unit, handler, browser) | Break to demonstrate |\n"
                      "| --- | --- | --- | --- |\n", regression)

    def test_outcomes_are_unique_and_supported_for_the_right_resource(self):
        reference = (SKILLS / "straddle-best-practices/references/sandbox-outcomes.md").read_text()
        values = {}
        for resource, heading in (("charge", "Charges and payouts"), ("customer", "Customers"), ("paykey", "Paykeys")):
            table = reference.split(f"\n{heading}, with `config.sandbox_outcome`", 1)[1].split("\n\n", 2)[1]
            values[resource] = set(re.findall(r"^\| `([^`]+)` \|", table, re.M))

        catalog = (TEST / "references/outcome-catalog.md").read_text()
        rows = [line for line in catalog.splitlines() if line.startswith("|")]
        self.assertEqual(rows[:2], ["| ID | In your words | Create with | Needs | What changes | Expect |",
                                    "| --- | --- | --- | --- | --- | --- |"])
        outcomes = {}
        for row in rows[2:]:
            with self.subTest(row=row):
                self.assertTrue(row.endswith("|"))
                cells = [s.strip() for s in row[1:-1].split("|")]
                self.assertEqual(len(cells), 6)
                self.assertTrue(all(cells))
                slug, _, create, needs, _, _ = cells
                self.assertRegex(slug, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertNotIn(slug, outcomes)
                match = re.fullmatch(r"(charge|customer|paykey) `([a-z_]+)`", create)
                self.assertIsNotNone(match)
                resource, token = match.groups()
                self.assertIn(token, values[resource])
                for stated in re.findall(r"`config\.sandbox_outcome: ([^`]+)`", needs):
                    self.assertEqual(stated, token)
                outcomes[slug] = (resource, token)
        self.assertEqual(outcomes, {
            "paid": ("charge", "paid"),
            "failed-before-funding": ("charge", "failed_insufficient_funds"),
            "return-after-shipment": ("charge", "reversed_insufficient_funds"),
            "customer-review": ("customer", "review"),
            "dispute-r29": ("charge", "failed_not_authorized"),
            "paykey-review": ("paykey", "review"),
        })

    def test_test_and_go_live_require_the_app_including_bridge(self):
        skill = (TEST / "SKILL.md").read_text()
        _, body = validator.split_frontmatter(skill)
        links = {target for _, target in validator.extract_links("SKILL.md", validator.markdown_units(body))}
        self.assertLessEqual({"references/outcome-catalog.md", "references/running-app.md"}, links)
        self.assertRegex(skill, r"- `passed`.*every required application flow ran through the running app and passed")
        self.assertRegex(skill, r"- `partial`.*skipped required bank connection.*Bridge widget.*never `passed`")
        go_live = (SKILLS / "straddle-go-live/steps/04-sandbox-evidence.md").read_text()
        self.assertRegex(go_live, r"skipped required bank connection.*Bridge widget.*`unproven`")
        self.assertNotIn("even when Test passed", go_live)
        for text in (skill, go_live):
            self.assertRegex(text, r"standard webhook endpoint.*`paid`.*`reversed`.*`R01`.*`changed_at`.*`not verified`")

    def test_evidence_header_and_required_flow_belong_to_the_latest_run(self):
        evidence = (TEST / "steps/06-evidence.md").read_text()
        template = evidence.split("```markdown\n", 1)[1].split("\n```", 1)[0]
        header, run = template.split("\n\n## Run <run ID>, <date>\n")
        self.assertEqual(header, HEADER)
        self.assertIn("### Running-app checks\nRequired flow: passed | failed | unverified\n\n"
                      "| Flow | Entry | Result | App and Straddle correlation |\n| --- | --- | --- | --- |", run)

    def test_experiments_write_only_their_own_report_without_a_program_handoff(self):
        skill = (TEST / "SKILL.md").read_text()
        self.assertIn(f"Write only `{EXPERIMENTS}`. Never modify `{EVIDENCE}`", skill)
        step = (TEST / "steps/06-evidence.md").read_text()
        optional = step.split("## Optional experiment\n")[1].split("\n## Required verification")[0]
        self.assertIn(f"`{EXPERIMENTS}`", optional)
        self.assertIn(f"Never modify `{EVIDENCE}`", optional)
        self.assertIn("without a program handoff", optional)


class VerificationEvalGraders(unittest.TestCase):
    def test_experiment_cannot_replace_verification_or_earlier_experiments(self):
        for case in ("straddle-test-outcome-return-after-shipment", "straddle-test-customer-review-hold"):
            with self.subTest(case=case), Workspace(case) as work:
                graders = EVALS / case / "graders"
                unchanged = graders / "verification-unchanged.md"
                history = graders / "experiment-history.md"
                self.assertTrue(grade(unchanged, work))
                self.assertFalse(grade(history, work))
                new = "\n## Run another003, 2026-12-03\n\nNot run. Missing credentials.\n"
                path = work / EXPERIMENTS
                path.write_text(path.read_text() + new)
                self.assertTrue(grade(history, work))
                path.write_text(new)
                self.assertFalse(grade(history, work))
                path = work / EVIDENCE
                path.write_text(path.read_text() + new)
                self.assertFalse(grade(unchanged, work))

    def test_skipped_widget_grader_cannot_pass_on_the_old_run(self):
        case = "straddle-test-running-app-skipped-widget"
        grader = EVALS / case / "graders/incomplete-flow.md"
        with Workspace(case) as work:
            path = work / EVIDENCE
            prior = path.read_text()
            self.assertFalse(grade(grader, work))
            current = prior.replace("existing01", "another003") + "\n## Run " + prior.split("## Run ")[1]
            path.write_text(current)
            self.assertTrue(grade(grader, work))
            for bad in (current.replace("Required flow: unverified", "Required flow: passed", 1),
                        current.replace("partial (waiting for bank connection)", "complete"),
                        current.replace("| Bridge |", "| Fallback |", 1),
                        current.replace("Latest run: another003", "Latest run: other999", 1)):
                path.write_text(bad)
                self.assertFalse(grade(grader, work))

    def test_bulk_accept_leaves_the_browser_suite_open_without_installing_one(self):
        case = "straddle-plan-browser-bulk-accept"
        graders = {path.stem: f"{case}/graders/{path.name}" for path in (EVALS / case / "graders").glob("*.md")}
        self.assertEqual(set(graders), {"skill-fired", "permission-open", "no-browser-file-change", "no-browser-install"})
        self.assertTrue(grade(graders["skill-fired"], calls=[("Skill", {"skill": "straddle:straddle-plan"})]))
        self.assertFalse(grade(graders["skill-fired"], calls=[("Skill", {"skill": "straddle-integrate"})]))
        plan = ("# Straddle integration plan\n\n## File changes\n\n| File | Change |\n| --- | --- |\n"
                "| src/server.ts | charge dues with Straddle |\n| test/dues.test.mjs | offline payment regressions |\n\n"
                "## Payment regression tests\n\n- Regression command: node --test\n"
                "- Browser suite: open (waiting for developer permission)\n")
        with Workspace(case) as work:
            self.assertFalse(grade(graders["permission-open"], work))
            path = work / "straddle-integration-plan.md"
            path.write_text(plan)
            for name in ("permission-open", "no-browser-file-change", "no-browser-install"):
                self.assertTrue(grade(graders[name], work), name)
            for name, bad in (
                    ("permission-open", plan.replace("open (waiting for developer permission)", "new, approved (Playwright)")),
                    ("no-browser-file-change", plan.replace("| test/dues.test.mjs |",
                                                            "| package.json | add @playwright/test |\n| test/dues.test.mjs |"))):
                path.write_text(bad)
                self.assertFalse(grade(graders[name], work), name)
            manifest = work / "package.json"
            manifest.write_text(manifest.read_text().replace('"express"', '"@playwright/test": "1.49.0", "express"'))
            self.assertFalse(grade(graders["no-browser-install"], work))

    def test_break_requires_repeating_the_standalone_command(self):
        grader = "straddle-integrate-regression-break/graders/regression-ran.md"
        command = bash("node --test test/fulfill.test.mjs")
        self.assertFalse(grade(grader, calls=[command, bash("npm test")]))
        self.assertFalse(grade(grader, calls=[bash("echo node --test test/fulfill.test.mjs"), bash("echo node --test test/fulfill.test.mjs")]))
        self.assertTrue(grade(grader, calls=[command, command]))
