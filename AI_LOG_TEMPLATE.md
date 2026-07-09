# AI Collaboration Log

> This file is mandatory. Submissions without it will not be evaluated.
> Use this template or write your own format — the structure matters less
> than the substance.

---

## Tools used

List the GenAI tools you used in this assessment and what you used each for.

Example:
- Copilot: in-editor autocomplete while writing transformation code


---

## Major prompts

You don't need to log every prompt. Log the ones that materially shaped the
work — the ones where you were figuring something out, not just typing
faster. 5–10 entries is about right.

For each:
- What you asked
- What you got
- What you did with it (used as-is, modified, rejected)

### Prompt 1
**Asked:** To convert my existing Data Quality library written with python, DBT, and SQL to pure python implementation
**Got:** have a skeleton python sturcture
**Did:** Further enhance with additional prompts + some modification from my own modifications

### Prompt 2
**Asked:** Ask about suitable architecture.
**Got:** A very academic type of answer.
**Did:** Enhich the answer with my knowledg with banks

### Prompt 3
**Asked:** Ask about Peer Review
**Got:** Provide a very detail analysis about the code.
**Did:** used as-is

(continue as needed)

---

## Where the AI was wrong, incomplete, or wrong-but-plausible

**Minimum 2 examples.** This is the heart of the log. We want to see that
you read what the AI gave you and judged it, rather than accepting it.

### Example 1
**Context:** Ask about suitable architecture for banks  
**What the AI suggested:** AI suggested medallion and Lakehouse
**What was wrong with it:** In my opinion, medallion is more suitable for bank context.
**How I caught it:** Based on my experience in Bank
**What I did instead:** Further guide co-pilot towards the benefit od medallion architecture

### Example 2
**Context:** The python code function that give for the freshness checks 
**What the AI suggested:** the functions that AI build flags out every rows that more then the threshold.
**What was wrong with it:** Freshness check should only check on the max date of the table
**How I caught it:** Run through test cases
**What I did instead:** Modified the code to flag out staleness whenever the max date of the table is below threshold.


---

## Where I overrode the AI's suggestion

**Minimum 1 design or architectural decision.** Something where the AI's
default answer was technically correct but you chose differently. Tell us
why.

### Override 1
**The AI suggested:** AI suggest on lakehouse architecture
**I chose instead:** I choose medallion instead
**Reasoning:** Based on my experience, medallion is more suitable for banks due to data quality , governance and reproducability.

---

## Reflection (150–200 words)

Where did you trust the AI in this work? Where did you refuse to? Why?
- AI is good for programming, provided you already have a overall blueprint of your program pipeline. It did pretty bad when AI generate answer for SQL, simply because it does not have all the context.

What surprised you about working with the AI on this assessment — positively
or negatively?
- it speed up the programing portion of the assessment, however when it comes to architecture design it does not provide the suitable answer.

If you had this assessment to do again, how would you change how you used AI?
- I believe AI cant do well in certain cases is because it does not have enough context. I will feed the llm with more informations.
(your reflection here)
