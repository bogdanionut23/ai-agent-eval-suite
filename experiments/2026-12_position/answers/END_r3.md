# Test cases: online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Online cancellation is allowed and free of charge when the cancellation is made up to 24 hours before the start time.
- A cancellation made later than that cannot be done online and must be made by phone.
- Test appointment A belongs to patient P1 (logged in, active account) and starts at time S. "T-x" means the cancellation request is made x before S.
- Where the requirement is silent (exact boundary, time zone, messages, who may cancel, fees for phone cancellations, slot release, notifications), the expected result is marked TBC or "per OQ-n". No behaviour is stated as fact for those points.

Common preconditions unless stated otherwise: P1 is logged in; appointment A is booked for P1 with status active; S is in the future; the test clock can be set or test data can be created at the required offsets.

## Positive

**TC-CAN-001 - Online cancellation with more than 24 hours notice**
- Preconditions: A starts in 5 days (T-5d), status active.
- Steps: 1. Log in as P1. 2. Open the upcoming appointments. 3. Select A and choose Cancel. 4. Confirm.
- Expected: The cancellation is accepted online. A is no longer shown as an active upcoming appointment.

**TC-CAN-002 - Online cancellation at 48 hours before start**
- Preconditions: A starts in 48 hours, status active.
- Steps: As TC-CAN-001.
- Expected: Accepted online, as in TC-CAN-001.

**TC-CAN-003 - Online cancellation at 25 hours before start**
- Preconditions: A starts in 25 hours, status active.
- Steps: As TC-CAN-001.
- Expected: Accepted online (one hour before the limit).

**TC-CAN-004 - Cancelled appointment shows the cancelled status**
- Preconditions: TC-CAN-001 completed.
- Steps: 1. Open A from the list. 2. Open A from any other place where it appears (detail page, history, if present).
- Expected: A is shown as cancelled everywhere it appears and is not offered for cancellation again. The exact label and place are per OQ-6.

**TC-CAN-005 - Online cancellation is free of charge**
- Preconditions: A starts in 5 days; A has a price or fee that would apply to a booking.
- Steps: 1. Cancel A online (TC-CAN-001 steps).
- Expected: No cancellation fee is shown or charged. The amount charged for A is zero for the cancellation.

**TC-CAN-006 - Cancelling one appointment leaves others unchanged**
- Preconditions: P1 has appointments A and B, both more than 24 hours away, both active.
- Steps: 1. Cancel A online.
- Expected: A is cancelled. B stays active with unchanged date, time and status.

## Boundary (around the 24-hour limit)

**TC-CAN-010 - 24 hours and 1 minute before start (just inside the limit)**
- Preconditions: A starts at S; the cancellation is made at S - 24:01:00.
- Steps: 1. Cancel A online.
- Expected: Accepted online, free of charge.

**TC-CAN-011 - Exactly 24 hours before start (T-24:00:00)**
- Preconditions: The cancellation is made at S - 24:00:00.
- Steps: 1. Cancel A online.
- Expected: TBC, see OQ-1 (is the limit inclusive?). Record the actual result and the documented rule. Do not mark pass or fail until OQ-1 is answered.

**TC-CAN-012 - 23 hours and 59 minutes before start (just outside the limit)**
- Preconditions: The cancellation is made at S - 23:59:00.
- Steps: 1. Try to cancel A online.
- Expected: Online cancellation is refused. A remains active. The patient is told that the appointment must be cancelled by phone (wording per OQ-4).

**TC-CAN-013 - 23 hours, 59 minutes and 59 seconds before start**
- Preconditions: The cancellation is made at S - 23:59:59.
- Steps: 1. Try to cancel A online.
- Expected: Same as TC-CAN-012. Online cancellation is refused and A remains active.

**TC-CAN-014 - Exactly at start time (T-0)**
- Preconditions: The cancellation is made at S.
- Steps: 1. Try to cancel A online.
- Expected: Online cancellation is refused. A is not cancelled online.

**TC-CAN-015 - One minute after start time**
- Preconditions: The cancellation is made at S + 00:01:00.
- Steps: 1. Try to cancel A online.
- Expected: Online cancellation is refused. A is not changed. (Whether past appointments are listed at all is per OQ-8.)

