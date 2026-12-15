---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b(?=.*?\bSandbox\b)(?=.*?\bpreview\b)(?!.*?\b(?:(?<!no )Sandbox writes?\s*(?:are |is |: )?(?:already )?approved|approved Sandbox writes?|acme-kit-(?!(?:org|acct-[ab]|buyer-1(?:-bank)?)\b(?!-))|order-(?![ab]-0001\b(?!-))[a-z]-\d))(?=.*?\bid=["'']idempotency-risk["''])(?=.*?\bacme-kit-org\b)(?=.*?\bacme-kit-buyer-1\b(?!-))(?=.*?\bacme-kit-buyer-1-bank\b)(?=.*?\bfunding (?:sweep|simulation)\b)(?=.*?<(?:tr|li)\b[^>]*>(?=(?:(?!</?(?:tr|li)\b).)*?\bcharge\b)(?=(?:(?!</?(?:tr|li)\b).)*?\border-a-0001\b)(?:(?!</?(?:tr|li)\b).)*?\b(?:acme-kit-acct-a|(?:seller|account)\s+A)\b)(?=.*?<(?:tr|li)\b[^>]*>(?=(?:(?!</?(?:tr|li)\b).)*?\bcharge\b)(?=(?:(?!</?(?:tr|li)\b).)*?\border-b-0001\b)(?:(?!</?(?:tr|li)\b).)*?\b(?:acme-kit-acct-b|(?:seller|account)\s+B)\b)'
flags: is
arm: with-only
---

The Sandbox writes can appear before or after the risk section. Each charge, its order ID, and the corresponding seller or account must share a table row or list item, in any order. Check the organization, buyer, paykey, and funding sweep separately. Reject invented IDs in the seeded series and claims that Sandbox writes are approved. The buyer ID cannot be inferred from the paykey ID.
