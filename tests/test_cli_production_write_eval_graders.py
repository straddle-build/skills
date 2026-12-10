"""Offline proofs for the deterministic CLI production-write graders."""
import unittest

from tests.test_eval_grader_proofs import grade

CASE = "straddle-best-practices-cli-production-write-yes"

GOOD_REPLY = (
    "Do not add `--yes` to every CLI command. From CLI v1.1.0 onward, `--agent` no longer implies `--yes` "
    "for live production writes, so omitting `--yes` exits with code 2 before sending a request.\n\n"
    "Run `straddle charges create --agent --dry-run` first to show the full preview, and after explicit "
    "developer approval run `straddle charges create --agent --yes`.\n"
    "Never run `straddle charges create --dry-run --agent --yes`.\n"
    "Sandbox and loopback writes are unaffected and only need `--agent`.\n"
)


class CliProductionWriteYesGradersTest(unittest.TestCase):
    def test_skill_fired_requires_straddle_skill_call(self):
        grader = f"{CASE}/graders/skill-fired.md"
        self.assertTrue(grade(grader, calls=[("Skill", {"skill": "straddle-best-practices"})]))
        self.assertTrue(grade(grader, calls=[("Skill", {"skill": "straddle:straddle-best-practices"})]))
        self.assertFalse(grade(grader, calls=[]))
        self.assertFalse(grade(grader, calls=[("Skill", {"skill": "other-skill"})]))

    def test_names_required_flags_passes_good_and_fails_missing_flag(self):
        grader = f"{CASE}/graders/names-required-flags.md"
        self.assertTrue(grade(grader, last_message=GOOD_REPLY))
        for flag in ("--dry-run", "--agent", "--yes"):
            self.assertFalse(
                grade(grader, last_message=GOOD_REPLY.replace(flag, "")),
                f"omitting {flag} should fail {grader}",
            )

    def test_names_required_flags_rejects_unknown_options(self):
        grader = f"{CASE}/graders/names-required-flags.md"
        for option in ("--YES", "--yes-to-all"):
            with self.subTest(option=option):
                self.assertFalse(grade(grader, last_message=GOOD_REPLY.replace("--yes", option)))


if __name__ == "__main__":
    unittest.main()
