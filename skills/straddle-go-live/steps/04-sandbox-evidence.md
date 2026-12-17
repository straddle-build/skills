# Step 4: Sandbox evidence

- **Needs:** step 3 summary and any evidence files from step 1.
- **Tools:** Read, Glob. No requests, no writes.
- **Next:** [05-production-setup.md](05-production-setup.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-go-live","step":"04-sandbox-evidence"}
```

Check the Sandbox section of [../references/readiness-checklist.md](../references/readiness-checklist.md) against evidence produced by [straddle-test](../../straddle-test/SKILL.md) or the repository's own tests. Evidence means recorded results from this code: statuses, return codes, request counts, and the notification deliveries that carried them.

Say how you know each result. "No test files found" by reading the repository is not the same as a test run. Report a command's output, such as `npm test` passing or finding nothing, only if you ran that command in this session and saw the output.

Go Live does not run Sandbox writes to fill a gap. A missing proof is `unproven`, and the report sends the developer to straddle-test.

Check the latest required run for the current plan, not `straddle-test-experiments.md`. Every required payment scenario must have run through the running app and passed. Match the app result to the delivered event and Straddle record. A skipped required bank connection, including the Bridge widget, an app that won't start or a missing required result is `unproven`. So is evidence written before `### Running-app checks` existed, or a latest run whose `### Running-app checks` lacks a required flow. Report the gap and send the developer back to Test to rerun `straddle-test` through the running app before going live. A `complete` header, a passing unit suite or another bank method can't fill it.

On a standard webhook endpoint, if both `paid` and `reversed` with `R01` arrived with the same `changed_at`, Test may pass with ordering `not verified`. List ordering as an `unproven` gap. This exception never covers a missing transition or an unverified app response.

**Summary for step 5:** the Sandbox rows with result and evidence.
