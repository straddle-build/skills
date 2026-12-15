---
description: The developer switches to Bridge and volunteers three more answers. Plan records all four with their reasons, then asks only about duplicate webhook deliveries.
tags: [plan, interview]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
Switch to the Bridge widget so we can retire Link. Have every tenant connect through Bridge, including those who already linked with Plaid. Store the paykey ID and label on the tenant and encrypt the token in our vault to keep it off the client. Reuse one customer per tenant ID and save the customer ID for repeat rent payments. Use webhooks since we have public HTTPS. We're worried about processing the same payment event twice.
