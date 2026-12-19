# Test cases: online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- T = appointment start time. Online cancellation is allowed when the request is made at or before T minus 24 hours (the window). After that, online cancellation is not allowed and the patient must cancel by phone.
- "Free of charge" is stated only for the online cancellation inside the window. The requirement does not say whether a phone cancellation is free or charged, or whether any fee applies online after the window. No fee outcome is assumed for those cases.
- The exact boundary (exactly 24:00:00 before T), the time zone, and the wording of messages are not stated. Cases that depend on them are marked [OQ-n] and their expected result is TBC until the question is answered.
- Where the requirement is silent, the expected result says "see OQ-n" and is not stated as fact.

Test data: patient P1 (logged in, valid account) with appointments A1 to A6 at different start times. Clinic and patient are in the same time zone unless a case says otherwise. Test clock is controllable so that "now" can be set relative to T.

## Positive

**TC-CAN-001 - Online cancel well inside the window**
- Preconditions: P1 logged in. A1 starts at T, system time is T minus 72 h. A1 is active.
- Steps: 1. Open A1 in the patient's appointments. 2. Choose Cancel. 3. Confirm.
- Expected: Cancellation is accepted. A1 is no longer an active appointment. No cancellation fee is applied (free of charge).

**TC-CAN-002 - Online cancel one day plus one hour before start**
- Preconditions: A2 starts at T. System time is T minus 25 h.
- Steps: 1. Cancel A2 online.
- Expected: Accepted, as TC-CAN-001.

**TC-CAN-003 - Online cancel one minute inside the window**
- Preconditions: A3 starts at T. System time is T minus 24 h 01 min.
- Steps: 1. Cancel A3 online.
- Expected: Accepted, no fee.

**TC-CAN-004 - Cancelled appointment shows the cancelled status**
- Preconditions: TC-CAN-001 done.
- Steps: 1. Open the appointments list or history.
- Expected: A1 is shown as cancelled. It is not shown as upcoming. Where cancelled items appear and how they are labelled is not stated (see OQ-7).

**TC-CAN-005 - Cancel one appointment, others unaffected**
- Preconditions: P1 has A4 and A5, both more than 24 h away.
- Steps: 1. Cancel A4 online.
- Expected: A4 is cancelled. A5 remains active and unchanged.

**TC-CAN-006 - Cancel from another device, same account**
- Preconditions: P1 logged in on device B. A6 more than 24 h away.
- Steps: 1. On device B, cancel A6 online.
- Expected: Accepted, same as TC-CAN-001. The cancellation is visible on device A after refresh.

## Boundary

**TC-CAN-007 - Exactly 24 hours before start [BLOCKED by OQ-2]**
- Preconditions: A7 starts at T. System time is T minus 24 h 00 min 00 s.
- Steps: 1. Cancel A7 online.
- Expected: TBC. Accepted if the window is inclusive, rejected if it is exclusive (OQ-2). The result must be deterministic and documented.

**TC-CAN-008 - One minute less than 24 hours before start**
- Preconditions: A8 starts at T. System time is T minus 23 h 59 min.
- Steps: 1. Cancel A8 online.
- Expected: Rejected. A8 stays active. The patient is directed to cancel by phone (wording see OQ-5).

**TC-CAN-009 - One second less than 24 hours before start**
- Preconditions: A9 starts at T. System time is T minus 23 h 59 min 59 s.
- Steps: 1. Cancel A9 online.
- Expected: Rejected, as TC-CAN-008. Same reading of the boundary as TC-CAN-007 applies (OQ-2).

**TC-CAN-010 - One minute before start**
- Preconditions: A10 starts at T. System time is T minus 1 min.
- Steps: 1. Cancel A10 online.
- Expected: Rejected. A10 stays active.

**TC-CAN-011 - Appointment start time has passed**
- Preconditions: A11 started at T. System time is T plus 5 min.
- Steps: 1. Try to cancel A11 online.
- Expected: Rejected. A11 is not cancelled online. Whether it is shown as completed, missed or not cancellable is not stated (OQ-8).

**TC-CAN-012 - Window measured in the clinic time zone [BLOCKED by OQ-3]**
- Preconditions: Clinic in zone Z1. Patient device in zone Z2, with a difference of several hours. A12 starts at 10:00 clinic time on day D. Patient's local time is set so that the 24 h point falls between the two zones' readings.
- Steps: 1. Attempt online cancel just inside and just outside the 24 h point, as seen in the clinic zone.
- Expected: TBC. The decision must follow the time zone defined in OQ-3. Both sides must give the same result for the same absolute time.

**TC-CAN-013 - Daylight saving change between now and the appointment [BLOCKED by OQ-3]**
- Preconditions: A DST change occurs in the 24 h before T.
- Steps: 1. Attempt online cancel at T minus 24 h measured in absolute elapsed time.
- Expected: TBC (OQ-3). Measured as absolute elapsed time, a DST change should not move the window by an hour. The rule must be documented.

**TC-CAN-014 - Appointment booked inside the 24-hour window**
- Preconditions: P1 books A14 at T minus 3 h. System time is T minus 3 h.
- Steps: 1. Open A14. 2. Try to cancel online.
- Expected: Online cancellation is not allowed, since the window has already closed at booking. The patient must cancel by phone. This follows from the requirement's rule, but the requirement does not state it for bookings made inside the window, so confirm with the product owner (OQ-1).

