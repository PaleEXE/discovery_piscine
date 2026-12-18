# Agentic 2x0 — Exercise 03: Publish It

## Persona Combination Tests

*(See `ex00/README.md` for full Test A, Test B, and Test C outputs.)*

---

## Instruction Hierarchy

*(See `ex01/README.md` for Step 1 and Step 2 prompts and outputs.)*

---

## First Posting

*(See `ex02/README.md` for `SYSTEM_PROMPT`, `STYLE_REFERENCE`, and few-shot analysis.)*

---

## Publish It

### Which Job Was Hardest to Adapt to Our Combined Style, and Why

The **Head of Customer Success** posting was the hardest to adapt to our combined style. Technical (Backend Developer) and creative (Brand Designer) roles naturally lend themselves to concrete, tangible imagery—pipelines, visual identities, things you build and ship—whereas a strategic management brief ("define CS processes for the next phase of growth") easily pulls the AI back into stiff corporate clichés like "strategic leadership" and "driving retention." Keeping that posting sharp, human, and consistent with the other two required explicit anti-cliché rules and a concrete style reference so the leadership role still sounded like it came from the same company.

### What Changed in the System Prompt for the Language Version

To produce the **French** version (`SYSTEM_PROMPT_FR`), I kept the entire base `SYSTEM_PROMPT` and `STYLE_REFERENCE` intact so the 4-part structure, 2-sentence pitch cap, and priority rule stayed identical, and appended a dedicated `LANGUAGE & ADAPTATION RULE` block. That block instructs the AI to write in natural, idiomatic French rather than a literal word-for-word translation, localizes the plain-text section headers (`Détails :`, `Ce que vous apportez :`, `Les plus :`), and specifies modern, direct `vous` while explicitly banning stiff French HR clichés such as *"Nous recherchons un profil dynamique et motivé"*.
