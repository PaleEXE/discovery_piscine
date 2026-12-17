# Exercise 03 — Three Profiles, One Format

## Format Robustness

### Which Candidate Broke the Format and What Happened
**Candidate 3** (the incomplete profile where `Name`, `Current role`, `Experience`, and `Skills` are all set to `unknown`) breaks a naive system prompt. Without explicit missing-data instructions, the AI either drops the required fields and responds with a conversational apology ("I cannot summarize this candidate because no information was provided"), leaves awkward placeholder brackets behind, or hallucinates generic skills to fill the 3-bullet template.

### How I Handled the Incomplete Profile
I updated `SYSTEM_PROMPT_LABELED` with explicit fallback and anti-hallucination rules:
- Explicitly forbade the AI from inventing, assuming, or extrapolating any information not present in the profile.
- Instructed it to output `"Not provided"` for any missing or `"unknown"` field and a single `- Not provided` bullet under `SKILLS`.
- Added a dedicated rule for incomplete profiles so `VERDICT` clearly states that the application cannot be evaluated until complete candidate information is received, keeping the exact same card structure as Candidates 1 and 2.

### How I Adapted the System Prompt for the Prose Version
Following Legal's data protection policy update prohibiting labeled field names (such as `PROFILE`, `STRENGTHS`, `CANDIDATE`, `SKILLS`, or `VERDICT`) in official HR documents, I could not simply delete the labels—doing so would leave fragmented lines and bullet points instead of readable prose. Instead, I wrote `SYSTEM_PROMPT_PROSE` to:
- Replace the labeled template and bullet list with an explicit three-sentence single-paragraph blueprint covering the exact same information (Sentence 1: name and current/last role; Sentence 2: up to three key skills; Sentence 3: one-sentence recruiter verdict).
- Explicitly ban labeled field names, colon prefixes, bullet points, numbered lists, headings, and markdown so the output is strictly plain prose.
- Include a prose-specific fallback rule so Candidate 3 is still handled gracefully in natural sentences without inventing information or breaking the policy.
