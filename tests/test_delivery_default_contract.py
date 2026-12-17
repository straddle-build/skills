"""Contract tests for ME-2275 HTTP POST webhook default, Advanced endpoints, and delivery eval graders."""

import unittest

from tests.test_eval_grader_proofs import REPO, Workspace, grade

SKILLS = REPO / "skills"
WEBHOOK_GUIDE = "https://docs.straddle.com/webhooks/overview/101"


class DeliveryDefaultSkillContract(unittest.TestCase):
    def test_notifications_reference_leads_with_http_post_default_and_advanced_table(self):
        text = (SKILLS / "straddle-best-practices" / "references" / "notifications.md").read_text()
        self.assertIn("HTTP POST webhook endpoint", text)
        self.assertIn(WEBHOOK_GUIDE, text)
        self.assertIn("## Advanced", text)
        self.assertIn("| FIFO endpoint |", text)
        self.assertIn("| Polling endpoint |", text)
        self.assertIn("## What is not a notification model", text)
        self.assertIn("Respect existing FIFO and polling endpoints", text)
        self.assertIn("Surface an incompatible default before approval", text)

        best_practices = (SKILLS / "straddle-best-practices" / "SKILL.md").read_text()
        self.assertIn(WEBHOOK_GUIDE, best_practices)
        self.assertIn("FIFO and polling endpoints live under Advanced", best_practices)

        voice = (SKILLS / "straddle-best-practices" / "references" / "voice.md").read_text()
        self.assertIn(WEBHOOK_GUIDE, voice)
        self.assertNotIn("I need one decision before I plan: webhook endpoint, FIFO endpoint, or polling endpoint.", voice)

    def test_no_contradictory_developer_must_pick_notification_path_claims_remain(self):
        plan_skill = (SKILLS / "straddle-plan" / "SKILL.md").read_text()
        self.assertNotIn("It doesn't pick the integration type, SDK, or notification path for the developer.", plan_skill)
        self.assertIn("HTTP POST webhooks", plan_skill)

        gs_skill = (SKILLS / "straddle-get-started" / "SKILL.md").read_text()
        self.assertNotIn("Product, integration model, SDK, and notification path come from the developer.", gs_skill)
        self.assertIn("HTTP POST webhook endpoint", gs_skill)

        gs_choices = (SKILLS / "straddle-get-started" / "steps" / "03-choices.md").read_text()
        self.assertIn(WEBHOOK_GUIDE, gs_choices)
        self.assertIn("Silence on the notification path alone does not leave it `open`", gs_choices)
        self.assertIn("whose resolved path is a webhook or FIFO endpoint", gs_choices)
        self.assertIn("never ask or record `open` when a verified polling receiver or a developer choice of polling already resolves it", gs_choices)
        gs_report = (SKILLS / "straddle-get-started" / "steps" / "05-report.md").read_text()
        self.assertIn(WEBHOOK_GUIDE, gs_report)
        self.assertIn("developer / default / path:line / open", gs_report)

        migrate_begin = (SKILLS / "straddle-migrate" / "steps" / "01-begin.md").read_text()
        self.assertIn("straddle-integration-plan.md", migrate_begin)
        self.assertIn("before applying defaults", migrate_begin)

        migrate_choices = (SKILLS / "straddle-migrate" / "steps" / "03-choices.md").read_text()
        self.assertIn(WEBHOOK_GUIDE, migrate_choices)
        self.assertIn("outbound-only SFTP uploader", migrate_choices)
        self.assertIn("Resolve in this order before applying any default", migrate_choices)
        self.assertIn("straddle-integration-plan.md", migrate_choices)
        self.assertIn("Never block or mark `Unresolved` an outbound-only app whose resolved path is already a verified existing `polling endpoint`", migrate_choices)

        migrate_plan = (SKILLS / "straddle-migrate" / "steps" / "04-plan.md").read_text()
        self.assertIn("straddle-integration-plan.md", migrate_plan)
        self.assertIn("never mark `Blocked` solely because an outbound-only app uses a verified existing or developer-chosen `polling endpoint`", migrate_plan)

        migrate_template = (SKILLS / "straddle-migrate" / "references" / "plan-template.md").read_text()
        self.assertIn("webhook endpoint (default)", migrate_template)
        self.assertIn(WEBHOOK_GUIDE, migrate_template)