## Negative

**TC-CAN-015 - Online cancel one day before start is rejected**
- Preconditions: A15 starts at T. System time is T minus 12 h.
- Steps: 1. Cancel A15 online.
- Expected: Rejected. A15 stays active and unchanged. No charge or other state change.

**TC-CAN-016 - Cancel control not offered inside the window**
- Preconditions: A16 starts in 6 h.
- Steps: 1. Open A16 in the patient's appointments.
- Expected: The online Cancel control is hidden or disabled. If it is disabled, a phone instruction is shown. Exact UI form is see OQ-4.

**TC-CAN-017 - API call bypassing the UI inside the window**
- Preconditions: A17 starts in 6 h. Valid session token for P1.
- Steps: 1. Send the cancel request for A17 directly to the API.
- Expected: Server rejects it with a client error (4xx). A17 stays active. The rule is enforced on the server, not only in the UI. Server enforcement is the expected design and is confirmed in OQ-6.

**TC-CAN-018 - Cancel attempted after start by API**
- Preconditions: A18 already started.
- Steps: 1. Send the cancel request directly to the API.
- Expected: Rejected with a 4xx error. State unchanged.

**TC-CAN-019 - Cancel another patient's appointment**
- Preconditions: P2 has A19, more than 24 h away. P1 is logged in.
- Steps: 1. As P1, send a cancel request for A19.
- Expected: Rejected (403 or 404). A19 unchanged for P2.

**TC-CAN-020 - Cancel without logging in**
- Preconditions: Patient not logged in. A20 more than 24 h away.
- Steps: 1. Open a cancel link or call the cancel endpoint without a session.
- Expected: Not cancelled. The user is asked to log in, or the request is refused with 401 or 403. Whether guest cancellation exists at all is see OQ-9.

**TC-CAN-021 - Cancel an already cancelled appointment**
- Preconditions: A21 cancelled online in TC-CAN-001 style.
- Steps: 1. Try to cancel A21 again.
- Expected: No second cancellation and no error that changes the state. The exact message is see OQ-10.

**TC-CAN-022 - Double click on Cancel inside the window**
- Preconditions: A22 more than 24 h away.
- Steps: 1. Click Confirm cancellation twice quickly.
- Expected: A22 is cancelled once. No duplicate record or charge. No confusing error for the patient.

**TC-CAN-023 - Session expires during the cancel action**
- Preconditions: A23 more than 24 h away. Session expires after the patient opens the confirmation dialog.
- Steps: 1. Confirm the cancellation after the session has expired.
- Expected: Not cancelled silently. The patient is asked to log in again. A23 stays active. The result must be visible to the patient.

**TC-CAN-024 - Cancel at the window edge, then the request fails on the server**
- Preconditions: A24 starts at T. System time is T minus 24 h 00 min 30 s. Network or server error on confirm.
- Steps: 1. Confirm cancellation. 2. Server error is returned. 3. Retry after the window has passed.
- Expected: If the first request did not complete, the appointment is still active. The retry after the window is rejected and the patient is directed to phone. No partial state (cancelled in one place, active in another).

**TC-CAN-025 - Phone instruction is shown after the window closes**
- Preconditions: A25 starts in 10 h.
- Steps: 1. Open A25 and try to cancel online.
- Expected: The patient is told that the cancellation must be made by phone. The phone number and exact message are see OQ-5. The message must not state that the cancellation was made.

## Open questions

1. Booking inside the window: can an appointment booked less than 24 hours before its start be cancelled online at all? The requirement covers cancellations, not bookings.
2. Boundary: is "up to 24 hours before" inclusive (cancel at exactly T minus 24:00:00 is allowed) or exclusive? Which time precision applies (seconds or minutes)?
3. Time zone and clock: is the 24 hours measured in the clinic's time zone, the patient's, or the server's? How is a DST change handled? Is the window measured in absolute elapsed time?
4. UI form when the window is closed: is the Cancel control hidden, disabled, or shown with a message?
5. Message and phone number: what exact text and which phone number are shown after the window closes, and is the message localised?
6. Enforcement: is the 24-hour rule enforced on the server as well as in the UI? What response code is expected for a violating API request?
7. Cancelled appointments: how are they shown in the patient's list or history, and for how long?
8. Past and in-progress appointments: what does the patient see for an appointment that has already started, and is it shown as completed, missed or not cancellable?
9. Guest and non-registered patients: can anyone cancel without an account (for example by a link in an email)? How is the identity of the patient checked?
10. Repeat cancellation: is a second cancel request treated as success, as an error, or as no-op, and what message is shown?
11. Fees: does the requirement mean that there is any fee for a phone cancellation, or for a late online cancellation? Is a deposit or prepayment involved, and is it refunded on an online cancellation? "Free of charge" is stated only for online cancellation inside the window.
12. Slot release: is the freed time slot made available to other patients immediately after an online cancellation? Is there a waiting list?
13. Notifications: is a cancellation confirmation sent by email or SMS to the patient, and does it state the time of cancellation?
14. Clinic-side cancellation: can the clinic or staff cancel an appointment online or in the system, and does the 24-hour rule apply to them?
15. Rescheduling: is changing the time of an appointment (not cancelling it) also covered by the 24-hour rule, and is it allowed online?
16. Audit: must cancellations be logged with the time of request and the actual system time used for the window check?
