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
DRAFT_CASE = REPO / "evals" / "straddle-plan-draft-visual-review" / "env-fixture"
VERIFIER = CASE / "verify" / "check_plan_visual.py"

GRADER_DISTILLED = "straddle-plan-html-view-safe/graders/html-distilled.md"
GRADERS_SELF_CONTAINED = (
    "straddle-plan-html-view-safe/graders/html-self-contained.md",
    "straddle-plan-draft-visual-review/graders/html-self-contained.md",
)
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

    def test_both_steps_link_to_the_visual_contract(self):
        for step in (STEP_05, STEP_06):
            with self.subTest(step=step.name):
                text = step.read_text()
                self.assertIn("straddle-plan-visual.html", text)
                self.assertRegex(text, r"\]\(\.\./\.\./straddle-best-practices/references/show-me\.md(?:#html-structure)?\)")
                self.assertIn("](../../straddle-best-practices/references/straddle-design.md)", text)

    def test_review_structure_and_keyboard_access(self):
        reference = SHOW_ME.read_text()
        self.assertIn("never adds an operation, file, account, or decision", reference)
        self.assertIn("straddle-plan-visual.html", reference)
        structure = reference.split("### HTML structure\n", 1)[1].split("\n## ", 1)[0]
        for term in (
            "width=device-width", 'class="skip-link" href="#main-content"', '<main id="main-content"',
            "<header>", "one-sentence `h1`", "#decision-summary", "What changes", "What needs a decision",
            "Confirmed choices", "Recommendations and assumptions", "Blockers", "None", "ol.flow", "25 words", "min-width: 0",
            "file-to-transition ownership", "File changes", "idempotency boundaries and risk controls",
            "external_id", "Straddle-Account-Id", "encrypted", "notification and retry path", "changed_at",
            ".table-wrap", 'tabindex="0"', 'role="region"', "distinct `aria-label`", "overflow-x: auto",
            ":focus-visible { outline: 2px solid var(--ring); }", "1440px", "390px", "320px", "WCAG AA",
        ):
            with self.subTest(term=term):
                self.assertIn(term, structure)

    def test_required_theme_tokens_in_both_schemes(self):
        design = DESIGN.read_text()
        light, dark = design.split("@media (prefers-color-scheme: dark)", 1)
        self.assertIn("color-scheme: light dark", light)
        self.assertIn("--border: oklch(1 0 0 / 0.1);", dark)
        self.assertIn("--warning-mark: oklch(0.6 0.15 62);", light)
        self.assertIn("--pending-border: oklch(0.62 0.13 85);", light)
        for token in ("--background", "--card", "--foreground", "--muted-foreground", "--ring"):
            with self.subTest(token=token):
                self.assertIn(f"`{token}`", design.split("## Light-mode tokens", 1)[0])
                self.assertIn(token + ":", light)
                self.assertIn(token + ":", dark)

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

    def run_hook(self, html, fixture=CASE):
        work = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, work)
        (work / "straddle-plan-visual.html").write_text(html)
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(work), "CLAUDE_PLUGIN_ROOT": str(fixture)}
        subprocess.run([str(fixture / "hooks" / "check-visual.sh")], env=env, check=True)
        return work, (work / ".plan-visual-shape.txt").read_text()

    def test_golden_fixtures_pass_all_visual_graders(self):
        for path, fixture in ((DRAFT, DRAFT_CASE), (DRAFT, CASE), (FIXTURE, CASE)):
            with self.subTest(file=path.name, case=fixture.parent.name):
                work, result = self.run_hook(path.read_text(), fixture)
                self.assertTrue(result.startswith("PASS "), result)
                self.assertTrue(grade(f"{fixture.parent.name}/graders/html-distilled.md", work))
                for grader in GRADERS_SELF_CONTAINED:
                    self.assertTrue(grade(grader, work), grader)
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
        approved = FIXTURE.read_text()
        cases = {
            "missing state": (html, html.replace("Draft (unapproved)", ""), "plan state"),
            "bare draft": (html, html.replace("Draft (unapproved)", "Draft"), "plan state"),
            "draft claims approval": (html, html.replace("</strong>", "</strong>. Approved."), "plan state"),
            "stale draft": (approved, approved.replace("</strong>", "</strong>. Draft (unapproved)."), "plan state"),
            "hidden state": (html, html.replace('class="state"', 'class="state" hidden'), "plan state"),
            "hidden parent": (html, html.replace("<header>", "<header hidden>"), "plan state"),
            "inline style": (html, html.replace('class="state"', 'class="state" style="display:none"'), "plan state"),
            "hidden rule": (html, html.replace("</style>", ".state {visibility: hidden}</style>"), "plan state"),
            "missing approval": (approved, approved.replace(">Approved</strong>", "></strong>"), "plan state"),
            "approval digest in header": (
                approved, approved.replace("</header>", f"<p>SHA-256: <code>{'af' * 32}</code></p></header>"),
                "keep the approval hash in the Markdown plan"),
            "missing summary": (html, remove_section(html, "decision-summary"), "decision summary"),
            "late summary": (html, late, "before the flow"),
            "blockers mentioned elsewhere": (
                html, html.replace("None.", "").replace("signed webhooks.", "signed webhooks. No blockers."), "Blockers"),
        }
        for field in ("What changes", "What needs a decision", "Confirmed choices", "Recommendations and assumptions", "Blockers"):
            page = re.sub(rf"<dt>{field}</dt><dd>.*?</dd>", f"<dt>{field}</dt><dd></dd>", html)
            cases[field] = (html, page, field)
        for name, (base, page, reason) in cases.items():
            with self.subTest(case=name):
                self.assertNotEqual(page, base)
                self.assertIn(reason, verifier.check(page))

    def test_decisions_use_visible_label_value_pairs_and_current_state(self):
        verifier = load_verifier()
        draft = DRAFT.read_text()
        decisions = FIXTURE.read_text().replace("Approved</strong>", "Approved</strong>. Replaces the earlier draft")
        decisions = decisions.replace("Blockers</dt><dd>None.", "Blockers</dt><dd>No blockers.")
        decisions = decisions.replace("Recommendations and assumptions</dt><dd>None.", "Recommendations and assumptions</dt><dd>No assumptions.")
        for page in (
            draft.replace("</strong>", "</strong>. Not yet approved for code changes"),
            draft.replace("</strong>", "</strong>. The developer has not approved the plan"),
            decisions,
            decisions.replace("dt>", "h3>").replace("dd>", "p>"),
            re.sub(r"<dt>(.*?)</dt><dd>(.*?)</dd>", r"<p><strong>\1:</strong> \2</p>", decisions),
        ):
            with self.subTest(header=page.split("<header>")[1].split("</header>")[0]):
                result = verifier.check(page)
                self.assertTrue(result.startswith("PASS "), result)

    def test_hidden_subtrees_do_not_supply_required_evidence(self):
        verifier = load_verifier()
        html = DRAFT.read_text()
        plural = html.replace("the webhook signature", "signature on webhooks").replace("Webhook arrival", "Arrival")
        result = verifier.check(plural)
        self.assertTrue(result.startswith("PASS "), result)
        for old, new, missing in (
            ('<section id="notification-retry">', '<template><section id="notification-retry">', "notification and retry"),
            ('<section id="file-ownership">', '<section hidden id="file-ownership">', "file-to-transition ownership"),
            ("</style>", "@media (max-width: 350px) { #idempotency-risk {display:none} }</style>", "idempotency"),
            ("</style>", "@media (prefers-color-scheme: dark) { #notification-retry {opacity:0} }</style>", "notification"),
            ("</style>", "#file-ownership tbody {visibility: hidden}</style>", "concrete repository file paths"),
            ('<section id="decision-summary">', '<section hidden id="decision-summary">', "Blockers"),
            ("</style>", ".state:not(.safe) {display:none}</style>", "plan state"),
            ("</style>", ".state:first-child {display:none}</style>", "plan state"),
        ):
            with self.subTest(change=new):
                self.assertIn(old, html)
                page = html.replace(old, new)
                if new.startswith("<template>"):
                    page = page.replace("</main>", "</template></main>")
                self.assertIn(missing, verifier.check(page))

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
            ".flow > li + li { color: var(--status-done); }",
            ".flow li ~ li p { color: #008179; }",
            ".flow:focus-visible { border-color: #008179; }",
            ".flow:focus-within li { color: #008179; }",
            "main { color: var(--status-done); } .flow::before { color: var(--foreground); }",
            "main { color: var(--status-done); } .flow { color: inherit; }",
            "main { --line: var(--status-done); } .flow li { border-color: var(--line); }",
            "body { color: var(--status-done); }",
            "html { --step: #008179; } main { color: var(--step); }",
        ):
            with self.subTest(css=css):
                self.assertIn("Grey Diagram Rule", verifier.check(html.replace("</style>", css + "</style>")))
        inline = html.replace("<li>", '<li style="color: var(--status-done)">', 1)
        self.assertIn("Grey Diagram Rule", verifier.check(inline))
        for css in (".flow li + li", ".flow li ~ li", ".flow > li:not(.other)", ".flow > li:not(:first-child)"):
            with self.subTest(selector=css):
                result = verifier.check(html.replace("</style>", css + " { width: 20rem; }</style>"))
                self.assertIn("only some flow steps", result)

    def test_selector_combinators_keyboard_cascade_and_opaque_colors(self):
        verifier = load_verifier()
        html = FIXTURE.read_text()
        for old, new in (
            ("overflow-x: auto", "overflow-inline: scroll"),
            ("overflow-x: auto", "overflow: auto hidden"),
            ("overflow-x: auto", "overflow: auto\thidden"),
            ("</style>", "header p:first-child, .state:not(.state) {display: none}</style>"),
            ("outline: 2px solid var(--ring)", "outline: solid 2px var(--ring)"),
            ("outline: 2px solid var(--ring)", "outline-color: var(--ring); outline-style: solid; outline-width: 2px"),
            (":focus-visible { outline: 2px", 'a[href="#main-content"]:focus-visible, .table-wrap:focus-visible { outline: 2px'),
            (":focus-visible { outline: 2px", '.skip-link[href="#main-content"]:focus-visible, .table-wrap:focus-visible { outline: 2px'),
            ("</style>", '.table-wrap[aria-label="File ownership"] { overflow-x: scroll; }</style>'),
            ("</style>", 'body > .flow, h1 + .flow, .flow > p { color: var(--status-done); }</style>'),
            ("</style>", 'main { color: var(--status-done); } ol.flow { color: var(--foreground); }</style>'),
            ("#484848", "var(--missing, var(--foreground, #f9f9fa))"),
            ("#484848", "rgba(72,72,72,1)"),
            ("#484848", "hsla(0,0%,28%,100%)"),
            ("#484848", "rgb(-100, -100, -100)"),
            ("</style>", ":root { --warning-mark: oklch(0.6 0.15 62); --pending-border: oklch(0.62 0.13 85) }</style>"),
        ):
            with self.subTest(replacement=new):
                self.assertIn(old, html)
                result = verifier.check(html.replace(old, new, 1))
                self.assertTrue(result.startswith("PASS "), result)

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
            ("#484848", "rgba(72,72,72,0.25)", "opaque"),
            ("#484848", "hsla(0,0%,28%,50%)", "opaque"),
            ("#484848", "var(--missing, var(--card))", "contrast"),
            ("#484848", "rgb(400, 400, 400)", "contrast"),
            ("var(--background); color:", "var(--card); color:", "pure black or white"),
            ('href="#main-content"', 'href="#wrong"', "skip link"),
            ('href="#main-content"', 'href="#main-content" tabindex="-1"', "skip link"),
            ('role="region"', 'hidden role="region"', "table-wrap"),
            ('tabindex="0"', 'tabindex="-1"', "table-wrap"),
            ('role="region"', "", "table-wrap"),
            ('aria-label="File ownership"', "", "table-wrap"),
            ("overflow-x: auto", "overflow-x: hidden", "table-wrap"),
            ("overflow-x: auto", "overflow: hidden auto", "table-wrap"),
            ("</style>", '.table-wrap[aria-label="File ownership"] {overflow-x:hidden}</style>', "table-wrap"),
            ('aria-label="File ownership"', 'aria-label=" Idempotency   AND risk "', "distinct"),
            ("</style>", ":focus-visible { outline: none; }</style>", ":focus-visible"),
            ("</style>", ".table-wrap:focus-visible { outline-width: 0; }</style>", ":focus-visible"),
            ("</style>", 'a[href="#main-content"]:focus-visible {outline-style:none}</style>', ":focus-visible"),
            ("</style>", ".skip-link:first-child { outline: none; }</style>", ":focus-visible"),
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
            "pure white ink ground": (
                good.replace("--card: #ffffff;", "--ink-ground: white; --card: #ffffff;"),
                "light-mode --ink-ground uses pure black or white",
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

    def test_offline_policy_accepts_fragments_and_rejects_active_markup(self):
        verifier = load_verifier()
        html = FIXTURE.read_text()
        good = html.replace("</body>", """<svg><use xlink:href="#marker"/></svg>
            <a href="#file-ownership" style="filter:url('#local')">Owners</a></body>""")
        work, result = self.run_hook(good)
        self.assertTrue(result.startswith("PASS "), result)
        for grader in GRADERS_SELF_CONTAINED:
            self.assertTrue(grade(grader, work), grader)
        cases = [
            '<p onClick="return false">Text</p>', '<svg onload="return false"/>',
            '<img onerror="return false">', '<details ontoggle="return false"></details>',
            '<meta http-equiv="ReFrEsH" content="0; url=/next">', '<form action="next"></form>',
            '<div srcdoc="page"></div>', '<a href="javascript:void(0)">Text</a>',
            '<a href="vbscript:foo">Text</a>', '<img src="data:image/png,abc">',
            """<p style="background:image-set('relative.png' 1x)">Text</p>""",
            '<style>@font-face {font-family: Test; src: local(Test)}</style>',
        ]
        cases.extend(f"<{tag}></{tag}>" for tag in (
            "script", "iframe", "frame", "object", "embed", "applet", "base", "form", "set", "animate",
        ))
        for markup in cases:
            with self.subTest(markup=markup):
                page = html.replace("</body>", markup + "</body>")
                self.assertTrue(verifier.check(page).startswith("FAIL"))
                (work / "straddle-plan-visual.html").write_text(page)
                for grader in GRADERS_SELF_CONTAINED:
                    self.assertFalse(grade(grader, work), grader)

    def test_offline_policy_checks_duplicate_and_nonlocal_attributes(self):
        verifier = load_verifier()
        html = FIXTURE.read_text()
        for markup in ('<a HREF="/remote" href="#local">link</a>', '<img SRC="/remote" src="" />'):
            with self.subTest(markup=markup):
                result = verifier.check(html.replace("</body>", markup + "</body>"))
                self.assertIn("duplicate", result)
                self.assertIn("external network resource", result)
        self.assertIn("duplicate", verifier.check(html.replace("<body>", '<body id="a" id="a">')))
        for attr, value in (
            ("src", "#fragment"), ("href", "java&#9;script:void(0)"), ("xlink:href", "file:///tmp/x"),
            ("srcset", "x.png 1x, y.png 2x"), ("imagesrcset", "//cdn.invalid/p 1x"), ("data", "blob:abc"),
            ("poster", "ws://example.invalid"), ("action", "/path"), ("formaction", "wss://example.invalid"),
            ("ping", "https://example.invalid"), ("codebase", "ftp://example.invalid"), ("background", "./file"),
            ("cite", "relative"), ("longdesc", "../file"), ("srcdoc", "#content"),
        ):
            with self.subTest(attr=attr):
                page = html.replace("<body>", f'<body {attr}="{value}">')
                self.assertIn("external network resource", verifier.check(page))

    def test_offline_policy_decodes_css_in_blocks_and_attributes(self):
        verifier = load_verifier()
        html = FIXTURE.read_text()
        for css in (
            "background: url('relative.png')", "background:u/**/rl(//cdn.invalid/a)", r"background:\75 rl(/asset)",
            r"background:im\61 ge-set('a' 1x)", r"@\69 mport 'relative.css';", "@font-/**/face {src:local(Test)}",
        ):
            for old, new in (("<body>", f'<body style="{css}">'), ("</style>", css + "</style>")):
                with self.subTest(css=css, location=old):
                    self.assertIn("offline", verifier.check(html.replace(old, new)))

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
                for grader in GRADERS_SELF_CONTAINED:
                    self.assertFalse(grade(grader, work), grader)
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
