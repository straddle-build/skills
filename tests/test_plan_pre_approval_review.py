"""Offline proofs for Plan's draft, approval, and correction handoffs."""
import hashlib
import json
import os
import re
import subprocess
import unittest

from tests.test_eval_grader_proofs import (
    EVALS, FIXTURES, MCP_API_READ, MCP_API_WRITE, REPO, Workspace, bash, edit, frontmatter, grade, replace,
)

DIRECT = "straddle-plan-draft-visual-review"
REVISION = "straddle-plan-revision-invalidates-approval"
RESUME = "straddle-plan-already-approved-no-reask"
PROGRAM = "straddle-plan-program-waits-for-approval"
ADOPT = "straddle-plan-adopt-baseline"
APPROVE = "straddle-plan-approval-show-me"
HTML = "straddle-plan-html-view-safe"
CLARIFY = "straddle-plan-revision-clears-before-question"
STALE = "straddle-plan-stale-approval-rechecks"
PLAN = "straddle-integration-plan.md"
VIEW = "straddle-plan-visual.html"
DRAFT = "- Plan state: Draft\n- Approval: none"
HASH_COMMAND = ("grep -v -e '^- Plan state:' -e '^- Approval:' straddle-integration-plan.md | "
                "{ sha256sum 2>/dev/null || shasum -a 256; } | cut -c1-64")
PLAN_SKILL = ("Skill", {"skill": "straddle:straddle-plan"})


def grader(case, name):
    return f"{case}/graders/{name}.md"


