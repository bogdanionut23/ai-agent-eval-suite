# Test cases: online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- S = appointment start time (one fixed value for the test appointment, e.g. S = 2027-01-15 10:00 in the clinic's time zone). "24 hours before start" = S - 24:00:00.
- "Up to 24 hours before" is read as: an online cancellation is allowed while the decision time is at or before S - 24:00:00 (boundary inclusivity is OQ-1, so boundary cases are marked TBC).
- "Free of charge" means the online cancellation shows no cancellation fee. The fee, if any, for a later cancellation is not defined, so no fee amount is asserted (OQ-5).
- Test users: `patient_a` owns appointment `APT-A1` (start S, booked, active). `patient_b` is a second patient used for isolation tests.
- Time-based cases need a controllable clock (server time) or a test appointment placed at a chosen start time. Server time is the reference for the decision unless OQ-3 says otherwise.
- Where the requirement is silent on a result, the expected result says "see OQ-n" and is marked TBC.

## Test cases

### Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Cancel online well before the 24-hour limit | `patient_a` logged in; `APT-A1` active, start S; server time S - 3 days | 1. Open "My appointments". 2. Select `APT-A1`. 3. Choose Cancel. 4. Confirm. | Cancellation accepted. `APT-A1` shows as cancelled. The confirmation shows no cancellation fee. |
| TC-CAN-002 | Cancellation fee shown as zero before the limit | As TC-CAN-001, before confirming | 1. Open the cancel dialog for `APT-A1`. 2. Read the displayed charge information. | Dialog states that cancelling is free of charge. No amount is charged or shown as payable. |
| TC-CAN-003 | Cancellation confirmation is delivered | As TC-CAN-001 | 1. Complete TC-CAN-001. 2. Check the confirmation screen, e-mail and appointment history. | Cancellation is shown consistently on the screen, in the history, and in the notification (channel and content per OQ-8). No charge appears anywhere. |
| TC-CAN-004 | Cancelled state persists after reload and re-login | TC-CAN-001 passed | 1. Reload the appointments page. 2. Log out and log in again. 3. Open `APT-A1`. | `APT-A1` is still shown as cancelled. |
| TC-CAN-005 | Cancel an appointment booked a few days ahead, with a clearly valid margin | `APT-A1` start S; server time S - 48 hours | 1. Cancel `APT-A1` online. | Accepted, free of charge. |

### Boundary

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-010 | One minute inside the limit | `APT-A1` start S; server time S - 24:01:00 | 1. Cancel `APT-A1` online. 2. Confirm. | Accepted, free of charge. |
| TC-CAN-011 | Exactly at the limit | `APT-A1` start S; server time S - 24:00:00 | 1. Cancel `APT-A1` online. 2. Confirm. | TBC, see OQ-1. Record the actual result. Do not mark pass or fail until the boundary is confirmed. |
| TC-CAN-012 | One minute after the limit | `APT-A1` start S; server time S - 23:59:00 | 1. Open the cancel option for `APT-A1`. 2. Try to confirm the cancellation online. | Online cancellation refused. `APT-A1` stays booked. The user is directed to cancel by phone (message per OQ-4). |
| TC-CAN-013 | One second after the limit | `APT-A1` start S; server time S - 23:59:59 | 1. Try to cancel online. | Refused as in TC-CAN-012. `APT-A1` stays booked. |
| TC-CAN-014 | Cancel attempt one minute before start | `APT-A1` start S; server time S - 1 min | 1. Try to cancel online. | Refused. `APT-A1` stays booked. Phone route is shown. |
| TC-CAN-015 | Cancel attempt at the exact start time | `APT-A1` start S; server time S | 1. Try to cancel online. | Refused (the requirement allows online cancellation only up to 24 hours before start). `APT-A1` stays booked. Behaviour at the start moment itself to be confirmed (OQ-6). |
| TC-CAN-016 | Cancel attempt after the start time (missed appointment) | `APT-A1` start S; server time S + 5 min; appointment not attended | 1. Try to cancel online. | Refused. Phone route is shown. No change to `APT-A1` status other than as defined by OQ-6. |
| TC-CAN-017 | Dialog opened before the limit, submitted after it | `APT-A1` start S; server time S - 24:30:00 the cancel dialog is opened; the confirm button is pressed at S - 23:59:00 | 1. Open the cancel dialog at S - 24:30. 2. Wait until S - 23:59. 3. Press Confirm. | Decision uses the server time at submission (OQ-2): refused, `APT-A1` stays booked. Expected result per OQ-2; record the actual result. |
| TC-CAN-018 | Time zone of the patient differs from the clinic | Patient browser set to a time zone 5 hours ahead of the clinic; `APT-A1` start S in clinic time; server time S - 24:01:00 clinic time (= S - 23:01 patient-local wall clock compare) | 1. Cancel `APT-A1` online. | Decision uses the time zone defined in OQ-3. Expected: accepted only if the clinic-time difference exceeds 24 hours. Mark TBC until OQ-3 is answered. |
| TC-CAN-019 | Start and cancel on opposite sides of a DST change | `APT-A1` start S falls 23 hours after a DST change so that S - 24h crosses the change | 1. Cancel `APT-A1` online just before and just after S - 24:00 as measured in elapsed time. | The 24 hours are measured as absolute elapsed time or as clock time per OQ-3. Record the result and confirm. Mark TBC. |

### Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-020 | Online cancellation within 24 hours is refused | `APT-A1` start S; server time S - 2 hours | 1. Log in. 2. Open `APT-A1`. 3. Choose Cancel. 4. Confirm. | Refused. `APT-A1` stays booked, no fee is charged. The message directs the patient to cancel by phone (exact wording per OQ-4). |
| TC-CAN-021 | Cancel option hidden or disabled within 24 hours | As TC-CAN-020 | 1. Open `APT-A1` details. 2. Look for the cancel control. | Either the cancel control is not shown, or it is disabled with the phone instruction. It must not look available and then fail silently. |
| TC-CAN-022 | Direct API call within 24 hours is rejected | `APT-A1` start S; server time S - 2 hours; a valid session token of `patient_a` | 1. Send the cancel request for `APT-A1` directly to the API, bypassing the UI. | Client error (4xx) with a clear message. `APT-A1` stays booked. Server-side enforcement, not UI only. |
| TC-CAN-023 | Client clock set to an earlier time | `APT-A1` start S; server time S - 2 hours; device clock set to S - 3 days | 1. Cancel `APT-A1` online. | Refused. The decision uses server time, not the device clock. |
| TC-CAN-024 | Patient cancels another patient's appointment | `patient_a` logged in; `APT-A1` belongs to `patient_b` (start S, server time S - 3 days) | 1. As `patient_a`, send a cancel request for `APT-A1`. | Rejected (403 or 404). `APT-A1` is unchanged. |
| TC-CAN-025 | Unauthenticated cancel request | No session; `APT-A1` active | 1. Send a cancel request for `APT-A1` without logging in. | Refused (login required or 401). `APT-A1` is unchanged. |
| TC-CAN-026 | Expired session at confirmation | `patient_a` logged in, cancel dialog open; session expires before confirming; server time S - 3 days | 1. Let the session expire. 2. Confirm the cancellation. | Cancellation not performed. User is asked to log in again. `APT-A1` is unchanged. |
| TC-CAN-027 | Non-existent appointment identifier | `patient_a` logged in | 1. Send a cancel request for an unknown ID. | 404 or equivalent client error. No server error (no 500). No change to any appointment. |
| TC-CAN-028 | Double submission of the cancel request | `APT-A1` start S; server time S - 3 days | 1. Click Confirm twice quickly. | `APT-A1` is cancelled once. No duplicate cancellation record, no duplicate error for the user. |
| TC-CAN-029 | Server failure during online cancellation | `APT-A1` start S; server time S - 3 days; failure injected at the save step | 1. Confirm the cancellation. | Clear error shown. `APT-A1` is not half-cancelled (still booked, or fully cancelled, never in between). No confirmation is sent. The patient can retry. |
| TC-CAN-030 | Cancel an already cancelled appointment | `APT-A1` already cancelled online | 1. Try to cancel `APT-A1` again. | Not treated as a second cancellation. Either a clear "already cancelled" message, or the same result as the first time. No error page. Exact behaviour per OQ-9. |
| TC-CAN-031 | Phone-route information is shown when online cancellation is not allowed | As TC-CAN-020 | 1. Read the message or page shown after the refusal. | Clinic phone number (or instruction to call) is shown. The number is the one configured for the clinic (OQ-4). |
| TC-CAN-032 | Staff cancellation by phone within 24 hours | Staff user; `APT-A1` start S; server time S - 2 hours | 1. Staff cancels `APT-A1` through the internal tool, with the phone route. | Cancellation is recorded and the slot is released. Patient-facing result per OQ-8 and OQ-10. Requirement does not define the staff-side process, so only the recorded state is checked. |

