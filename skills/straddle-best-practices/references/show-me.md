---
name: show-me
description: Help the user understand the current topic visually with concise diagrams, code-shape sketches, and focused HTML artifacts.
source: humanlayer/skills plugins/show-me/skills/show-me/SKILL.md at 6ab9013 (MIT, Copyright (c) 2026 HumanLayer; notice in third-party-licenses.md beside this file), as adapted in straddleio/straddle-form .agents/skills/show-me/SKILL.md at 545d9975cda57031fe4b900242089b90355c2fc6. The text under "Views", from its first paragraph through "guidance", is that form copy, verbatim. "Where Straddle skills use it" and the "Views" heading are Straddle's additions. Loaded by straddle-plan, straddle-integrate and straddle-test; not a standalone skill.
---

## Where Straddle skills use it

The following limits take precedence over the general guidance in "Views", including its instructions to write or open a file. Never open another app or browser without the developer's explicit permission.

| Skill and step | Point | Typical view |
| --- | --- | --- |
| Plan, [step 5](../../straddle-plan/steps/05-handoff.md) | What changes and what needs a decision | A saved Draft HTML review, an inline Mermaid sequence of the payment and notification flow, and a `diff` file tree from the file-change table |
| Integrate, [step 4](../../straddle-integrate/steps/04-preview.md) | The Sandbox writes in the preview | A call tree or Mermaid chain of the preview rows by number: which returned ID feeds which row, and which account each row runs as |
| Test, [step 3](../../straddle-test/steps/03-preview.md) | Account A/B switching and the notification flow | A Mermaid sequence of the A and B requests, where the account header is sent or omitted, and how each outcome arrives through the webhook, FIFO, or polling endpoint |

A visual never adds an operation, file, account, or decision. Show only IDs, external IDs, row numbers, and facts from the plan, preview, or run. Never include credentials, tokens, paykey values, unmasked data, or environment file contents. Keep the preview table and approval question as the step gives them. The developer approves the plan or preview, not the picture.

Keep inline diagrams to about eight nodes so they also read as text. Use Mermaid's `neutral` theme, without `classDef`, `style` colors, or emoji.

