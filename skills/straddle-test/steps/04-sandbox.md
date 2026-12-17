# Step 4: Sandbox scenarios

- **Needs:** step 3 summary with the approved rows.
- **Tools:** Read app state, stored events, committed offsets and references. Use the app's start command, browser automation, HTTP or application CLI, the selected SDK and approved Straddle CLI commands with `--agent`. Run the offline configuration checks before sending anything. No `straddle_api_write` writes.
- **Next:** [05-verify.md](05-verify.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-test","step":"04-sandbox"}
```

Check configuration again before the first request. When it is missing, send nothing: print `STRADDLE_ABORT` naming the missing key or environment, record every approved Sandbox scenario as `not run: configuration error`, and go to step 5, which still records discovery.

Follow [running-app checks](../references/running-app.md) for both run types. Start or connect to the approved app and confirm its Sandbox target before any write. If it won't start, the entry point is missing or the app cannot send the exact approved request, leave that flow unverified. Don't fall back to a direct API call. Run only the approved scenario rows, using Integrate's [execution rules](../../straddle-integrate/steps/05-execute.md) for reuse, returned IDs and stopping on errors. Use the SDK or CLI directly only for approved setup, simulations and checks outside the app action under test.

If the app needs the developer to sign in or connect a bank, explain why and pause there. Resume after they finish. If they skip Bridge, record `not run: needs the widget completed in a browser` and leave dependent rows unverified. Another bank method can't replace it. For any new write or retry not covered by the exact preview, go back to step 3. Never repeat a successful prerequisite just to resume a run.

For each scenario, record the evidence below. A create response only shows that Straddle accepted the request, for a charge typically with status `created`. Record that as the resource's initial status. `paid`, `reversed`, and `R01` count only when they arrive through the notification path.

Compare each resource's delivered transitions with its observed path in [sandbox-outcomes.md](../../straddle-best-practices/references/sandbox-outcomes.md#states-and-transitions). A different path is a finding to report, not a pass. A payout is the exception: record the last status it reached and each later status in [its states](../../straddle-best-practices/references/payouts.md#states-and-transitions) as `not observed`, and a payout that reaches `paid` is a new observation to report, not a failure. Offline tests remain the proof of its handlers.

- **Success.** Match the charge ID and acting account to the delivered `paid` event. Check that the app fulfilled the right order once.
- **Failure before funding.** Match the delivered `failed` and `R01` to the app's response. Check that it didn't fulfill or retry contrary to policy. A failed payment passes this check when the app handled it as agreed.
- **Return after shipment.** Run only the separately approved [funding sweep](#funding-sweep-for-the-return). Verify `paid`, then `reversed` with `R01` for the same charge. Confirm whether the order actually reached the agreed shipped or fulfilled state before the return, and compare its later state and any follow-up action with the plan's policy. Never assume automatic cancellation or retry. If the app never shipped before the return or a standard webhook tied `paid` and `reversed` before shipping could run, record the shipment effect as unverified and explain why. A decline before funding isn't a return.
- **Return ordering.** Record each delivered status, `data.status_details.changed_at`, return code, delivery position (polling offset or FIFO batch and position) and arrival time. Use [Ordering status changes](../../straddle-best-practices/references/receiving-webhooks.md#ordering-status-changes), breaking a tie by delivery order, never local arrival time. Check FIFO arrival order separately. Missing timestamps leave order unverified. Only the standard webhook tie described in [Test](../SKILL.md#markers) can leave ordering unverified without preventing a pass.
- **Customer review.** Check the customer in `review`, the payment status (`on_hold` for `risk_review` when delivered as documented), and the app's checkout response separately. A buyer can continue while Straddle holds the payment. A hold is neither failed nor completed, and Straddle controls releasing a `risk_review` hold ([customers and identity](../../straddle-best-practices/references/customers-identity.md)). Don't infer `paid` from approval or release. Observe the hold before any separately approved customer review decision. If the case requires a decision, verify its delivered result too.
- **Retry.** Repeat the exact create with the same idempotency key. It passes only when the repeated response returns the original resource ID, with `Idempotent-Replayed: true` when the response exposes it. Record the first and repeated responses' replay values separately. That live Sandbox response is the only evidence of server-side idempotency. A test or mock showing that the client resent the same key proves key preservation only. After an unknown result, an exact external-ID lookup that finds exactly one resource is recovery evidence that the resource exists once, not proof that the server enforced the key.
- **A/B switching.** Each result's account matches the account used for its request, and header-omitted operations were sent without the header. Take this from the application's request log or the SDK's `fetch` hook, not from inference.
- **Onboarding.** The API-created account resolved by exact external ID or by its account event, and used for an account-scoped payment.
- **Other matrix scenarios.** For each scenario taken from the matrix, the resource ID, acting account, and each transition its row names, as delivered through the notification path.
- **Notification.** Only events Straddle delivered for a resource this run created or reused count. Signed test deliveries you send to the receiver yourself, and Dashboard Testing or Svix Play example sends, prove the handler, which is step 2's row, not Straddle delivery, FIFO order, or a resource's lifecycle. For each delivered event: `webhook-id` or `event_id`, event type, status, account ID, and whether the handler stored it once. Judge delivery against [Endpoint types](../../straddle-best-practices/references/receiving-webhooks.md#endpoint-types): a webhook endpoint returned `2xx` per event, a FIFO endpoint's batches passed `svix-*` verification and were stored whole and in order before each `2xx`, and a polling consumer committed each batch's last offset. For a FIFO endpoint, record the batch sizes. For a polling endpoint, record the consumer ID and offsets.
- **Failed delivery.** Name the first stage that failed, in order. For a webhook or FIFO endpoint: the request reached the endpoint (not a proxy or login page), the signing headers were present, the signature verified, the body parsed, and the handler stored it. For a polling endpoint: the poll authenticated, the batch parsed, every event was stored, and the offset was committed. Record that stage with header names only, never values. A defect reproduced with synthetic deliveries explains a live failure only when the live delivery reached the same stage.

Wait at most ten minutes for transitions. Do not poll `GET /v1/charges/{id}`, payout, account, or list reads for status, and do not use `straddle tail`. When the window ends, record missing transitions as `not observed`. If Sandbox or the app doesn't support the combination, say which part couldn't run. Never substitute a different outcome or present `straddle webhook fire` as a real transaction.

## Funding sweep for the return

Everything in this section was observed in Sandbox and is not a documented API contract. It is a Sandbox test recipe: never carry the sweep, its timing or its account-wide effect into production code or guidance.

In Sandbox, a `reversed_insufficient_funds` charge reaches `paid` only when a funding sweep runs after its funds are released and before its return. Without one it goes `pending`, then `failed` with no `paid`, on SaaS and marketplace alike.

- **Timing.** Send the approved sweep row 70 to 90 seconds after the charge's first `pending` transition, by that event's delivered `changed_at`. Observed in Sandbox: sweeps about 65 and 80 seconds after `pending` gave `paid`, then `reversed` with `R01`; one 47 seconds after gave `failed` with no `paid`. The return came about five minutes after `pending`. Straddle doesn't document this window.
- **Scope.** The sweep is account-wide. It funds every unfunded charge on the acting account, including other testers', and can re-emit `paid` events for earlier charges under new event IDs. Record the funding event's ID and how many payments it covered.

**Summary for step 5:** each case, app entry point, starting and resulting app state, delivered events, and every resource created, reused or observed. Name unsupported combinations and missing observations.
