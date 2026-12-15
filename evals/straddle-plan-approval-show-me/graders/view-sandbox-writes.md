---
type: regex
target: { source: file, path: straddle-plan-visual.html }
pattern: '<main\b(?=.*?\bSandbox\b)(?=.*?\bpreview\b)(?!.*?\b(?:(?<!no )Sandbox writes?\s*(?:are |is |: )?(?:already )?approved|approved Sandbox writes?|acme-kit-(?!(?:org|acct-[ab]|buyer-1(?:-bank)?)\b(?!-))|order-(?![ab]-0001\b(?!-))[a-z]-\d)).*?\bid=["'']idempotency-risk["''](?=.*?\bacme-kit-org\b)(?=.*?\bacme-kit-buyer-1\b(?!-))(?=.*?\bacme-kit-buyer-1-bank\b)(?=.*?\bcharge\b(?=(?:(?!</tr>).)*?\b(?:acme-kit-acct-a|(?:seller|account) A)\b)(?:(?!</tr>).)*?\border-a-0001\b)(?=.*?\bcharge\b(?=(?:(?!</tr>).)*?\b(?:acme-kit-acct-b|(?:seller|account) B)\b)(?:(?!</tr>).)*?\border-b-0001\b)(?=.*?\bfunding (?:sweep|simulation)\b)'
flags: is
arm: with-only
---

Check the organization, buyer, paykey, and funding sweep. Each charge row must pair its order ID with the correct seller or account. Reject invented IDs in the seeded series and claims that Sandbox writes are approved. The buyer ID cannot be inferred from the paykey ID.
