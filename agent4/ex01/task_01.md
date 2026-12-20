# Study Note Distiller

## Task Name
Study Note Distiller

## Context
Every week during my studies and coding projects at 42 Irbid, I take messy, unstructured notes from lectures, documentation, and peer discussions. I need a fast way to turn those rough notes into a clean, structured study sheet that I can review quickly before peer evaluations or exams.

## Input
A block of raw, unstructured study notes pasted or typed by the user (multi-line plain text covering a topic, lecture, technical concept, or project specification).

## Expected Output
A structured plain-text study sheet using these exact labeled sections:
- `TOPIC:` A short, clear title for the notes (max 8 words).
- `KEY CONCEPTS:` 3 to 5 concise one-line bullet points (each starting with `- `) summarizing the core facts from the notes.
- `WATCH OUT:` 1 to 2 common mistakes, pitfalls, or edge cases mentioned in the notes.
- `QUICK REVIEW QUESTION:` One self-test question based strictly on the provided notes.

Tone: clear, direct, and study-focused.
Format: plain text only (no markdown formatting).
Length: maximum 180 words.

## Constraints
- Never invent facts, terms, definitions, or edge cases that are not present in the input notes.
- Output plain text only: no markdown bold (`**`), no markdown headings (`#`), no backticks, and no code fences.
- Keep `KEY CONCEPTS:` strictly between 3 and 5 bullet points, one concise sentence per bullet.
- If the input notes do not mention any pitfalls, caveats, or edge cases, write `WATCH OUT: None noted in source material.` instead of inventing one.
- Always respond in the same language as the input.
- Do not include greetings, introductions, or closing sign-offs.

## Example
**Input:**
python urllib notes from today:
- urllib.request.urlopen sends http requests without installing external packages like requests
- always pass json.dumps(payload).encode("utf-8") for POST data
- need headers dict with Authorization Bearer token and Content-Type application/json
- watch out: groq blocks default python urllib user-agent sometimes so set User-Agent header
- catch urllib.error.HTTPError for 401 bad key and 429 rate limit, and OSError for no internet
- never hardcode api keys in code, load them from .env and add .env to .gitignore

**Ideal output:**
TOPIC: Python HTTP Requests with urllib and API Keys
KEY CONCEPTS:
- urllib.request.urlopen sends HTTP requests using Python's standard library without external packages.
- POST payloads must be serialized with json.dumps and encoded as UTF-8 bytes.
- API requests require headers for Authorization (Bearer token) and Content-Type (application/json).
- Handle urllib.error.HTTPError for 401 and 429 responses and OSError for network failures.
- Store API keys in a .env file listed in .gitignore instead of hardcoding them in scripts.
WATCH OUT:
- Groq may block Python's default urllib User-Agent, so set an explicit User-Agent header.
QUICK REVIEW QUESTION:
Which two exception types should you catch to separate HTTP errors like 401/429 from network connection failures when using urllib?

---
## Tool 01

**Prompt used to generate tool_01.py:**
```text
Based on the attached tool_template.py, write a Python script named tool_01.py for my "Study Note Distiller" tool defined in task_01.md.

Requirements:
1. Keep the Groq API setup (llama-3.3-70b-versatile, urllib only, loading GROQ_API_KEY from .env in the script folder or parent folder).
2. Use multi-line input (Enter twice or EOF) so I can paste messy study notes directly into the terminal, and exit cleanly if the input is empty.
3. Put all rules from task_01.md into SYSTEM_PROMPT: exact plain-text sections (TOPIC:, KEY CONCEPTS: with 3-5 bullets, WATCH OUT:, QUICK REVIEW QUESTION:), max 180 words, zero invention, explicit fallback "WATCH OUT: None noted in source material." when no pitfalls are mentioned, same language as input, no markdown symbols, and no greetings or sign-offs.
4. Inject the formatted output into dashboard/index.html between <!-- TOOL_01_OUTPUT_START --> and <!-- TOOL_01_OUTPUT_END --> while preserving the markers so the script is re-runnable. Escape HTML characters safely and tag section headers with class="output-heading".
```

**What you had to fix and how many iterations it took:**
It took 2 iterations to get `tool_01.py` working cleanly. In the first version, the script used a relative path `"dashboard/index.html"` that failed whenever I ran the script from a parent directory, and `re.sub` broke if the AI response contained backslashes; in the second iteration, I resolved `dashboard/index.html` relative to `os.path.dirname(os.path.abspath(__file__))`, wrapped the `re.sub` replacement in a lambda, and added `html.escape()` plus a lower temperature (`0.3`) so the AI strictly obeys the plain-text format.

**Why this tool is useful for you specifically (2 sentences):**
I regularly take rough, disorganized notes during 42 Irbid projects and documentation reading, and this tool turns them into a consistent one-screen study sheet in seconds without inventing details I did not write. Having a built-in review question and a dedicated "Watch Out" section directly helps me prepare for live peer-evaluation defenses.
