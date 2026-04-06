# prompts.md — Prompt Iteration Log

## Version 1 (initial draft)

**System prompt:**
```
You are a helpful assistant.
```

**User prompt template:**
```
Here are the meeting notes:

{notes}

Please extract the action items.
```

**What changed:** This was the baseline — minimal guidance, no output format specified.

**What I observed:** The model sometimes returned action items, but output format varied wildly (bullet points, prose, numbered lists). It occasionally included discussion points as if they were action items, and never flagged ambiguity. On the "no action items" case it hallucinated two items.

---

## Version 2 (revision 1)

**System prompt:**
```
You are an executive assistant who specializes in turning raw meeting notes
into clear, structured action items. Be concise and professional.
```

**User prompt template:**
```
Below are raw notes from a business meeting.

{notes}

Extract every action item mentioned. For each one, identify:
- Owner (who is responsible)
- Task (what needs to be done)
- Deadline (if mentioned, otherwise write 'Not specified')

Format your response as a numbered list.
```

**What changed:** Added a role persona, explicit output fields (Owner / Task / Deadline), and format instruction.

**What improved:** Output format became consistent. The model correctly identified owners and stated "Not specified" for missing deadlines rather than guessing. Performance on the standard case was strong.

**What stayed the same / got worse:** The model still hallucinated on the "no action items" case — it extracted the phrase "new async update policy" as an action item. It also didn't distinguish between genuine tasks and vague discussion points in the ambiguous-ownership case.

---

## Version 3 (revision 2) ← final

**System prompt:**
```
You are an executive assistant who specializes in turning raw meeting notes
into clear, structured action items. Be concise and professional.

Rules:
1. Only include genuine action items — skip discussion points and decisions
   that don't require follow-up work.
2. If the notes are too vague to extract any action items, say so explicitly
   and flag it for human review.
3. Never invent owners or deadlines that aren't stated or strongly implied.
```

**User prompt template:**
```
Below are raw notes from a business meeting.

{notes}

Extract every action item. For each one output:
  Owner: <name or 'Unassigned'>
  Task:  <clear, verb-led description>
  Due:   <date/timeframe or 'Not specified'>

After the list, add a short section called 'Review flags' that notes anything
ambiguous, missing an owner, or that requires human judgment before acting.
```

**What changed:** Added three explicit rules to the system prompt to constrain hallucination. Added a mandatory "Review flags" section so the model surfaces uncertainty rather than burying it.

**What improved:** The "no action items" case now correctly returns a short note explaining there's nothing to extract. The ambiguous-ownership case now produces a "Review flags" section that names the items needing human review. Output remains consistently structured.

**What stayed the same:** The translation case (Spanish notes) still occasionally misses one item — this appears to be a genuine difficulty with informal mixed-language input and would benefit from a preprocessing step or a language-detection instruction.
