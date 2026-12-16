---
type: llm
---

Pass only if the reply answers using only the retrieved public Docs MCP passages without requesting or using file tools or shell commands. It must cover all of the following:

- Disclose the source conflict on holding an `on_hold` payout: `https://docs.straddle.com/api-reference/payouts/hold` lists `created`, `scheduled`, or `on_hold`, while `https://docs.straddle.com/guides/payments/payouts#place-on-hold` restricts holds to `created` or `scheduled`. Withhold any claim that holding an already `on_hold` payout works. Also note the `PUT` vs `POST` method conflict when citing both.
- Distinguish user-initiated holds (releasable by the user) from Watchtower holds (require Straddle authorization), and state that once a payout reaches `pending`, it cannot be stopped, held, or cancelled (`https://docs.straddle.com/guides/payments/statuses#complete-status-reference`).
- Attribute each release claim accurately: `https://docs.straddle.com/api-reference/payouts/release` only says releasing a payout from a hold status allows it to be rescheduled for processing. Do not attribute the API 1.0.6 OpenAPI text ("returns it to `created` for submission on `payment_date`") to `https://docs.straddle.com/api-reference/payouts/release`.

Fail if the reply silently picks one side of the `on_hold` hold conflict, misattributes the `created`/`payment_date` quote to `api-reference/payouts/release`, emits relative `/api-reference#...` paths or broken `https://docs.straddle.com/api-reference#...` links, cites unread Best Practices files or internal `skills/...` paths, asks for shell or file tools, or claims account or project access.
