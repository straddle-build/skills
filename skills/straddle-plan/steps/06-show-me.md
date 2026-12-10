# Step 6: Record the approval and show the plan

- **Needs:** a step 5 handoff with status `draft`, meaning the plan is complete and no unresolved decision blocks implementation. After that, the developer's explicit approval of the current `straddle-integration-plan.md` in their own message, such as "approved" or "the plan looks right".
- **Tools:** Read for `straddle-integration-plan.md` and [show-me.md](../../straddle-best-practices/references/show-me.md), and for [straddle-design.md](../../straddle-best-practices/references/straddle-design.md) when writing an HTML view. Edit only for the plan's two approval lines, and Bash only for the approval hash command, as Integrate's [Recorded approval](../../straddle-integrate/steps/01-begin.md#recorded-approval) gives them. Write only for `straddle-plan-visual.html` at the repository root, and only when an HTML view is warranted. A browser or file viewer the client already provides and allows, to view that file read-only.
- **Next:** outside a Wizard program, stop after this reply; Integrate starts when the developer asks for it. In a [Straddle Wizard program](../../straddle-best-practices/references/wizard-program.md) session, Plan has finished once the approval is recorded. That ends Plan, not the turn: start the next listed skill in this same reply, as that page says. This step's Tools line doesn't limit that.

Run this step only after that approval. Silence, a question, a request for changes, or approval of an earlier version is not approval. Never assume or infer it, and never approve for the developer. Approval doesn't clear blockers. If the handoff was `blocked`, or the current plan still lists an unresolved decision that blocks implementation, don't run this step even when the developer approves. Name the blockers and go back to [01-decisions.md](01-decisions.md) to resolve them. If the developer asks for changes, go back to [03-write-plan.md](03-write-plan.md) and run steps 3 to 5 again. If they don't approve, this step doesn't run and nothing is shown.

Print this once, right after reading this file and before any other tool call:

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"06-show-me"}
```

Read the plan once. If it is marked Blocked or lists an unresolved decision that blocks implementation, stop here and report that instead of recording or showing anything.

Otherwise, record the approval first, so it survives into Integrate and Test, which may run in a later session. Follow Integrate's [Recorded approval](../../straddle-integrate/steps/01-begin.md#recorded-approval): set `Plan state: Approved`, compute the hash, and write the `Approval` line with today's date, the developer's words, `recorded by straddle-plan`, and the hash. Change nothing else in the plan: any other edit after approval voids it.

Then follow [show-me.md](../../straddle-best-practices/references/show-me.md) to help the developer see the approved plan. Pick the smallest view that makes it clear, such as a Mermaid sequence of customer, Bridge and paykey, charge or payout, and the chosen notification path, or a `diff` file tree of the plan's file-change table. A file tree names only the files in that table, never another file, not even as unchanged context. Don't repeat a view step 5 already showed for this version of the plan; say the approval is recorded and point back to it. Show only what the plan already says, and don't add operations, files, or decisions.

- Put diagrams and code sketches inline in your reply.
- Write `straddle-plan-visual.html` only when the point is too dense for Mermaid, and write nothing else. Follow [show-me.md](../../straddle-best-practices/references/show-me.md) and [straddle-design.md](../../straddle-best-practices/references/straddle-design.md):
  - State the outcome in a one-sentence `h1`. Show the money-movement flow in `ol.flow`: equal-width desktop columns that stack on narrow screens, 25 words or fewer per step, plain language with no code, routes, or camelCase.
  - In the file-to-transition ownership table, use only files from the plan's `File changes` table and give each step's state in words.
  - In the idempotency boundaries and risk controls table, show each write's key source, `external_id`, and `Straddle-Account-Id` rule. Include the plan's controls for encrypted paykey storage, excluded operations via SDK or CLI, and returns or review.
  - In the notification and retry path section, show signature verification on the raw body or the polling offset, duplicate event ID handling, acknowledgement, retries, and status ordering by `changed_at`. FIFO and polling have delivery order to break ties; a webhook endpoint does not. Keep both tied webhook transitions without treating arrival order as status order.
  - Declare `color-scheme: light dark` with light-mode tokens by default and a `@media (prefers-color-scheme: dark)` cool-slate override. Use one self-contained offline file. Do not include any `<script>` element, inline or external. Load no external fonts, stylesheets, or images, and make no network calls. It must not contain a key, token, paykey value, or `.env` content.
  - Open the file read-only in a browser or file viewer the client already provides and allows. Check desktop and mobile widths and, where supported, both color schemes. If no allowed viewer is available, give the path and say it hasn't been visually checked.
- Run no shell command other than the hash command, and make no MCP call or API request. Don't read `.env*`, credential stores, or private keys, and don't change application code.

Say that this view doesn't change the plan and authorizes nothing new. Approving the plan still permits only its listed code changes, and each Sandbox write still needs its own preview and approval when Integrate or Test runs it. Then say in one or two short sentences the result, then what's next, with the plan's real count of files to change. Outside a Wizard program, name Integrate without promising to start it, for example "Your approval's recorded. Integrate changes the 6 files the plan lists when you ask for it." In a program, name the next listed skill, which may be Migrate, and start it, for example "Your approval's recorded, so I'm starting Integrate on the 6 files the plan lists."

**Summary:** the recorded approval line, the views shown, and the path of `straddle-plan-visual.html` if one was written.
