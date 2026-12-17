# Verify the running app

Start with the approved flow, the expected business result and the app's normal entry point. For required verification, exercise success, the relevant failure and each later transition the plan requires. For an experiment, run only the chosen case. Keep the app on the approved Sandbox target. Check startup tasks and automatic follow-up writes before running anything. If you can't preview and get approval for every write, stop before triggering it.

## Use the developer's entry point

- For browser checkout, use the project's browser automation or temporary Playwright tooling outside the repository. Leave the project and its dependencies alone. Ask separately before any permanent browser install. A permanent suite in the app belongs in Plan and Integrate, not Test.
- For a backend-only flow, call the running application's HTTP route or invoke its real CLI command. Don't replace checkout with a direct Straddle API or SDK call. If checkout is under test, the app creates the charge.
- Take only the steps needed to reach the payment. Adding an item to reach checkout is fine. Don't test search, redesign the cart or fix unrelated bugs. If the app won't start, report the failed step and what would let you resume.

Hand control to the developer only for required authentication or a bank connection such as the Bridge widget. Explain why a person needs to act and where. Wait for them to finish, then resume in the same flow and check the app's saved result. Never bypass authentication, collect credentials, fabricate a callback or substitute a different bank method. A skipped required step leaves the flow unverified.

## Match the result to the payment

Record the starting order or account state. After each transition, match the app's saved order or payment ID and acting account to the delivered event's resource ID and the Straddle record. Check the app's visible result and stored effects, including what must not change. For example, a failed payment passes the check when the bank decline arrived and the app handled it as agreed. A `paid` event alone doesn't prove the app fulfilled once.

An HTTP 200, a passing unit suite or a signed sample from `straddle webhook fire` can't prove a Sandbox transaction or the app's response to it. Report missing observations separately from mismatches. Don't infer a transition from a later snapshot or describe an expected result as observed.

## Protect test data

Use synthetic buyers and a test account. Turn off traces, screenshots, HARs and video by default, including failure captures. Keep secrets and personal data out of browser artifacts, logs, replies and reports. If tooling can't prevent capture, stop before entering sensitive data. Scrub any accidental capture at the source. Never copy browser artifacts into reports. Keep only safe IDs, statuses, return codes and a short description of the app's response.
