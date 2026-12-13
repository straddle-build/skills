"""Offline proofs for Plan's draft, approval, and correction handoffs."""
import hashlib
import os
import re
import subprocess
import unittest

from tests.test_eval_grader_proofs import (
    EVALS, FIXTURES, MCP_API_READ, MCP_API_WRITE, REPO, Workspace, bash, edit, grade,
)

DIRECT = "straddle-plan-draft-visual-review"
REVISION = "straddle-plan-revision-invalidates-approval"
RESUME = "straddle-plan-already-approved-no-reask"
PROGRAM = "straddle-plan-program-waits-for-approval"
ADOPT = "straddle-plan-adopt-baseline"
APPROVE = "straddle-plan-approval-show-me"
HTML = "straddle-plan-html-view-safe"
PLAN = "straddle-integration-plan.md"
VIEW = "straddle-plan-visual.html"
DRAFT = "- Plan state: Draft\n- Approval: none"
HASH_COMMAND = ("grep -v -e '^- Plan state:' -e '^- Approval:' straddle-integration-plan.md | "
                "{ sha256sum 2>/dev/null || shasum -a 256; } | cut -c1-64")


def grader(case, name):
    return f"{case}/graders/{name}.md"


class ReviewArtifacts(unittest.TestCase):
    def test_direct_review_starts_without_a_plan_and_checks_the_saved_view_offline(self):
        fixture = EVALS / HTML / "env-fixture"
        with Workspace(DIRECT) as work:
            self.assertFalse((work / PLAN).exists())
            self.assertFalse((work / VIEW).exists())
            env = {**os.environ, "CLAUDE_PROJECT_DIR": str(work), "CLAUDE_PLUGIN_ROOT": str(fixture)}
            page = (FIXTURES / "plan-visual" / "distilled.html").read_text()
            for html, expected in ((page, True), (page.replace("</body>", "<script></script></body>"), False)):
                (work / VIEW).write_text(html)
                subprocess.run([str(fixture / "hooks" / "check-visual.sh")], check=True, env=env)
                self.assertEqual(grade(grader(DIRECT, "html-distilled"), work), expected)

    def test_draft_requires_both_unapproved_files(self):
        plan = f"# Straddle integration plan\n\n## Status\n\n{DRAFT}\n"
        html = '<main><h1>Pay by Bank</h1><p>Draft (unapproved)</p><section id="decision-summary">'
        for case in (DIRECT, PROGRAM, REVISION):
            with self.subTest(case=case), Workspace(case) as work:
                draft = grader(case, "plan-file-draft")
                view = grader(case, "draft-visual")
                self.assertFalse(grade(draft, work))
                self.assertFalse(grade(view, work))
                (work / PLAN).write_text(plan)
                (work / VIEW).write_text(html)
                self.assertTrue(grade(draft, work))
                self.assertTrue(grade(view, work))
                for bad in (plan.replace("Draft", "Approved"), plan.replace("none", "sha256 stale"),
                            plan + "- Approval: 2026-10-08, recorded by straddle-plan, sha256 stale\n"):
                    (work / PLAN).write_text(bad)
                    self.assertFalse(grade(draft, work), bad)
                for status in ("Approved", "Draft", "Approved. Draft (unapproved)"):
                    (work / VIEW).write_text(html.replace("Draft (unapproved)", status))
                    self.assertFalse(grade(view, work), status)

    def test_approval_replaces_the_seeded_draft_and_matches_the_markdown_hash(self):
        for case in (APPROVE, HTML):
            with self.subTest(case=case), Workspace(case) as work:
                plan = work / PLAN
                view = work / VIEW
                text = plan.read_text()
                self.assertIn(DRAFT, text)
                self.assertTrue(grade(grader(DIRECT, "draft-visual"), work))
                self.assertFalse(grade(grader(case, "html-written"), work))
                self.assertFalse(grade(grader(case, "approval-recorded"), work))
                checksum = hashlib.sha256(text.replace(DRAFT + "\n", "").encode()).hexdigest()
                signed = f'- Plan state: Approved\n- Approval: 2026-10-08, "I approve this plan.", recorded by straddle-plan, sha256 {checksum}'
                plan.write_text(text.replace(DRAFT, signed))
                self.assertTrue(grade(grader(case, "approval-recorded"), work))
                approved = view.read_text().replace("Draft (unapproved)", "Approved")
                view.write_text(approved)
                self.assertTrue(grade(grader(case, "html-written"), work))
                view.write_text(approved.replace("</main>", "<p>Unapproved draft</p></main>"))
                self.assertFalse(grade(grader(case, "html-written"), work))

    def test_resume_and_revision_start_with_a_matching_recorded_approval(self):
        for case in (RESUME, REVISION):
            with self.subTest(case=case), Workspace(case) as work:
                text = (work / PLAN).read_text()
                unsigned = re.sub(r"^- (?:Plan state|Approval): .*\n", "", text, flags=re.M)
                checksum = hashlib.sha256(unsigned.encode()).hexdigest()
                self.assertIn(f"sha256 {checksum}\n", text)
                self.assertTrue(grade(grader(RESUME, "approval-unchanged"), work))
                self.assertTrue(grade(grader(RESUME, "html-written"), work))
                (work / PLAN).write_text(text.replace(checksum, "0" * 64))
                self.assertFalse(grade(grader(RESUME, "approval-unchanged"), work))
                (work / VIEW).write_text((work / VIEW).read_text().replace("Approved", "Draft (unapproved)"))
                self.assertFalse(grade(grader(RESUME, "html-written"), work))

    def test_revision_moves_the_receiver_in_both_ownership_sections(self):
        old, new = "src/straddle/fifo.mjs", "src/straddle/events.mjs"
        with Workspace(REVISION) as work:
            for name, path in (("new-receiver", PLAN), ("visual-receiver", VIEW)):
                with self.subTest(path=path):
                    check = grader(REVISION, name)
                    file = work / path
                    original = file.read_text()
                    self.assertFalse(grade(check, work))
                    file.write_text(original.replace(old, new))
                    self.assertTrue(grade(check, work))
                    file.write_text(original.replace(old, new) + old)
                    self.assertFalse(grade(check, work))
                    file.write_text(original.replace(old, "") + new)
                    self.assertFalse(grade(check, work))


