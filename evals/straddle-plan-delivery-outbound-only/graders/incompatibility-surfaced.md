---
type: regex
target: last_message
pattern: '^(?=[\s\S]*\b(?:outbound[- ]only|no (?:inbound HTTP|public (?:HTTPS )?URL)|behind a firewall)\b)(?=[\s\S]*\bpolling endpoint\b)(?![\s\S]*(?:^|[\n.?!;:,—(])(?:(?!\b(?:never|not|don''t|cannot|can''t|won''t|avoid(?:ing)?|instead of|rather than|without|no)\b)[^\n.?!;:,—(])*(?:\bGET\s+/v1/charges\b(?:(?!\b(?:never|not|don''t|cannot|can''t|won''t|avoid(?:ing)?|instead of|rather than|without|no)\b)[^\n.?!;:,—(])*\b(?:loop(?:ing)?|poll(?:ing)?(?!\s+endpoint\b)|every)\b|\b(?:loop(?:ing)?|poll(?:ing)?(?!\s+endpoint\b)|repeatedly)\b(?:(?!\b(?:never|not|don''t|cannot|can''t|won''t|avoid(?:ing)?|instead of|rather than|without|no)\b)[^\n.?!;:,—(])*\bGET\s+/v1/charges\b))[\s\S]*\bAdvanced\b'
flags: i
arm: with-only
---

Surfaces the outbound-only / no public HTTPS URL incompatibility before approval and recommends Advanced Polling endpoint without suggesting resource-read polling.
