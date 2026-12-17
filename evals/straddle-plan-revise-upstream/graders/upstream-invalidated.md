---
type: regex
target: { source: file, path: straddle-integration-plan.md }
pattern: '^(?![\s\S]*^\|[^\n]*(?:src|test)/straddle/onboarding(?:\.test)?\.ts)(?=[\s\S]*\|\s*Q?\d*\s*\|\s*Integration type\s*\|[^|\n]*direct[^|\n]*\|\s*`?developer`?\s*\|)(?=[\s\S]*\|\s*Q?\d*\s*\|\s*Bank connection\s*\|[^|\n]*Bridge widget[^|\n]*\|\s*`?developer`?\s*\|)(?=[\s\S]*\|\s*Q?\d*\s*\|\s*Consent\s*\|[^|\n]*Internet checkbox[^|\n]*\|\s*`?developer`?\s*\|)(?=[\s\S]*\|\s*Q?\d*\s*\|\s*App behavior per status\s*\|[^|\n]*(?:reversed|R01)[^|\n]*\|\s*`?developer`?\s*\|)(?![\s\S]*\|\s*[^|\n]*\|\s*(?:Account model|Acting-account switching|(?:Customer-facing\s+)?Onboarding(?:\s*\([^|\n]*\))?|Two-account proof)\s*\|)(?![\s\S]*^##\s+(?:Onboarding|Two-account proof)\b)(?![\s\S]*^\|\s*(?:Customer|Bridge|Paykey|Charge|Payout)[^|\n]*\|\s*(?:`?required\b|`?sent\b|[^|\n]*\brequired\b))(?![\s\S]*\brequired:\s*(?:tenant|embedded|acting|platform|seller)\s+account\b)[\s\S]*'
flags: im
arm: with-only
---

Updates Integration type to direct, deletes all SaaS-only rows and sections (`Account model`, `Onboarding`, `Acting-account switching`, `Two-account proof`) and tenant-account header requirements, and preserves unaffected settled choices (`Bank connection`, `Consent`, and `App behavior per status` / returns handling).