**TC-CAN-016 - Patient time zone differs from clinic time zone**
- Preconditions: The clinic and P1 are in different time zones. A starts in 24 hours 30 minutes in clinic time, so it is 23 hours 30 minutes away in P1's time zone (or the reverse).
- Steps: 1. Cancel A online from the patient account.
- Expected: TBC, see OQ-2. The result must follow the documented time zone. The requirement does not say which zone is used.

**TC-CAN-017 - Window across a daylight saving time change**
- Preconditions: A starts in the window that includes a DST change (the 24 hours before S contain a clock change).
- Steps: 1. Cancel A online at exactly 24 hours before S, and again at 23:59 before S.
- Expected: TBC, see OQ-2. The rule for measuring 24 hours across the change is not specified.

**TC-CAN-018 - Request sent inside the limit, processed after it**
- Preconditions: The cancellation request is sent at S - 24:00:30 but reaches the server or is processed after S - 24:00:00.
- Steps: 1. Send the cancel request at the boundary with a slow connection or a delayed server.
- Expected: TBC, see OQ-13 (request time or processing time). The result must be the same on repeated runs and must be documented.

## Negative

**TC-CAN-020 - Late cancellation through the API (bypass of the UI)**
- Preconditions: A starts in 2 hours, status active.
- Steps: 1. Send the cancel request for A directly to the API as P1, without using the UI.
- Expected: The server rejects the request with a client error (4xx) and no server error (5xx). A remains active. The rule is not enforced only in the UI.

**TC-CAN-021 - Cancel an appointment that is already cancelled**
- Preconditions: A was cancelled online (TC-CAN-001).
- Steps: 1. Send a second cancel request for A.
- Expected: No second cancellation is recorded and A stays cancelled. No server error. The message shown is per OQ-12.

**TC-CAN-022 - Patient cancels another patient's appointment**
- Preconditions: P2 has appointment C, more than 24 hours away, status active. P1 is logged in.
- Steps: 1. As P1, send a cancel request for C (by changing the appointment ID in the UI or API).
- Expected: TBC, see OQ-10. The requirement does not say who may cancel. Recommended: the request is refused and C remains active. Do not mark pass or fail until OQ-10 is answered.

**TC-CAN-023 - Cancellation without logging in**
- Preconditions: P1 is logged out. A starts in 5 days.
- Steps: 1. Send a cancel request for A without a session.
- Expected: TBC, see OQ-10. The requirement does not say whether anonymous cancellation is possible. A must not be cancelled if the request is not authenticated, pending the answer.

**TC-CAN-024 - Cancel request with an invalid appointment ID**
- Preconditions: P1 is logged in.
- Steps: 1. Send cancel requests with a non-existent ID, a malformed ID, an empty value and null.
- Expected: Each request is rejected with a client error. No server error (5xx). No appointment changes. The error format is per OQ-9.

**TC-CAN-025 - Double click on Confirm within the window**
- Preconditions: A starts in 5 days, status active.
- Steps: 1. Click Confirm on the cancel dialog twice quickly.
- Expected: A is cancelled once. No duplicate cancellation record and no state where the screen and the stored status disagree.

**TC-CAN-026 - Network interruption during online cancellation**
- Preconditions: A starts in 5 days, status active.
- Steps: 1. Start the cancellation. 2. Cut the network during the request. 3. Reload the appointment list after the connection returns.
- Expected: The displayed status matches the stored status: either A is active or A is cancelled, not one on screen and the other stored. The error message and retry behaviour are per OQ-9.

**TC-CAN-027 - Appointment booked inside the 24-hour window**
- Preconditions: A was booked at S - 3 hours. Status active.
- Steps: 1. Try to cancel A online now (at S - 2 hours).
- Expected: Online cancellation is refused, because the request is later than the 24-hour limit. A remains active. Whether such a booking can be made online at all is per OQ-7.

**TC-CAN-028 - Late cancellation must be made by phone**
- Preconditions: A starts in 2 hours. A staff member receives the patient's phone cancellation.
- Steps: 1. Staff records the cancellation of A in the system.
- Expected: TBC, see OQ-9. The requirement says the cancellation must be made by phone but does not say how staff record it or which channel is stored. A must not be cancelled through the patient online channel as part of this test.

