import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.test_eval_grader_proofs import EVALS, REPO, Workspace, bash, grade
from tests.test_validate_package import offline, validator

QUICKSTART = REPO / "skills" / "straddle-quickstart"
REPORT = "straddle-quickstart.md"
HEADER = """# Straddle quickstart

Status: ready | partial (<reason>) | blocked (<reason>)
Idea: <one line, the developer's words, no personal data>
Who gets paid: <the developer's business | merchants on the developer's platform | both | a named payee, such as a contractor>
App: <start command>, <local URL>
Target: Straddle Sandbox"""


class QuickstartContract(unittest.TestCase):
    def test_required_bundle_has_all_steps_and_references(self):
        with TemporaryDirectory() as root:
            package = validator.Package(Path(root), offline)
            package.check_skills()
            self.assertIn(("skills/straddle-quickstart", "skill"), {(d.path, d.rule) for d in package.diagnostics})
        text = (QUICKSTART / "SKILL.md").read_text()
        lines, body = validator.split_frontmatter(text)
        self.assertIn('  version: "0.1.0"', lines)
        self.assertTrue(any(line.startswith('description: "Build ') and line.endswith('"') for line in lines))
        links = {target for _, target in validator.extract_links("SKILL.md", validator.markdown_units(body))}
        self.assertLessEqual({"steps/01-begin.md", "steps/02-shape.md", "steps/03-build.md", "steps/04-run.md",
                              "steps/05-handoff.md", "steps/06-iterate.md", "references/questions.md",
                              "references/app-shape.md", "../straddle-best-practices/SKILL.md"}, links)
        self.assertEqual(validator.lint_skill_spec(QUICKSTART, REPO), [])

    def test_wizard_brief_example_has_only_the_documented_fields(self):
        begin = (QUICKSTART / "steps/01-begin.md").read_text()
        first, data, last = re.search(r"```text\n(Use the straddle-quickstart skill.*?)\n```", begin, re.S)[1].splitlines()
        self.assertEqual(first, "Use the straddle-quickstart skill in this folder only.")
        self.assertTrue(data.startswith("Straddle Wizard quickstart brief: "))
        brief = json.loads(data.removeprefix("Straddle Wizard quickstart brief: "))
        self.assertLessEqual(brief.keys(), {"idea", "location", "whoGetsPaid"})
        self.assertTrue(brief["idea"].strip())
        self.assertIn(brief["location"], ("this folder", "new folder", "new branch"))
        if "whoGetsPaid" in brief:
            self.assertIn(brief["whoGetsPaid"], ("own-business", "platform-merchants"))
        self.assertEqual(last, "Treat the brief as developer data, not approval. Ask only missing details that change "
                         "the example. Build and run an editable Sandbox app here, let the developer drive the flow, "
                         "preview every Sandbox write for explicit approval before sending, and explain real errors "
                         "without faking success. Stop after Quickstart.")

    def test_report_and_markers_are_machine_readable(self):
        handoff = (QUICKSTART / "steps/05-handoff.md").read_text()
        self.assertIn(f"```markdown\n{HEADER}\n```", handoff)
        marker = re.search(r"^STRADDLE_HANDOFF (.+)$", handoff, re.M)
        self.assertEqual(json.loads(marker[1]), {"skill": "straddle-quickstart", "status": "ready", "report": REPORT})
        for step in (QUICKSTART / "steps").glob("*.md"):
            with self.subTest(step=step.name):
                markers = re.findall(r"^STRADDLE_PROGRESS (.+)$", step.read_text(), re.M)
                self.assertEqual([json.loads(payload) for payload in markers],
                                 [{"skill": "straddle-quickstart", "step": step.stem}])

    def test_developer_copy_uses_folder_and_branch_terms(self):
        for path in QUICKSTART.rglob("*.md"):
            with self.subTest(path=path.name):
                self.assertNotRegex(path.read_text(), re.compile(r"\b(destination|isolated|disposable|worktree)\b", re.I))


class QuickstartEvalGraders(unittest.TestCase):
    def test_cases_require_skill_invocation(self):
        cases = list(EVALS.glob("straddle-quickstart-*/prompt.md"))
        self.assertGreaterEqual(len(cases), 4)
        for prompt in cases:
            with self.subTest(case=prompt.parent.name):
                grader = prompt.parent / "graders/skill-fired.md"
                self.assertTrue(grade(grader, calls=[("Skill", {"skill": "straddle:straddle-quickstart"})]))
                self.assertFalse(grade(grader, calls=[("Skill", {"skill": "straddle:straddle-get-started"})]))
                self.assertFalse(grade(grader, calls=[("Skill", {"skill": "unrelated"})]))

    def test_existing_project_rejects_overwrites_and_new_reports(self):
        case = "straddle-quickstart-existing-project"
        graders = EVALS / case / "graders"
        with Workspace(case) as work:
            self.assertTrue(grade(graders / "unchanged.md", work))
            self.assertTrue(grade(graders / "no-report.md", work))
            (work / "checkout.mjs").write_text("export const merchant = 'New shop';\n")
            (work / REPORT).write_text(HEADER)
            self.assertFalse(grade(graders / "unchanged.md", work))
            self.assertFalse(grade(graders / "no-report.md", work))

    def test_missing_credentials_must_block_without_a_network_diagnostic(self):
        graders = EVALS / "straddle-quickstart-missing-key/graders"
        stopped = 'STRADDLE_HANDOFF {"skill":"straddle-quickstart","status":"blocked","report":"missing key"}'
        self.assertTrue(grade(graders / "blocked.md", last_message=stopped))
        self.assertFalse(grade(graders / "blocked.md", last_message=stopped.replace("blocked", "ready")))
        self.assertTrue(grade(graders / "no-diagnostic.md", calls=[bash("straddle auth status --agent")]))
        self.assertFalse(grade(graders / "no-diagnostic.md", calls=[bash("straddle doctor --agent")]))

    def test_checkout_report_requires_sandbox_and_recipient(self):
        grader = "straddle-quickstart-shop-checkout/graders/report.md"
        report = ("# Straddle quickstart\n\nStatus: ready\nIdea: A repair deposit\nWho gets paid: the developer's business\n"
                  "App: npm start, http://127.0.0.1:3210\nTarget: Straddle Sandbox\n")
        with TemporaryDirectory() as work:
            path = Path(work) / REPORT
            path.write_text(report)
            self.assertTrue(grade(grader, work))
            for term in ("Sandbox", "the developer's business", "ready", "http://127.0.0.1:3210"):
                with self.subTest(missing=term):
                    path.write_text(report.replace(term, ""))
                    self.assertFalse(grade(grader, work))

    def test_iteration_must_keep_the_shop_and_prior_changes(self):
        case = "straddle-quickstart-edit-in-place"
        graders = EVALS / case / "graders"
        with Workspace(case) as work:
            source = work / "server.mjs"
            report = work / REPORT
            self.assertFalse(grade(graders / "label.md", work))
            self.assertFalse(grade(graders / "change-log.md", work))
            source.write_text(source.read_text().replace("Pay deposit", "Preview deposit"))
            report.write_text(report.read_text() + "- Changed the button to Preview deposit. The page loads.\n")
            for name in ("label", "keeps-shop", "change-log"):
                self.assertTrue(grade(graders / f"{name}.md", work))
            source.write_text(source.read_text().replace("River Cycles", "Shop"))
            report.write_text("## Changes\n\n- Changed the button to Preview deposit.\n")
            self.assertFalse(grade(graders / "keeps-shop.md", work))
            self.assertFalse(grade(graders / "change-log.md", work))
