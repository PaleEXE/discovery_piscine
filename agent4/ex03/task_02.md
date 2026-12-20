# Daily Focus Planner

## Task Name
Daily Focus Planner

## Context
At the start of each day or before a project deadline at 42 Amman, I have a scattered list of coding exercises, peer evaluations, reading, and personal errands competing for my time. I need a quick way to turn a rough brain-dump of tasks and my available hours into a realistic, prioritized action plan without over-scheduling myself.

## Input
A rough multi-line list of tasks the user wants to get done today (optionally including deadlines, estimated durations, and total available hours).

## Expected Output
A prioritized plain-text daily plan using these exact labeled sections:
- `TOP PRIORITY:` The single most important task to tackle first and a one-sentence reason why.
- `SCHEDULE:` A numbered list (`1.`, `2.`, `3.`...) of tasks in execution order with realistic time blocks that fit within the user's available hours.
- `DEFER OR DROP:` Any remaining tasks that do not fit into the available time (or `None - all tasks fit within your available time.`).

Tone: practical, direct, and grounded.
Format: plain text only (no markdown formatting).
Length: maximum 180 words.

## Constraints
- Never invent or add new tasks that the user did not mention.
- Total scheduled time must not exceed the user's stated available hours; any overflow tasks must go under `DEFER OR DROP:`.
- Preserve every hard deadline or fixed appointment time mentioned by the user.
- If the user does not state how many hours they have available, assume a 3-hour focus block and state `(Assuming 3 hours available)` on the first line of `SCHEDULE:`.
- Output plain text only: no markdown bold (`**`), no markdown headings (`#`), no backticks, and no code fences.
- Do not include greetings, motivational fluff, or closing sign-offs.

## Example
**Input:**
Available time: 4 hours this afternoon.
- Finish agent4 ex03 dashboard HTML/CSS (needs ~1.5h, deadline 6pm)
- Peer evaluation at 4pm (30 min)
- Re-read all 4 previous SKILLS.md files before defense (45 min)
- Clean up old test folders on desktop (30 min)
- Watch a 2-hour LangChain tutorial on YouTube
- Test tool_01.py and tool_02.py with real inputs (45 min)

**Ideal output:**
TOP PRIORITY: Finish agent4 ex03 dashboard HTML/CSS because it has a hard 6pm deadline and is required before testing and peer evaluation.
SCHEDULE:
1. Finish agent4 ex03 dashboard HTML/CSS (1h 30m)
2. Test tool_01.py and tool_02.py with real inputs (45m)
3. Peer evaluation at 4pm (30m)
4. Re-read all 4 previous SKILLS.md files before defense (45m)
5. Clean up old test folders on desktop (30m)
DEFER OR DROP:
- Watch a 2-hour LangChain tutorial on YouTube (does not fit in today's 4-hour window; move to after the defense).

---
## Tool 02

**Prompt used to generate tool_02.py:**
```text
Based on tool_template.py, generate a complete, working Python script named tool_02.py for my "Daily Focus Planner" specification in task_02.md.

Technical constraints (upfront so it works on the first try):
- Standard library only (html, json, os, re, sys, urllib.request, urllib.error).
- Resolve dashboard/index.html relative to os.path.dirname(os.path.abspath(__file__)) and load .env from the script folder or parent folder.
- Use Groq model llama-3.3-70b-versatile with temperature 0.3 and max_tokens 450.
- Collect multi-line input (Enter twice or EOF) and exit with an error if the input is empty.
- Inject formatted output between <!-- TOOL_02_OUTPUT_START --> and <!-- TOOL_02_OUTPUT_END --> using html.escape() and a lambda in re.sub so markers stay intact and backslashes never break substitution. Tag section headers (TOP PRIORITY:, SCHEDULE:, DEFER OR DROP:) with class="output-heading" and list items with class="output-item".

SYSTEM_PROMPT rules:
- Exact plain-text sections in order: TOP PRIORITY:, SCHEDULE: (numbered list), DEFER OR DROP:.
- Never invent tasks the user did not mention.
- Keep total scheduled time strictly within the user's stated available hours; put overflow tasks in DEFER OR DROP:.
- Preserve all hard deadlines and fixed appointment times.
- Fallback 1: if no available hours are given, assume 3 hours and put "(Assuming 3 hours available)" on the first line under SCHEDULE:.
- Fallback 2: if all tasks fit, write "DEFER OR DROP: None - all tasks fit within your available time."
- Max 180 words, plain text only (no markdown), no greetings or closing sign-offs.
```

**How this prompt differed from the one you wrote in Exercise 01 and why:**
In Exercise 01, I only described the task behavior and left path resolution, regex escaping, HTML escaping, and temperature unspecified, which forced a second iteration to fix bugs. For Exercise 02, I specified every technical edge case upfront (`os.path.abspath(__file__)`, `html.escape`, lambda in `re.sub`, `temperature = 0.3`, and both fallback rules), so `tool_02.py` worked cleanly on the first generation with zero code fixes needed.

**How this tool complements the first one in your daily life (2 sentences):**
Tool 01 turns raw study material into clean, reviewable knowledge sheets, while Tool 02 organizes my actual day into realistic time blocks so I finish my exercises and peer evaluations without over-scheduling. Together, they cover both halves of my weekly routine at 42 Amman: understanding what I learn and executing what I need to ship.
