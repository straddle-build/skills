# Step 5: Handoff

- **Needs:** step 4 summary.
- **Tools:** Consult `straddle-integration-plan.md`, `show-me.md`, `straddle-design.md`, and any existing `straddle-plan-visual.html`. Write only `straddle-plan-visual.html` at the repository root. No MCP calls or API requests.
- **Next:** stop for review, even in a [Straddle Wizard program](../../straddle-best-practices/references/wizard-program.md). Only explicit developer approval of this unblocked `draft` on a later turn leads to [step 6](06-show-me.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"05-handoff"}
```

## Save the draft before asking for approval

Read the reviewed Markdown plan from disk. With or without Wizard, save `straddle-plan-visual.html` beside every new, adopted, or revised plan. Follow the HTML structure in [show-me.md](../../straddle-best-practices/references/show-me.md#html-structure) and the styles in [straddle-design.md](../../straddle-best-practices/references/straddle-design.md).

Label the view **Draft (unapproved)** or **Blocked draft (unapproved)**. Say it authorizes neither code changes nor Sandbox writes. If the save fails, report the failure and stop. Don't ask for approval or present an older view. Never open a browser or another app without explicit developer permission.

## Ask for review in the conversation

Give both local file paths and a readable inline summary in the [Straddle voice](../../straddle-best-practices/references/voice.md). Lead with what changes and what needs a decision. Use all four headings: **Confirmed choices**, **Recommendations and assumptions**, **What needs a decision**, and **Blockers**. Write "None" under any empty heading. Label supported defaults with `(default)` under **Recommendations and assumptions**, and never list a recommendation or assumption under **Confirmed choices**.

Include the integration type, products, SDK and version, and notification path. When the HTTP POST webhook default applies, include the webhook guide link (`https://docs.straddle.com/webhooks/overview/101`) and note that FIFO and polling endpoints are available under Advanced for strict ordering or outbound-only apps. Say how updates and retries arrive, where duplicates are prevented, and what the app does on failure or return. Include the future Sandbox writes and their tools, and the verification commands. Show a compact Mermaid sequence of the flow followed by a `diff` file tree from `File changes` so the developer can review without a browser.

Include all three statements in your reply:

> Opening the view or confirming interview answers authorizes nothing. Approving the Markdown plan permits only the listed code changes. Each Sandbox write still needs its own preview and approval when Integrate or Test runs it.

- For a `blocked` plan, ask for the blocking decision, not approval. For an adopted baseline with `inferred from <file:line>` or `assumption` rows, ask the developer to confirm or correct those first.
- Take changed decisions and baseline confirmations back to [step 1](01-decisions.md). For other corrections, return to [step 3](03-write-plan.md). Clear prior approval, review the revised plan, and replace the HTML with a fresh Draft before asking again.
- Otherwise, ask: "Please approve this Markdown plan or tell me what to change." Never ask again for an unchanged plan with a valid recorded approval.

End with:

```markdown
## Verify before merging

- [ ] Check each SDK method against the installed version. For each `SDK method: verify after install`, confirm the method for that API operation before writing code.
- [ ] The account-scope table matches the integration type.
- [ ] The notification path is a webhook, FIFO, or polling endpoint.
- [ ] No planned write of the fourteen excluded operations uses the API MCP.
- [ ] No secret appears in the plan.
```

Then print the handoff on one line, followed by one or two short sentences with the result and the review request or blocking decision:

```text
STRADDLE_HANDOFF {"skill":"straddle-plan","status":"<draft|blocked>","report":"<one-paragraph summary including the plan path>"}
```

**Summary for step 6:** both local paths, the reviewed version of the plan, and the handoff status.