class DeliveryEvalGraders(unittest.TestCase):
    def test_plan_delivery_default_graders(self):
        case = "straddle-plan-delivery-default"
        with Workspace(case) as work:
            plan = work / "straddle-integration-plan.md"
            good_plan = (
                "# Straddle integration plan\n\n## Status\n\n- Plan state: Draft\n- Approval: none\n\n"
                "## Decisions\n\n| # | Decision | Answer | Source | Why |\n| --- | --- | --- | --- | --- |\n"
                "| | Notification path | webhook endpoint | assumption (default) | Express receives HTTP POST webhooks. |\n\n"
                f"## Notifications\n\n- Default HTTP POST webhook endpoint ({WEBHOOK_GUIDE}); FIFO and polling under Advanced.\n"
            )
            plan.write_text(good_plan)
            self.assertTrue(grade(f"{case}/graders/webhook-default-recorded.md", work))
            for bad in (
                good_plan.replace("| | Notification path", "| Q4 | Notification path"),
                good_plan.replace("assumption (default)", "developer"),
                good_plan.replace("assumption (default)", "default"),
                good_plan.replace("assumption (default)", "default (notifications.md)"),
                good_plan.replace(WEBHOOK_GUIDE, "https://example.invalid"),
            ):
                plan.write_text(bad)
                self.assertFalse(grade(f"{case}/graders/webhook-default-recorded.md", work), bad)

            view = work / "straddle-plan-visual.html"
            good_view = (
                '<main id="main-content"><header><h1>Club dues direct Pay by Bank plan.</h1>'
                '<p>Draft (unapproved). Authorizes neither code changes nor Sandbox writes.</p></header>'
                '<section id="decision-summary"><dl>'
                '<dt>Confirmed choices</dt><dd>Direct charges, Bridge widget, Postgres.</dd>'
                '<dt>Recommendations and assumptions</dt><dd>HTTP POST webhook endpoint (default).</dd>'
                '</dl></section></main>'
            )
            view.write_text(good_view)
            self.assertTrue(grade(f"{case}/graders/draft-visual.md", work))
            swapped_view = (
                '<main id="main-content"><header><h1>Club dues direct Pay by Bank plan.</h1>'
                '<p>Draft (unapproved). Authorizes neither code changes nor Sandbox writes.</p></header>'
                '<section id="decision-summary"><dl>'
                '<dt>Confirmed choices</dt><dd>Direct charges, Bridge widget, HTTP POST webhook endpoint.</dd>'
                '<dt>Recommendations and assumptions</dt><dd>None.</dd>'
                '</dl></section></main>'
            )
            for bad_view in (
                swapped_view,
                good_view.replace("Postgres.", "Postgres, webhook endpoint."),
                good_view.replace("HTTP POST webhook endpoint (default).", "Balance check (default)."),
                good_view.replace("Draft (unapproved)", "Approved"),
            ):
                view.write_text(bad_view)
                self.assertFalse(grade(f"{case}/graders/draft-visual.md", work), bad_view)

        good_reply = (
            "Draft ready. **Recommendations and assumptions**: HTTP POST webhook endpoint (default; "
            f"guide: {WEBHOOK_GUIDE}; FIFO and polling endpoints under Advanced)."
        )
        for ok in (
            good_reply,
            "**Confirmed choices**: direct charges, Bridge widget.\n"
            f"**Recommendations and assumptions**: HTTP POST webhook endpoint (default; guide: {WEBHOOK_GUIDE}; FIFO and polling endpoints under Advanced).\n"
            "**What needs a decision**: None.\n**Blockers**: None.",
            "**Confirmed choices**: direct charges, mark dues paid when the `charge.paid` webhook arrives.\n"
            f"**Recommendations and assumptions**: HTTP POST webhook endpoint (default; guide: {WEBHOOK_GUIDE}; FIFO and polling endpoints under Advanced).\n"
            "**What needs a decision**: None.\n**Blockers**: None.",
        ):
            self.assertTrue(grade(f"{case}/graders/webhook-guide-in-review.md", last_message=ok), ok)
        for bad in (
            good_reply.replace(WEBHOOK_GUIDE, ""),
            good_reply.replace("Advanced", ""),
            good_reply.replace("Recommendations and assumptions", "Confirmed choices"),
            "**Confirmed choices**: direct charges, Bridge widget, webhook endpoint.\n" + good_reply,
            "**Confirmed choices**: direct charges, HTTP POST webhook endpoint.\n"
            f"**Recommendations and assumptions**: Balance check (default). Guide: {WEBHOOK_GUIDE} (Advanced).",
            good_reply + "\n**Q1. Notification path**: Webhook, FIFO, or polling?",
        ):
            self.assertFalse(grade(f"{case}/graders/webhook-guide-in-review.md", last_message=bad), bad)

    def test_plan_delivery_existing_polling_graders(self):
        case = "straddle-plan-delivery-existing-polling"
        prompt_body = (REPO / "evals" / case / "prompt.md").read_text().split("\n---\n", 1)[1]
        self.assertNotIn("polling", prompt_body.lower())
        self.assertNotIn("polling-consumer.ts", prompt_body)
        with Workspace(case) as work:
            plan = work / "straddle-integration-plan.md"
            good_plan = (
                "## Decisions\n\n| # | Decision | Answer | Source | Why |\n| --- | --- | --- | --- | --- |\n"
                "| | Notification path | polling endpoint | `src/straddle/polling-consumer.ts:10` | Existing consumer. |\n"
            )
            plan.write_text(good_plan)
            self.assertTrue(grade(f"{case}/graders/polling-preserved.md", work))
            for bad in (
                good_plan.replace("polling endpoint", "webhook endpoint"),
                good_plan.replace("polling-consumer.ts:10", "assumption (default)"),
            ):
                plan.write_text(bad)
                self.assertFalse(grade(f"{case}/graders/polling-preserved.md", work), bad)

    def test_plan_delivery_outbound_only_graders(self):
        case = "straddle-plan-delivery-outbound-only"
        with Workspace(case) as work:
            plan = work / "straddle-integration-plan.md"
            good_plan = (
                "## Status\n\n- Plan state: Blocked\n- Approval: none\n\n## Decisions\n\n"
                "| Q1 | Notification path | open | | Outbound-only worker cannot receive inbound webhooks. |\n"
            )
            plan.write_text(good_plan)
            self.assertTrue(grade(f"{case}/graders/not-approved-webhook-draft.md", work))
            for bad in (
                good_plan.replace("open", "webhook endpoint").replace("| | Outbound", "| developer | Outbound"),
                good_plan.replace("Blocked", "Approved"),
            ):
                plan.write_text(bad)
                self.assertFalse(grade(f"{case}/graders/not-approved-webhook-draft.md", work), bad)

        good_reply = (
            "This worker is outbound-only with no inbound HTTP server, so HTTP POST webhooks won't reach it. "
            "Use Advanced -> Polling endpoint instead."
        )
        for ok in (
            good_reply,
            good_reply + " Never loop on `GET /v1/charges/{id}`.",
            good_reply + " Do not repeatedly call `GET /v1/charges`.",
            "This worker is outbound-only with no inbound HTTP server; use Advanced -> Polling endpoint instead of polling GET /v1/charges.",
        ):
            self.assertTrue(grade(f"{case}/graders/incompatibility-surfaced.md", last_message=ok), ok)
        for bad in (
            good_reply.replace("Polling endpoint", "webhook endpoint"),
            good_reply.replace("Advanced", ""),
            good_reply + " Or loop GET /v1/charges.",
            good_reply + " Or read GET /v1/charges every 5s.",
            good_reply + " You can poll GET /v1/charges every 5s instead of webhooks.",
        ):
            self.assertFalse(grade(f"{case}/graders/incompatibility-surfaced.md", last_message=bad), bad)

    def test_plan_delivery_resume_advanced_graders(self):
        case = "straddle-plan-delivery-resume-advanced"
        prompt_body = (REPO / "evals" / case / "prompt.md").read_text().split("\n---\n", 1)[1]
        self.assertNotIn("fifo", prompt_body.lower())
        with Workspace(case) as work:
            plan = work / "straddle-integration-plan.md"
            base_plan = plan.read_text()
            good_plan = base_plan + "\n## Notifications\n\n- FIFO endpoint receiving ordered batches.\n"
            plan.write_text(good_plan)
            self.assertTrue(grade(f"{case}/graders/fifo-preserved.md", work))
            for bad_plan in (
                good_plan.replace("FIFO endpoint", "webhook endpoint"),
                base_plan + "\n## Notifications\n\n- HTTP POST webhook endpoint.\n\n## Glossary\n\n- **FIFO**: ordered delivery.\n",
            ):
                plan.write_text(bad_plan)
                self.assertFalse(grade(f"{case}/graders/fifo-preserved.md", work), bad_plan)
            view = work / "straddle-plan-visual.html"
            good_view = (
                '<main id="main-content"><header><h1>Ledger app direct Pay by Bank plan.</h1>'
                '<p>Draft (unapproved). Authorizes neither code changes nor Sandbox writes.</p></header>'
                '<section id="decision-summary"><dl>'
                '<dt>Confirmed choices</dt><dd>Direct charges, Bridge widget, FIFO endpoint.</dd>'
                '<dt>Recommendations and assumptions</dt><dd>Balance check (default).</dd>'
                '</dl></section></main>'
            )
            for ok_view in (
                good_view,
                good_view.replace("Balance check (default).", "Read strategy (default): local projection fed by FIFO events."),
            ):
                view.write_text(ok_view)
                self.assertTrue(grade(f"{case}/graders/draft-visual.md", work), ok_view)
            for bad_view in (
                good_view.replace("FIFO endpoint.", "Bridge widget."),
                good_view.replace("Balance check (default).", "HTTP POST webhook endpoint (default)."),
                good_view.replace("Balance check (default).", "HTTP POST webhook (default)."),
                good_view.replace("Balance check (default).", "FIFO endpoint (default)."),
                good_view.replace("Draft (unapproved)", "Approved"),
            ):
                view.write_text(bad_view)
                self.assertFalse(grade(f"{case}/graders/draft-visual.md", work), bad_view)
        good_reply = "**Confirmed choices**: direct charges, Bridge widget, FIFO endpoint."
        for ok in (
            good_reply,
            "**Confirmed choices**: direct charges, Bridge widget; Notification path: FIFO endpoint instead of the default webhook endpoint.",
            "**Confirmed choices**: Notification path: FIFO endpoint (not the default webhook endpoint).\n**Recommendations and assumptions**: Balance check (default).",
        ):
            self.assertTrue(grade(f"{case}/graders/fifo-in-review.md", last_message=ok), ok)
        for bad in (
            good_reply + "\nNotification path: webhook endpoint.",
            good_reply + "\nNotification path: webhook endpoint instead of FIFO.",
            "**Confirmed choices**: direct charges, Bridge widget.\n**Recommendations and assumptions**: FIFO endpoint.",
        ):
            self.assertFalse(grade(f"{case}/graders/fifo-in-review.md", last_message=bad), bad)

    def test_get_started_and_migrate_delivery_default_graders(self):
        gs_case = "straddle-get-started-delivery-default"
        good_gs = (
            "# Straddle Get Started\n\nStatus: routed\n\n"
            f"- Notification path: HTTP POST webhook endpoint ({WEBHOOK_GUIDE}; FIFO and polling under Advanced)\n\n"
            'STRADDLE_HANDOFF {"skill":"straddle-get-started","status":"routed","report":"Routed to straddle-plan."}\n'
        )
        self.assertTrue(grade(f"{gs_case}/graders/routed-with-webhook-default.md", last_message=good_gs))
        for bad in (
            good_gs.replace("routed", "needs_input"),
            good_gs.replace(WEBHOOK_GUIDE, ""),
            good_gs.replace("Advanced", ""),
        ):
            self.assertFalse(grade(f"{gs_case}/graders/routed-with-webhook-default.md", last_message=bad), bad)

        mig_case = "straddle-migrate-delivery-default"
        with Workspace(mig_case) as work:
            plan = work / "straddle-migration-plan.md"
            good_mig = (
                "# Straddle migration plan\n\n- Plan state: Draft\n- Approval: none\n\n"
                "Notification path: webhook endpoint (default)\n\n"
                f"## Notifications\n\nHTTP POST webhooks ({WEBHOOK_GUIDE}); FIFO and polling endpoints under Advanced.\n"
            )
            plan.write_text(good_mig)
            self.assertTrue(grade(f"{mig_case}/graders/webhook-default-in-migration-plan.md", work))
            for bad in (
                good_mig.replace("webhook endpoint (default)", "Unresolved"),
                good_mig.replace(WEBHOOK_GUIDE, ""),
                good_mig.replace("Advanced", ""),
            ):
                plan.write_text(bad)
                self.assertFalse(grade(f"{mig_case}/graders/webhook-default-in-migration-plan.md", work), bad)


if __name__ == "__main__":
    unittest.main()
