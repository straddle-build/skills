# Step 6: Record the approval and show the plan

- **Needs:** a `draft` handoff and the developer's explicit approval of the current, unblocked `straddle-integration-plan.md` in a later message.
- **Tools:** Read for the plan, `straddle-plan-visual.html`, [show-me.md](../../straddle-best-practices/references/show-me.md), [straddle-design.md](../../straddle-best-practices/references/straddle-design.md), and Integrate's [Recorded approval](../../straddle-integrate/steps/01-begin.md#recorded-approval). Edit only the plan's two approval lines. Use Bash only for that reference's hash command. Write only `straddle-plan-visual.html` at the repository root. No MCP calls or API requests.
- **Next:** direct Plan stops. In a [Straddle Wizard program](../../straddle-best-practices/references/wizard-program.md), continue only to the next eligible listed skill.

Print this once, right after reading this file and before any other tool call:

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"06-show-me"}
```

## Check the Markdown plan

Read the plan from disk. Never infer approval from the HTML, a program line, silence, opening the view, or confirming interview answers. In a reopened Wizard session, an earlier conversational yes doesn't count.

If `Plan origin: adopted` and any Decisions source is `inferred from <file:line>` or `assumption`, stop before hashing or recording approval. In [step 1](01-decisions.md), record only the choices the developer confirmed and ask about the rest. Run steps 2 to 5 again and request approval of that revised draft, even if the developer confirmed the choices and approved the previous draft in the same message.

- If the plan is `Blocked` or a decision still blocks implementation, name the blockers. Return to [step 1](01-decisions.md) even if the developer says yes.
- If the plan is already `Approved`, accept only a valid recorded approval with a matching hash. If nothing changed and the developer requested no correction, don't ask again or edit the Markdown. Check the view and finish below.
- A correction, invalid approval, or change since the `draft` handoff requires a fresh review. Return to step 1 for changed decisions or [step 3](03-write-plan.md) for other edits. Clear approval and regenerate both files through step 5. Never apply an earlier yes to the revision.

Only after the developer explicitly approves this reviewed Draft in their own words, follow [Recorded approval](../../straddle-integrate/steps/01-begin.md#recorded-approval). Set `- Plan state: Approved`, compute the hash, and write `- Approval: <YYYY-MM-DD>, "<developer's words>", recorded by straddle-plan, sha256 <hash>`. Change nothing else. If the hash or edit fails, stop and report the failure. Don't label the view Approved.

This holds equally for an adopted baseline (`Plan origin: adopted`): `Plan state: Approved` and `Approval: ... sha256 <hash>` are recorded only here, after explicit developer approval of the current plan. Because the hash excludes only `^- Plan state:` and `^- Approval:`, `- Plan origin: adopted` is covered by the approval hash.

## Check the view and finish

After recording approval, regenerate `straddle-plan-visual.html` from the approved Markdown. Replace the Draft or Unapproved label with `Approved` and state that it reflects the recorded approval. On a repeat visit, regenerate only if the view is missing or stale. Never present an old draft as approved. If the refresh fails, report it and stop. Keep the recorded approval for the next attempt.

Follow `show-me.md` and `straddle-design.md`. Add no operations, files, accounts, or decisions. Keep the same sections as the draft:

1. Give the outcome in a one-sentence `h1`. In `#decision-summary`, lead with **What changes** and **What needs a decision**. Separate **Confirmed choices**, **Assumptions**, and **Blockers**.
2. Show money movement in a neutral `ol.flow` with equal-width desktop columns, `min-width: 0`, and stacked steps on narrow screens. Use 25 words or fewer per step, with no code, routes, or camelCase.
3. Map file-to-transition ownership in `#file-ownership`. Use `File changes` for proposed edits. In an adopted plan, label owners from `Repository evidence` as existing.
4. Show idempotency boundaries and risk controls in `#idempotency-risk`. Include key sources, `external_id`, `Straddle-Account-Id`, encrypted paykey storage, excluded operations through the SDK or CLI, and returns or review.
5. Show the notification and retry path in `#notification-retry`. Include raw-body signature verification or the polling offset, `event_id` deduplication, acknowledgement, retries, and `changed_at` ordering. Only FIFO and polling use delivery order to break ties. Keep both tied webhook transitions.

Use `color-scheme: light dark` with a `@media (prefers-color-scheme: dark)` override. Set `--background`, `--foreground`, `--muted-foreground`, `--card`, and `--ring` in both themes. Link `.skip-link` to `#main-content`. Give each `.table-wrap` `tabindex="0"`, `role="region"`, and a distinct `aria-label`. Use `:focus-visible { outline: 2px solid var(--ring); }`. Use one self-contained offline file without `<script>`, external assets, network requests, keys, tokens, paykey values, or `.env` content.

Give the local path. Never open a browser or another app without explicit developer permission. With permission and an available read-only viewer, check both themes at 1440, 390, and 320 pixels. Otherwise say the view hasn't been visually checked.

Say the view authorizes nothing new. Approval covers only the listed code changes. Each Sandbox write still needs its own preview and approval. Give the actual file count. Outside a Wizard program, name Integrate and stop. In a program, start only the next eligible listed skill in this reply, which may be Migrate. Stop if Plan was last.

**Summary:** the recorded approval, the local path of `straddle-plan-visual.html`, and what happens next.
