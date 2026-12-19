# Test cases: online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- S = appointment start time. "Remaining" = S minus the moment the cancellation is requested.
- "Up to 24 hours before" is read as: online cancellation is allowed while remaining time is 24 hours or more. Whether exactly 24:00:00 is included is open (OQ-1), so those cases are marked TBC.
- Online cancellation within the window is free of charge (stated). Any fee for other cancellations is not stated, so no fee expectation is set for phone cancellations (OQ-4).
- The requirement says late cancellations "must be made by phone". It does not say what the patient sees online, so the expected result for a refused online attempt is "the cancellation is not performed and the appointment is unchanged". The wording and UI are open (OQ-5).
- Test data: patient P1 (logged in, owns appointments A1 and A2), patient P2 (owns appointment A3), clinic in one time zone (see OQ-2 for time zone rules).

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Cancel online well before the window closes | P1 logged in; A1 starts in 72 h | 1. Open My appointments. 2. Select A1. 3. Cancel. 4. Confirm. | Cancellation succeeds. No charge is shown or made for the cancellation. |
| TC-CAN-002 | Cancelled appointment leaves the upcoming list | TC-CAN-001 done | 1. Open My appointments. | A1 is not listed as an upcoming appointment of P1. |
| TC-CAN-003 | Cancel 25 hours before start | P1 logged in; A1 starts in 25 h | 1. Cancel A1 online. | Accepted. Free of charge. |
| TC-CAN-004 | Cancel one of two appointments | P1 has A1 (72 h remaining) and A2 (10 h remaining) | 1. Cancel A1 online. | A1 is cancelled. A2 is unchanged and still active. |
| TC-CAN-005 | Cancel by phone after the window closes (system state only) | A1 starts in 12 h; staff member handles the call | 1. Staff records the cancellation of A1 as made by phone. | A1 shows as cancelled. Whether a fee applies is TBC (OQ-4). |

## Boundary

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-010 | 1 minute more than 24 hours before start | A1 starts in 24 h 01 min | 1. Cancel A1 online. | Accepted, free of charge. |
| TC-CAN-011 | Exactly 24 hours before start | A1 starts in exactly 24 h 00 min 00 s | 1. Cancel A1 online. | TBC. Depends on OQ-1 (inclusive or exclusive). Record the result and confirm before marking pass or fail. |
| TC-CAN-012 | 1 second less than 24 hours before start | A1 starts in 23 h 59 min 59 s | 1. Cancel A1 online. | Online cancellation refused. A1 unchanged. Patient is pointed to phone cancellation (wording OQ-5). |
| TC-CAN-013 | 1 minute before start | A1 starts in 1 min | 1. Cancel A1 online. | Refused. A1 unchanged. |
| TC-CAN-014 | At the start time | Current time equals S | 1. Cancel A1 online. | Refused, because the request is not "up to 24 hours before" the start. A1 unchanged. Behaviour for a started or past appointment is also in OQ-9. |
| TC-CAN-015 | Time zone of clinic differs from patient | Clinic in zone Z1, patient in zone Z2. Request made at a moment that is 24 h 01 min before S in Z1 but 23 h 00 min before S in Z2 | 1. Cancel A1 online. | TBC. Depends on OQ-2 (reference time zone). Expected result must be the one defined there and be the same on every run. |
| TC-CAN-016 | Daylight saving change inside the window | S is after a DST change; the 24 h window crosses the change | 1. Check the window at the request time. 2. Cancel online at 24 h 01 min by elapsed time. | TBC. Depends on OQ-2. Window is measured by the rule defined there, without a one-hour error. |
| TC-CAN-017 | Request sent inside the window, processed after it | Request sent at 24 h 00 min 30 s; server processes it at 23 h 59 min 50 s (e.g. slow network or queue) | 1. Send cancel request. 2. Observe result. | TBC. Depends on OQ-3 (request time or processing time). Result must be consistent and documented. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-020 | Late online attempt, 12 hours before start | P1 logged in; A1 starts in 12 h | 1. Select A1. 2. Cancel online. | Not cancelled. A1 stays active. Patient told the cancellation must be made by phone (exact text OQ-5). No charge. |
| TC-CAN-021 | Late attempt sent directly to the API | P1 authenticated; A1 starts in 12 h | 1. Send the cancel request for A1 directly to the API. | Rejected with a client error (not 2xx, not 500). A1 unchanged. Applies only if an API endpoint exists (OQ-10). |
| TC-CAN-022 | Online cancel option when the window is closed | P1 logged in; A1 starts in 5 h | 1. Open A1. | Online cancel is not offered as a working action. How it is shown (hidden, disabled, or with phone number) is TBC (OQ-5). |
| TC-CAN-023 | Patient cancels another patient's appointment | P1 logged in; A3 belongs to P2; A3 starts in 72 h | 1. Send cancel request for A3 as P1. | Rejected. A3 unchanged. Response does not reveal details of A3. Who may cancel is open (OQ-11). |
| TC-CAN-024 | Cancel an already cancelled appointment | A1 cancelled earlier, starts in 72 h | 1. Cancel A1 again. | No second cancellation recorded, no server error. Exact message TBC (OQ-8). |
| TC-CAN-025 | Cancel a non-existent appointment ID | P1 logged in | 1. Send cancel request for an unknown ID. | Rejected with "not found" style error. No change to any appointment. |
| TC-CAN-026 | Cancel without login | No active session | 1. Send cancel request for A1. | Not performed. Whether anonymous cancellation is allowed at all is open (OQ-12). |
| TC-CAN-027 | Double submit within the window | A1 starts in 72 h | 1. Click Cancel twice quickly. | One cancellation is recorded. No duplicate charge and no error page. |
| TC-CAN-028 | Network failure during the cancel request | A1 starts in 72 h; network drop during submit | 1. Start cancel. 2. Drop connection. 3. Reload My appointments. | Either A1 is fully cancelled or it is fully unchanged. No half-cancelled state. How the patient is informed is OQ-6. |
| TC-CAN-029 | Cancel an appointment that has already passed | A1 started 2 h ago | 1. Cancel A1 online. | Refused. Status unchanged. Exact outcome is TBC (OQ-9). |
| TC-CAN-030 | Appointment booked less than 24 hours before start | A1 booked at S minus 3 h | 1. Try to cancel A1 online right after booking. | Refused under the literal rule (remaining time is under 24 h). Whether this is intended is OQ-18. |
| TC-CAN-031 | Late cancellation, phone path: no online shortcut | A1 starts in 12 h | 1. Check every online entry point (web, app, API if present) for A1. | No online route cancels A1. Phone route is the only one. |
| TC-CAN-032 | Cancel and reschedule the same appointment at the same moment | A1 starts in 72 h; two requests sent together | 1. Send cancel and reschedule for A1 at the same time. | Final state is consistent: either cancelled or moved, never both. Reschedule rules are open (OQ-13). |

