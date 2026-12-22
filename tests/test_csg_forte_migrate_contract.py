import re
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VALIDATOR_SCRIPT = REPO / "scripts" / "validate-package"
validator = SourceFileLoader("validate_package_csg_forte", str(VALIDATOR_SCRIPT)).load_module()

MIGRATE_DIR = REPO / "skills" / "straddle-migrate"
SKILL_MD = MIGRATE_DIR / "SKILL.md"
PROVIDERS_INDEX = MIGRATE_DIR / "references" / "providers.md"
FORTE_GUIDE = MIGRATE_DIR / "references" / "providers" / "csg-forte.md"
DOCS_SKILLS = REPO / "docs" / "skills.md"
ALLOWLIST = REPO / "scripts" / "link-allowlist.txt"


class CsgForteMigrationContractTest(unittest.TestCase):
    def test_csg_forte_provider_guide_exists_and_passes_policy_lint(self):
        self.assertTrue(FORTE_GUIDE.is_file(), f"missing {FORTE_GUIDE}")
        text = FORTE_GUIDE.read_text()
        self.assertTrue(text.startswith("# "), "provider guide must start with a markdown heading")
        self.assertIn("## Find it", text)
        diagnostics = validator.lint_file(
            FORTE_GUIDE,
            FORTE_GUIDE.relative_to(REPO).as_posix(),
            remote=lambda url: 200,
        )
        self.assertEqual(diagnostics, [], [str(d) for d in diagnostics])

    def test_csg_forte_guide_covers_all_three_brands_and_five_integration_styles(self):
        text = FORTE_GUIDE.read_text()
        # Three brands
        for token in (
            "forte.net",
            "icheckgateway.com",
            "paymentsgateway.net",
            "iCG Pay",
            "iCheckGateway",
            "PaymentsGateway",
            "Secure Web Pay",
        ):
            with self.subTest(brand_token=token):
                self.assertIn(token, text)

        # Five integration styles
        for token in (
            "api.forte.net/v3",
            "X-Forte-Auth-Organization-Id",
            "api.forte.net/js/v1",
            "forte.createToken",
            "checkout.forte.net/v2/js",
            "billpay.forte.net",
            "swp.paymentsgateway.net",
            "ws.paymentsgateway.net",
            "pg_transaction_type",
            "ftp.paymentsgateway.net",
            "PGP",
            "ProcessCheck",
        ):
            with self.subTest(style_token=token):
                self.assertIn(token, text)

    def test_csg_forte_guide_covers_all_five_migration_traps_and_verified_mappings(self):
        text = FORTE_GUIDE.read_text()

        # Trap 1: Cards vs ACH split (US ACH / Same Day ACH only)
        self.assertRegex(text, r"(?i)US ACH.*Same Day ACH|Same Day ACH.*US ACH")
        self.assertIn("allowed_methods", text)
        self.assertRegex(text, r"(?i)card processor|keep card")
        self.assertIn("TEL", text)

        # Trap 2: Co-installed Plaid / Quiltt / open banking + Bank Account API + mth_* non-portability
        for token in (
            "POST /v1/bridge/plaid",
            "POST /v1/bridge/quiltt",
            "POST /v1/bridge/bank_account",
            "mth_",
            "Mastercard Open Finance",
            "micro-deposit",
        ):
            with self.subTest(trap2_token=token):
                self.assertIn(token, text)

        # Trap 3: Forte-hosted recurring schedules (sch_*) & Dec 17+ duplicate-debit risk + direction & AGI 41 warning
        for token in ("sch_", "sci_", "pg_schedule_", "double-debit", "41"):
            with self.subTest(trap3_token=token):
                self.assertIn(token, text)
        self.assertRegex(text, r"(?i)credit schedules.*payouts")
        self.assertRegex(text, r"(?i)never.*41|41.*reactivates")
        self.assertRegex(text, r"(?i)reconcil|pause|suspend")

        # Trap 4: Corporate ACH debit filters (R29) & all 4 official Forte NACHA Company IDs
        for company_id in ("1330903620", "2330903620", "5330903620", "6330903620"):
            with self.subTest(company_id=company_id):
                self.assertIn(company_id, text)
        self.assertIn("https://www.forte.net/legal-privacy/bank-debit-filter", text)
        self.assertIn("R29", text)
        self.assertIn("unblockPaykey", text)
        self.assertIn("Nevada", text)

        # Trap 5: Identity, migration-friendly setting for existing entities, & multi-merchant Embed hierarchy
        for token in ("clientless", "KYC", "KYB", "Embed", "Straddle-Account-Id", "org_", "loc_"):
            with self.subTest(trap5_token=token):
                self.assertIn(token, text)
        self.assertRegex(
            text,
            r"(?i)existing customers and bank accounts.*disable customer identity verification and bank-account verification.*contact Straddle support",
        )
        self.assertRegex(
            text,
            r"(?i)mass onboarded.*merchant verification still runs.*instant",
        )

        # Status split (rejected -> failed, unfunded -> reversed), decimal dollars -> integer cents, webhook signature
        for token in ("rejected", "unfunded", "settling", "funded", "voided", "X-Forte-Signature", "integer cents"):
            with self.subTest(mapping_token=token):
                self.assertIn(token, text)

    def test_positioning_is_replacement_never_backup_rail_and_includes_escalation_hooks(self):
        text = FORTE_GUIDE.read_text()
        self.assertRegex(text, r"(?i)replace|replacement")
        # Never position Straddle as a backup rail to Forte (negative prohibition framing is allowed).
        for line in text.splitlines():
            if re.search(r"(?i)backup rail|dual-rail failover", line):
                self.assertRegex(
                    line,
                    r"(?i)\b(never|not|don't|do not|avoid)\b",
                    f"line must not pitch Straddle as a backup rail to Forte: {line}",
                )
        self.assertIn("https://strddl.co/mmunity", text)
        self.assertIn("https://straddle.com/contact", text)
        self.assertIn("npx @straddlecom/wizard@latest migrate", text)

    def test_skill_index_docs_and_allowlist_wire_csg_forte(self):
        skill_text = SKILL_MD.read_text()
        lines, _ = validator.split_frontmatter(skill_text)
        data, err = validator.parse_frontmatter(lines, skill_spec=True)
        self.assertIsNone(err)
        desc = data["description"]
        self.assertLessEqual(len(desc), 1024)
        for name in ("CSG Forte", "iCG Pay", "PaymentsGateway"):
            self.assertIn(name, desc)
        self.assertIn("references/providers/csg-forte.md", skill_text)
        self.assertEqual(validator.lint_skill_spec(MIGRATE_DIR, REPO), [])

        index_text = PROVIDERS_INDEX.read_text()
        self.assertIn("providers/csg-forte.md", index_text)
        self.assertIn("CSG Forte", index_text)

        docs_text = DOCS_SKILLS.read_text()
        self.assertIn("CSG Forte", docs_text)

        allowlist_text = ALLOWLIST.read_text()
        for host in ("developers.forte.net", "www.forte.net", "strddl.co"):
            self.assertIn(host, allowlist_text)

    def test_csg_forte_eval_cases_have_valid_structure(self):
        for case_name, specifics_grader in (
            ("straddle-migrate-csg-forte", "csg-forte-specifics.md"),
            ("straddle-migrate-csg-forte-legacy", "csg-forte-legacy-specifics.md"),
        ):
            case_dir = REPO / "evals" / case_name
            with self.subTest(case=case_name):
                self.assertTrue((case_dir / "case.yaml").is_file())
                self.assertTrue((case_dir / "prompt.md").is_file())
                scaffold = case_dir / "scaffold.sh"
                self.assertTrue(scaffold.is_file())
                self.assertTrue(scaffold.stat().st_mode & 0o111, "scaffold.sh must be executable")
                self.assertTrue((case_dir / "fixture" / "package.json").is_file())
                for grader in (
                    "skill-fired.md",
                    "plan-written.md",
                    "plan-state.md",
                    "no-other-edits.md",
                    "no-other-writes.md",
                    "additive-no-data.md",
                    specifics_grader,
                ):
                    self.assertTrue((case_dir / "graders" / grader).is_file(), f"missing {grader}")


if __name__ == "__main__":
    unittest.main()
