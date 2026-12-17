# Exercise 02 — First Card in Code

## Prompt Template Explained

Unlike `USER_PROMPT` in `article.py`—which contained a single hardcoded request for one specific article—`USER_PROMPT_TEMPLATE` uses a `{candidate_profile}` placeholder that Python automatically fills with each candidate's raw profile text from `candidates.txt` at runtime. This matters when processing multiple candidates because you can reuse one standardized template and one system prompt across any number of profiles, guaranteeing consistent, ATS-ready cards without rewriting the prompt for each person.
