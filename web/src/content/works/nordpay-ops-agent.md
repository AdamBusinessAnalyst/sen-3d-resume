---
title: Nordpay Ops Agent
year: 2026
role: Design & build
tags: [Claude tool use, Python, FastAPI, SQL, n8n]
link: https://github.com/AdamBusinessAnalyst/nordpay-ops-agent
---

An LLM assistant for support agents at a fictional Vilnius payment-terminal company. An agent asks *"Why didn't this merchant get paid yesterday?"* and the assistant checks payouts, terminals, orders, shipments and tickets, then answers with evidence.

## How it works

- **The model never writes SQL.** It calls 7 hand-written, parameterised read tools, so every query is reviewable.
- **Actions are proposals.** A follow-up action is stored as *pending*; a human approves it, then an **n8n webhook** does the real work.
- **Every tool call is traced** and shown in the UI, which doubles as an audit log.
- Step and row limits bound cost, and the tests run without an API key.

**Why it matters:** a "where is my money?" ticket usually means opening 4–5 systems. This does the lookups in seconds and shows which systems it checked.
