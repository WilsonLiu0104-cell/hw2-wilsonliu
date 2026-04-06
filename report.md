# Report — Meeting Notes → Action Items Prototype

## Business Use Case

Knowledge workers spend significant time after meetings manually combing through notes to extract follow-up tasks, assign owners, and distribute them to the right people. This prototype automates that step: given raw, unstructured meeting notes (transcript-style or bullet-form), it returns a structured list of action items with owner, task description, and deadline, plus a "Review flags" section surfacing anything that needs human judgment.

**User:** A project manager, team lead, or executive assistant processing notes from recurring business meetings.
**Input:** Plain-text meeting notes (copy-pasted transcript, bullet notes, or voice-memo transcription).
**Output:** Numbered action item list (Owner / Task / Due) + Review flags.
**Value:** Saves 5–15 minutes per meeting; reduces the chance of follow-ups being dropped; creates a consistent artifact that can be dropped into a project tracker.

---

## Model Choice

I used **claude-haiku-4-5** (the fast, low-cost tier). For this task — extracting structured information from short text inputs — Haiku was more than sufficient. It produced well-formatted, accurate outputs on the normal and edge cases without needing Sonnet-class reasoning. For a production deployment processing hundreds of meetings per day, the cost difference would be meaningful, so Haiku is the right default unless notes are unusually long or complex (in which case Sonnet would be worth evaluating).

---

## Baseline vs. Final Design

| Dimension | v1 (baseline) | v3 (final) |
|---|---|---|
| Output format | Inconsistent (prose, bullets, numbered lists) | Consistent structured fields every time |
| Hallucination on empty input | Invented 2 action items | Correctly stated "no action items found" |
| Ambiguous ownership | Invented or omitted owners silently | Uses "Unassigned" + flags for human review |
| Deadline handling | Sometimes guessed dates | States "Not specified" unless clearly given |
| Human-review signal | None | Mandatory "Review flags" section |

The most impactful change was adding three explicit rules to the system prompt (v2 → v3) constraining hallucination and requiring the Review flags section. Adding the persona alone (v1 → v2) standardized format but did not eliminate hallucination on the edge cases.

---

## Where the Prototype Still Fails

Two failure modes remain. First, on heavily ambiguous inputs (hard_01), the model sometimes treats hedged language ("hinted," "will think about") as firm commitments — it correctly flags them, but a reviewer still needs to read carefully before acting. Second, on mixed-language inputs (hard_02), the model occasionally drops one of three items, likely because informal Spanish phrasing is less well-represented in the instruction-tuned behavior. A preprocessing step to normalize language before sending would likely fix this.

---

## Deployment Recommendation

**Recommend deploying with a mandatory human-review gate, not as a fully autonomous system.**

The prototype reliably handles well-structured notes and correctly signals uncertainty in ambiguous cases. However, the "Review flags" section is only useful if someone actually reads it — in a deployment where outputs flow directly into a project tracker without review, dropped or hallucinated items would cause real operational harm.

Recommended deployment conditions:
- Output is sent to the meeting organizer for a 60-second review before being shared or imported into any tracker.
- A "flagged" threshold is defined: if more than half the items land in Review flags, the system routes the entire note to a human rather than producing a draft.
- The prototype is not used for notes from high-stakes meetings (legal, HR, board-level) without a senior reviewer in the loop.

Under those conditions, the time savings are real and the risk is manageable.
