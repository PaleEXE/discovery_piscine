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