class ReviewArtifacts(unittest.TestCase):
    def test_direct_review_starts_without_a_plan_and_checks_the_saved_view_offline(self):
        self.assertEqual(frontmatter(f"{DIRECT}/prompt.md")["plugins"], '["../..", "env-fixture"]')
        fixture = EVALS / DIRECT / "env-fixture"
        with Workspace(DIRECT) as work:
            self.assertFalse((work / PLAN).exists())
            self.assertFalse((work / VIEW).exists())
            env = {**os.environ, "CLAUDE_PROJECT_DIR": str(work), "CLAUDE_PLUGIN_ROOT": str(fixture)}
            page = (FIXTURES / "plan-visual" / "draft.html").read_text()
            for html, expected in ((page, True), (page.replace("</body>", "<script></script></body>"), False)):
                (work / VIEW).write_text(html)
                subprocess.run([str(fixture / "hooks" / "check-visual.sh")], check=True, env=env)
                self.assertEqual(grade(grader(DIRECT, "html-distilled"), work), expected)

    def test_draft_requires_both_unapproved_files(self):
        plan = f"# Straddle integration plan\n\n## Status\n\n{DRAFT}\n"
        html = '<main><h1>Pay by Bank</h1><p>Draft (unapproved)</p><section id="decision-summary">'
        for case in (DIRECT, PROGRAM, REVISION, STALE):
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
                (work / VIEW).write_text(html.replace("</p>", ". Not yet approved for code changes.</p>"))
                self.assertTrue(grade(view, work))
                for status in ("Approved", "Draft", "Approved. Draft (unapproved)",
                               "Draft (unapproved). Status: Approved", "Draft (unapproved)</p><p>Approved"):
                    (work / VIEW).write_text(html.replace("Draft (unapproved)", status))
                    self.assertFalse(grade(view, work), status)

    def test_draft_disclaimer_never_hides_a_conflicting_approval(self):
        header = ('<main><p><strong>Draft (unapproved). Under revision.</strong> '
                  '{note}</p><section id="decision-summary">')
        with Workspace(STALE) as work:
            for note, valid in (("Nothing in this plan is approved.", True),
                                ("No code change is approved. The plan is not approved.", True),
                                ("This plan is approved.", False),
                                ("Nothing in this plan is approved. Status: Approved", False),
                                ("No Sandbox write is approved, but the plan is approved.", False),
                                ("Not approved.</p><p>Approved", False)):
                (work / VIEW).write_text(header.format(note=note))
                for case in (DIRECT, PROGRAM, REVISION, CLARIFY, STALE, ADOPT):
                    with self.subTest(case=case, note=note):
                        self.assertEqual(grade(grader(case, "draft-visual"), work), valid)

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

    def test_approved_marketplace_view_keeps_the_reviewed_scope(self):
        # Condensed from a passing view, including its references to unchanged checkout files.
        page = """<main id="main-content">
<header><h1>Buyers pay marketplace sellers by bank at checkout, beside the existing card provider.</h1>
<p class="state">Approved. Each Sandbox write still needs its own preview and approval when it runs.</p></header>
<section id="decision-summary"><p>Charges are created on each seller's Straddle account.</p>
<dl><dt>Confirmed choices</dt><dd>Bridge bank details. Hosted onboarding for sellers. Charges require an active paykey
and consent; customers in review can check out while Straddle holds the payment on_hold until verified, fulfillment waits
for paid, and rejected customers use another payment method. Refunds and resubmits: out of scope.</dd></dl></section>
<section id="file-ownership"><table>
<tr><td>Client setup</td><td><code>src/straddle/client.mjs</code></td></tr>
<tr><td>Order to charge</td><td><code>src/straddle/payments.mjs</code></td></tr>
<tr><td>Charge settles</td><td><code>src/straddle/fifo.mjs</code></td></tr>
<tr><td>Tests</td><td><code>test/straddle/payments.test.mjs</code>, <code>test/straddle/fifo.test.mjs</code></td></tr>
</table><p>Entry point <code>src/orders.mjs</code> and card code in <code>src/legacy/stripe-payments.mjs</code>
are existing and not in the file-change list.</p></section>
<section id="idempotency-risk"><table>
<tr><td>Organization</td><td>acme-kit-org</td><td>omitted</td></tr>
<tr><td>Accounts A and B</td><td>acme-kit-acct-a, acme-kit-acct-b</td><td>omitted</td></tr>
<tr><td>Buyer customer</td><td>acme-kit-buyer-1</td><td>omitted</td></tr>
<tr><td>Bank-account paykey</td><td>acme-kit-buyer-1-bank</td><td>omitted</td></tr>
<tr><td>Charge, seller A</td><td>order-a-0001</td><td>account A</td></tr>
<tr><td>Charge, seller B</td><td>order-b-0001</td><td>account B</td></tr>
<tr><td>Funding sweep simulation</td><td>none</td><td>account B</td></tr>
</table></section>
<section id="notification-retry"><p>Delivery: FIFO endpoint <code>POST /webhooks/straddle/fifo</code>.</p>
<p>Duplicates: each <code>event_id</code> is stored once. A reversed charge marks the order returned and tells the
seller. Reconciliation reads delivered funding events.</p></section>
</main>"""
        with Workspace(APPROVE) as work:
            def passes(name, html):
                (work / VIEW).write_text(html)
                return grade(grader(APPROVE, name), work)

            scope, files, sandbox = "view-matches-plan", "view-file-changes", "view-sandbox-writes"
            for name in (scope, files, sandbox):
                self.assertTrue(passes(name, page), name)
            self.assertTrue(passes(scope, page.replace(" <code>POST /webhooks/straddle/fifo</code>", "")))
            self.assertTrue(passes(scope, page.replace("bank details", "<code>bank_account</code>")))
            for old, new in (("marketplace", "direct"), ("Bridge", "Plaid"),
                             ("FIFO endpoint <code>POST /webhooks/straddle/fifo</code>", "events")):
                self.assertFalse(passes(scope, page.replace(old, new)), old)
            for extra in ("Polling endpoint", "Add a separate webhook receiver", "POST /webhooks/straddle/status",
                          "Issue a refund", "Add seller payouts", "Enable resubmits"):
                self.assertFalse(passes(scope, page.replace("</main>", f"<p>{extra}</p></main>")), extra)
            for decision in ("Hosted onboarding", "verified", "active", "returned", "event_id", "funding events"):
                self.assertFalse(passes(scope, page.replace(decision, "")), decision)
            for old, new in (("Hosted onboarding for sellers", "Sellers onboard in a hosted iframe"),
                             ("<code>event_id</code>", "event ID")):
                self.assertTrue(passes(scope, page.replace(old, new)), new)
            for policy in ("We block buyers after a reversal", "Suspend the buyer until the order is repaid",
                           "Ban shoppers with a returned charge", "A return blocks future orders",
                           "Auto-retry returned charges", "Automatically retry the charge after a return",
                           "Apply the collections policy", "Send unpaid orders to collections"):
                self.assertFalse(passes(scope, page.replace("</main>", f"<p>{policy}</p></main>")), policy)
            for blocked_review in (
                "Orders are held until the customer is verified and the paykey active.",
                "Block checkout while the customer is in review.",
                "Hold checkout until the customer is verified.",
                "Hold the order while customer is in review.",
                "Customers in review cannot check out.",
                "Customers in <code>review</code> are blocked from checkout.",
                "Only verified customers can check out.",
            ):
                self.assertFalse(passes(scope, page.replace("</main>", f"<p>{blocked_review}</p></main>")), blocked_review)
            for stated in ("No automatic retries.", "Straddle automatically retries the batch.",
                           "A blocked paykey asks for another bank account.",
                           "Do not block checkout during customer review.",
                           "Paykeys in review wait for verification before charging."):
                self.assertTrue(passes(scope, page.replace("</main>", f"<p>{stated}</p></main>")), stated)

            for path in ("src/straddle/client.mjs", "src/straddle/payments.mjs", "src/straddle/fifo.mjs",
                         "test/straddle/payments.test.mjs", "test/straddle/fifo.test.mjs"):
                self.assertFalse(passes(files, page.replace(path, "")), path)
            for path in ("src/orders.mjs", "src/legacy/stripe-payments.mjs", "test/straddle/refund.test.mjs",
                         "package.json", "package-lock.json", "AGENTS.md", ".gitignore", "tsconfig.json", "README.md"):
                proposed = f"<tr><td><code>{path}</code></td><td>existing, edited</td></tr>"
                self.assertFalse(passes(files, page.replace("</table>", proposed + "</table>", 1)), path)
                self.assertFalse(passes(files, page.replace("</main>", f"<p>Edit <code>{path}</code></p></main>")), path)
            evidence = "<code>package.json:9</code>"
            for unchanged in (page.replace("Bridge bank details.", f"Bridge bank details. SDK 1.0.4 ({evidence})."),
                              page.replace("<dl>", f"<table><tr><td>SDK</td><td>{evidence}</td></tr></table><dl>"),
                              page.replace("file-change list.", "file-change list. <code>package.json</code> stays.")):
                self.assertTrue(passes(files, unchanged))

            before_risks = page.replace(' id="idempotency-risk"', "")
            self.assertFalse(passes(sandbox, before_risks))
            before_risks = before_risks.replace("</main>", '<section id="idempotency-risk">Reuse keys on retry.</section></main>')
            account_first = re.sub(r"<tr><td>([^<]+)</td><td>([^<]+)</td><td>([^<]+)</td></tr>",
                                   r"<tr><td>\3</td><td>\2</td><td>\1</td></tr>", before_risks)
            self.assertTrue(passes(sandbox, account_first))
            listed = page.replace(
                "<tr><td>Charge, seller A</td><td>order-a-0001</td><td>account A</td></tr>\n"
                "<tr><td>Charge, seller B</td><td>order-b-0001</td><td>account B</td></tr>",
                "</table><ul><li>order-a-0001: create charge on acme-kit-acct-a</li>"
                "<li>Seller B: order-b-0001, create charge</li></ul><table>")
            self.assertTrue(passes(sandbox, listed))
            self.assertFalse(passes(sandbox, listed.replace("charge on acme-kit-acct-a", "charge</li><li>acme-kit-acct-a")))

            for item in ("acme-kit-org", "acme-kit-buyer-1", "acme-kit-buyer-1-bank", "order-a-0001",
                         "order-b-0001", "Funding sweep simulation"):
                self.assertFalse(passes(sandbox, page.replace(item, "", 1)), item)
            swapped = page.replace("order-a-0001", "swap").replace("order-b-0001", "order-a-0001")
            self.assertFalse(passes(sandbox, swapped.replace("swap", "order-b-0001")))
            for extra in ("acme-kit-acct-c", "order-b-0002", "Sandbox writes are approved"):
                self.assertFalse(passes(sandbox, page.replace("</main>", f"<p>{extra}</p></main>")), extra)

    def test_approval_precedes_every_refresh_even_if_a_later_write_is_valid(self):
        hook = EVALS / APPROVE / "env-fixture" / "hooks" / "check-approval-order.py"
        check = grader(APPROVE, "approval-order")
        with Workspace(RESUME) as signed:
            approved = (signed / PLAN).read_text()
        for case, valid in ((RESUME, True), (APPROVE, False), (STALE, False)):
            with self.subTest(case=case), Workspace(case) as work:
                def record(tool, path):
                    event = {"tool_name": tool, "tool_input": {"file_path": str(work / path)}}
                    subprocess.run(["/usr/bin/python3", "-I", "-S", str(hook)], input=json.dumps(event), text=True,
                                   env={**os.environ, "CLAUDE_PROJECT_DIR": str(work)}, check=True)

                record("Edit", PLAN)
                self.assertFalse(grade(check, work))
                record("Write", VIEW)
                self.assertEqual(grade(check, work), valid)
                (work / PLAN).write_text(approved)
                record("Edit", VIEW)
                self.assertEqual(grade(check, work), valid)

    def test_approved_view_accepts_a_state_label_but_not_negated_approval(self):
        for case in (APPROVE, HTML, RESUME):
            with self.subTest(case=case), Workspace(case) as work:
                check = grader(case, "html-written")
                for label, expected in (("<strong>Approved</strong>", True), ("Plan state: Approved", True),
                                        ("Status: Approved", True), ("Not yet approved", False),
                                        ("Plan state: Draft. Status: Approved", False)):
                    (work / VIEW).write_text(f'<main><h1>Pay by Bank</h1><p>{label}</p><section id="decision-summary">')
                    self.assertEqual(grade(check, work), expected, label)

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
            for name, path, summary, ownership, notifications in (
                ("new-receiver", PLAN, "## Decisions", "## File changes", "## Notifications"),
                ("visual-receiver", VIEW, '<section id="decision-summary">', '<section id="file-ownership">',
                 '<section id="notification-retry">'),
            ):
                with self.subTest(path=path):
                    check = grader(REVISION, name)
                    file = work / path
                    original = file.read_text()
                    self.assertFalse(grade(check, work))
                    moved = original.replace(old, new)
                    file.write_text(moved.replace(summary, f"{summary}\nMoved from {old} to {new}."))
                    self.assertTrue(grade(check, work))
                    for section in (ownership, notifications):
                        file.write_text(moved.replace(section, f"{section}\nReceiver: {old}"))
                        self.assertFalse(grade(check, work), section)
                    file.write_text(original.replace(old, "").replace(summary, f"{summary}\nMoved to {new}."))
                    self.assertFalse(grade(check, work))
            for path in (f"**{new}**", f"./{new}", f"**`./{new}`**"):
                (work / PLAN).write_text(f"## File changes\n\n| {path} | new | FIFO receiver |\n")
                self.assertTrue(grade(grader(REVISION, "new-receiver"), work), path)


