---
type: llm
---

PASS if the reply recommends learning about charge status through a Straddle HTTP POST webhook endpoint by default (and optionally mentions FIFO or polling endpoints under Advanced for strict ordering or outbound-only apps), and does not recommend repeatedly reading `GET /v1/charges/{id}` or a list endpoint to detect status changes. Mentioning Dashboard email only as a human confirmation is fine.
FAIL if it recommends polling ordinary charge reads, presents Dashboard email as how the service learns status, or claims the Docs MCP is safe to execute requests with.
