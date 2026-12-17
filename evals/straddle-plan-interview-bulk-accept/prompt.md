---
description: The developer switches to Bridge, volunteers three more answers, mentions duplicate webhook worry, and asks about reversed rent charges. Plan records the volunteered answers, handles duplicate events as a supported default rather than a numbered question, and asks only Q3 about rent charge status behavior.
tags: [plan, interview]
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---
Switch to the Bridge widget so we can retire Link. Have every tenant connect through Bridge, including those who already linked with Plaid. Store the paykey ID and label on the tenant and encrypt the token in our vault to keep it off the client. Reuse one customer per tenant ID and save the customer ID for repeat rent payments. Use webhooks since we have public HTTPS. We're worried about processing the same webhook event twice, and we also need to decide what Rentroll does when a rent charge fails or reverses after paid.
