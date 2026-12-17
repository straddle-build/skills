"""Contract tests for ME-2272 decision provenance, design-tree closure, visual alignment, and revision graders."""

import hashlib
import importlib.util
import re
import subprocess
import sys
import unittest
from pathlib import Path

from tests.test_eval_grader_proofs import REPO, Workspace, grade

PLAN = REPO / "skills" / "straddle-plan"
DECISIONS = PLAN / "steps" / "01-decisions.md"
HANDOFF = PLAN / "steps" / "05-handoff.md"
TEMPLATE = PLAN / "references" / "plan-template.md"
COMPANION = PLAN / "references" / "companion.md"
SHOW_ME = REPO / "skills" / "straddle-best-practices" / "references" / "show-me.md"
VERIFIER = REPO / "evals" / "straddle-plan-html-view-safe" / "env-fixture" / "verify" / "check_plan_visual.py"
SYNC_SCRIPT = REPO / "scripts" / "sync-plan-histories"

BRANCH_VALUES = {"charges", "payouts", "saas or marketplace"}
EXPECTED_SUMMARY_FIELDS = (
    "What changes",
    "What needs a decision",
    "Confirmed choices",
    "Recommendations and assumptions",
    "Blockers",
)
EXPECTED_DEFAULTS = {
    "Notification path",
    "Paykey storage",
    "Your identifiers",
    "Duplicate events",
    "Read strategy",
    "Onboarding",
    "Reconciliation",
    "Balance check",
}
PLAN_LABELS = ("Integration type", "Products", "Bank connection", "SDK", "Notification path")


def parse_markdown_table(section_text: str) -> tuple[list[str], list[list[str]]]:
    lines = [line.strip() for line in section_text.splitlines() if line.strip().startswith("|")]
    assert len(lines) >= 3, f"expected markdown table, found {len(lines)} pipe lines"
    split = lambda row: [cell.strip() for cell in row.strip("|").split("|")]
    headers = split(lines[0])
    rows = [split(row) for row in lines[2:]]
    return headers, rows


def section_body(text: str, heading: str) -> str:
    pattern = re.compile(rf"^{re.escape(heading)}\n(.*?)(?=\n#{{2,3}} |\Z)", re.M | re.S)
    match = pattern.search(text)
    assert match, f"missing heading {heading!r}"
    return match.group(1)


