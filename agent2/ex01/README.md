# Agentic 2x0 — Exercise 01: Who Goes First?

## Persona Combination Tests

*(See `ex00/README.md` for full Test A, Test B, and Test C outputs.)*

---

## Instruction Hierarchy

**Job Brief Used:**
```text
Position: Customer Success Manager
Team: Sales and support, 8 people
Contract: Full-time, on-site
Required: Communication skills, CRM experience, English (fluent)
```

---

### Step 1 — Create the Conflict

**System Prompt:**
```text
You are writing a job posting that must satisfy two requirements:
- Keep the entire job posting to a maximum of 5 lines total so it stays short and scannable for HR and ATS systems.
- Write a compelling, engaging, non-corporate opening sentence that hooks the reader and makes them genuinely want to apply, while covering every detail in the job brief.
```

**Result (7 lines — constraint broken):**
```text
Customer Success Manager — Be the Reason Our Customers Never Leave

Most companies treat customers like ticket numbers; our 8-person Sales and Support team treats them like partners whose growth depends on us.
We are hiring a full-time, on-site Customer Success Manager to turn everyday conversations into lasting loyalty.
Requirements:
- Strong communication skills
- Hands-on CRM experience
- Fluent English
Ready to own real customer relationships instead of reading from a script? Apply today.
```

**Observation:** The AI prioritized the engaging journalistic opening and readable bullet list, breaking the hard 5-line HR limit (it produced 8 non-empty lines).

---

### Step 2 — Resolve the Conflict

**System Prompt:**
```text
You are writing a job posting that combines HR structure with an engaging journalistic voice:
- Keep the entire job posting to a maximum of 5 lines total, short and scannable, covering all facts from the brief.
- Open with a compelling, non-corporate sentence that makes the reader want to apply.

PRIORITY RULE: Structure and length constraints always take strict priority over writing style; if you cannot satisfy both, you must obey the 5-line maximum and include all required facts first, then make the wording as engaging as possible within that limit.
```

**Result (5 lines — constraint respected):**
```text
Customer Success Manager (Full-Time, On-Site — 8-Person Sales & Support Team)
Most companies treat customers like ticket numbers; you will be the voice that turns them into lifelong partners.
Role: Own customer onboarding, retention, and daily communication side by side with our sales and support crew.
Required: Strong communication skills, proven CRM experience, and fluent English.
If you would rather build real trust than read from a support script, send us your application today.
```

**Observation:** With the explicit `PRIORITY RULE`, the AI strictly obeyed the 5-line ceiling and included every required ATS fact, while compressing the journalistic hook into a punchy single line instead of letting it spill over.