Integrate and Test never create a visual file. When either records an approval of `straddle-integration-plan.md` and `straddle-plan-visual.html` already exists at the repository root, it refreshes that file in place with Edit. The refreshed view matches the approved Markdown plan and shows **Approved**, as [HTML structure](#html-structure) and [straddle-design.md](straddle-design.md) say. If the refresh fails, it reports the failure and stops. Never leave a Draft view beside an Approved plan.

### Plan review

In step 5, always save `straddle-plan-visual.html` beside `straddle-integration-plan.md` **before approval**. This applies to greenfield and adopt mode, with or without Wizard, including a handoff in an existing session. Give the local path and a readable inline summary with both diagrams so the developer can review the plan without a browser.

Mark the view **Draft (unapproved)** or **Blocked draft (unapproved)**. Neither authorizes code changes or Sandbox writes. On a correction, reset the Markdown approval, revise the plan, and regenerate the draft together. Don't leave an Approved view beside a revised draft.

Opening the view or confirming an interview answer grants no approval. Only after the developer explicitly approves the current unblocked Markdown plan does [step 6](../../straddle-plan/steps/06-show-me.md) record approval and refresh the same file to **Approved**. Integrate and Test refresh an existing view the same way when they record that approval. Remove the draft label. Don't ask again for an unchanged plan with valid recorded approval. Approval covers only the listed code changes. Each Sandbox write still needs its own preview and approval.

### HTML structure

Build one self-contained offline file from the current Markdown plan. Use semantic HTML, a viewport meta tag with `width=device-width`, and one inline `<style>`. Link only to fragments in the same file. No `<script>`, event handlers, forms, embedded pages, redirects, network requests, remote fonts, images, external stylesheets, or private packages.

Use the [Straddle design tokens](straddle-design.md) with `color-scheme: light dark` and a `@media (prefers-color-scheme: dark)` override. Define `--background`, `--card`, `--foreground`, `--muted-foreground`, and `--ring` in both themes.

Keep this reading order:

1. Start with `<a class="skip-link" href="#main-content">Skip to plan</a>` and `<main id="main-content">`. In a `<header>`, use a one-sentence `h1` for the scope and outcome. Follow it with the plan state in words and what it authorizes. Never rely on color alone.
2. Lead the review with `#decision-summary`. Label **What changes** and **What needs a decision**. Distinguish **Confirmed choices**, **Recommendations and assumptions** (supported defaults labeled `(default)`, assumptions, and inferences), and **Blockers**. Pair each label with its value from the plan, for example `<dt>Blockers</dt><dd>None</dd>`. Write **None** for each empty group. Never turn a recommendation or assumption into a confirmed choice.
3. Show money movement in `ol.flow`. Give each step a name, one short plain line, and the Straddle object it creates or uses, in 25 words or fewer. No code, backticks, routes, SDK methods, camelCase, or ID placeholders. Follow the Grey Diagram Rule. Keep steps and connectors neutral, with no status fills or product accents. Reserve product hues for their assigned products outside the flow. Use equal-width desktop columns (`grid-template-columns: repeat(N, minmax(0, 1fr))`), `min-width: 0` on children, and one column on narrow screens.
4. In the file-to-transition ownership table (`#file-ownership`), name each transition, its state, and its owner. For proposed edits, use only paths in `File changes`. In adopt mode, label owners from `Repository evidence` as existing. Showing them doesn't authorize Integrate to edit them.
5. In the idempotency boundaries and risk controls table (`#idempotency-risk`), give each write's idempotency key source, `external_id`, and `Straddle-Account-Id` rule. Include the plan's controls for encrypted paykey storage, excluded operations through the SDK or CLI, and returns, clawbacks, or review.
6. In the notification and retry path section (`#notification-retry`), give the delivery path, signature verification on the raw body or polling consumer ID and offset, duplicate `event_id` handling, acknowledgement, and retries. Follow [Ordering status changes](receiving-webhooks.md#ordering-status-changes). Order by `changed_at`, falling back to `updated_at` if absent. Break ties by FIFO batch position or polling offset. Keep tied webhook transitions in history without inferring order from arrival. Include `paid` and `reversed` with R01 where in scope.

Keep tables flat on the page. Wrap each table in a `.table-wrap` with `overflow-x: auto`, `tabindex="0"`, `role="region"`, and a distinct `aria-label`. Give the skip link and scroll regions a visible keyboard focus ring with `:focus-visible { outline: 2px solid var(--ring); }`.

Keep the approval hash in the Markdown plan. In the Approved header, name the plan and the approval date instead. Let long paths and identifiers outside tables wrap with `code { overflow-wrap: anywhere; }`. Keep `table code { white-space: nowrap; }` inside the scroll regions.

Check keyboard navigation, WCAG AA contrast, and reflow without sideways page overflow at 1440px, 390px, and 320px in light and dark mode. If no permitted viewer is available, give the path and say what you couldn't verify.

## Views

Help the user understand the current topic of conversation visually. Skip the preamble and keep prose brief. Pick the smallest view that makes the key point clear.

- Show logic or an algorithm as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

- Show runtime control flow as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

- Show UI structure as a component tree, including state and module boundaries that matter:

```tsx
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

- Show file responsibility or a broad refactor as a shallow file tree:

```text
src/
├── commands/       # parses user actions
├── sessions/       # owns session state
└── transport/      # sends API requests
```

- Show component interaction, control flow, or data flow with Mermaid:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: choose command
    UI->>Daemon: send expanded prompt
    Daemon-->>UI: stream result
```

- Use `diff` when the point is what changes and the surrounding shape already exists. Match the diff shape to the topic.

For a component change:

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

For a file-layout change:

```diff
 src/
 ├── commands/
+│   └── show-me.ts       # expands the slash command
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

For a call-tree or call-stack change:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

For a state or control-flow change:

```diff
 on(save)
-  write content
+  if content is unchanged
+    return cached result
+  write new content
+  invalidate cache
```

- Show the whole block when most of it is new, when omitted context would hide ownership or order, or when the user needs a copyable target shape:

```ts
function expandSkill(command: string): string {
  const skillName = command.slice(1)
  return `use the ${skillName} skill`
}
```

- For a visual UI, layout, state comparison, or concept too dense for Mermaid, write one focused HTML file that fits the point. Match the product's colors, type, spacing, and components; use real labels and data; support desktop and mobile. Open it through the available browser or the operating system's supported file opener. If opening is unavailable, provide the file path and report that visual verification remains unperformed.

### guidance

Place each visual next to the short text it supports. Keep only the calls, files, props, states, and boundaries needed to answer the user's current question or the options to resolve the current discussion point.

You may use one of these, you may use several, it is unlikely you will use all of them. Use your judgement and don't overwhelm the user.

<!-- markdownlint-disable-file MD041 -->
