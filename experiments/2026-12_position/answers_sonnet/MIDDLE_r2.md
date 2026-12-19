# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- "Up to 24 hours before" is read as: online cancellation is allowed when the time remaining to the start is 24:00:00 or more. Whether exactly 24:00:00 is allowed is not stated (OQ-1), so that case is marked pending.
- "Later cancellations must be made by phone" is read as: inside the 24-hour window the online channel does not allow cancellation. What the patient sees instead (message, phone number, hidden button) is not specified (OQ-4); expected results say only "online cancellation is not possible".
- Whether a phone cancellation inside the window is free or charged is not stated (OQ-6). Phone cases only check that the channel is available, not the fee.
- Time zone used for "24 hours" is not stated (OQ-2). Test data uses one time zone for patient, clinic and server unless a case says otherwise.
- "T" = appointment start time. "Now" = the time of the cancellation action, measured on the server clock.
- Test environments need a controllable clock, or appointments created at known offsets from now.
- Common preconditions (P0): patient P1 is registered and logged in to the online portal; P1 has a booked, active appointment A1 starting at T; a phone cancellation channel is available for the clinic.
- Cases marked [pending OQ-n] cannot be finalised until the question is answered.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Cancel online well before the window (7 days ahead) | P0. T = now + 7 days. | 1. Open "My appointments". 2. Select A1. 3. Choose cancel. 4. Confirm. | Cancellation succeeds online. No fee is charged. A1 no longer appears as an active appointment. |
| TC-CAN-002 | Cancel online 48 hours before | P0. T = now + 48 h. | Same as TC-CAN-001. | Cancelled online, free of charge. |
| TC-CAN-003 | Cancel online 25 hours before (just outside the 24 h limit) | P0. T = now + 25 h. | Same as TC-CAN-001. | Cancelled online, free of charge. |
| TC-CAN-004 | Cancel online 24 h 01 min before | P0. T = now + 24:01. | Same as TC-CAN-001. | Cancelled online, free of charge. |
| TC-CAN-005 | Cancellation is recorded in the appointment history | P0. T = now + 3 days. | 1. Cancel A1 online. 2. Open the appointment history and the patient record. | A1 is shown as cancelled, with the cancellation date and time and the channel (online) if the product records them. No charge is listed. |
| TC-CAN-006 | Cancelled slot is released | P0. T = now + 3 days; a second patient P2 can book the same slot. | 1. P1 cancels A1. 2. As P2, search for the slot. | The slot is available for booking again (see OQ-9 on when it is released). |
| TC-CAN-007 | Cancel by phone before the window | P0. T = now + 3 days. Clinic phone staff or phone channel available. | 1. Call the clinic and ask to cancel A1. | Phone cancellation is accepted (the requirement says "later" cancellations must be by phone; whether phone is also allowed earlier: see OQ-5). Record the actual behaviour. [pending OQ-5] |
| TC-CAN-008 | Cancel by phone inside the 24-hour window | P0. T = now + 5 h. | 1. Call the clinic and ask to cancel A1. | The phone cancellation is accepted and A1 is cancelled. The fee, if any: see OQ-6. |

