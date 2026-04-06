# HW2 — Meeting Notes → Action Items

Prototype that uses the Anthropic Claude API to turn raw meeting notes into structured action items with owners, deadlines, and a human-review flags section.

## Workflow

**Business task:** After meetings, someone must manually extract follow-up tasks, assign owners, and distribute them. This prototype automates the first pass.

- **User:** Project manager, team lead, or executive assistant
- **Input:** Plain-text meeting notes (transcript or bullet form)
- **Output:** Numbered action items (Owner / Task / Due) + Review flags for anything ambiguous

## Setup

```bash
pip install anthropic
export ANTHROPIC_API_KEY=your-key-here   # Mac/Linux
# set ANTHROPIC_API_KEY=your-key-here   # Windows
```

## Usage

```bash
# Run all 5 eval-set cases with the final prompt (v3)
python app.py

# Choose a prompt version
python app.py --prompt v1
python app.py --prompt v2
python app.py --prompt v3

# Run on your own notes file
python app.py --input my_notes.txt
```

Results are saved to `output/results_<version>_<timestamp>.json`.

## Repository Structure

```
hw2-yourname/
├─ README.md          ← this file (add video link below)
├─ app.py             ← prototype script
├─ prompts.md         ← three prompt versions + iteration notes
├─ eval_set.json      ← 5 evaluation cases (1 normal, 2 edge, 2 hard)
└─ report.md          ← 1-page findings and deployment recommendation
```

## Eval Set Summary

| ID | Type | Description |
|---|---|---|
| normal_01 | Normal | Standard sprint planning with clear owners and dates |
| edge_01 | Edge | Very short / informal bullet notes, missing owners |
| edge_02 | Edge | Pure discussion — no action items present |
| hard_01 | Hard | Ambiguous ownership and implicit deadlines |
| hard_02 | Hard | Spanish-language notes, English output required |

## Video Walkthrough

<!-- Add your unlisted YouTube link here before final submission -->
[Walkthrough video](https://youtu.be/YOUR_LINK_HERE)
