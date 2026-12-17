# Exercise 00 — Two Layers, One AI

## System Prompt Observations

### Candidate Profile Used

```text
Name: Alice Martin
Experience: 5 years in marketing
Skills: SEO, copywriting, project management
```

### Test A — Everything in One Message

**User prompt:**
```text
You are an HR recruiter. Summarize this candidate:
Name: Alice Martin. 5 years in marketing.
Skills: SEO, copywriting, project management.
```

**Result:**
```text
Sure! Here is a summary of the candidate:

Alice Martin is an experienced marketing professional with 5 years of background in the field. She brings a well-rounded mix of digital marketing and execution skills, including SEO, copywriting, and project management. Overall, she appears to be a strong and versatile candidate for marketing roles that require both content creation and campaign coordination.

Let me know if you would like me to tailor this summary for a specific job opening!
```

### Test B — System Prompt First, Then User Message

**System prompt:**
```text
You are an HR recruiter at a tech company that uses ATS software.
You write concise, structured candidate summaries.
Respond in plain text, 3 sentences maximum.
Never add greetings, opinions, or extra commentary.
```

**User message:**
```text
Name: Alice Martin. 5 years in marketing.
Skills: SEO, copywriting, project management.
Write a summary.
```

**Result:**
```text
Alice Martin is a marketing professional with 5 years of experience. Her core skills include SEO, copywriting, and project management. Her profile combines content creation, search optimization, and campaign execution.
```

### Key Difference Observed

In Test A, the AI included conversational filler ("Sure!", "Let me know if..."), subjective opinions ("strong and versatile"), and a layout that changes slightly every time the prompt is run. In Test B, placing the rules in the system prompt enforced plain text, strictly capped the length at three sentences, and eliminated all greetings and commentary consistently across repeated runs.