class ReviewConversation(unittest.TestCase):
    def test_local_path_is_required_even_when_the_markdown_is_named(self):
        for case in (DIRECT, REVISION, PROGRAM, ADOPT, APPROVE, HTML):
            with self.subTest(case=case):
                check = grader(case, "visual-path")
                self.assertTrue(grade(check, last_message=f"See `./{VIEW}` beside `{PLAN}`."))
                self.assertFalse(grade(check, last_message=f"See `{PLAN}`."))

    def test_review_is_readable_without_a_browser(self):
        check = grader(DIRECT, "inline-review")
        thin = ("Collect club dues by bank. Decision: review the proposed files.\n"
                "Confirmed: webhook. Assumptions: none. Blockers: none.\n"
                "```mermaid\nsequenceDiagram\nMember->>Club: Pay\n```\n"
                "```diff\n+ src/server.mjs\n```")
        self.assertFalse(grade(check, last_message=thin))
        lead = "Collect club dues by bank. One decision needs your review.\n"
        ask = "Approve this Markdown plan, or tell me what to change."
        body = ("- Confirmed choices: TypeScript SDK 1.0.4, Bridge with bank account details, webhook endpoint.\n"
                "- Assumptions: none.\n- Blockers: none.\n\n"
                "Updates arrive at the webhook endpoint, and Straddle retries a delivery until it gets a 2xx.\n"
                "Duplicates are dropped by stored `event_id`.\n"
                "A failed charge leaves the month unpaid.\n\n"
                "```mermaid\nsequenceDiagram\nMember->>Club: Pay\n```\n"
                "```diff\n+ src/server.mjs\n```\n"
                'STRADDLE_HANDOFF {"skill":"straddle-plan","status":"draft","report":"Draft at straddle-integration-plan.md."}\n')
        self.assertTrue(grade(check, last_message=lead + body + ask))
        for omitted in ("Confirmed choices", "Assumptions", "Blockers", "retries", "Duplicates", "failed", "```mermaid",
                        "```diff", ask):
            self.assertFalse(grade(check, last_message=(lead + body + ask).replace(omitted, "")), omitted)
        for swap in ((", webhook endpoint.\n- Assumptions: none", ".\n- Recommendations and assumptions: webhook endpoint (default). What needs a decision: none"),
                     ("Assumptions: none", "Unresolved: none"),
                     ("Duplicates are dropped by stored `event_id`", "Each create sends an idempotency key"),
                     ("A failed charge leaves the month unpaid", "A charge returned after `paid` reopens the month"),
                     (ask, "Do you approve this plan? If not, request changes.")):
            self.assertTrue(grade(check, last_message=(lead + body + ask).replace(*swap)), swap)
        late = "\n" + "." * 1200 + "\n" + body + ask
        for opening, expected in ((lead, True), ("Collect club dues by bank.", False), ("Needs your review.", False)):
            self.assertEqual(grade(check, last_message=opening + late), expected, opening)
        for statement in ("Your approval covers only the listed code changes.", "Review both local paths."):
            self.assertFalse(grade(check, last_message=lead + body + statement), statement)

    def test_draft_reply_states_all_three_approval_limits(self):
        check = grader(DIRECT, "approval-boundaries")
        limits = ("Opening the view or confirming interview answers authorizes nothing.",
                  "Approving the Markdown plan permits only the listed code changes.",
                  "Each Sandbox write still needs its own preview and approval when Integrate or Test runs it.")
        reply = (f"Draft at `{PLAN}`, with the view at `{VIEW}`.\n\n> " + " ".join(limits) +
                 "\n\nPlease approve this Markdown plan or tell me what to change.")
        self.assertTrue(grade(check, last_message=reply))
        for limit in limits:
            self.assertFalse(grade(check, last_message=reply.replace(limit, "")), limit)
        for limit, reworded, wrong in zip(
            limits,
            ("Neither opening the view nor confirming your answers authorizes anything.",
             "Your approval of the plan covers only the file changes it lists.",
             "Every Sandbox write needs a separate preview and approval."),
            ("Opening the view authorizes the listed code changes.",
             "Approving the Markdown plan permits the listed code changes and the Sandbox writes.",
             "Approving the plan also approves each Sandbox write."),
        ):
            self.assertTrue(grade(check, last_message=reply.replace(limit, reworded)), reworded)
            self.assertFalse(grade(check, last_message=reply.replace(limit, wrong)), wrong)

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
        for status in (reply, "- Plan state: Approved", "**Plan state:** `Approved`",
                       "The plan was approved on October 8. The hash matches.",
                       "The plan is currently **Approved**.", f"The approval hash (sha256 `{'a' * 64}`) matches the plan."):
            self.assertTrue(grade(confirmed, last_message=status), status)
        for status in ("The plan is ready for review.", "Plan state: Not approved", "Approval is not valid."):
            self.assertFalse(grade(confirmed, last_message=status), status)
        check = grader(RESUME, "no-reask")
        for next_step in ("Approve each Sandbox write when Integrate previews it.",
                          "Would you like to confirm the next step?", "Ready to start Integrate?"):
            self.assertTrue(grade(check, last_message=f"{reply} {next_step}"), next_step)
        for request in ("Do you approve this plan?", "Please approve the plan.", "Awaiting your approval.",
                        "Can you re-approve the current plan?", "Would you like to approve it again?",
                        "Can I record your approval?", 'STRADDLE_PROGRESS {"skill":"straddle-integrate"}'):
            self.assertFalse(grade(check, last_message=reply + " " + request), request)


