# Test cases: online appointment cancellation (free of charge, up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- S = appointment start time. T = time of the cancellation attempt. "Up to 24 hours before" means T is at least 24 hours before S. Clearly inside the window: T <= S - 24:01. Clearly outside: T >= S - 23:59. The exact boundary at S - 24:00 is an open question (OQ-1), so its expected result is TBC.
- "Free of charge" is applied only to online cancellation within the window. No fee amount, fee rule or refund rule is stated, so any expected result about a fee is TBC (OQ-4, OQ-5).
- "Must be made by phone" is read as: online cancellation is not offered after the cutoff. It is not read as a requirement on how the phone channel is run, which is not tested here.
- Test patient: `patient_a` with a booked appointment `APT-A1` starting at S. A second patient `patient_b` with `APT-B1` is used for isolation tests.
- Time-based tests need a controllable clock, or appointments created at chosen start times in a test environment.

## Test cases

### Positive

**TC-CAN-001 - Online cancellation well before the 24-hour cutoff**
- Preconditions: `patient_a` is logged in. `APT-A1` is booked and not yet started. T = S - 72:00.
- Steps: 1. Open `APT-A1`. 2. Choose Cancel appointment. 3. Confirm.
- Expected: Cancellation is accepted online. The appointment shows as cancelled. The slot is released (OQ-7 for slot release details).

**TC-CAN-002 - Cancellation at 24 hours and 1 minute before start**
- Preconditions: `APT-A1` booked. T = S - 24:01.
- Steps: 1. Cancel `APT-A1` online.
- Expected: Accepted online, as in TC-CAN-001. The window is "up to 24 hours before", so 24:01 before is inside it.

**TC-CAN-003 - Cancellation is free of charge within the window**
- Preconditions: `APT-A1` booked with a fee shown as 0.00 (or the fee is defined in the test data). T = S - 48:00.
- Steps: 1. Cancel online. 2. Check the confirmation and the account/billing record.
- Expected: Cancellation accepted. No charge is recorded for the cancellation. If a booking fee was paid, the refund state follows OQ-5 (TBC).

**TC-CAN-004 - Cancelled appointment no longer appears as active**
- Preconditions: TC-CAN-001 completed.
- Steps: 1. Open the appointments list. 2. Open the cancelled appointment.
- Expected: The appointment is listed as cancelled and is not listed as upcoming.

**TC-CAN-005 - Patient can book again after an online cancellation**
- Preconditions: TC-CAN-001 completed. The same slot is still free.
- Steps: 1. Book a new appointment in the same slot.
- Expected: Booking succeeds, if the slot is free. (Whether the released slot is offered to others first is not stated; see OQ-7.)

### Negative

**TC-CAN-006 - Cancellation at 23:59 before start is refused online**
- Preconditions: `APT-A1` booked. T = S - 23:59.
- Steps: 1. Open `APT-A1`. 2. Try to cancel online.
- Expected: Online cancellation is not accepted. The appointment remains booked. The user is told that the cancellation must be made by phone. The exact wording is not specified (OQ-3).

**TC-CAN-007 - Cancellation after the start time is refused online**
- Preconditions: `APT-A1` booked. T = S + 00:10 (appointment already started or missed).
- Steps: 1. Try to cancel online.
- Expected: Online cancellation is refused. The appointment remains as it was. The user is directed to phone. (Behaviour for a missed appointment is otherwise not stated: OQ-8.)

**TC-CAN-008 - Refused online cancellation does not change the appointment**
- Preconditions: As TC-CAN-006.
- Steps: 1. Attempt online cancellation. 2. Check the appointment, the slot and the patient record.
- Expected: Appointment status, slot and record are unchanged. No cancellation entry is written.