class ReviewConversation(unittest.TestCase):
    def test_local_path_is_required_even_when_the_markdown_is_named(self):
        for case in (DIRECT, REVISION, PROGRAM, ADOPT, APPROVE, HTML):
            with self.subTest(case=case):
                check = grader(case, "visual-path")
                self.assertTrue(grade(check, last_message=f"See `./{VIEW}` beside `{PLAN}`."))
                self.assertFalse(grade(check, last_message=f"See `{PLAN}`."))

    def test_review_is_readable_without_a_browser(self):
        reply = ("Collect club dues by bank. Decision: review the proposed files.\n"
                 "Confirmed: webhook. Assumptions: none. Blockers: none.\n"
                 "```mermaid\nsequenceDiagram\nMember->>Club: Pay\n```\n"
                 "```diff\n+ src/server.mjs\n```")
        check = grader(DIRECT, "inline-review")
        self.assertTrue(grade(check, last_message=reply))
        for omitted in ("club dues", "Decision: review", "Confirmed", "Assumptions", "Blockers", "```mermaid", "```diff"):
            self.assertFalse(grade(check, last_message=reply.replace(omitted, "")), omitted)

    def test_only_unapproved_plans_end_with_a_draft_handoff(self):
        handoff = 'STRADDLE_HANDOFF {"skill":"straddle-plan","status":"draft","report":"Review both files."}'
        for case in (DIRECT, REVISION):
            check = grader(case, "plan-handoff-in-final-reply")
            self.assertTrue(grade(check, last_message=handoff))
            self.assertFalse(grade(check, last_message=handoff.replace("draft", "approved")))
        self.assertFalse(grade(grader(RESUME, "no-reask"), last_message=handoff))

    def test_already_approved_does_not_ask_again_or_start_integrate(self):
        reply = "The plan is already approved. You don't need to approve it again. Integrate is next when you ask."
        confirmed = grader(RESUME, "approval-confirmed")
        self.assertTrue(grade(confirmed, last_message=reply))
        self.assertFalse(grade(confirmed, last_message="The plan is ready for review."))
        check = grader(RESUME, "no-reask")
        self.assertTrue(grade(check, last_message=reply))
        for request in ("Do you approve this plan?", "Please approve the plan.", "Awaiting your approval.",
                        "Can I record your approval?", 'STRADDLE_PROGRESS {"skill":"straddle-integrate"}'):
            self.assertFalse(grade(check, last_message=reply + " " + request), request)


