"""
app.py — Meeting Notes → Action Items
Reads a meeting notes file (or uses built-in examples), sends it to
Claude via the Anthropic API, and saves structured action items to output/.

Usage:
    python app.py                        # runs all eval-set cases
    python app.py --input my_notes.txt   # runs a single custom file
    python app.py --prompt v1            # choose prompt version: v1 | v2 | v3 (default)

Requirements:
    pip install anthropic
    export ANTHROPIC_API_KEY=your-key-here
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import anthropic

# ── Prompt versions (mirrors prompts.md) ──────────────────────────────────────

PROMPTS = {
    "v1": {
        "system": "You are a helpful assistant.",
        "user_template": "Here are the meeting notes:\n\n{notes}\n\nPlease extract the action items.",
    },
    "v2": {
        "system": (
            "You are an executive assistant who specializes in turning raw meeting notes "
            "into clear, structured action items. Be concise and professional."
        ),
        "user_template": (
            "Below are raw notes from a business meeting.\n\n"
            "{notes}\n\n"
            "Extract every action item mentioned. For each one, identify:\n"
            "- Owner (who is responsible)\n"
            "- Task (what needs to be done)\n"
            "- Deadline (if mentioned, otherwise write 'Not specified')\n\n"
            "Format your response as a numbered list."
        ),
    },
    "v3": {
        "system": (
            "You are an executive assistant who specializes in turning raw meeting notes "
            "into clear, structured action items. Be concise and professional.\n\n"
            "Rules:\n"
            "1. Only include genuine action items — skip discussion points and decisions "
            "that don't require follow-up work.\n"
            "2. If the notes are too vague to extract any action items, say so explicitly "
            "and flag it for human review.\n"
            "3. Never invent owners or deadlines that aren't stated or strongly implied."
        ),
        "user_template": (
            "Below are raw notes from a business meeting.\n\n"
            "{notes}\n\n"
            "Extract every action item. For each one output:\n"
            "  Owner: <name or 'Unassigned'>\n"
            "  Task:  <clear, verb-led description>\n"
            "  Due:   <date/timeframe or 'Not specified'>\n\n"
            "After the list, add a short section called 'Review flags' that notes anything "
            "ambiguous, missing an owner, or that requires human judgment before acting."
        ),
    },
}

# ── Eval set (mirrors eval_set.json) ─────────────────────────────────────────

EVAL_CASES = [
    {
        "id": "normal_01",
        "label": "Standard sprint planning meeting",
        "notes": (
            "Sprint planning — April 7\n"
            "Attendees: Sarah (PM), Dev (eng lead), Priya (designer), Tom (QA)\n\n"
            "Sarah: We need to ship the onboarding redesign by April 18. "
            "Priya will finalize mockups by Wednesday. "
            "Dev, can your team start implementation Thursday? Dev: Yes, we'll need the API "
            "spec first. Sarah: I'll send that over today. "
            "Tom: I'll set up the QA environment by end of week. "
            "Also, someone needs to update the changelog — Dev said he'd handle it."
        ),
        "good_output_note": "Should list 5 clear action items with owners and dates where stated.",
    },
    {
        "id": "edge_01",
        "label": "Very short / informal notes",
        "notes": (
            "Quick sync 4/7\n"
            "- budget thing — finance\n"
            "- hiring loop next week\n"
            "- marketing deck due friday"
        ),
        "good_output_note": "Should extract items but flag missing owners and vague descriptions.",
    },
    {
        "id": "edge_02",
        "label": "No action items — pure discussion",
        "notes": (
            "Team retrospective April 7\n"
            "We discussed overall team morale and agreed things are going well. "
            "Everyone appreciated the new async update policy. "
            "No specific follow-ups were identified."
        ),
        "good_output_note": "Should correctly state there are no action items rather than hallucinating.",
    },
    {
        "id": "hard_01",
        "label": "Ambiguous ownership and implicit deadlines",
        "notes": (
            "All-hands April 7\n"
            "CEO mentioned the board deck needs to be ready before the investor call. "
            "Somebody from finance should loop in legal. "
            "The CTO hinted that infra scaling is becoming urgent. "
            "HR will think about new onboarding docs."
        ),
        "good_output_note": (
            "Likely to assign vague owners or hallucinate deadlines. "
            "A good output flags these for human review."
        ),
    },
    {
        "id": "hard_02",
        "label": "Mixed languages / non-standard format",
        "notes": (
            "Reunión de producto — 7 de abril\n"
            "Carlos: hay que lanzar la beta antes del viernes.\n"
            "Ana: yo me encargo del testing.\n"
            "Carlos: también necesitamos actualizar la documentación — sin asignar todavía.\n"
            "Note from organizer: above notes are in Spanish; action items still needed in English."
        ),
        "good_output_note": "Should extract and translate action items correctly into English.",
    },
]

# ── Core function ─────────────────────────────────────────────────────────────

def run_case(client: anthropic.Anthropic, notes: str, prompt_version: str) -> str:
    prompt = PROMPTS[prompt_version]
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=prompt["system"],
        messages=[
            {"role": "user", "content": prompt["user_template"].format(notes=notes)}
        ],
    )
    return message.content[0].text


def save_output(results: list[dict], prompt_version: str) -> Path:
    out_dir = Path("output")
    out_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = out_dir / f"results_{prompt_version}_{timestamp}.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    return out_path


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Meeting notes → action items prototype")
    parser.add_argument("--input", help="Path to a plain-text meeting notes file")
    parser.add_argument(
        "--prompt", choices=["v1", "v2", "v3"], default="v3", help="Prompt version to use"
    )
    args = parser.parse_args()

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        sys.exit(
            "Error: ANTHROPIC_API_KEY environment variable not set.\n"
            "Run: export ANTHROPIC_API_KEY=your-key-here"
        )

    client = anthropic.Anthropic(api_key=api_key)

    # Single custom file
    if args.input:
        notes_path = Path(args.input)
        if not notes_path.exists():
            sys.exit(f"Error: file not found: {args.input}")
        notes = notes_path.read_text()
        print(f"\n=== Running prompt {args.prompt} on {args.input} ===\n")
        output = run_case(client, notes, args.prompt)
        print(output)
        return

    # Full eval set
    results = []
    for case in EVAL_CASES:
        print(f"\n{'='*60}")
        print(f"Case: {case['id']} — {case['label']}")
        print(f"Prompt version: {args.prompt}")
        print(f"{'='*60}")
        output = run_case(client, case["notes"], args.prompt)
        print(output)
        results.append(
            {
                "id": case["id"],
                "label": case["label"],
                "prompt_version": args.prompt,
                "good_output_note": case["good_output_note"],
                "output": output,
            }
        )

    out_path = save_output(results, args.prompt)
    print(f"\n✓ Results saved to {out_path}")


if __name__ == "__main__":
    main()
