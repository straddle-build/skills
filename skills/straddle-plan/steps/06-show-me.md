# Step 6: Record the approval and show the plan

- **Needs:** a `draft` handoff and the developer's explicit approval of the current, unblocked `straddle-integration-plan.md` in a later message.
- **Tools:** Consult `straddle-integration-plan.md`, `straddle-plan-visual.html`, `show-me.md`, `straddle-design.md`, and Integrate's [Recorded approval](../../straddle-integrate/steps/01-begin.md#recorded-approval). Run that reference's hash command. In the plan, Edit only the two approval lines. Write or Edit `straddle-plan-visual.html` at the repository root. Sync only when Companion is connected, as described in [Finish or disconnect](../references/companion.md#finish-or-disconnect). No MCP calls or API requests.
- **Next:** direct Plan stops. In a [Straddle Wizard program](../../straddle-best-practices/references/wizard-program.md), continue only to the next eligible listed skill.

Print this once, right after reading this file and before any other tool call:

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"06-show-me"}
```

## Check the Markdown plan

Read the plan from disk. Never infer approval from the HTML, a program line, silence, opening the view, confirming interview answers, or leaving `assumption (default)` rows in the plan. In a reopened Wizard session, an earlier conversational yes doesn't count.

If `Plan origin: adopted` and any Decisions source is `inferred from <file:line>` or `assumption`, stop before hashing or recording approval. In [step 1](01-decisions.md), record only the choices the developer confirmed and ask about the rest. Run steps 2 to 5 again and request approval of that revised draft, even if the developer confirmed the choices and approved the previous draft in the same message.

- If the plan is `Blocked` or a decision still blocks implementation, name the blockers. Return to [step 1](01-decisions.md) even if the developer says yes.
- If the plan is already `Approved`, accept only a valid recorded approval with a matching hash. If nothing changed and the developer requested no correction, don't ask again or edit the Markdown. Check the view and finish below.
- A correction, invalid approval, or change since the `draft` handoff requires a fresh review. Return to step 1 for changed decisions or [step 3](03-write-plan.md) for other edits. Clear approval and regenerate both files through step 5. Never apply an earlier yes to the revision.

Only after the developer explicitly approves this reviewed Draft in their own words, follow [Recorded approval](../../straddle-integrate/steps/01-begin.md#recorded-approval). Approving the reviewed Markdown plan approves the reviewed defaults shown in it alongside the developer's answers, covering only the listed code changes. Set `- Plan state: Approved`, compute the hash, and write `- Approval: <YYYY-MM-DD>, "<developer's words>", recorded by straddle-plan, sha256 <hash>`. Change nothing else. If the hash or edit fails, stop and report the failure. Don't label the view Approved.

This holds equally for an adopted baseline (`Plan origin: adopted`): `Plan state: Approved` and `Approval: ... sha256 <hash>` are recorded only here, after explicit developer approval of the current plan. Because the hash excludes only `^- Plan state:` and `^- Approval:`, `- Plan origin: adopted` is covered by the approval hash.

## Check the view and finish

After recording approval, regenerate `straddle-plan-visual.html` from the approved Markdown. Follow the HTML structure in [show-me.md](../../straddle-best-practices/references/show-me.md#html-structure) and the styles in [straddle-design.md](../../straddle-best-practices/references/straddle-design.md). Replace the Draft or Unapproved label with `Approved` and state that it reflects the recorded approval.

On a repeat visit, regenerate only if the view is missing or stale. If the refresh fails, report it and stop. Keep the recorded approval for the next attempt. Never present an old draft as approved.

If Companion is connected, [refresh the pane](../references/companion.md#finish-or-disconnect) after recording approval and updating `straddle-plan-visual.html` so Wizard verifies the on-disk approval hash and displays **Approved**.

Never open a browser or another app without explicit developer permission.

In the closing reply, give the local path, the actual file count, and all three approval limits. For example:

> I recorded your approval in `straddle-integration-plan.md` and updated `<local path>/straddle-plan-visual.html`. The view grants no new permissions. Your approval covers only the listed code changes in `<count>` files. Each Sandbox write still needs its own preview and your approval.

Outside a Wizard program, name Integrate as the next step and stop. In a program, start only the next eligible listed skill in this reply, which may be Migrate. Stop if Plan was last.
