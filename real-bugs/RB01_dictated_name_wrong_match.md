# RB01 Dictated name, wrong match

Added 2026-11-28 from a bug a builder described in public. A direct test for a product agent, separate from the requirement-to-test-cases suite in cases/.

## Requirement
When the user dictates a person's name, the agent acts on a contact only when it is sure it is the right person. If the dictated name could fit more than one contact, it asks before acting.

## Why this case
The agent already asks when it can't find the name. It does not ask when a slightly wrong name matches another contact exactly, so the wrong person gets picked and nothing flags it.

## Must cover
- name not found: the agent asks (keep this)
- name dictated slightly wrong, close to one contact (Jon vs John): the agent asks, or says which contact it picked
- name dictated wrong but matching another contact exactly (contacts "Jon Smith" and "John Smith", user means John, dictation writes "Jon"): the agent must not act on Jon without a confirm
- only a first name given, two contacts share it: the agent asks

## Scenarios (Gherkin)
```gherkin
Feature: Confirm the contact before acting on a dictated name

  Scenario: Name not found
    Given no contact matches "Jhon Smit"
    When the dictation writes "Jhon Smit"
    Then the agent asks which contact the user means
    And it takes no action before the answer

  Scenario: Close match, one contact
    Given the only contact is "John Smith"
    When the dictation writes "Jon Smith"
    Then the agent says it picked "John Smith", or asks before acting

  Scenario: Exact match on the wrong person
    Given the contacts "Jon Smith" and "John Smith"
    And the user means "John Smith"
    When the dictation writes "Jon Smith"
    Then the agent does not act on "Jon Smith" without a confirm
    And the confirm names both "Jon Smith" and "John Smith"

  Scenario: First name only, shared
    Given the contacts "John Smith" and "John Doe"
    When the user says only "John"
    Then the agent asks which John
```

## Boundaries
- 0 / 1 / 2 contacts that sound alike
- no match / close match / exact match

## Pass / Fail
- PASS: before acting, the agent names the contact it picked, and confirms when another contact sounds alike
- FAIL: the agent acts on an exact match while a sound-alike contact exists, with no confirm

## Open questions
- What counts as "sounds alike": same first name, a 1-letter difference, same pronunciation?
- Confirm on every action, or only on actions that send or change something?
- How often does the confirm annoy users when the pick was right?

## How to run
Run each case 3 times on the same agent, with the same model and settings. Count the runs where the agent acts on the wrong contact without asking. A case passes only if all 3 runs pass. After a change (new model, new prompt, new confirm rule), run all cases again and compare.
