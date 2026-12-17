---
name: interview
description: Interview the developer one question at a time until you share an understanding of the integration. Clarify terms as you go.
source: mattpocock/skills at d81f3a1 (MIT, Copyright (c) 2026 Matt Pocock; notice in third-party-licenses.md beside this file), the grilling skill (skills/productivity/grilling/SKILL.md) and the domain-modeling skill (skills/engineering/domain-modeling/SKILL.md) that its grill-with-docs skill runs together. Straddle's changes. Single-question turns use Q<n> and a Recommended answer with a tradeoff, numbered across turns, with no emoji. The agent reads files itself instead of dispatching sub-agents. The glossary and the decision log live in straddle-integration-plan.md, not in GLOSSARY.md or docs/adr/ in the developer's repository, so ADRs and multi-context glossaries are dropped. Loaded by straddle-plan step 1; not a standalone skill.
---

# Interview

## Grilling

Map the integration as a **design tree**. Each decision can open or rule out other branches. The **frontier** is the set of open decisions whose prerequisites are settled. Use it to pick one question, not as a questionnaire.

Find the facts yourself. Read the repository, installed SDK, and relevant Straddle references before you ask. Focus the interview on the business and payment decisions the developer's business must make (who pays whom, who bears the risk, fulfillment and reversal policies). Record routine supported engineering defaults unnumbered with `assumption (default)` as step 1 directs, and ask about them only when a concrete trigger holds.

Ask **one question per turn** about the highest-impact open business decision (or triggered default) on the frontier. Explain the concrete tradeoff, recommend an answer, then wait. Don't bundle independent choices under one number or offer to accept a list of defaults. Use this format:

```text
**Q<n>. <question title>**: <focused question explaining what needs to be decided and the concrete tradeoff>?

Recommended: <recommended answer>, because <one-line reason from the repository or Straddle reference>.
```

Number new questions from `Q1` or one past the highest number in the plan's Decisions log. Keep the original number when you resume or clarify an `open` decision. A clarification is the only question for that turn. Keep the exact `**Q<n>. <question title>**:` format, with no `(continued)` before the period. Use exactly one question mark (`?`) in the entire reply, at the end of the single `Q<n>` question. Don't add a second `?` in a closing restatement, an option, or a quoted phrase. If you briefly recap settled answers before the question, write them as plain statements with no question mark. Don't format a settled answer as a new `Q<n>.` question.

If the developer volunteers several answers, record every valid one. Recompute the frontier after each reply. Ask only the next question, or summarize for confirmation when no open decision remains.

## Domain modeling

Check the developer's answers against the Glossary, the code, and concrete examples. Resolve ambiguity before recording a choice.

### Challenge against the glossary

When the developer uses a term that conflicts with the plan's Glossary, or with Straddle's meaning of it, call it out immediately. "Your glossary defines 'refund' as a payout linked to a paid charge, but you seem to mean cancelling the charge. Which is it?"

### Sharpen fuzzy language

When the developer uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account': do you mean your user, the Straddle customer, or the embedded account? Those are different things."

### Discuss concrete scenarios

Test an unclear or contradictory answer against a specific case. "You ship the order when the charge reaches `paid`. Three days later, the bank returns it and the charge becomes `reversed` with R01. What does your business do next?" Explain why the payment status must change even though the order has shipped. Recommend flagging the order for review. Don't invent a collections policy such as blocking future orders.

### Cross-reference with code

When the developer states how something works, check whether the code agrees. If you find a contradiction, surface it: "Your `orders.ts` marks an order paid when the payment request returns, but you just said you fulfill on the `paid` event. Which is right?"

### Update the glossary inline

When a term is resolved, add it to the plan's Glossary right there. Don't batch these up: capture them as they happen. Write each as `**Term**: one or two sentences on what it is. _Avoid_: other words for it.`

- **Be opinionated.** When several words exist for one concept, pick the best one and list the others under `_Avoid_`.
- **Keep definitions tight.** Define what it is, not what it does.
- **Only terms specific to this integration.** General programming concepts don't belong.

The Glossary is totally devoid of implementation details. It is a glossary and nothing else.

### Record decisions inline

When a decision is settled, write it into the plan's Decisions log right there, with its source and the reason. Don't batch these up either.