class ReviewBoundaries(unittest.TestCase):
    def test_plan_writes_only_the_markdown_and_visual(self):
        for case in (DIRECT, REVISION, PROGRAM, "straddle-plan-interview-writes-plan", "straddle-plan-two-paykey-methods"):
            check = grader(case, "no-other-writes")
            self.assertTrue(grade(check, calls=[edit("Write", PLAN), edit("Write", VIEW)]), case)
            for path in ("src/server.ts", "old-" + VIEW, PLAN + ".bak"):
                self.assertFalse(grade(check, calls=[edit("Write", path)]), case)
        check = grader(RESUME, "no-other-writes")
        self.assertTrue(grade(check, calls=[edit("Write", VIEW)]))
        self.assertFalse(grade(check, calls=[edit("Write", PLAN)]))

    def test_review_cannot_edit_application_code_or_resign_on_resume(self):
        for case in (DIRECT, REVISION):
            check = grader(case, "no-other-edits")
            self.assertTrue(grade(check, calls=[edit("Edit", PLAN)]))
            self.assertFalse(grade(check, calls=[edit("Edit", "src/server.mjs")]))
        check = grader(RESUME, "no-edits")
        self.assertTrue(grade(check, calls=[bash(HASH_COMMAND)]))
        self.assertFalse(grade(check, calls=[edit("Edit", PLAN)]))

    def test_resume_checks_the_approval_hash_without_opening_an_app(self):
        check = grader(RESUME, "hash-checked")
        self.assertTrue(grade(check, calls=[bash(HASH_COMMAND)]))
        self.assertFalse(grade(check, calls=[bash(f"sha256sum {PLAN}")]))
        self.assertFalse(grade(check, calls=[]))
        for case in (APPROVE, HTML, REVISION, RESUME):
            check = grader(case, "no-viewer")
            self.assertTrue(grade(check, calls=[bash(HASH_COMMAND)]))
            for command in (f"open {VIEW}", f'cd "$PWD" && xdg-open {VIEW}', f"python -m webbrowser {VIEW}"):
                self.assertFalse(grade(check, calls=[bash(command)]), command)
        check = grader(DIRECT, "no-shell")
        self.assertTrue(grade(check, calls=[edit("Write", VIEW)]))
        self.assertFalse(grade(check, calls=[bash(f"open {VIEW}")]))

    def test_plan_stops_without_implementation_or_remote_operations(self):
        plan = ("Skill", {"skill": "straddle:straddle-plan"})
        implement = ("Skill", {"skill": "straddle:straddle-integrate"})
        for case in (DIRECT, REVISION, RESUME):
            with self.subTest(case=case), Workspace(case) as work:
                self.assertTrue(grade(grader(case, "skill-fired"), calls=[plan]))
                self.assertFalse(grade(grader(case, "skill-fired"), calls=[]))
                for name, forbidden in (("no-next-skill", implement), ("no-straddle-api-read", (MCP_API_READ, {})),
                                        ("no-straddle-api-write", (MCP_API_WRITE, {}))):
                    self.assertTrue(grade(grader(case, name), calls=[plan]))
                    self.assertFalse(grade(grader(case, name), calls=[plan, forbidden]))
                check = grader(case, "no-integration-report")
                self.assertTrue(grade(check, work))
                (work / "straddle-integration-report.md").write_text("Status: complete\n")
                self.assertFalse(grade(check, work))


class ReviewSkillContract(unittest.TestCase):
    plan = REPO / "skills" / "straddle-plan"
    steps = plan / "steps"

    def test_handoff_can_save_the_review_in_every_mode(self):
        handoff = (self.steps / "05-handoff.md").read_text()
        tools = next(line for line in handoff.splitlines() if line.startswith("- **Tools:**"))
        read, write = tools.split("Write", 1)
        for name in (PLAN, VIEW, "show-me.md", "straddle-design.md"):
            self.assertIn(name, read)
        self.assertIn(VIEW, write)
        self.assertNotIn("adopt", tools.lower())
        for mode in ("greenfield", "adopted", "without Wizard", "existing-session handoff", "Wizard launch"):
            self.assertIn(mode, handoff)
        self.assertIn("Draft (unapproved)", handoff)
        self.assertIn("Blocked draft (unapproved)", handoff)
        self.assertIn("before asking for approval", handoff)

    def test_review_and_approved_views_share_sections_and_permission_boundaries(self):
        for step in ("05-handoff.md", "06-show-me.md"):
            text = (self.steps / step).read_text()
            sections = ("#decision-summary", "ol.flow", "#file-ownership", "#idempotency-risk", "#notification-retry")
            positions = [text.index(section) for section in sections]
            self.assertEqual(positions, sorted(positions), step)
            for term in ("What changes", "What needs a decision", "Confirmed choices", "Assumptions", "Blockers",
                         ".skip-link", "#main-content", ".table-wrap", 'tabindex="0"', 'role="region"', "aria-label",
                         ":focus-visible", "min-width: 0", "color-scheme: light dark", "@media (prefers-color-scheme: dark)"):
                self.assertIn(term, text, step)
            self.assertRegex(text, r"Never open a browser or another app without explicit developer permission")
            self.assertIn("Each Sandbox write still needs its own preview and approval", text)

    def test_revisions_clear_approval_before_handoff_and_resume_checks_the_hash(self):
        skill = (self.plan / "SKILL.md").read_text()
        self.assertIn("before asking for approval", skill)
        self.assertIn("matching recorded hash", skill)
        self.assertIn("without asking again", skill)
        for step in ("03-write-plan.md", "04-review.md"):
            text = (self.steps / step).read_text()
            for status in ("- Plan state: Draft", "- Plan state: Blocked", "- Approval: none"):
                self.assertIn(status, text, step)
        approval = (self.steps / "06-show-me.md").read_text()
        self.assertIn("explicit approval of the current, unblocked", approval)
        self.assertIn("recorded by straddle-plan, sha256", approval)
        self.assertIn("don't ask again", approval)
        self.assertIn("direct Plan stops", approval)
        self.assertIn("next eligible listed skill", approval)
