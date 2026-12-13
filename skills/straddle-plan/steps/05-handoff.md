# Step 5: Handoff

- **Needs:** step 4 summary.
- **Tools:** Read for `straddle-integration-plan.md`, [show-me.md](../../straddle-best-practices/references/show-me.md), [straddle-design.md](../../straddle-best-practices/references/straddle-design.md), and any existing `straddle-plan-visual.html`. Write only `straddle-plan-visual.html` at the repository root. No shell commands, MCP calls, or API requests.
- **Next:** stop for review, even in a [Straddle Wizard program](../../straddle-best-practices/references/wizard-program.md). Only explicit developer approval of this unblocked `draft` on a later turn leads to [step 6](06-show-me.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"05-handoff"}
```

## Save the draft before asking for approval

Read the reviewed Markdown plan from disk. Always write `straddle-plan-visual.html` beside it, including after every correction. This applies to greenfield and adopted plans, direct use without Wizard, an existing-session handoff, and a Wizard launch. If the save fails, report the failure and stop. Don't ask for approval or present an older view.

Follow `show-me.md` and `straddle-design.md`. Use a one-sentence `h1`. Label the view **Draft (unapproved)** or **Blocked draft (unapproved)** in text. Say it authorizes neither code changes nor Sandbox writes. Include only what the plan says, in this order:

1. In `#decision-summary`, lead with **What changes** and **What needs a decision**. Separate **Confirmed choices**, **Assumptions**, and **Blockers**. Say "None" for an empty group.
2. Show money movement in a neutral `ol.flow` with equal-width columns, `min-width: 0`, and stacked steps on narrow screens.
3. Map file-to-transition ownership in `#file-ownership`. Use `File changes` for proposed edits and `Repository evidence` for existing owners in an adopted plan.
4. Show idempotency boundaries and risk controls in `#idempotency-risk`, including key sources, `external_id`, `Straddle-Account-Id`, and encrypted paykey storage.
5. Show the notification and retry path in `#notification-retry`, including duplicate handling and status ordering by `changed_at`.

Keep the HTML self-contained and offline. Never include `<script>`, external assets, keys, tokens, paykey values, or `.env` content.

Use `color-scheme: light dark` with a `@media (prefers-color-scheme: dark)` override. Set `--background`, `--foreground`, `--muted-foreground`, `--card`, and `--ring` in both themes. Link `.skip-link` to `#main-content`. Give each `.table-wrap` `tabindex="0"`, `role="region"`, and a distinct `aria-label`. Use `:focus-visible { outline: 2px solid var(--ring); }`. Never open a browser or another app without explicit developer permission.

## Ask for review in the conversation

Give the local file paths and a readable inline summary in the [Straddle voice](../../straddle-best-practices/references/voice.md). Lead with what changes and what needs a decision, separating confirmed choices, assumptions, and blockers. Include the integration type, products, SDK and version, notification path, future Sandbox writes and their tools, and verification commands. Show a compact Mermaid sequence of the flow and a `diff` file tree from `File changes` so the developer can review without a browser.

Opening the view or confirming interview answers authorizes nothing. Approving the Markdown plan permits only the listed code changes. Each Sandbox write still needs its own preview and approval when Integrate or Test runs it.

- For a `blocked` plan, ask for the blocking decision, not approval. For an adopted baseline with `inferred from <file:line>` or `assumption` rows, ask the developer to confirm or correct those first.
- Take changed decisions and baseline confirmations back to [step 1](01-decisions.md). For other corrections, return to [step 3](03-write-plan.md). Clear prior approval, review the revised plan, and replace the HTML with a fresh Draft before asking again.
- Otherwise, ask the developer to approve this Markdown plan or say what to change. Never ask again for an unchanged plan with a valid recorded approval.

End with:

```markdown
## Verify before merging

- [ ] Every SDK method in the plan exists in the installed SDK version.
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
