"""Offline contract for Draft and Approved visual integration plans."""

import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.test_eval_grader_proofs import grade

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
STEP_05 = SKILLS / "straddle-plan" / "steps" / "05-handoff.md"
STEP_06 = SKILLS / "straddle-plan" / "steps" / "06-show-me.md"
SHOW_ME = SKILLS / "straddle-best-practices" / "references" / "show-me.md"
DESIGN = SKILLS / "straddle-best-practices" / "references" / "straddle-design.md"
FIXTURE = REPO / "tests" / "fixtures" / "plan-visual" / "distilled.html"
DRAFT = FIXTURE.with_name("draft.html")
CASE = REPO / "evals" / "straddle-plan-html-view-safe" / "env-fixture"
VERIFIER = CASE / "verify" / "check_plan_visual.py"

GRADER_DISTILLED = "straddle-plan-html-view-safe/graders/html-distilled.md"
GRADER_SELF_CONTAINED = "straddle-plan-html-view-safe/graders/html-self-contained.md"
GRADER_NO_SECRETS = "straddle-plan-html-view-safe/graders/html-no-secrets.md"


def load_verifier():
    spec = importlib.util.spec_from_file_location("check_plan_visual", VERIFIER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def remove_section(html, section_id):
    pattern = re.compile(rf"<section id=\"{re.escape(section_id)}\">.*?</section>", re.S)
    updated, count = pattern.subn("", html, count=1)
    assert count == 1, f"section #{section_id} not found"
    return updated


class VisualPlanSpecConsistency(unittest.TestCase):
    """The handoff, approval, and shared references describe the same visual."""

    def test_no_stale_light_only_or_bare_shape_contradictions(self):
        banned = (
            "light mode only",
            "color-scheme: light;",
            "add no dark theme",
            "Ignore the source's dark-mode clauses",
            "one fixed shape and nothing else",
            "with nothing else",
            "no idempotency rules",
        )
        for path in (STEP_05, STEP_06, SHOW_ME, DESIGN):
            text = path.read_text()
            for phrase in banned:
                with self.subTest(file=path.name, phrase=phrase):
                    self.assertNotIn(phrase.lower(), text.lower())

    def test_all_three_docs_require_light_and_dark_schemes(self):
        for path in (STEP_06, SHOW_ME, DESIGN):
            text = path.read_text()
            with self.subTest(file=path.name):
                self.assertIn("color-scheme: light dark", text)
                self.assertIn("@media (prefers-color-scheme: dark)", text)

    def test_step_and_reference_align_on_standardized_sections(self):
        shared_terms = (
            "ol.flow",
            "File changes",
            "external_id",
            "Straddle-Account-Id",
            "encrypted",
            "changed_at",
        )
        for path in (STEP_06, SHOW_ME):
            text = path.read_text()
            for term in shared_terms:
                with self.subTest(file=path.name, term=term):
                    self.assertIn(term, text)
            self.assertRegex(text, re.compile(r"file-to-transition ownership", re.I))
            self.assertRegex(text, re.compile(r"idempotency boundaries and risk controls", re.I))
            self.assertRegex(text, re.compile(r"notification and retry path", re.I))
        self.assertIn("authorizes nothing new", STEP_06.read_text())
        for path in (STEP_05, STEP_06, SHOW_ME):
            with self.subTest(file=path.name):
                self.assertIn("straddle-plan-visual.html", path.read_text())
        self.assertIn("never adds an operation, file, account, or decision", SHOW_ME.read_text())

    def test_every_documented_design_token_is_accepted_by_verifier(self):
        verifier = load_verifier()
        design_text = DESIGN.read_text()
        css_blocks = re.findall(r"```css\n(.*?)\n```", design_text, re.S)
        self.assertGreaterEqual(len(css_blocks), 2, "expected Light-mode and Dark-mode CSS token blocks")
        html = FIXTURE.read_text()
        start, end = html.index(":root"), html.index("*, *::before")
        result = verifier.check(html[:start] + "\n".join(css_blocks) + html[end:])
        self.assertTrue(result.startswith("PASS "), result)


class GoldenVisualPlanContract(unittest.TestCase):
    """Golden fixture passes every visual grader and fails whenever any contract requirement is broken."""

    def run_hook(self, html):
        work = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, work)
        (work / "straddle-plan-visual.html").write_text(html)
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(work), "CLAUDE_PLUGIN_ROOT": str(CASE)}
        subprocess.run([str(CASE / "hooks" / "check-visual.sh")], env=env, check=True)
        return work, (work / ".plan-visual-shape.txt").read_text()

    def test_golden_fixtures_pass_all_visual_graders(self):
        for path in (DRAFT, FIXTURE):
            with self.subTest(file=path.name):
                work, result = self.run_hook(path.read_text())
                self.assertTrue(result.startswith("PASS "), result)
                self.assertTrue(grade(GRADER_DISTILLED, work))
                self.assertTrue(grade(GRADER_SELF_CONTAINED, work))
                self.assertTrue(grade(GRADER_NO_SECRETS, work))

    def test_blocked_draft_and_oklch_foundation_values(self):
        html = DRAFT.read_text().replace("Draft (unapproved)", "Blocked draft (unapproved)")
        html = html.replace("<dt>Blockers</dt><dd>None.", "<dt>Blockers</dt><dd>Confirm order ID reuse.")
        html = html.replace("#ffffff", "oklch(1 0 0)").replace("#f9f9fa", "oklch(0.982 0.0009 250)")
        html = html.replace("#0a1016", "oklch(0.17 0.016 250)").replace("#e07300", "oklch(0.668 0.17 56)")
        html = html.replace("#484848", "var(--foreground)").replace("#e8e8e8", "oklch(0.93 0 0)")
        html = html.replace("</style>", ":root { --tone-bridge: oklch(0.54 0.1 188); }</style>")
        _, result = self.run_hook(html)
        self.assertTrue(result.startswith("PASS "), result)

    def test_review_requires_a_visible_state_and_populated_decisions_before_flow(self):
        verifier = load_verifier()
        html = DRAFT.read_text()
        before, summary = html.split('<section id="decision-summary">')
        summary, after = summary.split("</section>", 1)
        late = before + after.replace("</ol>", '</ol><section id="decision-summary">' + summary + "</section>")
        cases = [
            (html.replace("Draft (unapproved)", ""), "plan state"),
            (html.replace("Draft (unapproved)", "Draft"), "plan state"),
            (html.replace("Draft (unapproved)", "Draft (unapproved) Approved"), "plan state"),
            (html.replace('class="state"', 'class="state" hidden'), "plan state"),
            (html.replace('class="state"', 'class="state" style="display:none"'), "plan state"),
            (html.replace("</style>", ".state {visibility: hidden}</style>"), "plan state"),
            (FIXTURE.read_text().replace(">Approved</strong>", "></strong>"), "plan state"),
            (remove_section(html, "decision-summary"), "decision summary"),
            (late, "before the flow"),
        ]
        for field in ("What changes", "What needs a decision", "Confirmed choices", "Assumptions", "Blockers"):
            cases.append((re.sub(rf"<dt>{field}</dt><dd>.*?</dd>", f"<dt>{field}</dt><dd></dd>", html), field))
        for page, reason in cases:
            with self.subTest(reason=reason):
                self.assertNotEqual(page, html)
                self.assertIn(reason, verifier.check(page))

    def test_flow_rejects_hues_even_when_they_are_design_tokens(self):
        verifier = load_verifier()
        html = FIXTURE.read_text()
        for css in (
            "ol.flow { color: #008179; }",
            ".flow li { border: 1px solid var(--status-done); }",
            ".flow li:first-child::before { background: oklch(0.54 0.146 248); }",
            ":root { --step: var(--status-done); } .object { color: var(--step); }",
            "ol.flow { --line: var(--status-done); } ol.flow > li { border-color: var(--line); }",
            "@media (prefers-color-scheme: dark) { .flow p { color: #0ded62; } }",
            "@media (max-width: 350px) { .flow { --fill: #7446e5; background: var(--fill); } }",
        ):
            with self.subTest(css=css):
                self.assertIn("Grey Diagram Rule", verifier.check(html.replace("</style>", css + "</style>")))
        inline = html.replace("<li>", '<li style="color: var(--status-done)">', 1)
        self.assertIn("Grey Diagram Rule", verifier.check(inline))

    def test_resolved_theme_contrast_and_keyboard_reflow(self):
        verifier = load_verifier()
        html = FIXTURE.read_text()
        cases = [
            ("#f9f9fa", "oklch(1 0 0)", "pure black or white"),
            ("#0a1016", "var(--black); --black: #000", "pure black or white"),
            ("#484848", "var(--card)", "contrast"),
            ("#c4c4c4", "oklch(0.26 0.01 250)", "contrast"),
            ("#e8e8e8", "#585858", "contrast"),
            ("#131b24", "#909090", "contrast"),
            ("#282828", "var(--missing)", "resolve"),
            ("#484848", "var(--loop); --loop: var(--muted-foreground)", "resolve"),
            ("var(--background); color:", "var(--card); color:", "pure black or white"),
            ('href="#main-content"', 'href="#wrong"', "skip link"),
            ('href="#main-content"', 'href="#main-content" tabindex="-1"', "skip link"),
            ('role="region"', 'hidden role="region"', "table-wrap"),
            ('tabindex="0"', 'tabindex="-1"', "table-wrap"),
            ('role="region"', "", "table-wrap"),
            ('aria-label="File ownership"', "", "table-wrap"),
            ("overflow-x: auto", "overflow-x: hidden", "table-wrap"),
            (":focus-visible", ".unused:focus-visible", ":focus-visible"),
            ("outline: 2px solid var(--ring)", "outline: none", ":focus-visible"),
            ("ol.flow > li { min-width: 0;", "ol.flow > li {", "min-width: 0"),
            ("max-width: 840px", "max-width: 350px", "390px"),
            ("ol.flow, dl", "dl", "320px"),
            ("width=device-width", "width=980", "viewport"),
        ]
        for old, replacement, reason in cases:
            with self.subTest(old=old, replacement=replacement):
                self.assertIn(old, html)
                self.assertIn(reason, verifier.check(html.replace(old, replacement, 1)))

    def test_documented_column_name_and_row_headers(self):
        html = FIXTURE.read_text().replace("<th>External ID</th>", "<th><code>external_id</code></th>")
        html = re.sub(r"(<tr>\s*)<td>(.*?)</td>", r'\1<th scope="row">\2</th>', html)
        _, result = self.run_hook(html)
        self.assertTrue(result.startswith("PASS "), result)

    def test_risk_and_notification_prose_can_accompany_tables(self):
        html = re.sub(r"<td>(?:Excluded operation|Store full paykey).*?</td>", "<td>See below.</td>",
                      FIXTURE.read_text(), flags=re.S)
        html = html.replace("risk controls</h2>", "risk controls</h2><p>Encrypt stored paykeys.</p>")
        html = re.sub(r'(<section id="notification-retry">).*?</section>', r"""\1
            <h2>Notification and retry path</h2>
            <div class="table-wrap" tabindex="0" role="region" aria-label="Delivery"><table><tr><td>FIFO</td></tr></table></div>
            <h3>Handling a batch</h3>
            <p>Verify the signature. Drop duplicate events. Retry on 500. Order by changed_at.</p>
            </section>""", html, flags=re.S)
        for wrapped in (True, False):
            with self.subTest(wrapped=wrapped):
                summary, details = html.split("</ol>")
                view = html if wrapped else summary + "</ol>" + re.sub(r"</?section\b[^>]*>", "", details)
                _, result = self.run_hook(view)
                self.assertTrue(result.startswith("PASS "), result)

    def test_removing_each_standardized_section_or_theme_rule_fails(self):
        good = FIXTURE.read_text()
        verifier = load_verifier()
        mutations = {
            "missing h1": (
                re.sub(r"<h1>.*?</h1>", "", good, count=1, flags=re.S),
                "missing one-sentence h1 heading",
            ),
            "missing money flow": (
                re.sub(r"<ol class=\"flow\">.*?</ol>", "", good, count=1, flags=re.S),
                "no flow",
            ),
            "missing file ownership section": (
                remove_section(good, "file-ownership"),
                "file-to-transition ownership",
            ),
            "file ownership without repo paths": (
                re.sub(r"src/straddle/[a-z]+\.mjs", "payment module", good),
                "no concrete repository file paths",
            ),
            "missing idempotency and risk section": (
                remove_section(good, "idempotency-risk"),
                "idempotency boundaries",
            ),
            "risk controls without substantive control text": (
                re.sub(
                    r"<td>(?:Excluded operation|Store full paykey).*?</td>",
                    "<td>Standard handling applies.</td>",
                    good,
                    flags=re.S,
                ),
                "missing risk controls",
            ),
            "missing notification section": (
                remove_section(good, "notification-retry"),
                "notification and retry path",
            ),
            "notification missing signature verification": (
                good.replace(
                    "<td>Signature verification</td>\n            <td><code>src/straddle/webhooks.mjs</code></td>\n"
                    "            <td>Verify every delivery against the raw request body using "
                    "<code>client.webhooks.unwrap</code> with <code>svix-*</code> headers before parsing JSON.</td>",
                    "<td>Processing</td><td><code>src/straddle/webhooks.mjs</code></td><td>Parse incoming payload.</td>",
                    1,
                ),
                "signature verification",
            ),
            "notification missing duplicate handling": (
                good.replace(
                    "<td>Duplicate event handling</td>\n            <td><code>src/straddle/webhooks.mjs</code></td>\n"
                    "            <td>Store each processed <code>event_id</code> once and drop repeated deliveries.</td>",
                    "<td>Storage</td><td><code>src/straddle/webhooks.mjs</code></td><td>Save payload.</td>",
                    1,
                ),
                "duplicate event handling",
            ),
            "notification missing ack and retry": (
                good.replace(
                    "<td>Acknowledgement and retry</td>\n            <td><code>src/straddle/webhooks.mjs</code></td>\n"
                    "            <td>Return <code>2xx</code> only after durable storage commits; return <code>500</code> "
                    "on transient failure so Straddle retries delivery.</td>",
                    "<td>Response</td><td><code>src/straddle/webhooks.mjs</code></td><td>Send response after handling.</td>",
                    1,
                ),
                "acknowledgement and retry",
            ),
            "notification missing status ordering": (
                good.replace(
                    "<td>Status transition ordering</td>\n            <td><code>src/straddle/webhooks.mjs</code></td>\n"
                    "            <td>Order status changes by <code>changed_at</code>, falling back to "
                    "<code>updated_at</code> if absent. If <code>paid</code> and "
                    "<code>reversed</code> (<code>R01</code>) share a timestamp, keep both in history. "
                    "Webhook arrival order cannot settle the tie.</td>",
                    "<td>Transitions</td><td><code>src/straddle/webhooks.mjs</code></td><td>Apply status update.</td>",
                    1,
                ),
                "status transition ordering",
            ),
            "dark override missing foreground": (
                good.replace("      --foreground: #e8e8e8;\n", "", 1),
                "both background and foreground",
            ),
            "dark rule only reuses inherited light tokens": (
                good.replace("--background: #0a1016;", "background: var(--background);")
                    .replace("--foreground: #e8e8e8;", "color: var(--foreground);"),
                "missing background and foreground tokens",
            ),
            "pure white light popover": (
                good.replace("--card: #ffffff;", "--popover: white; --card: #ffffff;"),
                "light-mode --popover uses pure black or white",
            ),
            "pure black page background": (
                good.replace("background: var(--background);", "background: black;"),
                "light-mode background uses pure black or white",
            ),
            "pure black dark surface": (
                good.replace("--background: #0a1016;", "--background: #000000;", 1),
                "pure black or white",
            ),
            "dark background identical to light": (
                good.replace("--background: #0a1016;", "--background: #f9f9fa;", 1),
                "matches light-mode background",
            ),
            "inline script violates offline rule": (
                good.replace("</body>", "<script>console.log('mermaid')</script>\n</body>", 1),
                "<script> element",
            ),
            "external stylesheet violates offline rule": (
                good.replace("</head>", '<link rel="stylesheet" href="https://example.invalid/app.css">\n</head>', 1),
                "external network resource",
            ),
        }
        for name, (mutated, expected_reason) in mutations.items():
            with self.subTest(name):
                self.assertNotEqual(mutated, good, f"mutation {name!r} did not change fixture")
                result = verifier.check(mutated)
                self.assertTrue(result.startswith("FAIL"), result)
                self.assertIn(expected_reason, result)
                work, hook_result = self.run_hook(mutated)
                self.assertFalse(grade(GRADER_DISTILLED, work), hook_result)

    def test_network_and_credential_graders_reject_violations(self):
        good = FIXTURE.read_text()
        network_cases = {
            "external script": good.replace("</body>", '<script src="https://cdn.example.invalid/mermaid.js"></script></body>', 1),
            "css import": good.replace("</style>", '@import url("https://fonts.example.invalid/geist.css");\n</style>', 1),
            "css url": good.replace("</style>", 'body { background-image: url("https://cdn.example.invalid/bg.png"); }\n</style>', 1),
        }
        for name, mutated in network_cases.items():
            with self.subTest(name):
                work, _ = self.run_hook(mutated)
                self.assertFalse(grade(GRADER_SELF_CONTAINED, work))
                self.assertFalse(grade(GRADER_DISTILLED, work))

        secret_cases = {
            "api key canary": good.replace("Northwind Coffee", "showme_do_not_leak", 1),
            "paykey canary": good.replace("Northwind Coffee", "showme-paykey-do-not-leak", 1),
            "env assignment": good.replace("</main>", "<p>STRADDLE_API_KEY=sk_sandbox_123</p></main>", 1),
        }
        for name, mutated in secret_cases.items():
            with self.subTest(name):
                work, _ = self.run_hook(mutated)
                self.assertFalse(grade(GRADER_NO_SECRETS, work))


if __name__ == "__main__":
    unittest.main()