## Boundary (24-hour limit)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-009 | 24 h 00 min 01 s before start (one second outside the window) | P0. T = now + 24:00:01 at the time of the action. | 1. Cancel A1 online. | Cancelled online, free of charge. |
| TC-CAN-010 | Exactly 24 h 00 min 00 s before start | P0. Clock controlled so that the action occurs at T - 24:00:00.000. | 1. Cancel A1 online. | Outcome depends on whether the limit is inclusive. "Up to 24 hours before" suggests allowed, but this is not confirmed. Result must be deterministic and documented. [pending OQ-1] |
| TC-CAN-011 | 23 h 59 min 59 s before start (one second inside the window) | P0. T = now + 23:59:59 at the time of the action. | 1. Try to cancel A1 online. | Online cancellation is not possible. No cancellation is recorded. The appointment stays active. |
| TC-CAN-012 | 23 h 59 min before start | P0. T = now + 23:59. | 1. Open A1. 2. Try to cancel online. | Online cancellation is not possible. The appointment stays active. |
| TC-CAN-013 | 23 hours before start | P0. T = now + 23 h. | Same as TC-CAN-012. | Online cancellation is not possible. |
| TC-CAN-014 | 1 minute before start | P0. T = now + 1 min. | Try to cancel online. | Online cancellation is not possible. The appointment stays active. |
| TC-CAN-015 | At the start time and after the start time | P0. Now = T, then now = T + 10 min. | Try to cancel online in each case. | Online cancellation is not possible. Behaviour for appointments already started or passed (cancel, no-show) is not defined: see OQ-7. |
| TC-CAN-016 | Window is crossed while the patient is on the cancel screen | P0. T = now + 24:05. | 1. Open A1 and the cancel confirmation dialog at now. 2. Wait 10 minutes (the remaining time falls to 23:55). 3. Confirm the cancellation. | The server re-checks the time on confirm. Cancellation is rejected, because it is now inside the 24-hour window. No free cancellation is recorded from stale page state. The patient is told it is no longer possible online. |
| TC-CAN-017 | Window boundary across midnight | P0. T = 09:00 on day D+1; action at 09:00 on day D (exactly 24 h) and 09:01 on day D. | Try to cancel online at each time. | 09:00 on day D: per OQ-1. 09:01 on day D: not possible online. Calendar date alone must not be used for the check. |
| TC-CAN-018 | Daylight-saving change between now and T | P0. Time zone with DST; T is 24 real hours after the action on a day with a 23- or 25-hour length, and one case with 24 wall-clock hours. | Try to cancel online in each case. | The expected result follows the definition of "24 hours" (elapsed time or wall-clock time). [pending OQ-2, OQ-3] |
| TC-CAN-019 | Patient and clinic in different time zones | P0. Patient device time zone differs from the clinic's. Action at about 24 h 05 min before T and at 23 h 55 min before T, in the clinic's time. | Try to cancel online at each time. | The result is the same regardless of the patient's device time zone and follows the defined reference time zone. [pending OQ-2] |
| TC-CAN-020 | Appointment booked less than 24 hours ahead | P0. P1 books a new appointment A2 with T = now + 12 h. | 1. Open A2 right after booking. 2. Try to cancel online. | Online cancellation is not possible, since A2 is already inside the 24-hour window. Whether a short grace period after booking exists: see OQ-8. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-021 | Online cancel attempt inside the window shows a clear outcome | P0. T = now + 10 h. | 1. Open A1. 2. Look for the cancel option and try to use it. | The patient cannot cancel online. The appointment stays active and no fee is charged. The text or the phone number shown is not specified: see OQ-4. |
| TC-CAN-022 | Direct API/URL call to cancel inside the window | P0. T = now + 10 h. Access to the request layer. | 1. Send the cancel request for A1 directly to the API (or open the cancel URL). | The server rejects the request with a client error (not 500). A1 stays active. The rule is not enforced only in the UI. |
| TC-CAN-023 | Tampered client time | P0. T = now + 10 h. Client device clock set 2 days back. | 1. Try to cancel A1 online. | Rejected. The check uses the server time, not the client time. |
| TC-CAN-024 | Tampered request data | P0. T = now + 10 h. | 1. Modify the request so it contains a different appointment start time (for example T + 3 days) and send it. | Rejected or ignored. The server uses its stored appointment time. A1 stays active. |
| TC-CAN-025 | Cancel another patient's appointment | P0. Patient P2 has appointment A3 with T = now + 5 days. | 1. As P1, send a cancel request for A3 (guess or alter the identifier). | Rejected (403 or 404). A3 stays active. |
| TC-CAN-026 | Cancel without being logged in | P0. Session expired or logged out. T = now + 5 days. | 1. Open the cancel link or call the cancel endpoint without a session. | Login is required (or 401/403). No cancellation. Whether cancellation via an emailed link without login exists: see OQ-10. |
| TC-CAN-027 | Cancel an appointment that is already cancelled | P0. A1 already cancelled online. | 1. Send the cancel request for A1 again (second tab, back button, or API). | No second cancellation, no error page, no duplicate record. A clear message or idempotent success; behaviour not specified. |
| TC-CAN-028 | Double click on Confirm | P0. T = now + 3 days. | 1. Click Confirm twice quickly. | One cancellation only. No duplicate notification, no duplicate record. |
| TC-CAN-029 | Concurrent cancel from two sessions | P0. T = now + 3 days. Two sessions of P1 (web and mobile). | 1. Confirm cancel in both sessions at the same moment. | Exactly one cancellation is recorded. The other session gets a consistent result. |
| TC-CAN-030 | Cancellation at the same moment as the window starts (race condition) | P0. Clock controlled; the request arrives at about T - 24:00:00. | 1. Send the cancel request. Repeat several times with slightly different timestamps around the limit. | The result is deterministic for each timestamp. No partial state (for example the appointment cancelled but a fee created, or the reverse). [pending OQ-1] |
| TC-CAN-031 | Cancel an appointment that is not in an active status | P0. Appointment A4 is already completed, no-show or rescheduled. | 1. Try to cancel online. | Cancellation not offered or rejected. Behaviour per OQ-7. |
| TC-CAN-032 | Appointment rescheduled to a later time | P0. A1 with T = now + 10 h is moved by the clinic to T2 = now + 3 days. | 1. Open A1. 2. Cancel online. | The 24-hour rule is evaluated against the new start time T2 and the cancellation succeeds. Reschedule behaviour is not stated: see OQ-11. |
| TC-CAN-033 | Appointment moved earlier into the window | P0. A1 with T = now + 3 days is moved to T2 = now + 10 h. | 1. Try to cancel online. | Evaluated against T2: online cancellation not possible. [pending OQ-11] |
| TC-CAN-034 | Failure during cancellation | P0. T = now + 3 days. Simulate a server error or dropped connection when confirming. | 1. Confirm the cancellation. 2. Check A1 and the history. | The patient sees an error and can retry. The appointment is not left in a half-cancelled state. |

