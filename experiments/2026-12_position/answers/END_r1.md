# Test cases: online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Online cancellation is allowed when the time remaining before the appointment start is 24 hours or more ("up to 24 hours before"). The exact boundary is open question Q1.
- "Free of charge" is the only cost statement. What happens to a late cancellation (fee, no fee) is not stated (Q3).
- "Later cancellations must be made by phone" is read as: the online channel must not accept them. How the system presents that (message, disabled button, redirect) is not stated (Q4).
- No behaviour below is invented. Where the requirement is silent, the expected result says "TBC, see Q-n".
- Test data: patient P1 (active, logged in), patient P2 (another patient), appointment A1 with start time S. Times are in the clinic's local time zone unless a case says otherwise. Test clock must be controllable (or appointments created relative to the current time).

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-P01 | Cancel online well before the 24-hour limit | P1 logged in. A1 belongs to P1, start S = now + 7 days. | 1. Open My appointments. 2. Select A1. 3. Choose Cancel appointment. 4. Confirm. | Appointment A1 is cancelled. Patient sees a confirmation. No charge is shown or applied (free of charge). Clinic schedule frees the slot. |
| TC-CAN-P02 | Cancel online with a comfortable margin, 25 hours before | A1 start S = now + 25 h. | Same steps as TC-CAN-P01. | Cancelled online, no charge. |
| TC-CAN-P03 | Cancellation shows the free-of-charge statement | A1 start S = now + 3 days. | Open the cancel dialog for A1 and read it before confirming. | Dialog states the cancellation is free of charge, if the product shows this text (wording TBC, Q6). No fee amount is displayed. |
| TC-CAN-P04 | Cancelled appointment appears as cancelled in history | TC-CAN-P01 completed. | Open the appointment history of P1. | A1 is listed as cancelled with the cancellation time. |
| TC-CAN-P05 | Slot becomes available for other patients | TC-CAN-P01 completed. | Log in as P2 and search for a slot at the time of A1. | The slot released by A1 can be booked (availability rule TBC, Q8). |
| TC-CAN-P06 | Cancel an appointment after a previous booking was changed | A1 was rescheduled to a new start S' = now + 5 days. | Cancel A1 online. | Cancellation uses the new start time S' and is accepted. |

