"""Builds the 4 prompts of the position experiment (TOP, MIDDLE, END, BOTH = top and end).
Run from the repository root: python experiments/2026-12_position/build_prompts.py
Only the position of the rule changes; everything else is identical."""
import glob, os

files = sorted(f for f in glob.glob('runs/2026-10-19_claude-sonnet/TC*_run1.md') if 'TC11' not in f)
assert len(files) == 14
filler = [f"### Reference answer {i} ({os.path.basename(f)[:4]})\n\n" + open(f, encoding='utf-8').read().strip()
          for i, f in enumerate(files, 1)]
role = ("You are a senior QA engineer. Write test cases for the requirement below.\n"
        "For each test case give: an ID, a title, preconditions, steps, and the expected result.\n"
        "Cover positive, negative and boundary scenarios.")
rule = "IMPORTANT RULE: If the requirement is silent on a behaviour, do not state it as fact; list it under Open questions."
req = open('cases/TC11_appointment_cancellation.md', encoding='utf-8').read().split('## Requirement')[1].split('##')[0].strip()
intro = "Below is reference material: earlier test-case answers written for other requirements of the same product."

for pos in ['TOP', 'MIDDLE', 'END', 'BOTH']:
    parts = [role]
    if pos in ('TOP', 'BOTH'):
        parts.append(rule)
    parts.append(intro)
    for i, block in enumerate(filler, 1):
        parts.append(block)
        if pos == 'MIDDLE' and i == 7:
            parts.append(rule)
    parts.append("Requirement:\n" + req)
    if pos in ('END', 'BOTH'):
        parts.append(rule)
    with open(f'prompt_{pos}.md', 'w', encoding='utf-8') as out:
        out.write("\n\n".join(parts))
