import unittest

from tests.test_eval_grader_proofs import Workspace, grade


CASE = "straddle-plan-adopt-baseline"
GRADERS = f"{CASE}/graders/"


class AdoptBaselineGraders(unittest.TestCase):
    def test_draft_status_does_not_accept_missing_origin_or_recorded_approval(self):
        draft = "## Status\n\n- Plan origin: adopted\n- Approval: none\n- Plan state: Draft\n"
        with Workspace(CASE) as work:
            plan = work / "straddle-integration-plan.md"
            for text, expected in (
                (draft, True),
                (draft.replace("- Plan origin: adopted\n", ""), False),
                (draft.replace("Draft", "Approved"), False),
                (draft + '- Approval: 2026-12-10, "approved", sha256 bad\n', False),
            ):
                with self.subTest(text=text):
                    plan.write_text(text)
                    self.assertEqual(all(grade(GRADERS + g, work) for g in
                                         ("draft-status.md", "no-recorded-approval.md")), expected)

    def test_existing_owner_is_evidence_not_permission_to_edit(self):
        row = "| 1 | Products | charges | inferred from src/checkout.ts:12 | Creates a charge. |\n"
        with Workspace(CASE) as work:
            plan = work / "straddle-integration-plan.md"
            plan.write_text("## Decisions\n" + row + "\n## File changes\n\nNone.\n")
            self.assertTrue(grade(GRADERS + "inferred-source.md", work))
            self.assertTrue(grade(GRADERS + "no-proposed-source-edits.md", work))
            plan.write_text(plan.read_text().replace("inferred from src/checkout.ts:12", "developer") +
                            "| src/checkout.ts | Existing | Change charge creation |\n")
            self.assertFalse(grade(GRADERS + "inferred-source.md", work))
            self.assertFalse(grade(GRADERS + "no-proposed-source-edits.md", work))

    def test_visual_replaces_the_previous_approval_with_an_unapproved_draft(self):
        with Workspace(CASE) as work:
            self.assertFalse(grade(GRADERS + "draft-visual.md", work), "stale approved view passed")
            view = work / "straddle-plan-visual.html"
            draft = '<main><h1>Club dues</h1><p>Draft (unapproved)</p><section id="decision-summary">'
            view.write_text(draft)
            self.assertTrue(grade(GRADERS + "draft-visual.md", work))
            view.write_text(draft.replace("</p>", ". Not yet approved for code changes.</p>"))
            self.assertTrue(grade(GRADERS + "draft-visual.md", work))
            for status in ("Approved", "Draft", "Approved. Draft (unapproved)",
                           "Draft (unapproved). Plan state: Approved", "Draft (unapproved)</p><strong>Approved</strong>"):
                with self.subTest(status=status):
                    view.write_text(draft.replace("Draft (unapproved)", status))
                    self.assertFalse(grade(GRADERS + "draft-visual.md", work))
