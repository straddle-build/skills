"""Check the Plan instructions Claude Code, Codex, and OMP receive, including resumed interviews."""
import json
import re
import unittest
from pathlib import Path

from tests.test_validate_package import run_cli

REPO = Path(__file__).resolve().parents[1]
PLAN = REPO / "skills" / "straddle-plan"
COMPANION = PLAN / "references" / "companion.md"


class CompanionContract(unittest.TestCase):
    def test_bundle_marker_is_a_regular_file_and_passes_policy(self):
        self.assertTrue(COMPANION.is_file())
        self.assertFalse(COMPANION.is_symlink())
        self.assertEqual(run_cli("--offline", str(COMPANION)), (0, []))
        text = COMPANION.read_text()
        self.assertNotRegex(text, r"`wizard[\s`]")
        self.assertNotRegex(text, r"(?i)\b(?:poll|watch|sleep|loop|tail|execute)\w*|"
                                  r"\.env\b|\.claude/settings|--session\b|--pid\b")

    def test_direct_plan_neither_launches_wizard_nor_grants_companion_tools(self):
        skill = (PLAN / "SKILL.md").read_text()
        self.assertIn("explicitly asks for Wizard Companion in Claude Code, Codex, or OMP", skill)
        steps = {path.name: path.read_text() for path in (PLAN / "steps").glob("*.md")}
        for text in (skill, steps["01-decisions.md"]):
            self.assertIn("Never launch Wizard automatically or start a second agent", text)
            self.assertRegex(text, r"explicit(?:ly)? .*?\]\((?:\.\./)?references/companion\.md\)")
        for text in (skill, *steps.values()):
            self.assertNotRegex(text, r"\b(?:straddle-)?wizard companion (?:open|receive|check|sync)\b|"
                                      r"\bMonitor\b|run_in_background|\bnotify\b|`bash`")
        tools = {name: next(line for line in text.splitlines() if line.startswith("- **Tools:**"))
                 for name, text in steps.items()}
        self.assertEqual({name for name, line in tools.items() if "Bash" in line}, {"02-sources.md", "06-show-me.md"})
        self.assertIn('Bash only for `straddle which "<capability>" --agent` and `straddle <command> --help`;',
                      tools["02-sources.md"])
        self.assertIn("Use Bash only for that reference's hash command and, when Companion is connected, the syncs in "
                      "[Finish or disconnect](../references/companion.md#finish-or-disconnect).", tools["06-show-me.md"])

    def test_opt_in_and_disclosure_precede_open_with_a_live_question(self):
        before, command, after = COMPANION.read_text().partition("`straddle-wizard companion open --client claude --json`")
        self.assertTrue(command)
        self.assertIn("explicitly asks to connect", before)
        self.assertIn("handoff alone isn't consent", before)
        disclosure = next(line for line in before.splitlines() if line.startswith("> "))
        for term in ("project path", "active question", "flow steps", "selected option", "confirmed decisions",
                     "plan approval status", "never exchange", "credentials", "API keys", "raw keystrokes",
                     "full transcripts", "approvals for plans or Sandbox writes"):
            self.assertIn(term, disclosure)
        self.assertIn("current question JSON on stdin", after)
        self.assertRegex(after, r"`fallback`.*returned `fallbackCommand`.*that command with `--plain`.*"
                                r"same project.*Allow.*chat.*`fallbackCommand` is absent.*"
                                r"`straddle-wizard` or `straddle-wizard --plain`.*receiving")
        self.assertRegex(after, r"`unsupported`.*continue.*chat")
        self.assertRegex(after, r"Pass the same `--client` value you used with `open` to every later Companion command")
        self.assertRegex(after, r"`Monitor`.*`straddle-wizard companion receive <runId> --client claude`.*timeout"
                                r".*isn't a disconnect")
        self.assertRegex(after, r"`Bash`.*run_in_background: true.*"
                                r"`straddle-wizard companion receive <runId> --client claude --once`.*Restart")

    def test_codex_requires_sandbox_approval_and_leaves_wake_to_wizard(self):
        before, command, after = COMPANION.read_text().partition("`straddle-wizard companion open --client codex --json`")
        self.assertTrue(command)
        self.assertRegex(before, r"(?m)^> .*never exchange.*approvals for plans or Sandbox writes")
        self.assertRegex(before, r"Codex CLI.*macOS and Linux, not native Windows.*inherit `CODEX_THREAD_ID`"
                                 r".*`CODEX_SESSION_ID`.*approve.*outside the sandbox.*stay in the sandbox.*in chat")
        self.assertRegex(after, r"^ outside the sandbox.*current question JSON on stdin")
        self.assertRegex(after, r"`connected` or `fallback`.*end the turn.*Don't use `Monitor`.*"
                                r"background shell receiver.*subagent in Codex")
        self.assertRegex(after, r"selects an option.*declines.*disconnects.*`codex queue`.*original Codex thread"
                                r".*draft prompt.*check Companion or answer in chat")

    def test_omp_receives_events_without_blocking_chat_or_reapplying_selections(self):
        before, command, after = COMPANION.read_text().partition("`straddle-wizard companion open --client omp --json`")
        self.assertTrue(command)
        self.assertRegex(before, r"(?m)^> .*never exchange.*approvals for plans or Sandbox writes")
        self.assertRegex(before, r"Oh My Pi \(OMP 19\.4\.9\).*macOS and Linux, not native Windows.*async `bash`"
                                 r".*`notify`.*inherit `PI_SESSION_ID`.*`PI_TERMINAL_OWNER_PID`.*`OMP_BASH_SESSION`"
                                 r".*native Windows.*in chat")
        self.assertRegex(after, r"^\. Pass the current question JSON on stdin")
        self.assertRegex(after, r"`fallback`.*Claude Code and OMP.*receiving immediately.*without waiting")
        receiver = after.split("### OMP\n", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(receiver, r"(?m)^For `connected` or `fallback`, start one `bash` receiver")
        self.assertIn("`straddle-wizard companion receive <runId> --client omp`", receiver)
        self.assertIn(r"""`notify: '^\{"event":'`""", receiver)
        self.assertRegex(receiver, r"`async: true`.*End the turn without calling `wait`.*draft prompt.*Restart.*timeout")
        self.assertRegex(receiver, r"replays earlier stdout.*`declined` or `disconnected` event first.*"
                                   r"Ignore replayed `selection` lines.*already handled")

    def test_flow_example_and_preview_identify_real_options(self):
        text = COMPANION.read_text()
        self.assertRegex(text, r"build `steps` from the files, endpoints, and providers.*repository")
        payload = re.search(r"```json\n(.*?)\n```", text, re.S)[1]
        self.assertLess(len(payload.encode()), 64 * 1024)
        question = json.loads(payload)["question"]
        self.assertRegex(question["number"], r"^Q[1-9]\d*$")
        options = {option["id"]: option for option in question["options"]}
        self.assertEqual(len(options), 2)
        self.assertIn("Plaid Link", options[question["recommendedOptionId"]]["label"])
        preview = json.loads(re.search(r'`(\{"kind":"preview".*?\})`', text)[1])
        self.assertIn("Bridge", options[preview["optionId"]]["label"])
        for option in options.values():
            self.assertTrue(option["steps"])
            for step in option["steps"]:
                self.assertTrue({"id", "title", "detail"} <= step.keys() <= {"id", "title", "detail", "object"})
        self.assertRegex(text, r"preview.*without answering.*advancing the revision")

    def test_chat_corrections_clear_a_selection_before_changing_decisions(self):
        text = COMPANION.read_text()
        self.assertRegex(text, r'Chat answers and corrections.*precedence.*Q1.*Q2.*sync `\{"question":null\}`'
                               r'.*clear any prior approval.*before editing decisions.*sync the next eligible question')

    def test_selection_checks_the_same_revision_before_a_conditional_edit(self):
        text = COMPANION.read_text()
        self.assertRegex(text, r"`straddle-wizard companion sync <runId> <revision> --client claude --json` in Claude "
                               r"Code, or `straddle-wizard companion sync <runId> <revision> --client codex --json` "
                               r"outside the sandbox in Codex")
        self.assertIn("`straddle-wizard companion sync <runId> <revision> --client omp --json`", text)
        self.assertRegex(text, r"`selection` event in Claude Code or OMP.*never in parallel")
        self.assertRegex(text, r"`selection`.*never in parallel")
        self.assertRegex(text, r"Wizard notification.*selection in Codex.*check Companion in Codex or OMP\..*"
                               r"never in parallel:\s*1\. Read")
        read, check, edit, sync = re.findall(r"^\d+\. (.+)$", text, re.M)
        self.assertIn("Read `straddle-integration-plan.md`", read)
        self.assertIn("`straddle-wizard companion check <runId> <revision> --client claude --json` in Claude Code", check)
        self.assertIn("`straddle-wizard companion check <runId> <revision> --client codex --json` outside the sandbox "
                      "in Codex", check)
        self.assertIn("`straddle-wizard companion check <runId> <revision> --client omp --json`", check)
        self.assertIn("when verifying a `selection` event, the event", check)
        self.assertIn("For a Codex notification or a manual check, use the selection from the check result", check)
        for field in ("valid: true", "revision", "questionId", "optionId", "optionLabel"):
            self.assertIn(field, check)
        self.assertRegex(edit, r"Edit `straddle-integration-plan.md` only if chat hasn't superseded the answer\."
                               r".*entire previous `## Decisions` block")
        self.assertRegex(sync, r"next open question is ready, save its open row and sync it using the checked revision")
        self.assertRegex(sync, r'research it first, sync `\{"question":null\}`.*then save the next open row and sync '
                               r"that question.*before you ask it or end the turn")
        self.assertRegex(text, r"Every open question you ask in chat must also be the question shown in the pane\. "
                               r'Send `\{"question":null\}` and stop there only at the interview summary or when '
                               r"moving to step 2")
        self.assertRegex(text, r"valid: false.*edit conflict.*discard.*Reread the plan.*sync the current open question")

    def test_chat_approval_refreshes_the_pane_and_disconnect_preserves_answers(self):
        text = COMPANION.read_text()
        self.assertIn("never approve the plan, code edits, or Sandbox writes", text)
        self.assertRegex(text, r"Only the developer can approve.*explicitly in chat")
        self.assertRegex(text, r'step 6.*Plan state: Approved.*approval hash.*straddle-plan-visual\.html'
                               r'.*sync `\{"question":null\}`.*verifies.*\*\*Approved\*\*')
        finish = (PLAN / "steps" / "06-show-me.md").read_text().split("## Check the view and finish")[1]
        self.assertRegex(finish, r"If Companion is connected.*companion\.md.*after recording approval.*approval hash")
        self.assertRegex(text, r"`declined`.*`disconnected`.*Keep all confirmed decisions.*same open question in chat")
        self.assertRegex(text, r'STRADDLE_ABORT.*\{"kind":"detach"\}')

    def test_resumed_interviews_load_the_same_skill_decision_step_and_interview_reference(self):
        skill = (PLAN / "SKILL.md").read_text().split("\n---\n", 1)[1].lstrip("\n")
        numbered = ["\n".join(f"{number}\t{line}" for number, line in enumerate(path.read_text().splitlines(), 1))
                    for path in (PLAN / "steps" / "01-decisions.md", PLAN / "references" / "interview.md")]
        histories = list((REPO / "evals").glob("straddle-plan-interview-*/history.jsonl"))
        self.assertTrue(histories)
        for path in histories:
            with self.subTest(case=path.parent.name):
                messages = [json.loads(line)["message"] for line in path.read_text().splitlines()]
                blocks = [block for message in messages if message["role"] == "user"
                          and isinstance(message["content"], list) for block in message["content"]]
                self.assertEqual([block["text"].partition("\n\n")[2] for block in blocks
                                  if block.get("text", "").startswith("Base directory for this skill:")], [skill])
                results = [block["content"] for block in blocks if block["type"] == "tool_result"]
                for file in numbered:
                    self.assertIn(file, results)