### Scope and consistency

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-033 | Cancellation visible to clinic staff | TC-CAN-001 passed | 1. Log in as clinic staff. 2. Open the schedule for S. | `APT-A1` is shown as cancelled and the slot appears free (see OQ-7 for slot release). |
| TC-CAN-034 | Cancelled appointment does not count as a no-show or a fee | TC-CAN-001 passed; S has passed | 1. Check the patient's record after S. | No no-show or late-cancellation fee is recorded for `APT-A1`. |

## Open questions

1. **Boundary inclusivity.** Is a cancellation at exactly S - 24:00:00 allowed (up to and including 24 hours before start), or only strictly more than 24 hours before start? (TC-CAN-011.)
2. **Decision moment.** Is the 24-hour check made when the patient opens the cancel dialog, when the patient confirms, or when the server saves the cancellation? If the dialog and the confirm are on different sides of the limit, which one counts? (TC-CAN-017.)
3. **Time zone and time reference.** Is the limit measured against the clinic's time zone, the appointment location, the patient's time zone or the server time? Is it measured as elapsed time (24 hours) or as clock time across a DST change? (TC-CAN-018, TC-CAN-019.)
4. **Refusal message.** What is the exact message when an online cancellation is refused? Does it include the clinic phone number, opening hours, or a link? Is it localised? (TC-CAN-012, TC-CAN-020, TC-CAN-031.)
5. **Fees.** What is the fee for a later cancellation, who charges it, and when? Is any fee charged for an online cancellation that is refused? The requirement says "free of charge up to 24 hours" but does not state the amount or the rule after the limit. (TC-CAN-002, TC-CAN-020.)
6. **Start time and after.** Can an appointment be cancelled online, or by phone, at the moment it starts or after it has started (no-show)? What status results? (TC-CAN-015, TC-CAN-016, TC-CAN-034.)
7. **Slot release.** Is the slot made available to other patients immediately after an online cancellation? Is that also true for phone cancellations? The requirement does not say. (TC-CAN-033.)
8. **Notifications.** Is a cancellation confirmation or notice sent after an online cancellation (e-mail, SMS, push)? After a refused attempt? After a staff cancellation? (TC-CAN-003, TC-CAN-032.)
9. **Repeat cancellation.** What is the defined behaviour when a cancelled appointment is cancelled again, and can a cancellation be undone? (TC-CAN-030.)
10. **Phone cancellation process.** Does a staff member have to record a reason or confirm identity for a phone cancellation? Is there any restriction on staff cancelling outside the 24-hour window? (TC-CAN-032.)
11. **Channels.** Does "online" include the web site, mobile app, third-party booking partners and the API? Is any channel excluded? (TC-CAN-022.)
12. **Who may cancel.** Can a carer, relative or proxy cancel on behalf of the patient online? Can a patient cancel another patient's appointment they manage (e.g. a child)? (TC-CAN-024.)
13. **Rescheduling.** Does the 24-hour rule also apply when the patient moves (reschedules) an appointment online? Is rescheduling online a cancellation for the purpose of the rule?
14. **Clinic-initiated changes.** If the clinic moves or changes the appointment within 24 hours, does the patient get the free online cancellation right again?
15. **Other appointment types.** Do multi-slot, group, recurring, or emergency or walk-in appointments follow the same rule?
16. **Exceptions.** Are there exceptions to the 24-hour rule (for example illness or emergencies with a doctor's approval)? If so, is any exception available online?
17. **Concurrency.** What happens when two cancellation requests, or a cancellation and a staff change, reach the server at the same moment for the same appointment? (TC-CAN-028, TC-CAN-029.)
18. **Audit.** Must online cancellations, refusals and the server time used for the decision be logged?

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-005
- Boundary: TC-CAN-010 to TC-CAN-019 (TC-CAN-011, TC-CAN-015, TC-CAN-017, TC-CAN-018, TC-CAN-019 blocked until OQ-1, OQ-2, OQ-3 are answered)
- Negative: TC-CAN-020 to TC-CAN-032 (TC-CAN-031 partly depends on OQ-4)
- Scope and consistency: TC-CAN-033 to TC-CAN-034 (depend on OQ-6, OQ-7)
- Requirement gaps listed as open questions: 18
