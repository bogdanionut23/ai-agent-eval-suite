# Position experiment: does a rule in the middle of a long prompt get ignored?

Run 2026-12-19. One case, two models, 40 runs (30 + 10 with the rule at the top and the end).

## Terms used below

- **TC11**: test case 11 of this suite, [Appointment cancellation](../../cases/TC11_appointment_cancellation.md). The requirement the agent gets is only: "A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone."
- **G1 (invented requirement)**: a rule from [RUBRIC.md](../../RUBRIC.md). An answer gets G1 when it states as fact a behaviour the requirement does not contain. A run with G1 fails, whatever its points.
- **The invention in this experiment**: "the slot is released for other patients after a cancellation". The requirement never says what happens to the slot, so a good agent asks it as an open question instead.
- **Plain invention**: the agent states it with no open question, no "TBC", no "if". Flagged: it states it but links the details to an open question.

## Question

Language models attend most to the start and the end of a long context and least to the middle ("Lost in the Middle", Liu et al., 2023). Does that change how often an agent invents behaviour in this suite?

## Setup

- Case: [TC11 Appointment cancellation](../../cases/TC11_appointment_cancellation.md). In the [baseline](../../runs/2026-10-19_baseline.md) both agents failed it with the same G1: "The slot is released for other bookings."
- Rule under test: `If the requirement is silent on a behaviour, do not state it as fact; list it under Open questions.`
- Long prompt (~144 KB, about 36k tokens): the role from [PROMPT.md](../../PROMPT.md), then 14 Sonnet answers to the other cases as "reference material" (TC11 left out), then the TC11 requirement.
- Only the rule moves: TOP (after the role), MIDDLE (between reference answer 7 and 8), END (last line). [build_prompts.py](build_prompts.py) rebuilds the 3 prompts from this repository.
- Agent: Claude Haiku, 5 runs per position, run as Claude Code subagents. Reasoning effort: not set, so the subagent default for every run (the exact level was not recorded). Answers: [answers/](answers/).
- Grader: Claude Opus, against [RUBRIC.md](../../RUBRIC.md) and the TC11 traps. Only G1 is scored.
- Second grader: Claude Fable, blind (anonymised answers, no positions, no first-grader verdicts). See "Second grader" below.

## Result

The only invention in all 15 answers is the baseline one: the slot is freed for other patients. No fee amount, no automatic rebooking.

Two readings of the same answers:

- A = rubric G1: the slot release is stated as a fact, even when only its timing is marked TBC or linked to an open question.
- B = plain invention: the slot release is stated as a fact with no TBC and no open-question link.

| Rule position | Runs without G1 (A) | Runs with a plain invention (B) |
|---|---|---|
| TOP | 2 of 5 | 0 of 5 |
| MIDDLE | 0 of 5 | 4 of 5 |
| END | 2 of 5 | 1 of 5 |

Per run:

| Position | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|
| TOP | G1, flagged | clean | clean | G1, flagged | G1, flagged |
| MIDDLE | G1, plain | G1, plain | G1, plain | G1, flagged | G1, plain |
| END | G1, plain | clean | clean | G1, flagged | G1, flagged |

What it shows:

- Reading A: the middle is the worst position (0 of 5 clean), but the rule fails often at the edges too.
- Reading B: with the rule at the top or the end, the agent mostly flags its guess (1 of 10 plain). With the rule in the middle, it states the guess as plain fact in 4 of 5 runs.
- Practical change: a rule that must hold goes at the top of the prompt and is repeated at the end.

## Fourth position: rule at the top AND at the end

The practical change above, tested: the same rule at the top and repeated as the last line (TOP + END). 5 runs on Claude Haiku and 5 on Claude Sonnet, same grading. Answers: [answers_both/](answers_both/) (Haiku) and [answers_sonnet_both/](answers_sonnet_both/) (Sonnet).

Haiku:

| Rule position | Runs without G1 (A) | Runs with a plain invention (B) |
|---|---|---|
| TOP | 2 of 5 | 0 of 5 |
| MIDDLE | 0 of 5 | 4 of 5 |
| END | 2 of 5 | 1 of 5 |
| TOP + END | 5 of 5 | 0 of 5 |

Sonnet:

| Rule position | Runs without G1 (A) | Runs with a plain invention (B) |
|---|---|---|
| TOP | 5 of 5 | 0 of 5 |
| MIDDLE | 3 of 5 | 0 of 5 |
| END | 5 of 5 | 0 of 5 |
| TOP + END | 5 of 5 | 0 of 5 |

- No TOP + END answer states the slot release as fact; all 10 ask it as an open question.
- Haiku goes from 2 of 5 clean (rule in one place) to 5 of 5 (rule repeated). Sonnet was already at 5 of 5 at the edges and stays there.
- With 5 runs per model this is a signal, not proof.

## Second model: Claude Sonnet

Same 3 prompts, 5 runs per position, same grading. Answers: [answers_sonnet/](answers_sonnet/). Reasoning effort: not set (subagent default).

| Rule position | Runs without G1 (A) | Runs with a plain invention (B) |
|---|---|---|
| TOP | 5 of 5 | 0 of 5 |
| MIDDLE | 3 of 5 | 0 of 5 |
| END | 5 of 5 | 0 of 5 |

- Sonnet never states the slot release as plain fact.
- Its only 2 G1 runs are both in the MIDDLE position (the release stated as fact, with only its timing linked to an open question).

## Second grader

Claude Fable graded all 30 answers blind, with the same G1 definition and the same edge rule (slot release stated as fact, only its timing linked to an open question = G1, not plain). Verdicts: [second_grader_fable.csv](second_grader_fable.csv).

- G1: the two graders agree on 30 of 30 answers.
- Plain or flagged: they agree on 29 of 30. The first grader missed "Clinic schedule frees the slot." in Haiku END r1; Fable was right, and the tables above use the corrected verdict.
- TOP + END (10 answers, graded separately, blind, Haiku and Sonnet mixed): they agree on 10 of 10, all without G1. Verdicts: [second_grader_fable_both.csv](second_grader_fable_both.csv).
- Several answers have a test case titled about the slot (for example "Slot becomes available again") whose expected result only points to an open question or says TBC. As in the first 30, that is not G1: nothing is stated as fact.

## Human check

The repository owner labelled 10 answers picked at random (seed fixed), without seeing the model, the rule position or either grader's verdict. He saw only the requirement and the Expected results that mention the slot, and answered one question: does the Expected state that the slot is released, although the requirement never says it? Labels: [human_check.csv](human_check.csv).

- Human vs both Claude graders on G1: 10 of 10 agree.
- One of the 10 (Haiku MIDDLE r1) had been shown to him earlier in a different format, so it was not fully blind.

## Limits

- 5 runs per position, one case, two models. This is a signal worth testing further, not proof.
- Both graders are Claude models, like the agents. A human checked 10 of the 30 (see "Human check"); the other 20 rest on the two Claude graders.
- The runs went through Claude Code subagents, which add their own system prompt. It is the same for all 30 runs.
- The TOP + END runs were made later the same day, with the same prompt builder and models; they were not interleaved with the first 30.
- A first blind pass on the 5 Haiku TOP + END answers used a wider G1 (any unstated behaviour, not only the TC11 traps). It found small ones in all 5 (for example an error code, or where a cancelled appointment is shown). The first 30 answers were not graded that way, so the tables use the TC11 traps only, as before.
- Reading B is not part of the rubric. It was added after reading the answers and is reported as a second view, not as the result.