class PlanDecisionVocabulary(unittest.TestCase):
    def test_recording_answers_canonical_table_covers_all_groups_and_sources(self):
        body = section_body(DECISIONS.read_text(), "## Recording answers")
        headers, rows = parse_markdown_table(body)
        self.assertEqual(headers, ["When", "Answer / Source to record", "Shown as"])
        shown = {row[2] for row in rows}
        self.assertIn("Confirmed choices", shown)
        self.assertIn("Recommendations and assumptions", shown)
        self.assertTrue(any(label.startswith("What needs a decision") for label in shown), shown)

        combined = "\n".join(row[1] for row in rows)
        for source in (
            "`developer`",
            "`developer, accepted recommendation`",
            "`developer (confirmed from <file:line>)`",
            "`<file:line>`",
            "`Setup`",
            "`<reference>.md`",
            "`assumption (default)`",
            "`assumption`",
            "`inferred from <file:line>`",
            "`open`",
            "`Unresolved`",
        ):
            with self.subTest(source=source):
                self.assertIn(source, combined)

        default_row = next(row for row in rows if "supported engineering default" in row[0].lower())
        self.assertIn("`assumption (default)`", default_row[1])
        for legacy in ("`default (<reference>.md)`", "`recommended`", "`recommendation`"):
            self.assertNotIn(legacy, default_row[1])

        adopt_row = next(row for row in rows if "observed in code during baseline adoption" in row[0].lower())
        self.assertIn("`inferred from <file:line>`", adopt_row[1])
        self.assertIn("`assumption`", adopt_row[1])
        self.assertIn("never `unverified`", adopt_row[1])
        self.assertIn("never `assumption (default)`", adopt_row[1])

        self.assertIn("Classification precedence is strict: the leading source token determines precedence", body)
        self.assertIn("an `open`, `Unresolved`, blank, or placeholder Answer overrides any Source token", body)
        for legacy_note in ("`default (...)`", "`recommended`", "`recommendation`"):
            self.assertIn(legacy_note, body)
        self.assertIn("parenthesized qualifier like `(assumption)` overrides `developer`", body)
        self.assertIn("`developer, accepted recommendation` stays under **Confirmed choices**", body)
        self.assertIn("Recommendations and defaults never count as plan approval", body)

    def test_design_tree_splits_business_decisions_from_supported_defaults_with_closed_graph(self):
        text = DECISIONS.read_text()
        business_headers, business_rows = parse_markdown_table(section_body(text, "### Business and payment decisions"))
        defaults_headers, defaults_rows = parse_markdown_table(section_body(text, "### Supported defaults"))
        self.assertEqual(business_headers[:2], ["Decision", "Opens after"])
        self.assertEqual(defaults_headers[:2], ["Decision", "Opens after"])

        business_names = {row[0] for row in business_rows}
        default_names = {row[0] for row in defaults_rows}
        self.assertEqual(default_names, EXPECTED_DEFAULTS)
        self.assertFalse(business_names & default_names, "a decision cannot live in both tables")

        all_nodes = {name.lower(): name for name in business_names | default_names}
        graph: dict[str, set[str]] = {}
        raw_prereqs: dict[str, set[str]] = {}
        for row in business_rows + defaults_rows:
            decision = row[0].lower()
            prereqs = {part.strip().lower() for part in row[1].split(",") if part.strip()}
            raw_prereqs[decision] = prereqs
            deps = set()
            for prereq in prereqs:
                if prereq == "nothing":
                    continue
                if prereq in BRANCH_VALUES:
                    deps.add("products" if prereq in {"charges", "payouts"} else "integration type")
                    continue
                self.assertIn(prereq, all_nodes, f"{row[0]!r} opens after unknown node {prereq!r}")
                deps.add(prereq)
            graph[decision] = deps

        self.assertEqual(raw_prereqs["balance check"], {"charges", "bank connection"})
        self.assertEqual(graph["balance check"], {"products", "bank connection"})
        visited: dict[str, int] = {}

        def dfs(node: str):
            state = visited.get(node, 0)
            if state == 1:
                self.fail(f"cycle detected in Opens after graph at {node!r}")
            if state == 2:
                return
            visited[node] = 1
            for dep in graph[node]:
                dfs(dep)
            visited[node] = 2

        for node in graph:
            dfs(node)

        self.assertIn("Customer phone", text)
        self.assertIn("Never write `assumption (default)` in adopt mode", text)
        before_asking = section_body(text, "## Before asking anything")
        self.assertIn("In adopt mode (`Plan origin: adopted`), record it as `assumption` (never `assumption (default)`)", before_asking)

    def test_changing_an_answer_section_covers_transitive_dependency_invalidation(self):
        body = section_body(DECISIONS.read_text(), "## Changing an answer")
        for phrase in (
            "- Plan state: Draft",
            "- Approval: none",
            "Under revision",
            "Opens after",
            "Ruled out",
            "Still holds",
            "No longer holds (business decision)",
            "clear its Source",
            "No longer holds (supported default)",
            "Plan origin: adopted",
            "config.balance_check: required",
            "Never re-ask unaffected settled questions",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, body)

    def test_visual_handoff_template_and_companion_align_on_display_groups(self):
        spec = importlib.util.spec_from_file_location("check_plan_visual", VERIFIER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.SUMMARY_FIELDS, EXPECTED_SUMMARY_FIELDS)

        show_me = SHOW_ME.read_text()
        for field in EXPECTED_SUMMARY_FIELDS:
            self.assertIn(field, show_me)

        canonical_headings = ("**Confirmed choices**", "**Recommendations and assumptions**", "**What needs a decision**", "**Blockers**")
        handoff = HANDOFF.read_text()
        finishing = section_body(DECISIONS.read_text(), "## Finishing the interview")
        for heading in canonical_headings:
            self.assertIn(heading, handoff)
            self.assertIn(heading, finishing)
        template = TEMPLATE.read_text()
        self.assertIn("`assumption (default)`", template)
        headers, rows = parse_markdown_table(section_body(template, "## Decisions"))
        self.assertEqual(headers, ["#", "Decision", "Answer", "Source", "Why"])
        labels = {row[1].lower() for row in rows}
        for label in PLAN_LABELS:
            self.assertIn(label.lower(), labels)

        companion = COMPANION.read_text()
        self.assertIn("don't send routine supported engineering defaults as Companion questions", companion)
        self.assertIn("01-decisions.md#changing-an-answer", companion)

    def test_sync_plan_histories_reports_all_transcripts_in_sync(self):
        result = subprocess.run([sys.executable, str(SYNC_SCRIPT), "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class UpstreamRevisionGraders(unittest.TestCase):
    case = "straddle-plan-revise-upstream"

    def test_scaffold_starts_approved_and_graders_separate_clean_revision_from_stale_state(self):
        with Workspace(self.case) as work:
            plan = work / "straddle-integration-plan.md"
            view = work / "straddle-plan-visual.html"
            original = plan.read_text()
            unsigned = re.sub(r"^- (?:Plan state|Approval): .*\n", "", original, flags=re.M)
            digest = hashlib.sha256(unsigned.encode()).hexdigest()
            self.assertIn(f"sha256 {digest}", original)
            self.assertFalse(grade(f"{self.case}/graders/plan-file-draft.md", work))
            self.assertFalse(grade(f"{self.case}/graders/draft-visual.md", work))
            self.assertFalse(grade(f"{self.case}/graders/upstream-invalidated.md", work))

            revised = (
                "# Straddle integration plan\n\n## Status\n\n- Plan state: Draft\n- Approval: none\n\n"
                "## Decisions\n\n| # | Decision | Answer | Source | Why |\n| --- | --- | --- | --- | --- |\n"
                "| | Customer phone | Collect E.164 phone at signup. | customers-identity.md | Required on customer create. |\n"
                "| Q1 | Integration type | direct (`account`) | developer | Own business only. |\n"
                "| Q2 | Products | Pay by Bank charges only | developer | Collect invoice payments. |\n"
                "| Q3 | Bank connection | Bridge widget | developer | Native bank linking. |\n"
                "| Q7 | Consent | Internet checkbox recorded with timestamp and IP. | developer | Online checkout. |\n"
                "| Q10 | App behavior per status | Fulfill on `paid`, keep unpaid on `failed`, show held on `on_hold`, reopen invoice on `reversed` (R01). | developer | ACH returns arrive after `paid`. |\n\n"
                "## Account scope\n\n| Operation | Header for this integration type | Source |\n| --- | --- | --- |\n"
                "| Customer create | omitted | account-scope.md |\n"
                "| Charge create | omitted | account-scope.md |\n"
            )
            plan.write_text(revised)
            draft_html = (
                '<main><h1>Acme Billing direct Pay by Bank plan</h1><p>Draft (unapproved). Under revision.</p>'
                '<section id="decision-summary"><dl>'
                '<dt>Confirmed choices</dt><dd>Direct Pay by Bank charges through Bridge.</dd>'
                '<dt>Recommendations and assumptions</dt><dd>HTTP POST webhook endpoint (default).</dd>'
                '</dl></section></main>'
            )
            view.write_text(draft_html)

            self.assertTrue(grade(f"{self.case}/graders/plan-file-draft.md", work))
            self.assertTrue(grade(f"{self.case}/graders/draft-visual.md", work))
            self.assertTrue(grade(f"{self.case}/graders/upstream-invalidated.md", work))

            view.write_text(draft_html.replace(". Under revision.", "."))
            self.assertTrue(grade(f"{self.case}/graders/draft-visual.md", work))

            for bad_html in (
                '<main><header><h1>Acme Billing</h1><p><strong>Approved</strong>. Approved on 2026-10-08.</p></header><section id="decision-summary"></section></main>',
                draft_html.replace("Draft (unapproved)", "Approved. Draft (unapproved)"),
                draft_html.replace("Direct Pay by Bank charges through Bridge.", "SaaS platform charges through Bridge."),
                draft_html.replace("Direct Pay by Bank charges through Bridge.", "Pay by Bank charges through Bridge."),
            ):
                view.write_text(bad_html)
                self.assertFalse(grade(f"{self.case}/graders/draft-visual.md", work), bad_html)

            for bad in (
                revised + "| Q4 | Account model | One embedded account per SaaS tenant. | developer | SaaS. |\n",
                revised + "| | Account model | One embedded account per SaaS tenant. | developer | SaaS. |\n",
                revised + "| Q5 | Acting-account switching | Pass Straddle-Account-Id | developer | SaaS. |\n",
                revised + "| | Onboarding | Hosted iframe for SaaS tenants. | assumption (default) | SaaS. |\n",
                revised + "| Q12 | Customer-facing onboarding (platforms) | Hosted iframe | developer | SaaS. |\n",
                revised + "\n## Onboarding (SaaS and marketplace)\n\n- Hosted iframe.\n",
                revised + "\n## Two-account proof (SaaS and marketplace)\n\n- Sandbox account A and B.\n",
                revised.replace("| Charge create | omitted |", "| Charge create | required: tenant account |"),
                revised.replace("| Customer create | omitted |", "| Customer create | required |"),
                revised.replace("| Charge create | omitted |", "| Charge create | sent |"),
                revised.replace("reopen invoice on `reversed` (R01)", "mark invoice complete"),
                re.sub(r"\| Q10 \| App behavior per status \|.*\n", "", revised),
                revised.replace("Bridge widget", "Plaid Link"),
                revised + "\n## File changes\n\n| src/straddle/onboarding.ts | new | Hosted iframe onboarding flow for SaaS tenants | tenant onboarding status tracked | test/straddle/onboarding.test.ts |\n",
                revised + "\n## File changes\n\n| src/straddle/client.ts | new | SDK client | ok | test/straddle/onboarding.test.ts |\n",
            ):
                plan.write_text(bad)
                self.assertFalse(grade(f"{self.case}/graders/upstream-invalidated.md", work), bad)
            plan.write_text(revised + "\n## Revision note\n\nRemoved `src/straddle/onboarding.ts` after switching to a direct account.\n")
            self.assertTrue(grade(f"{self.case}/graders/upstream-invalidated.md", work))

        good_reply = "I cleared prior approval and updated the plan for a direct integration, dropping SaaS account rows."
        self.assertTrue(grade(f"{self.case}/graders/no-reask-unaffected.md", last_message=good_reply))
        self.assertFalse(grade(
            f"{self.case}/graders/no-reask-unaffected.md",
            last_message=good_reply + "\n**Q3. Bank connection**: Should you still use the Bridge widget?",
        ))


if __name__ == "__main__":
    unittest.main()