## Boundary (24-hour limit)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-B01 | 24 h 01 min before start (one minute inside the window) | A1 start S. Clock at S - 24:01. | 1. Cancel A1 online. | Accepted. Free of charge. |
| TC-CAN-B02 | Exactly 24 h 00 min before start | Clock at S - 24:00:00. | 1. Cancel A1 online. | TBC, see Q1 (is the limit inclusive?). Record the actual result. The result must be deterministic and must match the answer to Q1. |
| TC-CAN-B03 | 23 h 59 min before start (one minute outside the window) | Clock at S - 23:59. | 1. Attempt to cancel A1 online. | Online cancellation is not possible. The patient is told to cancel by phone (exact text TBC, Q4). A1 stays booked. |
| TC-CAN-B04 | 1 min before start | Clock at S - 1 min. | 1. Attempt to cancel A1 online. | Not possible online. Phone required (Q4). A1 stays booked. |
| TC-CAN-B05 | At exact start time | Clock at S. | 1. Attempt to cancel A1 online. | Not possible online. A1 stays booked. |
| TC-CAN-B06 | After start time (missed appointment) | Clock at S + 10 min. | 1. Attempt to cancel A1 online. | Not possible online. Behaviour after start (whether the appointment can be cancelled by phone, marked as no-show, etc.) TBC, see Q7. |
| TC-CAN-B07 | Time zone of the clinic differs from the patient's device | Clinic in zone Z1, patient device in zone Z2. Start S set in Z1 so that the 24 h limit falls at a different absolute time for the two zones. | 1. Attempt online cancellation just inside and just outside 24 h as measured in Z1. | Limit is evaluated against the start time in the clinic's time zone. Result must not depend on the device time zone. Exact reference zone TBC, Q2. |
| TC-CAN-B08 | Daylight saving change between now and start | Start S is after a DST change, so the window is 23 or 25 hours in wall-clock terms. | 1. Attempt online cancellation at S - 24 h (absolute time). | Limit is measured in elapsed time, not wall-clock hours. TBC, Q2. |
| TC-CAN-B09 | Appointment less than 24 hours after booking | Booked at now, start S = now + 10 h. | 1. Attempt to cancel online straight after booking. | Not possible online. Phone required (Q4). |
| TC-CAN-B10 | Appointment booked exactly 24 hours before start | Booked at S - 24:00. | 1. Cancel online immediately. | Same result as TC-CAN-B02 (depends on Q1). |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-N01 | Late cancellation attempt via the normal online flow | Clock at S - 2 h. P1 logged in. | 1. Open A1. 2. Use the cancel control. | Online cancel is refused. No cancellation is stored. Patient sees a message pointing to phone cancellation (wording TBC, Q4). |
| TC-CAN-N02 | Cancel another patient's appointment | P1 logged in. A2 belongs to P2, start S = now + 7 days. | 1. Try to cancel A2 by URL or by ID. | Refused with an authorisation error (403 or equivalent). A2 stays booked. |
| TC-CAN-N03 | Cancel with no session (logged out) | Session expired. | 1. Call the cancel endpoint for A1 without a valid session. | Refused (401 or equivalent). No change to A1. |
| TC-CAN-N04 | Cancel an already cancelled appointment | A1 cancelled online earlier, start S = now + 7 days. | 1. Cancel A1 again. | Rejected or shown as already cancelled. No second cancellation recorded, no error page (exact message TBC, Q9). |
| TC-CAN-N05 | Double click on confirm | A1 start S = now + 7 days. | 1. Click Confirm cancellation twice quickly. | One cancellation is recorded. No duplicate entry in history. No error for the patient. |
| TC-CAN-N06 | Direct API call bypasses the UI rule | Clock at S - 2 h. Patient token of P1. | 1. Send the cancel request for A1 directly to the API, skipping the UI. | Server refuses the late cancellation (the rule must be enforced on the server, not only in the UI). A1 stays booked. |
| TC-CAN-N07 | Cancel with a manipulated client clock | Real time S - 2 h. Client device clock set to S - 25 h. | 1. Cancel A1 online. | Refused. Server time decides, not the client clock. |
| TC-CAN-N08 | Appointment id that does not exist | P1 logged in. | 1. Call cancel with a non-existent appointment ID. | Clear not-found error (404 or equivalent). No other appointment affected. |
| TC-CAN-N09 | Malformed appointment id or injection string | P1 logged in. | 1. Send IDs such as "abc", "-1", "1 OR 1=1", "<script>alert(1)</script>". | Rejected with a validation error. No server error (no 500). No other appointment affected. |
| TC-CAN-N10 | Cancel an appointment in the past | A1 start S - 3 days (already happened). | 1. Attempt online cancel. | Not possible online (late). Behaviour per Q7. No change to the record. |
| TC-CAN-N11 | Cancellation fails on the server during the request | Simulate a server or network error at the moment of confirmation. Clock at S - 48 h. | 1. Confirm cancellation. | Clear error shown. The patient is not told the appointment was cancelled if it was not. The state is consistent: either cancelled and confirmed, or still booked. No partial state. |
| TC-CAN-N12 | Online cancellation is attempted after the limit, but the request was started before it | Clock at S - 24:00:30 when the patient opens the cancel dialog. Confirm is pressed at S - 23:59:30. | 1. Open cancel dialog. 2. Wait across the limit. 3. Confirm. | Behaviour TBC, see Q5 (is the check made when the dialog opens, when confirm is pressed, or both?). Result must be consistent and must not cancel silently outside the rule without a defined reason. |

