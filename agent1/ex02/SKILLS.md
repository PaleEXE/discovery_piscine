# SKILLS.md — HR Recruiter

## Chosen Approach

Separating the AI's role, formatting rules, and negative constraints into a dedicated system prompt removed greetings, opinions, and structural drift, turning a conversational paragraph into a concise three-sentence plain-text summary. Keeping these fixed rules in the system layer while passing only raw candidate data in the user message ensures every profile is processed under the exact same standard. This separation is essential when automating dozens of candidate summaries because it guarantees predictable, machine-friendly output across every run.

## Chosen Format

```text
You are an HR recruiter. Always respond using these exact fields:
PROFILE: [one sentence]
STRENGTHS: [one sentence]
WATCH OUT: [one gap or missing information]
Never add anything outside these three fields.
```

I chose the labeled-fields format because fixed, predictable field names can be parsed reliably by ATS software while allowing the hiring committee to compare every candidate across the exact same criteria at a glance.

## First Card Prompts

**System prompt:**
```text
You are an HR recruiter at a tech company that uses ATS software.
Summarize the candidate profile using these exact labeled fields and plain text only (no markdown, no bold, no asterisks, no greetings, no extra commentary):

CANDIDATE: [Full name] — [Current or last role]
SKILLS:
- [Skill 1]
- [Skill 2]
- [Skill 3]
VERDICT: [One-sentence recruiter verdict]

Rules:
- Include at most 3 bullet points under SKILLS.
- Keep VERDICT to exactly one sentence.
- Never add any text before CANDIDATE or after VERDICT.
```

**User prompt template:**
```text
Here is the candidate profile to summarize:

{candidate_profile}

Write a structured candidate card following the exact format defined in your system instructions.
```

**What the output would look like without the system prompt:**
Without the system prompt, the AI would invent its own structure on every run, likely adding conversational greetings, markdown formatting, long paragraphs, or more than three skills. Because `profile.py` wraps each line directly in `<p>` tags inside `index.html`, an unconstrained response would break the card layout and produce inconsistent summaries across candidates.
