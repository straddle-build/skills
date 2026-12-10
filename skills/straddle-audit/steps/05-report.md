# Step 5: Report

- **Needs:** step 4 summary.
- **Tools:** Write for `straddle-audit-report.md` at the repository root only. No edits to application source code and no remote writes.
- **Next:** end the read-only audit phase here with `STRADDLE_HANDOFF`. Open [06-recover.md](06-recover.md) only when the developer (or `wizard audit`) later invokes remediation with explicitly approved finding numbers.

Print:

```text
STRADDLE_PROGRESS {"skill":"straddle-audit","step":"05-report"}
```

Write `straddle-audit-report.md` in this shape. In chat, open with two or three plain sentences in the [Straddle voice](../../straddle-best-practices/references/voice.md), leading with the finding that matters most, then show the report's summary and findings table:

```markdown
# Straddle audit

Status: findings | clean | blocked
SDK: <package version, source path>   Contract: <version>   Model: <direct / SaaS / marketplace / unknown>   Environment: <host / unknown>

## Symptom
<sanitized>

## Findings
| # | Severity | File:line | Category | Finding | Confidence | Evidence (SDK / contract) | Recovery |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Checked and dismissed
| File:line | Hypothesis | Why dismissed |
| --- | --- | --- |

## Context gathered
<versions, request IDs, configuration errors, the optional read if one ran>

## Recovery steps
1. <ordered, concrete steps; remote writes are for the developer to run with preview and approval>
```

Assign `Severity` (`Critical`, `High`, `Medium`, or `Low`) to every row in `## Findings`. Keep `Severity` distinct from `Confidence`: `Severity` is the risk if the code runs, while `Confidence` (`high`, `medium`, `low`) is how strong the evidence is.

| Severity | Use when |
| --- | --- |
| Critical | Exposed key or signing secret, unverified webhooks (`S1`, `N2`, `N3`, `N4`), or direct money loss or wrong-party movement (such as fulfilling on `paid` without handling `reversed` in `P1`, or unguarded refund or resubmit in `P3`). |
| High | Missing or wrong account scope (`A1` to `A5`), missing key check or sensitive data in logs (`S2`, `S5`), missing idempotency or unbounded create retries (`K3`, `K4`), missing paykey status guard (`P2`), broken delivery, dedupe, or routing handling (`N5`, `N6`, `N8`, `N9`), or Sandbox shortcuts reachable in production (`C3`). |
| Medium | Reliability, reconciliation, or SDK and contract drift without direct secret exposure or immediate wrong money movement (`S3`, `S4`, `N1`, `N7`, `K2`, `C1`, `C2`, `C4`, `P4`). |
| Low | Minor drift, hardening gaps, or unverifiable hypotheses with no direct path to moving money or exposing a secret. |

Order findings by `Severity` (`Critical`, `High`, `Medium`, `Low`), and within the same severity by impact: money movement and safety first, then account scope, notifications, SDK drift, contract drift.

Unverifiable findings go in the findings table at low confidence. A report with any finding, unverifiable ones included, is not `clean`.

End the report with the checklist below. Leave every box unchecked. The checklist is for the developer to tick after checking, not a record of what the skill verified.

```markdown
## Verify before merging

- [ ] Each finding cites application `file:line` and the installed SDK or contract evidence that confirmed it.
- [ ] Dismissed hypotheses are listed with the reason.
- [ ] No key, token, signing secret, account number, or customer PII appears in this report.
- [ ] No code changed before a finding was approved.
- [ ] `git status` was checked in every worktree before any commit.
```

End the read-only audit phase here without editing application code or opening `06-recover.md`. Print the handoff, followed by one or two short sentences: the result (naming Critical and High counts when findings exist), then invite the developer to name which finding numbers, if any, to fix in step 6:

```text
STRADDLE_HANDOFF {"skill":"straddle-audit","status":"<status>","report":"straddle-audit-report.md: <one-paragraph summary>"}
```

**Summary for step 6:** the findings the developer later approves for fixing, by number.
