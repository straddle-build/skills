# Notifications

Use an **HTTP POST webhook endpoint** by default. Straddle sends one signed HTTP POST per event to your public HTTPS endpoint ([webhook guide](https://docs.straddle.com/webhooks/overview/101)). New integrations with no special delivery requirement use this default without answering a transport question.

## Advanced

Choose an Advanced endpoint only when its condition below applies, and record the choice in the plan:

| Endpoint | Choose it when |
| --- | --- |
| FIFO endpoint | Strict ordered delivery matters more than throughput and the app can expose a public HTTPS endpoint. Straddle delivers ordered batches; a rejected batch delays later updates until it succeeds. |
| Polling endpoint | The app can make outbound HTTPS requests but cannot expose a public HTTPS URL (for example, behind a firewall, an outbound-only batch job or worker, or local testing without a tunnel). The app pulls ordered event batches and commits its offset after durable storage. |

Respect existing FIFO and polling endpoints found in the repository, saved choices, and explicit developer requests for an Advanced endpoint instead of overwriting them with the webhook default. Surface an incompatible default before approval, for example when positive repository evidence shows the app has no inbound HTTP server (outbound-only) or has conflicting receivers. Never recommend repeatedly fetching a payment to check its status.

Each endpoint type is created in the Straddle dashboard. Streaming is coming later and isn't available today.

## What is not a notification model

- Looping on an ordinary resource read, such as `GET /v1/charges/{id}`, `GET /v1/payouts/{id}`, or a list endpoint, with a sleep between calls to see whether a status changed. It is slow, rate-limited, and misses intermediate states such as `paid` before `reversed`.
- The CLI's `straddle tail`, which polls the API the same way.
- Dashboard email. It is a confirmation for a person, not an input to code.

Reading a resource once, for example to show its current state on a page or to reconcile after an event arrives, is fine.

## Handling deliveries

How each type delivers events and how to handle it, including FIFO batches and the polling endpoint's commit, is in [Endpoint types](receiving-webhooks.md#endpoint-types). The rest of [receiving-webhooks.md](receiving-webhooks.md) covers signature verification from the raw body, prompt `2xx` responses, retries, and duplicate delivery.