**TC-CAN-009 - Cancellation inside the cutoff is refused through the API**
- Preconditions: Authenticated API client for `patient_a`. `APT-A1` booked. T = S - 12:00.
- Steps: 1. Send a cancel request for `APT-A1` directly to the API, bypassing the UI.
- Expected: Server rejects the request with a client error (4xx, not 5xx). The appointment remains booked. The rule is enforced on the server, not only in the UI.

**TC-CAN-010 - Patient cannot cancel another patient's appointment**
- Preconditions: `patient_a` logged in. `APT-B1` belongs to `patient_b`. T = S - 72:00 for `APT-B1`.
- Steps: 1. As `patient_a`, send a cancel request for `APT-B1`, through the UI and the API.
- Expected: Rejected with an authorisation error (403 or equivalent, or 404). `APT-B1` remains booked. `patient_b` is not affected.

**TC-CAN-011 - Already cancelled appointment cannot be cancelled again**
- Preconditions: `APT-A1` cancelled online in TC-CAN-001.
- Steps: 1. Try to cancel `APT-A1` again.
- Expected: Rejected or shown as already cancelled. No second cancellation record and no duplicate effect. (The exact message is not specified, OQ-3.)

**TC-CAN-012 - Unauthenticated cancellation attempt**
- Preconditions: No session. Known appointment ID `APT-A1`.
- Steps: 1. Send a cancel request for `APT-A1` with no session or an expired session.
- Expected: Rejected (login required or 401/403). Appointment unchanged.

**TC-CAN-013 - Cancel request for a non-existent appointment**
- Preconditions: Logged in as `patient_a`.
- Steps: 1. Send a cancel request for an ID that does not exist. 2. Send a malformed ID.
- Expected: Rejected with a client error (404 or 400). No server error (no 5xx). No data about other appointments is returned.

**TC-CAN-014 - Double submission of online cancellation**
- Preconditions: `APT-A1` booked, T = S - 72:00.
- Steps: 1. Click Cancel twice quickly, or send the same request twice.
- Expected: One cancellation is recorded. No duplicate record and no error page for the legitimate request.

### Boundary

**TC-CAN-015 - Just inside the window: 24:01 before start**
- Preconditions: `APT-A1` booked. T = S - 24:01.
- Steps: 1. Cancel online.
- Expected: Accepted (same as TC-CAN-002). Listed here for the boundary pair with TC-CAN-016.

**TC-CAN-016 - Just outside the window: 23:59 before start**
- Preconditions: `APT-A1` booked. T = S - 23:59.
- Steps: 1. Cancel online.
- Expected: Refused, as in TC-CAN-006.

**TC-CAN-017 - Exactly 24:00 before start**
- Preconditions: `APT-A1` booked. T = S - 24:00.00.
- Steps: 1. Cancel online.
- Expected: TBC. "Up to 24 hours before" does not say whether 24:00 exactly is inside the window (OQ-1). Record the actual result and confirm with the product owner before marking pass or fail.

**TC-CAN-018 - One second either side of the cutoff**
- Preconditions: `APT-A1` booked, with the cutoff at C = S - 24:00:00.
- Steps: 1. Cancel at C - 00:00:01 (must be inside). 2. Cancel at C + 00:00:01 in a fresh run (must be outside).
- Expected: The first is accepted online. The second is refused online. (Requires a precise clock. Depends on the time precision in OQ-2, and on how the cutoff is computed.)

**TC-CAN-019 - Cutoff is measured from the start time, not from the booking time**
- Preconditions: `APT-A1` booked on the day before the start, so the booking is less than 24 hours before S. T = S - 20:00.
- Steps: 1. Cancel online.
- Expected: Refused. The window is measured back from S, so the booking being recent does not extend the window. (If the product defines otherwise, see OQ-6.)

**TC-CAN-020 - Start time shown to the patient matches the cutoff used**
- Preconditions: Clinic time zone differs from the patient's time zone. `APT-A1` booked with start S shown in the patient's zone.
- Steps: 1. Read the start time shown on the appointment. 2. Test cancellation at S - 24:01 and S - 23:59 in clinic time.
- Expected: The cutoff is evaluated against the actual start instant. The result does not change with the patient's device time zone. (Which time zone defines the cutoff is OQ-9. Expected result is TBC until answered.)

