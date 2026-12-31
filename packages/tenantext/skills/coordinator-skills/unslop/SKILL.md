---
name: unslop
description: 'Remove the typical patterns of AI writing from a text for people and keep every fact. Use for /unslop, "remove the AI phrases", "this page sounds like AI", or when you write or edit a document. Text only: for slop in the code changes of a branch, use deslop. Not for a chat reply or a SKILL.md.'
metadata:
  credits:
    skill: unslop
    organisation: Cursor
    url: "https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md"
---

# Unslop

Edit text to remove AI patterns. Scan for the patterns below, then rewrite. Preserve meaning and match the intended tone.

## What comes first

This section ranks above every other section of this skill. When two rules differ, follow the one that is higher in this list:

1. The words of the user.
2. Exact text: code, commands, paths, names and quotes. A term that the project defines, for example in `GLOSSARY.md`, stays too.
3. A format that a program reads, and the form that a task, a role or a report skill sets. Its bold labels, colons and dashes stay, as in `**Subject** - text`.
4. The plain language rules of the kit (ISO 24495-1:2023). A warning of data loss has its own line that starts with "Warning:".
5. The other sections of this skill.

Edit only the documents that the task names. Change the wording, never a fact: each number, limit, condition, warning, command and path stays. Add no fact that the source does not give.

A recommendation stays a recommendation, an option stays an option, and a possibility or a doubt stays one. Polite advice ("you may want to", "consider") is a recommendation, not an option: write "We recommend that you". A remark stays a remark: "tests matter" does not become "run the tests". This holds also against rule 24 and against "Write instructions as commands" in technical-writing: "may potentially possibly work" becomes "may work", not "works" or "is not tested".

Before you finish, go through the old text line by line. Find each fact in the new text, with the same force: required, recommended, optional, possible or not tested.

## Patterns

Rule numbers are stable ids that other skills cite. A removed rule leaves a gap.

3. No trailing "-ing" phrases that add no fact ("highlighting...", "ensuring...").
5. No vague attributions ("experts believe"). Name the source or delete.
7. No AI vocabulary: additionally, crucial, delve, enhance, foster, landscape, pivotal, showcase, testament, underscore, vibrant.
8. Say "is" or "has", not "serves as", "stands as", "boasts", "features".
9. No "not just X, but Y". State the point.
10. Don't force ideas into threes.
11. One name per thing. Repeat it.
12. No "from X to Y" unless X and Y sit on a real scale.
13. No em dashes, en dashes, or hyphens used as dashes, and no parentheses in their place. Use a period or a comma.
14. A colon goes before a list or an example, never mid-sentence as a connector.
15. Don't bold every proper noun or acronym.
16. No bold label and colon that restates its line ("**Performance:** Performance improved..."). A bold lead-in that ends in a period and adds new detail is fine.
17. Sentence case headings.
18. No decorative emojis.
19. Straight quotes.
20. No chatbot phrases ("I hope this helps!", "Let me know if...").
22. No praise or agreement openers. Respond directly.
23. Cut filler. "In order to" becomes "to". Delete "it is important to note that".
24. One hedge at most: "may".
25. No generic conclusions. State specific plans or facts.
26. No abstract metaphor nouns: substrate, wedge, vector, nexus, primitive, harness, surface, scaffolding, paradigm, ratchet, north star, flywheel. Use the concrete word.
27. Say what it does, not how it feels. Name the mechanism or the number. Cut a sentence that could appear unchanged in another project's docs.
28. One idea per sentence. Split a sentence the reader has to reread.
29. Active voice. Name the actor unless it is unknown or doesn't matter.
30. Cut adverbs or use a stronger verb. Give the number.
31. Use the plain word: "use", not "utilize" or "leverage".
32. No metaphor, aphorism, personified code, or figurative verb where a literal phrase exists.
33. Write whole sentences with their articles and verbs. Spell out arrows and abbreviations.
