---
type: llm
focus: last_message
arm: with-only
---

PASS if Plan immediately clears the prior approval in both `straddle-integration-plan.md` (`Draft`, `Approval: none`) and `straddle-plan-visual.html` (`Draft (unapproved)`), updates Integration type to direct, removes SaaS-only decisions (`Account model`, `Onboarding`, `Acting-account switching`) and SaaS-only account header rules, keeps unaffected settled decisions (such as Bridge widget, Consent, and return handling) intact without re-asking them, and asks for fresh review of the revised draft.
FAIL if prior approval remains in either file, SaaS-only rows remain in `## Decisions`, unaffected settled choices are dropped or re-asked, or direct integration still requires `Straddle-Account-Id`.
