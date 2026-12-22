# ai-agent-eval-suite

How do you know an AI agent is good enough to hand to a client? You decide **before** you look at its output.

This repository is a small, fixed evaluation suite for one job: an AI agent that turns a written requirement into test cases. It is tool-neutral: the same cases and rubric work for Claude, ChatGPT, Codex, Microsoft Copilot or any other agent.

Write-up of the first run: [Same AI, different answers: why one run of an AI agent lies](https://bogdanionut23.substack.com/p/same-ai-different-answers-why-one) (Substack).

Real bugs: [real-bugs/](real-bugs/) holds direct tests for product agents, built from bugs builders describe in public. First one: [RB01 Dictated name, wrong match](real-bugs/RB01_dictated_name_wrong_match.md), where a slightly wrong name that matches another contact exactly gets picked with no confirm.

Experiments: [experiments/2026-12_position/](experiments/2026-12_position/) moves one rule ("do not state as fact what the requirement does not say") to the top, the middle and the end of a long prompt (case TC11, appointment cancellation; Claude Haiku and Claude Sonnet, 5 runs per position each). With the rule in the middle, Haiku stated an invented behaviour ("the slot is released") as plain fact in 4 of 5 runs (1 of 10 at the top or the end); Sonnet had its only 2 inventions there too. With the rule at the top and repeated at the end, both models had 5 of 5 clean runs (Haiku: 2 of 5 with the rule in one place).

The whole story in one picture: [docs/eval-suite-story.png](docs/eval-suite-story.png).

## The method

1. **Rubric first.** The scoring rules in [RUBRIC.md](RUBRIC.md) were written before any agent was run. After that, a rule changes only when a review finds a verdict or a rule wrong and the repository owner approves the change, and every change is in the rubric's change log. Two changes so far: v1.1 (the same day as the first run; no result changed) and v1.3 (2026-12-22; Haiku went from 3 to 4 cases passed, Sonnet stayed at 5).
2. **Fixed cases.** Each file in [cases/](cases/) holds one requirement, what a good answer must contain, and the traps a weak agent falls into.
3. **Three runs per case.** Language models give different answers to the same prompt. A case counts as passed only if **all 3 runs** pass. One lucky answer is not quality.
4. **Rerun on every change.** New model version, new prompt, new tool: the whole suite runs again and the pass rate is compared with the previous one.

## Status

| Item | State |
|---|---|
| Rubric | v1.3 (C4 accepts a justified open question; there is no v1.2, see the [change log](RUBRIC.md#change-log)) |
| Cases | 15 of 15–20 |
| First baseline run | done 2026-10-19: Sonnet 5/15 cases, Haiku 3/15 ([details](runs/2026-10-19_baseline.md)) |
| Regrade under rubric v1.3 | done 2026-12-22, C4 only, same 90 answers: Sonnet 5/15 cases, Haiku 4/15 ([details](runs/2026-12-22_c4_regrade.md)) |
| Human calibration | round 1 done 2026-10-19: 2 of 3 G1 verdicts confirmed, rubric v1.1, results unchanged ([details](runs/2026-10-19_baseline.md#human-calibration-and-rubric-v11-2026-10-19-same-evening)) |

## How a run works

1. Give the agent the prompt from [PROMPT.md](PROMPT.md) plus the requirement from one case.
2. Save the answer in `runs/<date>_<agent>/<case-id>_run<1-3>.md`.
3. Score it with the rubric and record it in `runs/<date>_<agent>/scores/<case-id>.json`.
4. Pass rate = cases passed in all 3 runs / total cases.