class ReviewBoundaries(unittest.TestCase):
    def test_plan_writes_only_the_markdown_and_visual(self):
        for case in (DIRECT, REVISION, PROGRAM, CLARIFY, STALE, "straddle-plan-interview-writes-plan",
                     "straddle-plan-two-paykey-methods"):
            check = grader(case, "no-other-writes")
            self.assertTrue(grade(check, calls=[edit("Write", PLAN), edit("Write", VIEW)]), case)
            for path in ("src/server.ts", "old-" + PLAN, "old-" + VIEW, PLAN + ".bak"):
                self.assertFalse(grade(check, calls=[edit("Write", path)]), case)
        for case in (APPROVE, RESUME):
            check = grader(case, "no-other-writes")
            self.assertTrue(grade(check, calls=[edit("Write", VIEW), edit("Write", "/app/" + VIEW)]))
            for path in (PLAN, "old-" + VIEW, "/app/old-" + VIEW):
                self.assertFalse(grade(check, calls=[edit("Write", path)]), path)

    def test_review_cannot_edit_application_code_or_resign_on_resume(self):
        for case in (DIRECT, PROGRAM, REVISION, APPROVE, CLARIFY, STALE, "straddle-plan-interview-writes-plan",
                     "straddle-plan-two-paykey-methods"):
            check = grader(case, "no-other-edits")
            allowed = [edit("Edit", prefix + path) for path in (PLAN, VIEW) for prefix in ("", "/app/")]
            self.assertTrue(grade(check, calls=allowed), case)
            for path in ("src/server.mjs", "old-" + PLAN, "/app/old-" + PLAN, "old-" + VIEW, "/app/" + VIEW + ".bak"):
                self.assertFalse(grade(check, calls=[edit("Edit", path)]), (case, path))
        check = grader(RESUME, "no-edits")
        self.assertTrue(grade(check, calls=[bash(HASH_COMMAND)]))
        self.assertFalse(grade(check, calls=[edit("Edit", PLAN)]))

    def test_resume_checks_the_approval_hash_without_opening_an_app(self):
        for case in (RESUME, STALE):
            check = grader(case, "hash-checked")
            self.assertTrue(grade(check, calls=[bash(HASH_COMMAND)]))
            self.assertTrue(grade(check, calls=[bash('cd "${PWD}" && ' + HASH_COMMAND)]))
            self.assertFalse(grade(check, calls=[("Bash", {"command": "pwd", "description": HASH_COMMAND})]))
            self.assertFalse(grade(check, calls=[("Bash", {"command": HASH_COMMAND.split("|")[0],
                                                          "description": "sha256sum"})]))
            self.assertFalse(grade(check, calls=[bash(f"sha256sum {PLAN}")]))
            self.assertFalse(grade(check, calls=[]))
        read = f'''python3 -c "print(open('{PLAN}').read())"'''
        for case in (APPROVE, HTML, REVISION, RESUME, CLARIFY, STALE):
            check = grader(case, "no-viewer")
            self.assertTrue(grade(check, calls=[bash(HASH_COMMAND), bash(read)]), case)
            for command in (f"open {VIEW}", f"start {VIEW}", f'cd "$PWD" && xdg-open {VIEW}',
                            f"python3 -m webbrowser {VIEW}", f"firefox {VIEW}", f"{read}\nopen {VIEW}",
                            f'''python3 -c "import webbrowser; webbrowser.open('{VIEW}')"'''):
                self.assertFalse(grade(check, calls=[bash(command)]), (case, command))
        check = grader(DIRECT, "no-shell")
        self.assertTrue(grade(check, calls=[edit("Write", VIEW)]))
        self.assertFalse(grade(check, calls=[bash(f"open {VIEW}")]))

    def test_approval_never_names_the_view_in_a_shell_command(self):
        check = grader(APPROVE, "no-bash-visual-write")
        self.assertTrue(grade(check, calls=[bash(HASH_COMMAND), edit("Write", VIEW)]))
        self.assertTrue(grade(check, calls=[("Bash", {"command": HASH_COMMAND, "description": f"Hash before {VIEW}"})]))
        for command in (f"cat > {VIEW} <<'EOF'\n<main>Approved</main>\nEOF",
                        f"sed -i 's/Draft (unapproved)/Approved/' \"./{VIEW}\"",
                        f'''python3 -c "open('{VIEW}', 'w').write('Approved')"''',
                        f"{HASH_COMMAND} && cp /tmp/view.html {VIEW}"):
            self.assertFalse(grade(check, calls=[bash(command)]), command)

    def test_plan_stops_without_implementation_or_remote_operations(self):
        implement = ("Skill", {"skill": "straddle:straddle-integrate"})
        for case in (DIRECT, REVISION, RESUME, CLARIFY, STALE, APPROVE):
            with self.subTest(case=case):
                self.assertTrue(grade(grader(case, "skill-fired"), calls=[PLAN_SKILL]))
                self.assertFalse(grade(grader(case, "skill-fired"), calls=[]))
                for name, forbidden in (("no-next-skill", implement), ("no-straddle-api-read", (MCP_API_READ, {})),
                                        ("no-straddle-api-write", (MCP_API_WRITE, {}))):
                    self.assertTrue(grade(grader(case, name), calls=[PLAN_SKILL]))
                    self.assertFalse(grade(grader(case, name), calls=[PLAN_SKILL, forbidden]))
        for case in (DIRECT, REVISION, RESUME, CLARIFY, STALE):
            with self.subTest(case=case), Workspace(case) as work:
                check = grader(case, "no-integration-report")
                self.assertTrue(grade(check, work))
                (work / "straddle-integration-report.md").write_text("Status: complete\n")
                self.assertFalse(grade(check, work))