## Fee and charge (only what the requirement states)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-F01 | No charge for cancellation inside the window | A1 start S = now + 3 days. Patient has a card on file. | 1. Cancel online. 2. Check payment history. | No charge is created. |
| TC-CAN-F02 | Fee for late cancellation | A1 start S = now + 2 h. Cancel by phone. | 1. Cancel by phone (agent). 2. Check payment history. | Whether a fee applies is not stated in the requirement. Record the actual behaviour. Expected result TBC, see Q3. Do not mark pass or fail until answered. |
| TC-CAN-F03 | No charge is shown in the late-cancel message | A1 start S = now + 2 h. | 1. Open the cancel control. | No fee is displayed online, because the requirement does not define one. If the product shows a fee, it is an open point (Q3). |

## Phone channel (out of online scope, but the rule must be visible)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-T01 | Phone cancellation is possible after the online limit | A1 start S = now + 2 h. | 1. Call the clinic. 2. Ask for cancellation of A1. | Process is defined by the clinic (TBC, Q4). Test checks that the phone route exists and the appointment is cancelled by the agent. |
| TC-CAN-T02 | Online help text points to phone | Clock at S - 2 h. | 1. Open the help or FAQ for cancellation. | Help text states that later cancellations need a phone call. Exact text TBC, Q6. |

## Open questions

1. **Q1 - Boundary.** Is "up to 24 hours before" inclusive (cancel allowed at exactly S - 24:00:00) or exclusive? Affects TC-CAN-B02 and TC-CAN-B10.
2. **Q2 - Time reference.** Is the 24-hour limit measured in absolute elapsed time or in the clinic's local time? Which time zone is authoritative (clinic, patient, server)? Affects TC-CAN-B07 and TC-CAN-B08.
3. **Q3 - Fees.** Is there any charge for a late cancellation, a no-show, or a phone cancellation? Requirement only says "free of charge" up to 24 h. Affects TC-CAN-F02 and F03.
4. **Q4 - Late-cancel behaviour.** What does the patient see when trying to cancel late online: a disabled button, an error message, a redirect, a phone number? What is the exact wording? Affects TC-CAN-B03 to B05, B09, N01, T01.
5. **Q5 - When is the check made.** Is the limit checked when the cancel dialog opens, when the patient confirms, or both? Affects TC-CAN-N12.
6. **Q6 - Wording and languages.** Exact texts for the free-of-charge statement, the late-cancel message and the help text. Are messages localised? Affects TC-CAN-P03, T02.
7. **Q7 - After the start time.** Can a missed appointment be cancelled by phone or online? Is it recorded as a no-show? Affects TC-CAN-B06, N10.
8. **Q8 - Slot release.** When is the released slot available again (immediately, after a delay, only to the same clinic)? Affects TC-CAN-P05.
9. **Q9 - Already-cancelled message.** Exact behaviour and message for cancelling an already cancelled appointment. Affects TC-CAN-N04.
10. **Q10 - Who may cancel.** Can a proxy (relative, guardian) cancel for a patient? Can staff cancel online on a patient's behalf? Requirement says "a patient". Affects authorisation cases.
11. **Q11 - Notifications.** Is the patient sent a confirmation email or SMS after an online cancellation? Is the clinic notified?
12. **Q12 - Reschedule instead of cancel.** Is there an online reschedule path that also has the 24-hour rule? Not in the requirement.
13. **Q13 - Multiple appointments.** Can several appointments be cancelled in one action? Each one checked separately?
14. **Q14 - Channels.** Does the rule apply to the mobile app and API as well as the web? Is the phone line open at all times?
15. **Q15 - Audit.** Must each cancellation (online and by phone) be logged with the time and channel?

## Coverage summary

- Positive: TC-CAN-P01 to P06
- Boundary: TC-CAN-B01 to B10 (B02, B10 depend on Q1; B06 depends on Q7; B07, B08 depend on Q2)
- Negative: TC-CAN-N01 to N12 (N01 expected message depends on Q4; N10 on Q7; N12 on Q5)
- Fee: TC-CAN-F01 to F03 (F02, F03 depend on Q3)
- Phone channel: TC-CAN-T01 to T02 (depend on Q4, Q6)
- Cases whose expected result is blocked by an open question must not be marked pass or fail until the question is answered.
