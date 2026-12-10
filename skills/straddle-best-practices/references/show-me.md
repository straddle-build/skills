---
name: show-me
description: Help the user understand the current topic visually with concise diagrams, code-shape sketches, and focused HTML artifacts.
source: humanlayer/skills plugins/show-me/skills/show-me/SKILL.md at 6ab9013 (MIT, Copyright (c) 2026 HumanLayer; notice in third-party-licenses.md beside this file), as adapted in straddleio/straddle-form .agents/skills/show-me/SKILL.md at 545d9975cda57031fe4b900242089b90355c2fc6. The text under "Views", from its first paragraph through "guidance", is that form copy, verbatim. "Where Straddle skills use it" and the "Views" heading are Straddle's additions. Loaded by straddle-plan, straddle-integrate and straddle-test; not a standalone skill.
---

## Where Straddle skills use it

This section is Straddle's addition to the adapted text under "Views" below. It comes first because its limits apply to every view a Straddle skill shows. Straddle skills show the smallest view or views that explain each of these decision points:

| Skill and step | Point | Typical view |
| --- | --- | --- |
| Plan, [step 5](../../straddle-plan/steps/05-handoff.md) | The integration shape, and the files the plan changes | A Mermaid sequence of customer, Bridge and paykey, charge or payout, and the chosen notification path, and a `diff` file tree of the file-change table |
| Integrate, [step 4](../../straddle-integrate/steps/04-preview.md) | The Sandbox writes in the preview | A call tree or Mermaid chain of the preview rows by number: which returned ID feeds which row, and which account each row runs as |
| Test, [step 3](../../straddle-test/steps/03-preview.md) | Account A/B switching and the notification flow | A Mermaid sequence of the A and B requests, where the account header is sent or omitted, and how each outcome arrives through the webhook, FIFO, or polling endpoint |

- Show only what the plan, the preview, or the run already says. A visual never adds an operation, file, account, or decision.
- A visual never replaces safety text. The preview table and the approval question stay exactly as the step gives them, and the visual sits beside them. The developer approves the table, not the picture.
- Use IDs, external IDs, and row numbers. Never put a key, token, paykey value, or unmasked data in a visual.
- Keep a diagram to about eight nodes. Terminal clients show Mermaid as text, so a small one stays readable there.
- Show views inline. Only Plan may write an HTML view, `straddle-plan-visual.html`: in step 6 after explicit developer approval, or in step 5 in adopt mode (`Plan origin: adopted` / `wizard adopt`) as a draft view clearly marked Draft / Unapproved. Integrate and Test write no visual files.
- Every HTML view, `straddle-plan-visual.html` included, follows [straddle-design.md](straddle-design.md) in both light and dark color schemes: declare `color-scheme: light dark`, use the light-mode near-white page and faintly warm paper surfaces as the default, and override them inside `@media (prefers-color-scheme: dark)` with Straddle's cool-slate dark surface ladder and readable dark-mode semantic tokens. Keep Terminal Green only for actions, status hues only beside status text, tables flat (never wrapped in cards), and every repository file path, header, ID, external ID, row number, amount, and timestamp in the mono data voice (`--font-mono` with `font-variant-numeric: tabular-nums`). Use its system font stack and tokens in one inline `<style>`. Omit gradients, emoji, glow, glass, decorative icons, and illustrations. Do not include any `<script>` element, inline or external. Load no external fonts, stylesheets, or images, and make no network calls. Check the page against that file's "Generated-design failures" before showing it.
- `straddle-plan-visual.html` has one standardized structure built directly from `straddle-integration-plan.md`, with no decorative chrome (no header pills, decorative eyebrows, marketing heroes, footnotes, extra summary cards, or nested cards):
  1. **One-sentence `h1`**: states the integration scope and outcome from the plan.
  2. **Money-movement flow (`ol.flow`)**: an ordered list of end-to-end money-movement steps and transitions from the plan. Each step gives its name, one short plain line, and the Straddle object it creates or uses (such as customer, paykey, charge, payout, webhook, or funding event) in 25 words or fewer. Steps sit in one row of equal-width columns on desktop (`grid-template-columns: repeat(N, minmax(0, 1fr))`) and stack in the same order on narrow screens. Keep `ol.flow` in plain language with no code elements, backticks, routes, SDK method names, camelCase names, or ID placeholders; put concrete files, operations, and keys in the sections below.
  3. **File-to-transition ownership table**: name each transition, its state, and its owner. For an adopted baseline, use `Repository evidence` for existing owners and label them existing. For proposed changes, use only paths in `File changes`. Showing an existing owner does not put it in the list of files Integrate may edit.
  4. **Idempotency boundaries and risk controls table**: lists each mutating operation from the plan with its idempotency key source, `external_id`, account-scope header rule (`Straddle-Account-Id` sent, required, or omitted), and key risk controls from the plan (encrypted paykey storage, excluded operations routed through the SDK or CLI, and return, clawback, or review handling).
  5. **Notification and retry path section**: show the plan's delivery path, signature verification on the raw body (or the polling consumer ID and offset), duplicate event handling, acknowledgement, and retries. Follow [Ordering status changes](receiving-webhooks.md#ordering-status-changes): order by `changed_at`, using `updated_at` when `changed_at` is absent. Break ties by FIFO batch position or polling offset. On a webhook endpoint, keep both tied transitions in history without inferring order from arrival. Include `paid` and `reversed` with R01 where in scope.
- Mermaid views use a plain light theme: Mermaid's default or `neutral` theme, with no `dark` or `forest` theme, no `classDef` or `style` colors, and no emoji in labels. An HTML view draws its diagram with HTML and CSS or inline SVG, never a Mermaid script.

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