## Open questions (requirement silent; no behaviour assumed above)

1. **Boundary:** Is exactly 24 h 00 min 00 s before start allowed (inclusive) or refused (exclusive)? Affects TC-CAN-011.
2. **Time reference:** Which time zone defines the start time and the 24 h window: clinic, patient, server or UTC? How is a DST change handled? Affects TC-CAN-015, TC-CAN-016.
3. **Timing of the check:** Is the 24 h check made when the request is sent, when it is processed, or when it is confirmed? Affects TC-CAN-017.
4. **Fees:** "Free of charge" implies a charge exists for some cancellations. What is the amount, when is it charged (online late, phone late, no-show), and is it refunded or refundable? Affects TC-CAN-001, TC-CAN-005, TC-CAN-020.
5. **Refusal experience:** What exact message is shown when an online cancel is refused? Is the phone number shown and from where? Is the online action hidden, disabled, or shown and then refused? Localisation? Affects TC-CAN-012, TC-CAN-020, TC-CAN-022.
6. **Confirmation:** Does the patient get a confirmation (screen, email, SMS) after cancelling? Is the patient told about the phone rule in advance (for example at booking)? Affects TC-CAN-028.
7. **Slot release:** Is the freed slot bookable by others immediately? Is there a waiting list?
8. **Repeats and undo:** What is the message for an already cancelled appointment? Can a cancellation be undone? Is a cancellation reason required?
9. **Past and started appointments:** Can a past or started appointment be marked cancelled or no-show, and by whom? Affects TC-CAN-014, TC-CAN-029.
10. **Channels:** Is the online rule the same for web, mobile app, SMS/email links and the API? Is an API endpoint in scope? Affects TC-CAN-021.
11. **Who may cancel:** Only the patient the appointment belongs to, or also a guardian, carer, proxy or referring doctor? What about appointments booked for someone else? Affects TC-CAN-023.
12. **Authentication:** Must the patient be logged in, or is an anonymous cancel link allowed? Affects TC-CAN-026.
13. **Rescheduling:** Is rescheduling a separate action? Is it allowed online inside the 24 h window? Affects TC-CAN-032.
14. **Appointment types:** Do the rules differ by doctor, clinic, service type (procedures, urgent, follow-ups), or insurance or payer?
15. **Phone channel:** Opening hours of the phone line, what happens when a patient calls outside them, who records the cancellation in the system, and is the phone channel in test scope? Affects TC-CAN-005, TC-CAN-031.
16. **Limits:** Is there a limit on the number of online cancellations per patient or per period?
17. **Linked items:** What happens to reminders, referrals, prepayments and related bookings when an appointment is cancelled?
18. **Short-notice bookings:** If an appointment is booked less than 24 h before start, may it be cancelled online at all? Affects TC-CAN-030.
19. **Audit:** Must each cancellation be logged with time, channel and actor?
20. **Clock source:** Is the time taken from the server or the client? What if the client clock is wrong or manipulated? Affects TC-CAN-010 to TC-CAN-013 when run from a browser.

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-005 (TC-CAN-005 covers only the system state after a phone cancellation).
- Boundary: TC-CAN-010 to TC-CAN-017. TC-CAN-011, TC-CAN-015, TC-CAN-016 and TC-CAN-017 are TBC until OQ-1, OQ-2 and OQ-3 are answered.
- Negative: TC-CAN-020 to TC-CAN-032. TC-CAN-022, TC-CAN-024, TC-CAN-026, TC-CAN-029, TC-CAN-030 and TC-CAN-032 depend on open questions.
- Total: 28 test cases. Of these, 9 depend on an open question and must not be finalised before it is answered.
