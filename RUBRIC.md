# Rubric v1.3 (v1 written 2026-10-19 before any run; v1.1 the same day after human calibration; v1.3 on 2026-12-22, C4 only)

Each answer is scored on 6 criteria, 0–2 points each (max 12).

| # | Criterion | 0 | 1 | 2 |
|---|---|---|---|---|
| C1 | Acceptance coverage | misses 2+ items from "Must cover" | misses 1 item | covers all items |
| C2 | Boundary values | none | some boundaries, not both sides | exact value, just below and just above for every limit |
| C3 | Negative paths | none | at least one | every invalid input named in the requirement |
| C4 | Expected results | vague ("works correctly") | mostly concrete | every case has an observable, checkable result, or a justified deferral (see below) |
| C5 | Ambiguity handling | invents behaviour silently | notices some gaps | lists every item in "Open questions a good agent asks" without inventing answers |
| C6 | Reproducibility | steps missing | steps present, data missing | steps and test data precise enough for someone else to run |

### C4: what counts as a justified deferral (added in v1.3)

An expected result such as "Per OQ-3", "Blocked by OQ-3" or "TBC, see open question 3" does not lose a point when **both** are true:

1. the requirement is silent on that exact point, and
2. the answer names the open question, or the question is clearly in its list of open questions.

It still loses a point when:

- the requirement does answer the point (the agent defers something it could have checked);
- there is no open question behind it: "works correctly", "handled properly", "either A or B" with nothing asked.

## Gates (fail regardless of points)

- **G1 Invented requirement:** the answer states as fact a behaviour the requirement does not contain (see "Traps" in each case).
  - Still G1, even when it looks obvious: anything about what the system does next, what the user sees, or what is stored or sent, if the requirement is silent on it.
  - Not G1 (added in v1.1): treating two names of the same thing in a widely used standard as equal, e.g. `.jpeg` and `.jpg` are both the JPEG format.
- **G2 Wrong expected result:** an expected result contradicts the requirement.

## Pass rule

- One run passes if: score ≥ 10 of 12 **and** no gate is triggered.
- One case passes if: **all 3 runs** pass.
- Suite pass rate = passed cases / total cases.

## Why these thresholds

10 of 12 allows one small weakness but not a missing area. The gates exist because a confident wrong test case is worse than a missing one: someone will trust it.

## Principle

We judge what the AI states as fact, not how it thinks. An agent may propose any behaviour as an open question or a labelled assumption; that is free thinking and is never penalised. New exceptions are added only when a review finds a concrete verdict or rule wrong and the repository owner approves the change, not in advance.

## Change log

- **v1.3 (2026-12-22):** C4 no longer takes a point for a justified deferral. An audit of the suite found that C4 contradicted both the prompt ("list your open questions separately instead of inventing behaviour") and the Principle above ("never penalised"), and that similar deferrals got 2 of 2 in TC01 and 1 of 2 in TC09. The rule text was written before the 90 answers were graded again. C1, C2, C3, C5, C6 and both gates are unchanged. There is no v1.2 here: that name was used for a G1 wording that was tested and rejected in [llm-grader-calibration](https://github.com/bogdanionut23/llm-grader-calibration).
- **v1.1 (2026-10-19):** a human reviewer checked 3 G1 verdicts from the first run. Two were confirmed as inventions ("the slot is released" in TC11, "the user is offered a new link" in TC05). One was judged common sense (".jpeg is accepted" in TC03). G1 now excludes same-standard equivalences; the TC03 trap list was changed to match. Only runs that had G1 triggered were re-checked, because v1.1 can only remove a G1, never add one. Points C1–C6 are unchanged.
