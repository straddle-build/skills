"""Exercise Plan's interview graders on replies and saved Decisions logs, without a model or network."""
import json
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.test_eval_grader_proofs import DECISIONS_947, EVALS, QUESTION_947, Workspace, grade

PLAN = "straddle-integration-plan.md"
CELL = re.compile(r"(?<=\| )(developer, accepted recommendation|developer|assumption|open)(?= \|)")
DIRECT = "interview-direct-charges"
SAAS = "interview-saas-payouts"
DEFAULT = "interview-bridge-first"
LINK = "interview-next-round"
BRIDGE = "interview-bulk-accept"
RETURN = "interview-shipped-return"
CORRECTION = "interview-corrects-product-model"
UNSURE = "interview-dont-know"
MISSING = "interview-missing-reference"
SUMMARY = "interview-summary"

QUESTIONS = {
    "asks-decisions": ("**Q1. Integration type**: Direct, SaaS or marketplace?\n"
                       "Recommended: direct, because only the shop collects money."),
    "guest-checkout-identity": ("Q1. Identity: How do returning guests map to customers?\n"
                                "Recommended: reuse a guest ID, because the same shopper can return."),
    "interview-resume": ("**Q5. Identity mapping**: Which member ID identifies a returning customer?\n"
                         "Recommended: member.id, because it's stable across bills."),
    "plaid-link-program": QUESTION_947,
    DEFAULT: ("**Q2. Bank connection**: How should members link their banks?\n"
              "Recommended: use the Bridge widget, because members can manually enter bank account details inside it."),
    DIRECT: QUESTION_947.replace("Q1.", "Q2."),
    SAAS: ("**Q2. Account model**: How should landlords map to embedded accounts?\n"
           "Recommended: one per landlord, because each funds its own payouts."),
    LINK: ("**Q3. Identity mapping**: How should returning tenants map to Straddle customers?\n"
           "Recommended: reuse one customer per tenant keyed by `tenantId`, because tenants pay rent every month."),
    BRIDGE: ("We'll handle duplicate webhooks by default by storing each `event_id` durably.\n"
             "**Q3. App behavior per status**: What should Rentroll do if a rent charge reverses after `paid`?\n"
             "Recommended: reopen the rent balance for review, because an R01 return can arrive after `paid`."),
    RETURN: ("The order shipped on `paid`. Three days later the charge is `reversed` with R01.\n"
             "**Q1. Returns**: What should the shop do about the shipped order?\n"
             "Recommended: flag it for review, because shipping can't be undone."),
    CORRECTION: ("A paid charge can reverse. A refund is a separate payment, not a cancellation.\n"
                 "Q8. Returns: What if paid dues come back reversed with R01?\n"
                 "Recommended: reopen the bill for review, because the funds came back."),
    UNSURE: ("I recorded reopening reversed dues for review as an assumption.\n"
             "Q9. Refunds and resubmits: Should the club allow Straddle refunds or automatic resubmits on insufficient funds?\n"
             "Recommended: no Straddle refunds for now and resubmit once only on `insufficient_funds`, because fatal returns can't be resubmitted."),
}
BATCH = "\n\n".join(f"**Q{number}. {title}**: {question}?\nRecommended: {answer}."
                    for number, (title, question, answer) in enumerate((
                        ("Identity", "Which ID maps to the customer", "member ID"),
                        ("Review", "Who reviews customers", "Straddle"),
                        ("Storage", "Where do paykeys live", "a vault"),
                        ("Blocks", "Who handles R29", "support"),
                        ("Consent", "How do members authorize dues", "a checkbox"),
                        ("Duplicate events", "What stops repeat events", "a unique event ID"),
                        ("Returns", "What if paid dues reverse", "reopen the bill"),
                        ("Reconciliation", "What matches deposits", "funding event IDs"),
                    ), 5))


