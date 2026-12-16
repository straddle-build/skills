import tempfile
import unittest
from pathlib import Path

from tests.test_validate_package import REPO, offline, run_cli, validator

ASK = REPO / "skills" / "straddle-ask" / "SKILL.md"
BEST_PRACTICES = REPO / "skills" / "straddle-best-practices" / "SKILL.md"
AUDIT = REPO / "skills" / "straddle-audit" / "SKILL.md"


def description(path):
    lines, _ = validator.split_frontmatter(path.read_text())
    return validator.parse_frontmatter(lines)[0]["description"].lower()


class AskSkillPackagingTest(unittest.TestCase):
    def test_package_rejects_a_missing_ask_skill(self):
        with tempfile.TemporaryDirectory() as root:
            package = validator.Package(Path(root), offline)
            package.check_skills()
            missing = {(d.path, d.rule) for d in package.diagnostics}
            self.assertIn(("skills/straddle-ask", "skill"), missing)

    def test_portable_skill_descriptors(self):
        for path, metadata in ((ASK, {"version"}), (BEST_PRACTICES, {"version"}), (AUDIT, {"version", "audit-area"})):
            with self.subTest(skill=path.parent.name):
                text = path.read_text()
                self.assertLess(len(text.splitlines()), 500)
                lines, _ = validator.split_frontmatter(text)
                fields, error = validator.parse_frontmatter(lines)
                self.assertIsNone(error)
                self.assertEqual(set(fields), {"name", "description", "metadata"})
                self.assertEqual(fields["name"], path.parent.name)
                self.assertTrue(fields["description"].strip())
                self.assertLessEqual(len(fields["description"]), 1024)
                self.assertEqual(set(fields["metadata"]), metadata)
                self.assertIsInstance(fields["metadata"]["version"], str)
                if path == ASK:
                    description_line = next(line for line in lines if line.startswith("description:"))
                    self.assertNotIn(description_line.split(":", 1)[1].strip(), (">-", ">", "|", "|-"))

    def test_bundled_references_are_reachable_and_pass_offline_policy(self):
        references = {"references/topic-routing.md", "references/handoffs-and-boundaries.md"}
        links = validator.extract_links(ASK.name, validator.markdown_units(ASK.read_text()))
        targets = {target for _, target in links}
        self.assertLessEqual(references, targets)
        self.assertIn("../straddle-best-practices/SKILL.md", targets)
        files = [ASK, BEST_PRACTICES, *(ASK.parent / target for target in references)]
        self.assertEqual(run_cli("--offline", *files), (0, []))

    def test_standalone_questions_route_to_ask_not_best_practices_or_audit(self):
        ask_description = description(ASK)
        shared_description = description(BEST_PRACTICES)
        audit_description = description(AUDIT)
        triggers, _, exclusions = ask_description.partition("not for ")
        self.assertRegex(triggers, r"(?:standalone|ordinary) [^.]*questions")
        for payment in ("payment", "charge", "payout"):
            self.assertIn(f"{payment} id", triggers)
        self.assertNotIn("accounts", exclusions)
        for task in ("setup", "planning", "implementation", "migration", "testing", "go-live", "audits", "payment reviews"):
            self.assertIn(task, exclusions)
        self.assertRegex(shared_description, r"questions [^.]*straddle-ask")
        self.assertNotIn("asks how a charge or payout behaves", shared_description)
        self.assertRegex(audit_description, r"questions [^.]*straddle-ask")
        self.assertRegex(audit_description, r"duplicate webhook[^.]*\bcode\b")