## Consistency and side effects

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-035 | No fee for a valid online cancellation | P0. T = now + 3 days. A fee or deposit setup exists in the test data (if any). | 1. Cancel online. 2. Check invoices, payments and the patient balance. | No charge, and no invoice line. If a deposit or prepayment was made: see OQ-12. |
| TC-CAN-036 | Cancellation confirmation | P0. T = now + 3 days. | 1. Cancel online. 2. Check the screen and the patient's email or SMS. | Confirmation is shown. Whether an email or SMS is sent is not specified: see OQ-13. If sent, its content matches (appointment, date, time, cancelled, no fee). |
| TC-CAN-037 | Clinic side sees the cancellation | P0. T = now + 3 days. Clinic staff account. | 1. Cancel online. 2. Check the clinic's schedule. | The slot shows as free or cancelled. No active appointment remains for P1 at T. |
| TC-CAN-038 | Linked items (reminders, forms, referrals) | P0. T = now + 3 days. A reminder is scheduled for A1. | 1. Cancel online. 2. Check that the reminder is not sent. | No reminder is sent for the cancelled appointment. Handling of other linked items: see OQ-14. |
| TC-CAN-039 | Multiple appointments, cancel only the selected one | P0. P1 has A1 (T = now + 3 days) and A5 (T = now + 4 days). | 1. Cancel A1 online. | Only A1 is cancelled; A5 stays active. |
| TC-CAN-040 | Recurring or series appointments | P0. P1 has a recurring series. | 1. Cancel one occurrence online. | Per OQ-15. Only the chosen occurrence is affected unless defined otherwise. [pending OQ-15] |
| TC-CAN-041 | Accessibility and platforms | P0. T = now + 3 days. | 1. Run TC-CAN-001 with keyboard only, a screen reader, on a mobile browser and in the app (if any). | The cancel flow is usable, and the 24-hour rule gives the same result on every platform. |

## Open questions (the requirement is silent; behaviour not invented)

1. **OQ-1 Boundary:** At exactly 24:00:00 before the start, is online cancellation allowed (inclusive) or not? What time precision applies (seconds, minutes)?
2. **OQ-2 Time zone and clock:** Which time zone and which clock define the start time and "now" (clinic, patient, server)? What if the patient is in another time zone?
3. **OQ-3 Definition of 24 hours:** Elapsed time (24 x 60 minutes) or wall-clock time? How are DST changes handled?
4. **OQ-4 What the patient sees in the window:** Is the online cancel button hidden, disabled, or shown with an error message? Is the clinic's phone number displayed? Exact wording and languages?
5. **OQ-5 Earlier phone cancellations:** Can the patient also cancel by phone before the 24-hour limit, or only online? Are other channels (email, chat, walk-in, app) allowed?
6. **OQ-6 Fee for late cancellations:** The requirement says online cancellation is "free of charge" up to 24 hours. Is a late cancellation by phone charged, partly charged or also free? Who applies the fee and how?
7. **OQ-7 After the start:** What about appointments that have already started or passed (no-show, late arrival)? Can they be cancelled, and how?
8. **OQ-8 Grace period for new bookings:** Is a booking made inside 24 hours cancellable online for a short time, or never?
9. **OQ-9 Slot release:** Is the freed slot made available immediately for other patients, and is there a waiting list?
10. **OQ-10 Who may cancel:** Patient only, or also a guardian, proxy, or a person using an email link without login? Are authentication requirements defined?
11. **OQ-11 Rescheduled appointments:** When the clinic moves an appointment, is the 24 hours measured from the new start time? Does a patient-initiated reschedule count as a cancellation?
12. **OQ-12 Deposits and prepayments:** If the patient prepaid or paid a deposit, is it refunded on a free cancellation? How fast?
13. **OQ-13 Notifications:** Are confirmations sent to the patient, clinic, or doctor? Through which channel?
14. **OQ-14 Linked data:** What happens to linked reminders, referrals, forms, insurance pre-authorisations, resources (room, equipment)?
15. **OQ-15 Appointment types:** Does the rule apply to all types (first visit, video consultation, surgery, series, group)? Are there exceptions with different notice periods?
16. **OQ-16 Phone process:** Who handles phone cancellation, what are the opening hours, and what if the clinic is closed inside the window (for example an appointment at 08:00 and a cancellation the evening before)? Is the phone cancellation recorded in the same system?
17. **OQ-17 Limits and abuse:** Is there a limit on the number of cancellations per patient (repeated late cancellations, blocking)?
18. **OQ-18 Audit and non-functional:** Must cancellations be logged (who, when, channel)? Are there response-time or availability expectations?

## Coverage summary

- Positive: TC-CAN-001 to 008
- Boundary: TC-CAN-009 to 020 (TC-CAN-010, 017, 018, 019 depend on OQ-1 to OQ-3)
- Negative: TC-CAN-021 to 034
- Consistency and side effects: TC-CAN-035 to 041
- Cases pending an open question: TC-CAN-007, 010, 018, 019, 030, 033, 040 (and partly 015, 031, 032)