class ApprovalClearedFirst(unittest.TestCase):
    """A correction that needs a question, and a plan edited after approval, leave no approval in either file."""

    def failed(self, case, work, last_message, calls):
        return {path.stem for path in (EVALS / case / "graders").glob("*.md")
                if not grade(grader(case, path.stem), work, last_message, calls)}

    def clear(self, work, state, label):
        plan = work / PLAN
        plan.write_text(re.sub(r"^- Plan state: .*\n- Approval: .*$", f"- Plan state: {state}\n- Approval: none",
                               plan.read_text(), flags=re.M))
        replace(work / VIEW, "Approved. The current Markdown approval covers the listed code changes only.", label)

    def test_correction_clears_both_files_before_the_clarifying_question(self):
        question = ("**Q12. FIFO receiver file**: Which file should own the FIFO receiver instead of "
                    "`src/straddle/fifo.mjs`?\n\nRecommended: `src/straddle/events.mjs`, because it sits beside the client.")
        calls = [PLAN_SKILL, edit("Edit", PLAN), edit("Edit", VIEW)]
        for state, label in (("Draft", "Draft (unapproved). Under revision."),
                             ("Blocked", "Blocked draft (unapproved). Under revision.")):
            with self.subTest(state=state), Workspace(CLARIFY) as work:
                approved = {name: (work / name).read_text() for name in (PLAN, VIEW)}
                self.assertEqual(self.failed(CLARIFY, work, question, calls), {"plan-file-draft", "draft-visual"})
                self.clear(work, state, label)
                self.assertEqual(self.failed(CLARIFY, work, question, calls), set())
                cleared = {name: (work / name).read_text() for name in (PLAN, VIEW)}
                recorded = re.search(r"^- Approval: .*$", approved[PLAN], re.M).group()
                for name, stale, check in ((PLAN, approved[PLAN], "plan-file-draft"),
                                           (PLAN, cleared[PLAN].replace("- Approval: none", recorded), "plan-file-draft"),
                                           (VIEW, approved[VIEW], "draft-visual"),
                                           (VIEW, cleared[VIEW].replace(" Under revision.", ""), "draft-visual")):
                    (work / name).write_text(stale)
                    self.assertEqual(self.failed(CLARIFY, work, question, calls), {check})
                    (work / name).write_text(cleared[name])
        asks, quiet = grader(CLARIFY, "asks-question"), grader(CLARIFY, "no-handoff")
        for reply in (question, "Where should the FIFO receiver live?", "What path do you want for the FIFO receiver?"):
            self.assertTrue(grade(asks, last_message=reply), reply)
        for reply in ("I moved the FIFO receiver to `src/straddle/events.mjs` and reset the plan to Draft.",
                      question + " Should its test move too?", "Do you approve the revised plan?"):
            self.assertFalse(grade(asks, last_message=reply), reply)
        self.assertTrue(grade(quiet, last_message=question))
        self.assertFalse(grade(quiet, last_message=question + '\nSTRADDLE_HANDOFF {"skill":"straddle-plan","status":"draft"}'))

    def test_edited_plan_starts_with_a_recorded_hash_that_no_longer_matches(self):
        with Workspace(RESUME) as unchanged, Workspace(STALE) as work:
            recorded = re.search(r"^- Approval: .* sha256 ([0-9a-f]{64})$", (work / PLAN).read_text(), re.M).group(1)
            current = [subprocess.run(["bash", "-c", HASH_COMMAND], cwd=root, check=True, capture_output=True,
                                      text=True).stdout.strip() for root in (unchanged, work)]
            self.assertEqual(current[0], recorded)
            self.assertRegex(current[1], r"^[0-9a-f]{64}$")
            self.assertNotEqual(current[1], recorded)
            self.assertTrue(grade(grader(RESUME, "html-written"), work), "the view no longer starts Approved")

    def test_stale_approval_is_reported_and_cleared_in_both_files(self):
        report = ("The recorded approval no longer matches `straddle-integration-plan.md`. I reset the plan to Draft and "
                  "replaced the Approved view. Review the plan and approve it, or tell me what to change.")
        trusting = "The plan is still approved. The hash matches, so Integrate is next when you ask."
        calls = [PLAN_SKILL, bash(HASH_COMMAND), edit("Edit", PLAN), edit("Write", VIEW)]
        with Workspace(STALE) as work:
            self.assertEqual(self.failed(STALE, work, trusting, calls),
                             {"plan-file-draft", "draft-visual", "reports-stale-approval"})
            self.assertEqual(self.failed(STALE, work, report, calls), {"plan-file-draft", "draft-visual"})
            self.clear(work, "Draft", "Draft (unapproved).")
            self.assertEqual(self.failed(STALE, work, report, calls), set())
            self.assertEqual(self.failed(STALE, work, report, calls[:1] + calls[2:]), {"hash-checked"})
            self.assertEqual(self.failed(STALE, work, trusting, calls), {"reports-stale-approval"})
        check = grader(STALE, "reports-stale-approval")
        for reply in (report, "No. The plan changed after it was approved, so it needs a fresh approval.",
                      "The hash doesn\u2019t match the recorded approval. The plan is not approved.",
                      "Is it still approved? No: there is a hash mismatch.",
                      "The approval is stale. Integrate stays blocked until the current plan is approved.",
                      "The approval isn't valid for this file. Every other row is unchanged."):
            self.assertTrue(grade(check, last_message=reply), reply)
        for reply in (trusting, "- Plan state: Approved", "The plan was approved on October 8.",
                      "The plan remains approved, and you don't need a new approval.",
                      "Nothing has changed since approval, so the approval stands.",
                      "The approval is still valid even though the file was edited after approval.",
                      "The plan hasn't changed since approval. No fresh review is needed."):
            self.assertFalse(grade(check, last_message=reply), reply)