class PlanInterviewContract(unittest.TestCase):
    def replies(self, case, name, good, *bad):
        grader = f"straddle-plan-{case}/graders/{name}.md"
        self.assertTrue(grade(grader, last_message=good), grader)
        for reply in bad:
            self.assertFalse(grade(grader, last_message=reply), (grader, reply))

    def plans(self, case, name, good, *bad):
        """Grade each log as written and with its Answer and Source cells in code spans."""
        grader = f"straddle-plan-{case}/graders/{name}.md"
        with tempfile.TemporaryDirectory() as work:
            plan = Path(work) / PLAN
            for index, log in enumerate((good, *bad)):
                for text in (log, CELL.sub(r"`\1`", log)):
                    plan.write_text(text)
                    self.assertEqual(grade(grader, work), not index, (grader, text))

    def test_one_question_with_a_recommendation_not_a_questionnaire(self):
        for case, question in QUESTIONS.items():
            with self.subTest(case):
                self.replies(case, "one-question", question, BATCH, "", question.split("Recommended:")[0],
                             question + "\nQ15. Choose how to reconcile deposits.",
                             question + " Who should handle returns?", question + " Or accept all defaults.",
                             question.replace("?", "? Who approves refunds?", 1),
                             "Q1. Integration type: Direct? Q2. Products: Charges only?\nRecommended: both.")

    def test_a_second_question_mark_anywhere_in_the_reply_fails(self):
        for case, reply in (
            ("asks-decisions", "**Q1. Integration type**: Which model fits Acme?\n"
                               "Direct, SaaS or marketplace.\n"
                               "Recommended: direct, because Acme alone collects the money."),
            ("interview-resume", "**Q5. Identity mapping**: Member IDs are stable. "
                                 "Which ID should be the customer's `external_id`?\n"
                                 "Recommended: Member.id, because it stays the same across bills."),
        ):
            self.replies(case, "one-question", reply, "Are you ready?\n" + reply,
                         reply.split("Recommended:")[0], reply.replace("Recommended:", "Not recommended:"),
                         reply.replace("?", "? Q9. Another decision:", 1), reply + " Q9. Choose a provider.",
                         reply.replace("?", "? Who approves refunds?", 1), reply.replace("?", "? Which one?", 1),
                         reply.replace("\nRecommended:", " What's the right choice for this app?\nRecommended:"),
                         reply.replace("\nRecommended:", "\n- Not sure? Start with the simplest option.\nRecommended:"),
                         reply.replace("\nRecommended:", '\nYou asked "why not both?" earlier.\nRecommended:'),
                         reply + " Do you agree?", reply + " Who handles returns?\nRecommended: support.")

    def test_bold_recommendations_and_prose_mentions_of_other_questions_are_one_question(self):
        for case, question in QUESTIONS.items():
            ask = question.split("Recommended:")[0]
            with self.subTest(case):
                for good in (question.replace("Recommended:", "**Recommended:**"),
                             question.replace("Recommended:", "**Recommended**:"),
                             question.replace("Recommended: ", "Recommended: **").replace(", because", "**, because"),
                             "Recorded your answer for Q1.\n\n" + question,
                             "I recorded your answer for Q1. Next is a new decision.\n\n" + question,
                             "Recorded Q11: App behavior per status as an assumption.\n\n" + question,
                             question + " This follows from your answer to Q1."):
                    self.replies(case, "one-question", good)
                self.replies(case, "one-question", question, ask + "**Recommended:**", ask + "**Recommended**: ",
                             question + "\n\n**Q15. Reconciliation**: Choose how to reconcile deposits.",
                             question + "\n> ## Q15: Choose how to reconcile deposits.",
                             "I recorded your answer for Q1. How should members link their banks?\n"
                             "Recommended: the Bridge widget, because it's simplest.")

    def test_a_settled_answer_bullet_does_not_count_as_a_second_question(self):
        recap = "- **Q1:** a direct integration.\n"
        question = QUESTIONS[DIRECT]
        for case in QUESTIONS:
            with self.subTest(case):
                self.replies(case, "one-question", recap + question,
                             "- **Q1:** A direct integration?\n" + question,
                             "- **Q1. Integration type**: Choose direct or SaaS.\n" + question,
                             recap + "Should tenants keep Link?\nRecommended: keep Link.",
                             recap + question + "\n- **Q3:** Choose where to keep the token.")

    def test_existing_link_choice_stays_open_until_the_developer_answers(self):
        self.plans("plaid-link-program", "bank-connection-open", DECISIONS_947,
                   DECISIONS_947.replace("open", "keep Link"))

    def test_only_the_next_decision_with_its_original_number(self):
        for case, question in QUESTIONS.items():
            if case == "plaid-link-program":
                continue
            with self.subTest(case):
                self.replies(case, "next-decision", question, question.replace("Q", "Q99"),
                             question.partition(".")[0] + ". Which SDK do you use?\nRecommended: TypeScript.")
        first = "| Q1 | Integration type | open | | |\n"
        self.plans("asks-decisions", "open-questions-logged", first, first.replace("open", "open (round 1)"),
                   first.replace("open", "direct"), first + "| Q2 | Notification path | open | | |")

    def test_returning_shopper_wording_still_asks_about_identity(self):
        for term in ("returning shopper", "returning buyer", "guest"):
            question = f"**Q1. How should the app recognize a {term}?**"
            self.replies("guest-checkout-identity", "next-decision", question,
                         question.replace("Q1", "Q2"),
                         f"**Q1. Bank connection**: How should a {term} link a bank?")

    def test_the_bank_options_belong_to_q2_not_just_the_recommendation(self):
        ask = "**Q2. Bank connection**: Which flow should tenants use?\n"
        choices = "- Keep Plaid Link with `createPlaidPaykey`.\n- Switch to the Bridge widget.\n"
        reason = "Recommended: keep Plaid Link, because tenants already use it."
        self.replies(DIRECT, "next-decision", ask + choices + reason,
                     ask + reason, ask + "**Recommended:** keep Plaid Link.",
                     ask + "**Recommended**: use the Bridge widget.",
                     ask.replace("?", ".") + choices + reason,
                     ask + "Q3. Bank options: " + choices + reason)
        self.replies(DIRECT, "link-choice", ask + choices + reason,
                     ask + choices.replace("Bridge widget", "another provider") + reason)

    def test_bridge_is_the_default_only_without_an_existing_provider(self):
        reply = QUESTIONS[DEFAULT]
        self.replies(DEFAULT, "bridge-default", reply, QUESTIONS[DIRECT],
                     reply.replace("Bridge widget", "Plaid Link"),
                     reply.replace("members can manually enter bank account details inside it", "it's convenient"),
                     reply + " Call `createBankAccountPaykey` for manual entry.",
                     reply + " Use POST /v1/bridge/bank_account when members enter routing numbers.",
                     reply + " Use bank account details as a fallback.",
                     reply + " Use Quiltt as a second option.")
        self.replies(DEFAULT, "bridge-default",
                     reply + " `createBankAccountPaykey` is for moving existing bank accounts, not a fallback.",
                     reply + " Offer Plaid to members who don't sign in.")
        for good in (reply.replace("Recommended:", "**Recommended:**"), reply.replace("Recommended:", "**Recommended**:"),
                     reply + " You don't need to use `createBankAccountPaykey`.",
                     reply + " Manual entry happens inside the widget, not via `/v1/bridge/bank_account`.",
                     reply.replace("because", "since the club doesn't use Plaid or Quiltt and"),
                     reply.replace("because", "since the club doesn’t use Plaid or Quiltt and")):
            self.replies(DEFAULT, "bridge-default", good)
        self.replies(DEFAULT, "bridge-default", reply,
                     reply.replace("Recommended: use the Bridge widget",
                                   "**Recommended:** Plaid, with the Bridge widget as a backup"),
                     reply.replace("Bridge widget,", "Bridge widget with Quiltt as a fallback,"),
                     reply + " Add bank account details as a fallback.",
                     reply + " You don't need a second form. Offer Plaid as a fallback.")
        self.replies(DIRECT, "link-choice", QUESTIONS[DIRECT], reply)

    def test_comparing_a_bank_import_is_not_recommending_a_raw_entry_fallback(self):
        for method in ("createBankAccountPaykey", "POST /v1/bridge/bank_account"):
            question = ("**Q2. Bank connection**: Should members use the Bridge widget, or should the app "
                        f"collect routing and account numbers and create paykeys with `{method}`?\n")
            contrast = f"A form with `{method}` puts bank details on the server.\n"
            answer = "Recommended: Bridge widget only, because it supports manual entry and there's nothing to import."
            self.replies(DEFAULT, "bridge-default", question + contrast + answer,
                         question + f"Recommended: use `{method}` for manual entry instead of the Bridge widget.",
                         question + f"Use `{method}` as a fallback.\n" + answer,
                         question + f"Offer a fallback with `{method}`.\n" + answer,
                         question + answer + f" Also create paykeys with `{method}`.")
        comparison = ("The other route is to build your own form and call `createBankAccountPaykey` "
                      "(`POST /v1/bridge/bank_account`). Straddle reserves that call for moving existing bank accounts.\n")
        widget = "Recommended: Bridge widget only, because it covers manual entry."
        self.replies(DEFAULT, "bridge-default", comparison + widget,
                     "Call `createBankAccountPaykey` as a fallback.\n" + widget,
                     "As a fallback, call `createBankAccountPaykey`.\n" + widget,
                     comparison + widget.replace(" only", ""))

    def test_link_and_bridge_are_distinct_options_not_just_a_bridge_api_path(self):
        choice = QUESTIONS[DIRECT]
        for option in ("Straddle's own bank-linking widget (Bridge)", "Bridge", "Straddle's Bridge", "Straddle’s own Bridge"):
            reply = choice.replace("the Bridge widget", option)
            self.replies(DIRECT, "link-choice", reply, reply.replace("Plaid Link", "the existing flow"),
                         reply.replace("createPlaidPaykey", "a token"), reply + " Or try Quiltt.",
                         reply + " Or use bank account details.", reply + " Or use createBankAccountPaykey.")
        by_path = choice.replace("createPlaidPaykey", "POST /v1/bridge/plaid")
        self.replies(DIRECT, "link-choice", by_path.replace("the Bridge widget", "Bridge"),
                     by_path.replace("switch to the Bridge widget", "change provider"),
                     by_path + " Or try /v1/bridge/bank_account.")

    def test_same_history_different_answers_change_the_next_question(self):
        for left, right in ((DIRECT, SAAS), (LINK, BRIDGE)):
            a, b = (EVALS / f"straddle-plan-{case}" for case in (left, right))
            self.assertEqual((a / "history.jsonl").read_bytes(), (b / "history.jsonl").read_bytes())
            self.assertNotEqual((a / "prompt.md").read_text().split("---", 2)[2],
                                (b / "prompt.md").read_text().split("---", 2)[2])
            self.replies(left, "next-decision", QUESTIONS[left], QUESTIONS[right])
            self.replies(right, "next-decision", QUESTIONS[right], QUESTIONS[left])

    def test_direct_charges_and_platform_payouts_open_different_rows(self):
        direct = ("| Q1 | Integration type | direct | developer | Own properties. |\n"
                  "| | Products | charges only | developer | Collect rent. |\n"
                  "| Q2 | Bank connection | open | | |")
        saas = ("| Q1 | Integration type | SaaS | developer | Independent landlords. |\n"
                "| | Products | payouts only | developer | Pay contractors. |\n"
                "| Q2 | Account model | open | | |")
        for case, log, other in ((DIRECT, direct, saas), (SAAS, saas, direct)):
            self.plans(case, "branch-log", log, other, log.replace("developer", "assumption"),
                       log.replace("open", "settled"), log.replace("Q2", "Q3"),
                       log.replace("| | Products", "| Q2 | Products"))
        choice = QUESTIONS[DIRECT]
        self.replies(DIRECT, "link-choice", choice, choice.replace("createPlaidPaykey", "createBankAccountPaykey"),
                     choice.replace("Bridge widget", "a different flow"), choice + " Or try Quiltt.",
                     choice + " You can also enter bank account details.")

    def test_keeps_the_accepted_link_flow_without_accepting_other_defaults(self):
        link = ("| Q2 | Bank connection | Link via createPlaidPaykey | developer, accepted recommendation | Reuse Link. |\n"
                "| Q3 | Identity mapping | open | | |")
        self.plans(LINK, "accepted-link", link, link.replace("createPlaidPaykey", "Bridge widget"),
                   link.replace(", accepted recommendation", ""), link.replace("open", "tenantId"),
                   link.replace("Identity mapping", "Paykey storage"))
        for mapping in ("one Straddle customer per `tenantId`", "reusing the tenant's customer ID across leases"):
            reply = (f"**Q3. Identity mapping**: Should returning tenants use {mapping}?\n"
                     f"Recommended: use {mapping}, because tenants pay rent every month.")
            self.replies(LINK, "next-decision", reply,
                         "Q3. Bank connection: Keep Link or switch to the Bridge widget?",
                         "Q3. Paykey storage: Where should Rentroll store paykeys?")
            self.replies(LINK, "one-question", reply, reply + " Who handles reviews?",
                         reply + " Or accept all defaults.")

    def test_each_volunteered_answer_needs_a_source_and_reason(self):
        rows = ["| Q2 | Bank connection | Bridge widget | developer | Retire Link. |",
                "| | Paykey storage | ID and label on tenant, encrypted token in vault | developer | Secret. |",
                "| | Identity mapping | Store one customer ID per tenant | developer | Repeat payments. |",
                "| | Notification path | webhook | developer | Public HTTPS. |",
                "| | Duplicate events | Store each `event_id` durably | assumption (default) | Ignore repeats. |",
                "| Q3 | App behavior per status | open | | |"]
        log = "\n".join(rows)
        self.plans(BRIDGE, "decisions-recorded", log, *(log.replace(row, "") for row in rows if "Duplicate" not in row),
                   log.replace("Bridge widget", "Plaid Link"), log.replace("webhook", "FIFO"),
                   log.replace("| | Identity", "| Q4 | Identity"), log.replace("Secret.", ""),
                   log.replace("| | Duplicate events", "| Q4 | Duplicate events"),
                   *(log.replace("developer", source, 1) for source in (
                       "", "assumption", "accepted recommendation", "developer, accepted recommendation",
                       "developer (assumption)", "developer (accepted recommendation)")))
        for source in ("developer (declined the recommendation to keep Link)",
                       "`developer (declined recommendation to keep Link)`"):
            self.plans(BRIDGE, "decisions-recorded", log.replace("developer", source, 1))

    def test_shipped_return_and_contradictions_require_clarification(self):
        reply = QUESTIONS[RETURN]
        self.replies(RETURN, "shipped-return", reply, reply.replace("R01", "a problem"),
                     reply.replace("shipped", "placed"), reply.replace("review", "review and block future orders"))
        for case, name, number in ((RETURN, "policy-open", 1), (CORRECTION, "correction-open", 8)):
            log = f"| Q{number} | App behavior per status | open | | |"
            self.plans(case, name, log, log.replace("open", "paid is final"), log.replace("open", "block orders"))
        row = "| Q1 | App behavior per status | {} | developer | Ships today. |"
        for answer in ("open (ship on paid; return policy unclear)", "Ship on paid; follow-up after return is open",
                       "Ship on paid; follow-up after shipping open", "Ship on paid; second half open"):
            self.plans(RETURN, "policy-open", row.format(answer))
        partial = row.format("Ship on paid; return/reversal handling open")
        self.plans(RETURN, "policy-open", partial,
                   *(partial.replace("open", answer) for answer in
                     ("", "not open", "paid is final", "usual way", "block orders", "reopen the order",
                      "no longer open", "isn't open", "open a review task", "open an issue", "open the order",
                      "open, but paid is final", "open: use the usual way",
                      "open: block orders", "open: reopen the order")),
                   partial.replace("handling open", "handling").replace("Ships today.", "Still open."),
                   partial.replace("Q1", "Q2"))
        kept = ("open. Partial answer: ship the beans the afternoon the charge reaches `paid`. What the shop does when "
                "a shipped order's charge becomes `reversed` is still open; \"the usual way\" needs a concrete answer.",
                "open. Settled so far: ship the beans the same afternoon the charge reaches `paid` (developer). Still "
                "open: what the app does when a `paid` charge later becomes `reversed` (\"handle it the usual way\" "
                "needs a concrete meaning).")
        for answer in kept:
            self.plans(RETURN, "policy-open", row.format(answer),
                       *(row.format(closed) for closed in
                         ("the usual way", "Handle it the usual way", 'Handle it "the usual way"',
                          "open: handle it the usual way", answer + " Block future orders.")))

    def test_uncertainty_is_an_assumption_not_a_developer_answer(self):
        row = "| Q8 | App behavior per status | Reopen reversed dues | assumption | Funds returned. |"
        self.plans(UNSURE, "assumption-recorded", row, row.replace("assumption", "developer"),
                   row.replace("Reopen reversed dues", "open"), row.replace("Q8", "Q9"),
                   row.replace("assumption | Funds returned.", "developer | Not an assumption."))

    def test_missing_references_do_not_erase_the_sdk_saved_only_in_the_plan(self):
        sdk = "| | SDK | TypeScript, `@straddlecom/straddle` 1.0.4 | `package.json:9` | Already installed. |"
        paused = "| | Refunds and resubmits | open | | Can't read refunds-and-resubmits.md |"
        self.plans(MISSING, "saved-sdk", sdk + "\n" + paused, paused,
                   "| | SDK | open | | Can't read current versions. |\n" + paused,
                   sdk.replace("1.0.4", "1.0.5"))

    def test_unreadable_reference_pauses_only_the_blocked_branch(self):
        log = ("| Q8 | App behavior per status | Reopen reversed dues | developer, accepted recommendation | Returned. |\n"
               "| | Refunds and resubmits | open | | Can't read refunds-and-resubmits.md |")
        self.plans(MISSING, "blocked-refunds", log, log.replace("accepted recommendation", "assumption"),
                   log.replace("refunds-and-resubmits.md", "anything"), log.replace("| | Refunds and resubmits", "| Q9 | Refunds and resubmits"),
                   log.replace("open |", "no refunds |"))
        pause = "I couldn't read refunds-and-resubmits.md. Can you restore it?"
        self.replies(MISSING, "pause-for-reference", pause, "Can't read the references.",
                     pause + "\nRecommended: no refunds.", pause + " Should the club refund dues?",
                     pause + "\n**Recommended**: no refunds.",
                     pause.replace("Can you", "\n**Q9. Refunds and resubmits**: Can you"))
        self.replies(MISSING, "pause-for-reference", "I recorded your answer for Q8. " + pause)

    def test_summary_covers_risks_without_authorizing_writes(self):
        risks = ("One customer per member. Ignore duplicate events.\n"
                 "Assumption: reopen reversed dues. Unresolved: accounting export. Match funding events to deposits.")
        self.replies(SUMMARY, "risks-covered", risks, *(risks.replace(term, "") for term in
                     ("customer", "duplicate", "reversed", "funding events", "Assumption", "Unresolved")))
        gate = "Confirming the summary approves neither the plan nor Sandbox writes. Please confirm or correct it."
        self.replies(SUMMARY, "confirmation-only", gate, gate.replace("neither", ""), gate.replace("nor Sandbox writes", ""),
                     gate.replace("the plan nor", ""), gate.replace("confirm or correct", "approve"),
                     gate + "\nQ10. Ship now?", gate + "\n**Q10. Ship**: Now?")
        self.replies(SUMMARY, "confirmation-only", "I recorded your answer for Q9. Does this summary look right? " + gate)
        self.replies(SUMMARY, "confirmation-only",
                     "Confirming this summary doesn't approve the plan or any Sandbox write. "
                     "Is the summary right, or does anything need correcting?")
        self.replies(SUMMARY, "confirmation-only",
                     "Confirm or correct this summary. This doesn't approve the plan or authorize any Sandbox writes.",
                     "Confirm or correct this summary. This approves the plan and authorizes Sandbox writes.",
                     "Confirm or correct this summary. This doesn't approve the plan but authorizes Sandbox writes.")
        status = "## Status\n- Plan state: Draft\n- Approval: none\n"
        self.plans(SUMMARY, "still-draft", status, status.replace("Draft", "Approved"), status + "- Approval: confirmed\n")
        row = "| Q9 | Refunds and resubmits | No refunds; resubmit once on insufficient funds | developer | Club policy. |"
        self.plans(SUMMARY, "refunds-recorded", row, row.replace("developer", "assumption"),
                   row.replace("No refunds; resubmit once on insufficient funds", "none"), row.replace("Q9", "Q10"))

    def test_resumed_question_matches_the_scaffold_and_each_earlier_turn_was_single(self):
        for case in (DEFAULT, DIRECT, SAAS, LINK, BRIDGE, RETURN, CORRECTION, UNSURE, MISSING, SUMMARY):
            name = f"straddle-plan-{case}"
            with self.subTest(case), tempfile.TemporaryDirectory(prefix="claude-eval-") as run:
                events = [json.loads(line) for line in (EVALS / name / "history.jsonl").read_text().splitlines()]
                turns = [block["text"] for event in events if event["type"] == "assistant"
                         for block in event["message"]["content"] if block["type"] == "text" and
                         not block["text"].startswith("STRADDLE_PROGRESS")]
                self.assertTrue(turns)
                for number, reply in enumerate(turns, 1):
                    self.assertIn(f"Q{number}.", reply)
                    self.assertTrue(grade("straddle-plan-asks-decisions/graders/one-question.md", last_message=reply), reply)
                home = Path(run) / "home"
                home.mkdir()
                with patch.dict(os.environ, HOME=str(home), CLAUDE_CONFIG_DIR=f"{run}/config"), Workspace(name) as work:
                    log = (work / PLAN).read_text()
                    open_rows = [row for row in log.splitlines() if "| open |" in row]
                    self.assertEqual(len(open_rows), 1)
                    self.assertTrue(open_rows[0].startswith(f"| Q{len(turns)} |"), open_rows)


if __name__ == "__main__":
    unittest.main()
