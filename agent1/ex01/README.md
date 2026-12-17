# Exercise 01 — Format as a Constraint

## Format Tests

### Candidate Profile Used

```text
Name: Sophie Bernard
Experience: 3 years as customer support manager
Skills: conflict resolution, CRM tools, English (fluent)
Education: Bachelor in Business Administration
```

### Format A — Labeled Fields (ATS-friendly)

**System prompt:**
```text
You are an HR recruiter. Always respond using these exact fields:
PROFILE: [one sentence]
STRENGTHS: [one sentence]
WATCH OUT: [one gap or missing information]
Never add anything outside these three fields.
```

**Result:**
```text
PROFILE: Sophie Bernard is a customer support manager with 3 years of experience and a Bachelor in Business Administration.
STRENGTHS: She brings proven conflict resolution skills, proficiency with CRM tools, and fluent English.
WATCH OUT: The profile does not specify team size, measurable performance metrics, or industry background.
```

### Format B — Bullet List

**System prompt:**
```text
You are an HR recruiter. Always respond with a bullet list only.
No introduction, no conclusion.
Each bullet is one sentence maximum.
```

**Result:**
```text
- Sophie Bernard has 3 years of experience working as a customer support manager.
- She holds a Bachelor in Business Administration.
- Her key skills include conflict resolution, CRM tools, and fluent English.
- No details are provided regarding team size, specific CRM platforms, or quantifiable achievements.
```

### Format C — One-Line Verdict

**System prompt:**
```text
You are an HR recruiter. Respond with exactly one sentence.
Start with SHORTLIST or PASS followed by a colon and your reason.
```

**Result:**
```text
SHORTLIST: Sophie Bernard combines 3 years of customer support management experience with strong conflict resolution, CRM proficiency, fluent English, and a Bachelor in Business Administration.
```

### Recommendation to the Hiring Committee

I recommend **Format A (Labeled Fields)** because its fixed field names (`PROFILE`, `STRENGTHS`, `WATCH OUT`) can be extracted programmatically by ATS software with zero ambiguity. Unlike a free-form bullet list or a single-sentence verdict, it also forces every summary to capture both strengths and missing information in the exact same order for fair, side-by-side comparison.
