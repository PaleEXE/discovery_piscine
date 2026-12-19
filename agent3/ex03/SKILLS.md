# SKILLS.md — Sales
<!--
    This is your Sales SKILLS.md.
    Do not overwrite your files from the previous projects.
    You now have 4 SKILLS.md files total.

    Fill in each section as you complete the exercises.
    Raw data (test results, prompts pasted) goes in README.md.
    This file is for your insights, decisions, and reflections only.
-->

## Data vs Invention
<!--
    Fill this in after Exercise 00.
    The Test A and Test B results go in README.md — not here.
-->

**Which specific details appeared in Test B, and why it is more effective (3 sentences):**
Test B pulled in Sophie Nguyen's exact name, her Operations Manager title at MediCare Solutions, the 120-employee headcount, her Excel and paper-based patient records, the heavy manual workload, and her upcoming Q3 audit. Anchoring the email in those real facts proves immediately that the sender understands her actual bottleneck instead of blasting a copy-pasted healthcare pitch filled with brackets like [Company Name] and [X%]. Highlighting the Q3 audit also creates genuine urgency tied to her own calendar, giving her a concrete reason to reply now rather than archiving the message.

**What would happen without "Do not invent" (1 sentence):**
Without "Do not invent any information that is not in the profile," the AI fills empty space with fabricated claims—like guaranteed compliance timelines or fake time-savings percentages—that destroy credibility the second a real prospect checks them.

---

## Reading the Room
<!--
    Fill this in after Exercise 01.
    The two Step 2 results go in README.md — not here.
-->

**What changed, and why "do not invent" matters in sales (2 sentences):**
Adding the system prompt shifted the AI from filling gaps with vague assumptions to sticking strictly to the facts on file and naturally asking Sophie about the missing details like her exact Q3 audit timeline instead of guessing. In sales, the "do not invent" constraint protects trust because one wrong claim about a prospect's setup or a made-up metric is enough to kill a warm lead on the first email.

---

## First Email
<!--
    Fill this in after Exercise 02.
    The system prompt and user prompt template go in README.md — not here.
-->

**What the email would look like without the client data (2 sentences):**
Without client data passed into `{client_profile}`, the AI has zero real context to anchor on, so it falls back on a generic healthcare pitch packed with blank placeholders just like Test A. Nothing in the message would tie back to Sophie Nguyen, MediCare Solutions' 120-person team, or their Q3 audit deadline, making it indistinguishable from cold spam.

---

## Three Clients No Excuses
<!--
    Fill this in after Exercise 03.
    Which client was hardest and what you added to the system prompt go in README.md.
-->

**How the AI handled the uncertainty, and whether the email still felt natural (2 sentences):**
In Version 2, the AI framed the CRM facts lightly with phrases like "From what I have on file" and conditional check-ins like "If your team is still..." so both Sophie's and Marcus's emails stayed natural without sounding apologetic or robotic. Because I also told the prompt to skip the outdated-data check-in when all fields are "unknown," Client 3 stayed brief and direct instead of awkwardly asking whether missing data was still missing.

**3 tips for personalized content from data:**
1. **Put "zero invention" at the top of an explicit instruction hierarchy:** Just saying "don't invent" isn't enough for smaller models—on my first `ex03` run, the AI still slipped in a made-up "30% cut in site-delay alerts" for Marcus until I explicitly banned unverified numbers, past client stories, and invented product features as Rule #1.
2. **Write a dedicated fallback for empty or incomplete records:** Never assume every CRM row is clean—when I tested Client 3 (where every field is `unknown`), a vague "acknowledge missing fields" rule made the AI list the blanks back at the prospect, so explicitly tell it to skip the missing-field inventory and ask one warm, direct discovery question instead.
3. **Verify every email by tracing details back to the source file and reading it as the recipient:** Before trusting a prompt at scale, point to at least two lines in `clients.txt` for every email, confirm that different industries don't share the same recycled sentence template, and use light check-in phrasing ("If that's still a priority...") instead of stiff disclaimers when data might be stale.