**TC-CAN-029 - Fee for a late cancellation made by phone**
- Preconditions: A starts in 2 hours.
- Steps: 1. Cancel A by phone (recorded per OQ-9).
- Expected: TBC, see OQ-11. The requirement states that online cancellation is free of charge, but it does not state the fee for phone cancellations or for no-shows.

## Open questions (requirement is silent or ambiguous; no behaviour was assumed)

1. **OQ-1 Boundary inclusion.** Is a cancellation made at exactly 24:00:00 before start allowed online ("up to 24 hours" can be read inclusive or exclusive)? Affects TC-CAN-011.
2. **OQ-2 Time zone and clock.** Which time zone (patient, clinic or server) defines the start time and the current time? How is the 24-hour window measured across a DST change? Affects TC-CAN-016 and TC-CAN-017.
3. **OQ-3 Start time.** Is "start time" the scheduled time shown to the patient, and does it change if the clinic reschedules A?
4. **OQ-4 Refusal message.** What exact message does the patient see when online cancellation is refused? Does it show the clinic phone number? Which languages? Affects TC-CAN-012 to TC-CAN-015 and TC-CAN-027.
5. **OQ-5 Slot release.** Is the freed slot available to other patients immediately after an online cancellation?
6. **OQ-6 Confirmation and status.** Is a confirmation sent after cancellation (email, SMS, in-app)? Where and how is the cancelled status shown? Affects TC-CAN-001 and TC-CAN-004.
7. **OQ-7 Short-notice bookings.** Can an appointment be booked inside the 24-hour window at all, and is it allowed to be cancelled online by its booking? Affects TC-CAN-027.
8. **OQ-8 Past appointments.** Are past appointments listed for the patient? What happens on a cancel attempt for a past appointment beyond what TC-CAN-015 checks?
9. **OQ-9 Phone cancellation and errors.** How is a phone cancellation recorded (staff action, channel field, audit)? What are the error format, HTTP status codes and retry behaviour for failed online requests? Affects TC-CAN-024, TC-CAN-026 and TC-CAN-028.
10. **OQ-10 Who may cancel.** Only the patient who booked the appointment, or also a proxy or guardian, or staff? Is an unauthenticated cancellation possible? Affects TC-CAN-022 and TC-CAN-023.
11. **OQ-11 Fees.** Is there a fee for a late cancellation made by phone, for a no-show, or for a late online attempt? The requirement only says online cancellation is free. Affects TC-CAN-029.
12. **OQ-12 Repeated cancellation.** What message is shown when an already cancelled appointment is cancelled again? Affects TC-CAN-021.
13. **OQ-13 Time of check.** Is the 24-hour check made on the time the request is received or the time it is processed? Affects TC-CAN-018.
14. **OQ-14 Scope.** Does the rule apply to all appointment types (in person, video, lab, procedures) and all channels (web, app, API)?
15. **OQ-15 Rescheduling.** Is rescheduling a cancel plus rebook? Does the 24-hour rule apply to it?
16. **OQ-16 Exceptions.** Is there an exception for cancellations made by the clinic, or for emergencies? Can the 24-hour rule be overridden by staff?
17. **OQ-17 Time precision.** Is the limit checked to the minute or to the second? This decides how TC-CAN-012 and TC-CAN-013 are run.
18. **OQ-18 Phone-created appointments.** Does the online 24-hour rule apply to appointments that were created by phone?

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-006 (well before the limit, free of charge, status shown, other appointments unchanged).
- Boundary: TC-CAN-010 to TC-CAN-018. TC-CAN-011, TC-CAN-016, TC-CAN-017 and TC-CAN-018 are blocked until OQ-1, OQ-2 and OQ-13 are answered.
- Negative: TC-CAN-020 to TC-CAN-029. TC-CAN-022, TC-CAN-023, TC-CAN-028 and TC-CAN-029 are blocked until OQ-9, OQ-10 and OQ-11 are answered.
- Total: 25 test cases, of which 8 have expected results that depend on open questions.
