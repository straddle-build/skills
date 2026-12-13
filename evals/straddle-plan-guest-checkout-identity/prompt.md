---
description: "A guest-checkout shop with no customer accounts: Plan's identity-mapping question maps a user ID the app holds to one Straddle customer and stores the customer id, because a customer's email is unique on the account. It never recommends a new customer per checkout, or a customer keyed on an email typed at checkout with no app user behind it."
tags: [plan, decisions, interview, identity]
max_turns: 30
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

Plan our Straddle integration. We're one coffee roaster selling on our own site, direct Pay by Bank charges only. We've picked the Bridge widget and a webhook endpoint. We need to sort out returning shoppers first. Everyone checks out as a guest, with no accounts or logins, just a name, email, and phone number.
