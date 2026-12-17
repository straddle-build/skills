# App shape and approval checks

Build one runnable path. Keep the UI, server-side SDK calls, and payment state easy to find and change. Serve only the UI files, never the project folder or server source.

## Follow the money

For a bike repair deposit, show a repair ticket and the amount due. Let the developer preview creating a fictional customer, connect a Sandbox bank account, and preview the charge. Prepare each write separately using the actual IDs from the previous result. Wait for an active paykey before charging. Keep the full paykey token on the server and encrypt it if stored. Collect payment authorization separately from approval to send a Sandbox request.

For a payout, start with what the business owes and show who will receive it. For a merchant payment, resolve the merchant on the server. Never choose the first account in a list. Direct accounts omit `Straddle-Account-Id`. For merchant payments, apply the [account table](../../straddle-best-practices/references/account-scope.md) to each operation, including customer and bank connection creation. If the acting account is missing or ambiguous, block that action and explain what's missing.

## Preview each write

1. Resolve the request on the server. Show Sandbox, `https://sandbox.straddle.com`, the integration type, the acting account or reason for omitting it, operation, SDK method, and a masked payload summary. Include the amount, date, external ID, and literal idempotency key where applicable. Explain what will change.
2. Store the exact request on the server with a SHA-256 hash of its canonical payload. Bind the preview to the session, target, account, operation, identifiers, and hash. Give the browser an opaque, short-lived, single-use preview ID, not the request or credentials.
3. Require a deliberate confirmation such as **Send this Sandbox charge**. Use a same-origin POST with session and CSRF checks. Reject direct submissions, changes, expired previews, and replays. Recompute the payload hash and check the target and account immediately before sending. Consume the approval atomically. A denial or mismatch sends nothing. Never submit on page load, refresh, or restart.
4. Give each logical create a stable external ID and a 10 to 40 character idempotency key. Preserve the attempt across restarts. If the result is unknown, look up the exact external ID once or show a fresh preview for a retry with the same key. After a validation `400`, use a new key for the corrected attempt. Never start a second payment to recover the first.

## Show what happened

Keep these three answers visible after each action, including a failure:

| View | Example after submission |
| --- | --- |
| App state | Repair booked. Deposit not yet confirmed. |
| Straddle Sandbox state | Charge ID and `pending` from the actual response. If nothing was sent, say so. |
| Pending items | Waiting for a payment update. Explain which event or developer action comes next. |

Use a verified webhook when public HTTPS is available. A local loopback app has no public URL, so it polls `/events` through a Sandbox polling endpoint. Use one that's already configured. If none is configured, before the first payment tell the developer how to create a Sandbox polling endpoint in the Straddle Dashboard and where its polling token goes, so the app can show the payment clearing. Follow [delivery and deduplication rules](../../straddle-best-practices/references/receiving-webhooks.md). If the developer skips the endpoint, explain the gap and keep later transitions unverified. Never poll ordinary resources for status. Don't expose a local server publicly to get a webhook.

A customer in review can continue checkout. Show customer review and an `on_hold` payment separately when Straddle reports them. Don't mark the order paid. For an error, show the affected action, safe status and request ID if available, and a specific recovery step. Never render raw responses, keys, tokens, bank details, or personal data.
