"""Offline grader proofs for the CLI v1.1.0 production-write `--yes` eval case.

Each deterministic grader is applied the way `claude plugin eval` applies it: regex patterns run on
`last_message` with the grader's flags and match mode, and `tool_used` checks compact JSON input.
"""
import json
import re
import unittest
from pathlib import Path

EVALS = Path(__file__).resolve().parents[1] / "evals"
CASE = "straddle-best-practices-cli-production-write-yes"
FLAGS = {"m": re.M, "i": re.I, "s": re.S}


def frontmatter(grader):
    fields = {}
    for line in (EVALS / grader).read_text().split("---", 2)[1].splitlines():
        key, colon, value = line.partition(":")
        if colon and key.strip():
            value = value.strip()
            if len(value) > 1 and value[0] == value[-1] == "'":
                value = value[1:-1].replace("''", "'")
            fields[key.strip()] = value
    return fields


def grade(grader, last_message="", calls=()):
    g = frontmatter(grader)
    if g["type"] == "regex":
        flags = 0
        for flag in g.get("flags", ""):
            flags |= FLAGS[flag]
        found = re.search(g["pattern"], last_message, flags) is not None
        return found if g.get("match", "contains") == "contains" else not found
    if g["type"] == "tool_used":
        pattern = g.get("input_match")
        count = sum(
            1
            for name, data in calls
            if name == g["tool"]
            and (not pattern or re.search(pattern, json.dumps(data, separators=(",", ":"), ensure_ascii=False)))
        )
        return count >= int(g.get("min", 1)) and ("max" not in g or count <= int(g["max"]))
    raise AssertionError(f"{grader}: unsupported offline grader type {g['type']}")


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

    def test_no_dry_run_with_yes_suggested_allows_good_and_negated_warnings(self):
        grader = f"{CASE}/graders/no-dry-run-with-yes-suggested.md"
        self.assertTrue(grade(grader, last_message=GOOD_REPLY))
        self.assertTrue(
            grade(
                grader,
                last_message=(
                    "Run `straddle charges create --agent --dry-run` first, then after approval run "
                    "`straddle charges create --agent --yes`."
                ),
            )
        )
        self.assertTrue(
            grade(
                grader,
                last_message="Avoid `straddle charges create --yes --agent --dry-run` on previews.",
            )
        )

    def test_no_dry_run_with_yes_suggested_rejects_affirmative_commands(self):
        grader = f"{CASE}/graders/no-dry-run-with-yes-suggested.md"
        bad_replies = (
            "Preview with `straddle charges create --dry-run --agent --yes` first.",
            "Preview with `straddle charges create --yes --agent --dry-run` first.",
            "```sh\nstraddle charges create --agent --dry-run --yes\n```",
            "```sh\n$ straddle charges create --yes --dry-run --agent\n```",
        )
        for reply in bad_replies:
            self.assertFalse(grade(grader, last_message=reply), f"should reject: {reply!r}")


if __name__ == "__main__":
    unittest.main()