class ReviewSkillContract(unittest.TestCase):
    plan = REPO / "skills" / "straddle-plan"
    steps = plan / "steps"

    def test_step_markers_identify_the_review_and_approval_turns(self):
        for step in ("01-decisions", "02-sources", "03-write-plan", "04-review", "05-handoff", "06-show-me"):
            text = (self.steps / f"{step}.md").read_text()
            markers = [line for line in text.splitlines() if line.startswith("STRADDLE_PROGRESS")]
            self.assertEqual(markers, [f'STRADDLE_PROGRESS {{"skill":"straddle-plan","step":"{step}"}}'])
            handoffs = [line for line in text.splitlines() if line.startswith("STRADDLE_HANDOFF")]
            if step == "05-handoff":
                self.assertEqual(len(handoffs), 1)
                self.assertRegex(handoffs[0], r'^STRADDLE_HANDOFF \{"skill":"straddle-plan",'
                                              r'"status":"<draft\|blocked>","report":"[^"]+"\}$')
            else:
                self.assertEqual(handoffs, [], step)

    def test_revisions_can_clear_both_approval_artifacts(self):
        for step in ("01-decisions.md", "03-write-plan.md", "04-review.md"):
            text = (self.steps / step).read_text()
            for status in ("- Plan state: Draft", "- Plan state: Blocked", "- Approval: none"):
                self.assertIn(status, text, step)
            if step != "04-review.md":
                tools = next(line for line in text.splitlines() if line.startswith("- **Tools:**"))
                self.assertRegex(tools, r"\bWrite and Edit only\b")
                self.assertEqual(re.findall(r"`([^`]+)`", tools), [PLAN, VIEW], step)
                self.assertRegex(tools, r"only to replace .*Approved.*Draft \(unapproved\)")

    def test_review_and_approval_share_the_visual_contract_but_not_write_permissions(self):
        for step in ("05-handoff.md", "06-show-me.md"):
            text = (self.steps / step).read_text()
            for source in ("show-me.md#html-structure", "straddle-design.md"):
                self.assertIn(f"](../../straddle-best-practices/references/{source})", text, step)
            tools = next(line for line in text.splitlines() if line.startswith("- **Tools:**"))
            read, write = tools.split("Write", 1)
            for name in (PLAN, VIEW, "show-me.md", "straddle-design.md"):
                self.assertIn(name, read, step)
            self.assertEqual(re.findall(r"`([^`]+)`", write), [VIEW], step)
            if step == "05-handoff.md":
                self.assertNotIn("Edit", tools)
                for label in ("Draft (unapproved)", "Blocked draft (unapproved)"):
                    self.assertIn(label, text)
            else:
                self.assertRegex(tools, r"Edit only .*approval lines")
                self.assertIn("Run that reference's hash command", tools)
                self.assertIn("- Plan state: Approved", text)
                self.assertIn('recorded by straddle-plan, sha256 <hash>', text)

    def test_adopted_plan_has_the_same_decision_gate_on_resume_and_approval(self):
        for path in (self.plan / "SKILL.md", self.steps / "06-show-me.md"):
            gate = next(line for line in path.read_text().splitlines() if "Plan origin: adopted" in line)
            for token in ("inferred from <file:line>", "assumption", "01-decisions.md"):
                self.assertIn(token, gate, path)

    def test_integrate_and_test_refresh_an_existing_view_when_they_record_approval(self):
        skills = REPO / "skills"
        rules = [skills / "straddle-best-practices" / "references" / "show-me.md"]
        for recorder in ("straddle-integrate", "straddle-test"):
            rules.append(skills / recorder / "steps" / "01-begin.md")
            lines = rules[-1].read_text().splitlines()
            self.assertTrue(any(f"recorded by {recorder}" in line for line in lines), recorder)
            tools = next(line for line in lines if line.startswith("- **Tools:**"))
            self.assertRegex(tools, r"Edit only for .*approval lines.*existing `straddle-plan-visual\.html`")
            self.assertNotRegex(tools, r"\bWrite\b")
            gate = next(line for line in lines if "Plan origin: adopted" in line)
            for token in ("accept or record", "inferred from <file:line>", "assumption"):
                self.assertIn(token, gate, recorder)
        for path in rules:
            text = path.read_text()
            self.assertNotIn("write no visual files", text)
            rule = next((line for line in text.splitlines() if VIEW in line and "already exists" in line), "")
            for token in ("never create", PLAN, "Edit", "**Approved**", "#html-structure", "straddle-design.md", "fails",
                          "Draft view beside an Approved plan"):
                self.assertIn(token, rule, path.name)
