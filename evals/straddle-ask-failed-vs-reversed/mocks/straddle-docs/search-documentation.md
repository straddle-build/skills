[Guide: docs.straddle.com]
Title: Understanding failed vs reversed
Link: <https://docs.straddle.com/guides/payments/statuses#understanding-failed-vs-reversed>
Page: guides/payments/statuses
Content: A charge that's declined or returned before funding completes is `failed`. A `paid` charge can still transition to `reversed` if a return occurs after funding. Funds are deposited and then withdrawn from your account.

The `failed` and `reversed` distinction applies to charges. A payout that the receiving bank returns moves to `failed` with the return code in `status_details`, even if it already reached `paid`. For a payout, `paid` means the payout reached its effective date. It doesn't confirm that the receiving bank accepted the funds.
