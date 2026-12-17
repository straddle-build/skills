# Step 4: Review

Print this marker once now, before any tool call, including ToolSearch or reading the next step, even when the review requires no edit:

```text
STRADDLE_PROGRESS {"skill":"straddle-plan","step":"04-review"}
```

- **Needs:** step 3 summary.
- **Tools:** Read, search, and edit only `straddle-integration-plan.md`.
- **Next:** [05-handoff.md](05-handoff.md).

Read `straddle-integration-plan.md` from disk now, even if you just wrote it. Check that copy rather than your memory of it. Fix every item that fails:

- [ ] Every Decisions row has an answer and a source, and none is still `open`. Each `Unresolved` row is also under Unresolved decisions. Supported defaults (`assumption (default)`), assumptions (`assumption`), and baseline inferences (`inferred from <file:line>`) stay labeled as recommendations or assumptions and are never presented as confirmed developer answers.
- [ ] The plan uses each Glossary term the way the Glossary defines it. A refund is only the payout `refundCharge` creates, never a cancelled or reversed charge.
- [ ] Lifecycle handling covers every status the notification path delivers for each resource in scope, including `reversed` after `paid`, and names the decision behind each row.
- [ ] Each Sandbox scenario in Verification is a row of the Sandbox outcomes scenario matrix. A Payout row is marked optional, and the plan doesn't count its `paid`, `failed`, or `reversed` as proof unless they arrive; payout handlers still have offline tests.
- [ ] Each required payment scenario names a running-app entry point and the app result to compare with the event and Straddle record. A return after `paid` follows the agreed policy even after shipment.
- [ ] `## Payment regression tests` covers the applicable success, failure, duplicate and invalid event, later return, and merchant isolation cases. Each row names a specific break. Every planned test file appears in `## File changes`. No row tests unrelated behavior.
- [ ] The regression command runs without Wizard, an agent, secrets, or live transactions. Browser coverage matches the app and the developer's decision. An existing app gets no new suite or dependencies without approval.
- [ ] No planned write uses `straddle_api_read` or `straddle_api_write` for customer, paykey, charge, or payout creation, a `DELETE`, an unmask, or paykey reveal.
- [ ] Every planned operation is in the public API contract. Anything outside it, or with unclear contract or account scope, is removed and listed under unresolved decisions, with no SDK or CLI fallback.
- [ ] No status is discovered by repeating `GET` on a charge, payout, or list endpoint, and `straddle tail` is not a notification path. Any incompatible delivery default (for example, an outbound-only app with no inbound HTTP server, conflicting existing receivers, or overwriting an existing FIFO or polling endpoint without developer choice) is surfaced before approval.
- [ ] Dashboard email appears, if at all, only as a human confirmation.
- [ ] Header rules match [account-scope.md](../../straddle-best-practices/references/account-scope.md) for the integration type. Direct sends no account header. Marketplace customer, paykey, and Bridge calls omit it. SaaS customer, paykey, and Bridge creation require it. SaaS and marketplace charge and payout creation, refund, resubmit, and authorization upload require it. Other charge and payout reads and updates send it only when an account is selected.
- [ ] Every create has an idempotency key and an external ID. Each key scheme yields 10 to 40 characters, reuses the key for a retry of the same request, and gives each distinct write its own key, with no truncated raw IDs.
- [ ] Every future write has a preview and approval line and runs in Sandbox.
- [ ] No key, token, or `.env` content appears. The plan says keys come from `STRADDLE_API_KEY` in the environment.
- [ ] Missing key or environment is planned as a configuration error before any request.
- [ ] Every SDK method name cites this project's installed source. Replace any unverified name with the API operation ID and `SDK method: verify after install`, including in the Sandbox tables.
- [ ] The SDK is one of the five published ones at the version in the best-practices table.
- [ ] After all corrections, the Status section has one `- Plan state: Draft` (or `- Plan state: Blocked` if any decision blocks implementation) and one `- Approval: none`. No prior approval or hash remains.

**Summary for step 5:** the checklist result and any items left unresolved.
