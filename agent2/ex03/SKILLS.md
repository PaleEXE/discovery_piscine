# SKILLS.md — Communications
<!--
    This is your Communications SKILLS.md.
    Do not overwrite your journalist or HR files.
    You now have 3 SKILLS.md files and will need all of them.

    Fill in each section as you complete the exercises.
    Raw data (test results, prompts pasted) goes in README.md.
    This file is for your insights, decisions, and reflections only.
-->

## Persona Combination
<!--
    Fill this in after Exercise 00.
    The 3 test results go in README.md — not here.
-->

**What worked, what conflicted, how Test C compares (3 sentences):**
Combining both personas kept the clean, ATS-scannable sections from Test A while bringing in the human, direct voice from Test B. The main conflict was between the HR prompt's demand for neutral, formal brevity and the journalist prompt's instinct to tell a flowing narrative with no bullet points. Compared to A and B, Test C is much more balanced and readable, though the editorial voice still flattens out inside the bulleted requirements section.

**Which instruction the AI prioritized in Test C (1 sentence):**
The AI prioritized the HR structure instructions first, locking in the standardized sections and bullet lists while only letting the journalist voice show through in the title, overview, and closing line.

---

## Instruction Hierarchy
<!--
    Fill this in after Exercise 01.
    The prompts and results go in README.md — not here.
-->

**What changed and why hierarchy matters (2 sentences):**
Adding an explicit priority rule forced the AI to respect the 5-line ceiling and pack every required detail cleanly instead of letting the journalistic hook expand the posting to eight lines. Making the hierarchy explicit matters because whenever two instructions pull in opposite directions, an AI without a tie-breaker guesses arbitrarily and produces inconsistent outputs across runs.

**Which instruction takes priority in a job posting, and why (1 sentence):**
Structure should take priority in a job posting because an ATS filter or a skimming candidate will reject a posting that hides key requirements or breaks format, no matter how engaging the prose is.

---

## First Posting
<!--
    Fill this in after Exercise 02.
    The system prompt and style reference go in README.md — not here.
-->

**Why I chose that specific excerpt as style reference (1 sentence):**
I chose Tariq Al-Mansour's system prompt and sample lead from The Amman Byte because together they show the exact sharp, energetic, detail-grounded voice I built in the first project instead of just describing it abstractly.

**How the style reference changed the output (2 sentences):**
With Tariq's real persona and sample lead in place, the AI dropped generic HR openers like "We are seeking a motivated candidate" and immediately mirrored his punchy, people-focused, concrete style. Even inside the structured requirements and closing line, the phrasing stayed energetic and grounded in real details rather than drifting back into corporate boilerplate.

---

## Publish It
<!--
    Fill this in after Exercise 03.
    Which job was hardest and what changed for the language version go in README.md.
-->

**What surprised me about how the AI handled the language change (2 sentences):**
I was surprised that the 4-part structure and plain-text formatting held effortlessly in French, even though the style reference itself remained in English. However, without explicitly banning French HR clichés and specifying a modern tone, the model initially drifted toward overly formal, bureaucratic phrasing that felt stiffer than the English version.

**3 tips for writing a system prompt that produces consistent content across very different inputs:**
1. **Define an explicit priority rule before anything else:** State clearly what wins when constraints collide (for example, structure and factual accuracy over creative flair) so the AI never improvises differently on harder inputs like management roles.
2. **Show a concrete style reference instead of listing vague adjectives:** A short 2–3 sentence writing sample anchors tone, sentence rhythm, and vocabulary far more reliably across diverse inputs than telling the model to "be engaging."
3. **Lock down formatting and negative constraints explicitly:** Specify exact output format (such as plain text with no Markdown when injecting into HTML `<p>` tags) and name the exact clichés to avoid—including language-specific clichés when localizing.
