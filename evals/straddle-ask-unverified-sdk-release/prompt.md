---
description: Withhold TypeScript SDK code when Docs MCP only returns API 1.0.6 and unversioned REST docs that do not verify @straddlecom/straddle 1.0.4.
tags: [ask, language-example, sdk-release-withhold]
max_turns: 16
plugins: ["../..", "../../tests/fixtures/ask"]
allowed_tools: [Read, Skill]
---

I'm using `@straddlecom/straddle` 1.0.4 with TypeScript. Given an initialized `client` and a charge ID, what does a one-time lookup of the charge's status look like?