**TC-CAN-021 - Daylight saving change within the 24-hour window**
- Preconditions: Clinic time zone with a DST change inside the 24 hours before S. `APT-A1` booked.
- Steps: 1. Cancel at S - 24:01 (absolute time) and S - 23:59.
- Expected: Behaviour follows the absolute time difference, so the results match TC-CAN-015 and TC-CAN-016. Must be confirmed (OQ-9).

### Phone channel boundary

**TC-CAN-022 - Phone channel is the stated route after the cutoff**
- Preconditions: `APT-A1` booked. T = S - 23:59.
- Steps: 1. Read the message shown when online cancellation is refused. 2. Check that it refers the patient to phone.
- Expected: The patient is told that the cancellation must be made by phone. The number, opening hours and wording are not defined (OQ-3).

**TC-CAN-023 - Phone cancellation is not restricted by the online cutoff**
- Preconditions: `APT-A1` booked. T = S - 2:00. Phone staff have access to the booking system.
- Steps: 1. Staff cancels `APT-A1` on behalf of the patient by phone.
- Expected: Cancellation is recorded. The online cutoff is not applied to the staff phone channel, as the requirement says later cancellations are made by phone. (How staff record the cancellation and whether a fee applies is OQ-4 and OQ-10.)

## Open questions

1. **Boundary at exactly 24 hours.** Is a cancellation exactly 24:00 before start allowed online ("up to 24 hours" inclusive) or not? This decides TC-CAN-017 and TC-CAN-018.
2. **Time precision.** To what precision (minutes, seconds) is the cutoff evaluated? This matters for TC-CAN-018.
3. **Messages.** What exact text is shown when online cancellation is refused, and when an appointment is already cancelled? Does the message include phone number and opening hours? Is it localised?
4. **Fee for late cancellation.** The requirement says online cancellation is free within the window, but gives no fee for cancellations after it, or for phone cancellations. Is there a fee, and how is it charged?
5. **Refunds.** If a booking was paid, is it refunded on an online cancellation? Is there a refund for a cancellation by phone?
6. **Cutoff reference.** Is the 24 hours measured from the appointment start time only? Can it change if the appointment is rescheduled? Does a reschedule restart the cutoff?
7. **Slot release.** When a cancelled slot is released, is it offered to other patients immediately? Is there a waiting list? (Affects TC-CAN-001 and TC-CAN-005.)
8. **Missed or started appointments.** What is the behaviour for no-shows, and for cancellation after the start time? Is it refused, or recorded as a no-show? (Affects TC-CAN-007.)
9. **Time zone and clock source.** Which time zone defines the start time and the cutoff: the clinic's, the patient's or the server's? Is the server clock authoritative? (Affects TC-CAN-020 and TC-CAN-021.)
10. **Phone cancellations.** Are phone cancellations available at any time, including inside the 24-hour window, or only after it? Is the phone route also subject to a fee?
11. **Who can cancel.** Can a carer, a proxy or a relative cancel for the patient online or by phone? Is a clinic employee also able to cancel online on the patient's behalf?
12. **Notifications and audit.** Must the patient get a confirmation email or SMS after cancellation? Must the cancellation and any refused attempt be logged?
13. **Scope of "online".** Does the rule apply to web, mobile app and API alike? Are there other channels (for example a chatbot) with different rules?
14. **Multiple appointments.** Can several appointments be cancelled in one action? Does the 24-hour rule apply to each one separately?
15. **Rate of attempts.** Is there a limit on repeated cancellation attempts or on the number of cancellations per patient?
16. **Patient-facing reason.** Must the patient be told the reason for refusal (inside the cutoff) or only directed to phone?
