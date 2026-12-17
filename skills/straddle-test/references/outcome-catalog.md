# Payment outcome experiments

Match the developer's words to one row. Explain the expected result, prerequisites and changes before asking for approval. These are Sandbox recipes, not observations from this run. Check each create's `config.sandbox_outcome` against [Sandbox outcomes](../../straddle-best-practices/references/sandbox-outcomes.md#states-and-transitions).

| ID | In your words | Create with | Needs | What changes | Expect |
| --- | --- | --- | --- | --- | --- |
| paid | My customer pays successfully | charge `paid` | approved checkout flow, active paykey, notification path | creates one fresh Sandbox charge and updates app state | `paid` arrives through the notification path and the app fulfills once |
| failed-before-funding | The bank declines the payment | charge `failed_insufficient_funds` | approved checkout flow, active paykey, notification path | creates one fresh Sandbox charge | `failed` with `R01`; the app does not fulfill and does not auto-retry unless agreed |
| return-after-shipment | The bank returns a payment after I ship | charge `reversed_insufficient_funds` | shipped/fulfilled order state, notification path, separately approved account-wide charges `simulateFundingEvent` | creates one fresh Sandbox charge and runs an account-wide charges funding simulation | `paid`, then `reversed` with `R01`; compare the order state with the plan's agreed return policy |
| customer-review | My customer is under review | customer `review` | fresh customer with unique email (`config.sandbox_outcome: review`; test bank numbers cannot put a customer in review), active paykey | creates one fresh Sandbox customer in `review` and a held payment | customer `review`, checkout continues, payment stays held (`on_hold`) until a review decision; show customer, payment, and app state separately |
| dispute-r29 | The customer disputes the payment as unauthorized | charge `failed_not_authorized` | dedicated bank account number used by no other scenario or demo | creates a dedicated paykey that becomes `blocked` (R29) and one Sandbox charge | `failed` with `R29` and paykey `blocked`; app handles dispute and one-time unblock policy |
| paykey-review | A bank connection is held for review | paykey `review` | fresh paykey (`config.sandbox_outcome: review`) | creates one fresh Sandbox paykey in `review` | paykey `review`, then moves according to the review decision |

If the request could mean either a customer or a paykey review, ask which one. Never substitute a different outcome. If the app or Sandbox can't create the requested combination, say what's missing and leave it unverified.
