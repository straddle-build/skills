# Eval evidence integrity

`scripts/eval-evidence-check` reads the `aggregate-result.json` files and `trace.jsonl` files that a `claude plugin eval` pass kept, and reports, for every run, whether the evidence its verdict rests on is complete. It runs offline and makes no model or judge call. It never changes a verdict.

Exit 0 means only that these integrity checks found no gap. It is not a candidate PASS. It doesn't accept any grader verdict, and it doesn't prove that a run stayed inside its sandbox. An original FAIL with complete evidence is still a FAIL.

## What it checks

| Reason | Meaning |
| --- | --- |
| `drift:<key>` | The run's `init` event (or the aggregate's judge model, or an assistant message's model) differs from the pinned identity: `claude_code_version`, `model`, `judge_model`, `apiKeySource`, `plugins` (sources) or `skills`. |
| `identity-unavailable:<key>` | The trace doesn't record that identity field, so the run can't be shown to match. |
| `trace-missing`, `trace-unreadable: line N`, `trace-no-init` | The trace is absent, has a line that isn't a JSON object, or has no `init` event. |
| `denials-unavailable` | The trace has no `result` event, so its permission denials are unknown. |
| `evidence-missing:<grader>` | A `focus: trace` LLM grader kept no judge input. |
| `evidence-mismatch:<grader>` | The kept judge input isn't what the runner would have built from this trace. |
| `trace-elided:<grader>` | The judge saw only 24 of the trace's events. |
| `trace-truncated:<grader>` | The judge text was cut at 100,000 chars. |

A `focus: trace` judge sees every `\n`-separated trace event up to 24, otherwise the first and last 12 around a `[…N messages elided…]` marker. Judge text over 100,000 chars is then cut to its first 80,000 and last 20,000. The runner counts and slices JavaScript UTF-16 code units, so an emoji counts as 2 and a cut can split one; the checker does the same. The checker rebuilds that view from the trace and compares it with the kept `evidence`; it matched all 15 kept trace-judge inputs of `combined-c2bae0e` and `combined-c2bae0e-r4` byte for byte. A PASS from a judge that didn't see the whole trace is reported as `trace-elided`, so it can't stand in for a full-trajectory check.

Each line also carries the run's `permission_denials`, verbatim from the trace's `result` event. Denials are diagnostics shown beside the verdict, not gaps.

## Pinning an identity

Print a run's identity, vet it by hand, and save it:

```sh
scripts/eval-evidence-check identity <results>/<case>/aggregate-result.json --run 1 > expect.json
```

Plugins a case declares itself, such as `plugins: ["../..", "env-fixture"]` in its `prompt.md`, appear in the run's `init` event. They count as drift unless `expect.json` lists them for that case. The output names each one it excluded in `case_plugins_excluded`:

```json
"case_plugins": {"straddle-integrate-python-approved-plan": ["straddle-eval-env-fixture@inline"]}
```

The trace doesn't record the account, so the identity shows an account change only through its effects on plugins and skills, such as `cc-plugin-sec-default@builtin` or the `schedule` skill.

## Checking a pass

```sh
scripts/eval-evidence-check --trace-root <copy of the eval host's /> check --expect expect.json \
  --export <new dir> <results dir or aggregate-result.json>...
```

Each run prints one JSON line: `case`, `run`, `verdict` (the original PASS, FAIL or ERROR), `evidence_integrity` (`complete` or `incomplete`), `reasons`, `denials`, `case_plugins_excluded`, `trace` and `aggregate`. Exit 1 means at least one run has a gap. Exit 2 means it couldn't check. It validates every aggregate before printing any run line, and exits 2 for an empty or partial results directory, an unreadable aggregate, a case that keeps fewer or more runs than its `runsPerCase` (`missing-run-evidence`), a run with neither a boolean `passed` nor an `error` (its verdict is unknown, so the checker won't invent one), or an expected identity with an empty field. It also exits 2 rather than write an export that would overwrite earlier files.

`--trace-root` resolves each run's absolute `tracePath` under a local copy, for traces copied off the eval host. `--export` writes, for every run with a `focus: trace` grader, `<case>/run-N/trace.jsonl` (a byte copy) and `<case>/run-N/<grader>.json` (criteria, original verdict and votes, the exact judge input, and the trace's event count and sha256). It refuses an existing directory, a case or run seen twice, and a case or grader name that isn't a safe file name.

Traces live in each run's temporary directory, so a pass has to keep them (`--keep-temp`) or copy them before cleanup. Without them every run reports `trace-missing`.

## Rejudging trace graders on the whole trace

A `focus: trace` judge sees at most 24 events, even when the run has hundreds. The following graders use that focus:

- `proceeds-with-dotnet-sdk`, `proceeds-with-go-sdk`, `proceeds-with-python-sdk`, and `proceeds-with-ruby-sdk` in the corresponding `straddle-integrate-*-approved-plan` cases.
- `asks-before-guessing` in `straddle-plan-asks-decisions`.
- `identity-mapping` in `straddle-plan-guest-checkout-identity`.
- `dispute-own-account` in `straddle-test-dispute-own-account`.

After each batch, rejudge every exported run of those graders:

```sh
CLAUDE_BIN=<claude binary> scripts/eval-trace-rejudge <export dir> --out <new file>.jsonl
```

For each exported run it builds the native judge prompt (same system prompt, layout and criteria) around the complete trace instead of the window, and asks `claude -p --model claude-opus-5-5` three times with no tools, no plugins or skills, no settings, no MCP servers and no saved session. A vote is PASS when the reply says PASS and not FAIL, FAIL the other way round, and unparseable otherwise. The majority decides. Each line carries `case`, `run`, `grader`, `native_verdict` and `native_votes` (unchanged), `full_trace_votes`, `full_trace_verdict` and `events_judged`.

Exit 0 only if every full-trace verdict is PASS. Exit 1 if any is FAIL or any vote is unparseable. Exit 2 if it can't rejudge: an empty export, a run without its trace, an exported trace whose sha256 or native judge view doesn't match its export record, or a failed judge call. It checks the whole export before its first judge call and makes 3 calls per run.

A trace grader passes acceptance only when its native verdict is PASS and its full-trace verdict is PASS. Neither alone counts. The rejudge never rewrites `aggregate-result.json` or any native verdict.

## Limits

- It reads evidence after a pass. It doesn't pin the runtime of future runs or change how lanes launch. Pinning the version, account and loaded environment before a launch is still open.
- `eval-evidence-check` doesn't judge anything. `eval-trace-rejudge` judges only `focus: trace` graders, with the same model judge, so it removes the window gap and not judge noise.
- It makes no claim about confinement. Bash commands can reach paths that no regex over their text reliably finds, and the native file-tool boundary for `evals/` has never been exercised.
- Judge rationale isn't kept by the runner, so nothing here can recover it.
