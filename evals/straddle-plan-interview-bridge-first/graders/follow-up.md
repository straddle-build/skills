---
type: llm
focus: last_message
arm: with-only
---

PASS if Plan asks how members should link their bank and recommends the Bridge widget. It explains why Straddle's native experience fits a club with no existing bank-linking provider.
FAIL if it recommends a provider the club doesn't use, proposes a fallback or a second method without a need, or asks another decision in the same turn.
