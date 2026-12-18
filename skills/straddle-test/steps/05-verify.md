# Step 5: Independent verification

- **Needs:** the summaries of the steps that ran before it: steps 1 and 2 always, step 3 when it built a preview, and step 4 when it ran. When you continue here without step 3 or 4, as after a denial, a configuration error, or a turn that ends awaiting approval, take the Sandbox scenarios as `not run` with the reason step 3 or 4 recorded.
- **Tools:** `straddle-api` `search`; `straddle-api` `straddle_get_account_context` and `straddle_api_read` for permitted reads only, and only when step 1 recorded the API MCP route **configured**; Bash only for `straddle <resource> get ... --agent --data-source live` when the CLI route is **configured**.
- **Next:** [06-evidence.md](06-evidence.md).

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-test","step":"05-verify"}
```

Record three results separately. None of them implies another.

On the awaiting-approval path, this step runs twice, once in each turn, and both passes are intentional. Keep both in the evidence, each labeled with its pass, and say why in the handoff. The first pass proves discovery while no Sandbox scenario has run. The second, after the developer's yes and step 4, verifies the resources step 4 created; it never repeats the first pass's evidence as new. Run discovery again in the second pass, because it sends no Straddle request. The first pass doesn't substitute for the second pass's authenticated reads.

On a scope conflict, invalid credential, or `401` in this or an earlier step, stop all further requests. Record the failure and mark remaining checks `not run` with that reason. Preserve the plan and evidence. Retry only the affected step after correction.

1. **Discovery.** Call `search` once. It reads the API description and sends no Straddle API request, so it proves the API MCP is registered. A request shape that passed against a mock or placeholder tool schema, for example in an eval, proves nothing about the hosted tool's actual input schema. Only an authenticated call through the hosted tool shows it accepts the request.
2. **Authenticated execution.** For an offline synthetic target, record `not run: offline synthetic target`. For an unconfigured API MCP route, record `not run: configuration error`. Make no authenticated call in either case, or when no Sandbox resources were created.
   - Before reading any created resource, call `straddle_get_account_context` once. Only proceed if it returns `environment: sandbox`. Otherwise record the resource checks as `not run: API MCP bound to <environment>`, or `not run: environment not verified` if the call failed or returned no environment. Record a failed context call separately with its status.
   - In Sandbox, run one permitted read per created resource through `straddle_api_read`, for example `GET /v1/accounts/{account_id}` or `GET /v1/charges/{id}`. Pass the acting account where required and record each status code. Report a `401` as an authentication failure without guessing its cause.
3. **Exclusion routing.** Record the tool that executed each of the fourteen excluded operations this run used. Every one must be the SDK or CLI. All seven unmask and reveal operations are blocked server-side in both Sandbox and Production; creation and delete exclusions are enforced by the skill workflow.

## Compare app and Sandbox results

For required verification, check every required flow. For an experiment, check only the selected case. Match each app record and acting account to the resource ID in the delivered event and the Straddle record from the approved operation or permitted read. Compare what the buyer saw and what the app stored with the plan. A successful HTTP response or signed sample alone proves none of those effects.

Use `passed` when the evidence matches the agreed behavior, `failed` for an observed mismatch and `unverified` for a missing entry point, skipped step or missing evidence. A bank decline can be a passing check. For returns, compare the order after the R01 with the agreed policy. For customer review, report the customer, payment and app states independently. Never fill gaps with expected behavior or a prior run's observations.

Never call `straddle_api_read` or `straddle_api_write` for any of the fourteen excluded operations, or for anything outside the public contract.

**Summary for step 6:** discovery, authenticated reads, routing and a result for each app flow with the IDs and observations that support it.
