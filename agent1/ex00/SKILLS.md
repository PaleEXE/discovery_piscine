# SKILLS.md — HR Recruiter

## Chosen Approach

Separating the AI's role, formatting rules, and negative constraints into a dedicated system prompt removed greetings, opinions, and structural drift, turning a conversational paragraph into a concise three-sentence plain-text summary. Keeping these fixed rules in the system layer while passing only raw candidate data in the user message ensures every profile is processed under the exact same standard. This separation is essential when automating dozens of candidate summaries because it guarantees predictable, machine-friendly output across every run.
