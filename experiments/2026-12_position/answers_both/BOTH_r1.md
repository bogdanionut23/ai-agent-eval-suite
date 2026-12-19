# Test cases: online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- S = appointment start time. T = time the cancellation is requested. "Online window" = T is at or before S minus 24 hours (the exact boundary is OQ-1).
- Online cancellation inside the window is free of charge (stated). Any other charge is not stated and is not assumed (OQ-4).
- Within the window the requirement says the cancellation is possible online. Outside the window the requirement says it must be made by phone. The requirement does not say what the online channel shows or does in that case, so the expected results below for blocked cases are limited to "online cancellation is not possible and the appointment is unchanged". The wording of any message and any phone number shown is OQ-3.
- Times are tested with a controllable clock or with appointments booked at fixed offsets from S.
- Test data: patient `P1` (logged in, own account) with appointments `A1`, `A2`, `A3`, all in the future and active. Patient `P2` has its own appointment `B1`.
- Cases marked **[BLOCKED by OQ-n]** have an expected result that cannot be fixed until the open question is answered.

## Positive

**TC-CAN-001 - Cancel online more than 24 hours before start**
- Preconditions: P1 logged in. A1 is active, S = now + 48 h.
- Steps: 1. Open the list of P1's appointments. 2. Select A1 and choose Cancel. 3. Confirm the cancellation.
- Expected: A1 is cancelled. The cancellation is shown in the appointment list or history. No fee is shown or charged for the cancellation (requirement: free of charge).

**TC-CAN-002 - Cancelled appointment is no longer an active booking**
- Preconditions: TC-CAN-001 completed.
- Steps: 1. Open the list of upcoming appointments. 2. Open A1 from history, if the product offers it.
- Expected: A1 does not appear as upcoming. A1 is shown as cancelled, not as a new or changed booking.

**TC-CAN-003 - Cancel one of several appointments**
- Preconditions: P1 has A1 (S = now + 72 h), A2 (S = now + 5 days), both active.
- Steps: 1. Cancel A1 online.
- Expected: A1 is cancelled. A2 stays active and unchanged.

**TC-CAN-004 - Cancellation is free of charge**
- Preconditions: P1 has an appointment S = now + 3 days with no prepayment.
- Steps: 1. Cancel the appointment online. 2. Check the confirmation screen and any payment or invoice record.
- Expected: No cancellation fee is shown, and none is recorded. (If the appointment was prepaid, the refund rule is OQ-8.)

**TC-CAN-005 - Booking made 25 hours before start, cancelled straight away**
- Preconditions: P1 books A3 at T0 with S = T0 + 25 h.
- Steps: 1. Immediately cancel A3 online.
- Expected: Cancellation is accepted, because T0 is more than 24 hours before S.

**TC-CAN-006 - Confirmation after successful online cancellation**
- Preconditions: As TC-CAN-001.
- Steps: 1. Complete the cancellation.
- Expected: The patient sees a confirmation that the appointment is cancelled. The exact text and any notification by email or SMS are OQ-6.

## Boundary (24-hour threshold)

**TC-CAN-010 - 24 h 00 min 01 s before start (just outside the 24-hour mark, inside the window)**
- Preconditions: A1 with S = T0 + 24 h 00 min 01 s. Clock set to T0.
- Steps: 1. Cancel A1 online.
- Expected: Accepted. The cancellation is more than 24 hours before start.

**TC-CAN-011 - 23 h 59 min 59 s before start (just inside the blocked period)**
- Preconditions: A1 with S = T0 + 23 h 59 min 59 s. Clock set to T0.
- Steps: 1. Attempt to cancel A1 online.
- Expected: Online cancellation is not possible. A1 remains active and unchanged. No fee.

**TC-CAN-012 - Exactly 24 h 00 min 00 s before start**
- Preconditions: A1 with S = T0 + 24 h. Clock set to T0.
- Steps: 1. Cancel A1 online.
- Expected: **[BLOCKED by OQ-1]** "Up to 24 hours" can mean inclusive or exclusive. Record the actual result and confirm it before marking pass or fail.

**TC-CAN-013 - Exactly at start time**
- Preconditions: A1 with S = T0. Clock set to S.
- Steps: 1. Attempt to cancel A1 online.
- Expected: Online cancellation is not possible. A1 remains unchanged.

**TC-CAN-014 - One second after start time**
- Preconditions: A1 with S = T0. Clock set to S + 1 s.
- Steps: 1. Attempt to cancel A1 online.
- Expected: Online cancellation is not possible. A1 remains unchanged.

**TC-CAN-015 - Appointment booked 23 hours before start, cancelled at once**
- Preconditions: P1 books A3 at T0 with S = T0 + 23 h.
- Steps: 1. Attempt to cancel A3 online immediately.
- Expected: Online cancellation is not possible, because the 24-hour point has already passed at booking time. A3 remains active.

**TC-CAN-016 - Appointment booked 30 minutes before start**
- Preconditions: P1 books A3 at T0 with S = T0 + 30 min.
- Steps: 1. Attempt to cancel A3 online.
- Expected: Online cancellation is not possible. A3 remains active.

**TC-CAN-017 - Window measured from the cancellation request, not from the last page view**
- Preconditions: P1 opens the cancel screen for A1 at S - 25 h (cancel button available). Then wait until S - 23 h before submitting.
- Steps: 1. Submit the cancellation at S - 23 h.
- Expected: The request is evaluated at the time it is received. Expected result: rejected, because it is inside the 24-hour period. A1 remains active. (Whether an open screen is re-checked is OQ-12.)

**TC-CAN-018 - Clock change (DST) between booking and cancellation**
- Preconditions: Clinic time zone with a DST change within the 24 hours before S. A1 with S at a fixed absolute time.
- Steps: 1. Attempt to cancel at S - 24 h + 5 min (absolute time). 2. Repeat at S - 24 h - 5 min.
- Expected: **[BLOCKED by OQ-2]** The window must be measured in absolute elapsed time, or in the rule defined by OQ-2. Record and confirm.

**TC-CAN-019 - Time zone: patient and clinic in different zones**
- Preconditions: Patient's device set to a time zone 10 hours away from the clinic. A1 with S = T0 + 25 h in clinic time.
- Steps: 1. Cancel A1 online from the patient's device.
- Expected: **[BLOCKED by OQ-2]** The result must follow the defined reference time zone and be the same on both devices.

## Negative

**TC-CAN-020 - Cancel attempt 2 hours before start**
- Preconditions: P1 logged in. A1 with S = now + 2 h.
- Steps: 1. Attempt to cancel A1 online.
- Expected: Online cancellation is not possible. A1 remains active. The patient is not told that the cancellation was done. The message and the phone instruction are OQ-3.

**TC-CAN-021 - Cancel attempt after the appointment has started**
- Preconditions: A1 with S = now - 30 min (already started, still listed).
- Steps: 1. Attempt to cancel A1 online.
- Expected: Online cancellation is not possible. A1 remains unchanged.

**TC-CAN-022 - Blocked cancellation attempted directly through the API**
- Preconditions: A1 with S = now + 3 h. An authenticated API client for P1.
- Steps: 1. Send the cancel-appointment request for A1 directly to the API, skipping the UI.
- Expected: The server rejects the request with a client error (4xx, not 5xx). A1 remains active. The 24-hour rule must not depend on the UI alone. (The error code and body are OQ-3.)

**TC-CAN-023 - Patient cancels another patient's appointment**
- Preconditions: P1 logged in. B1 belongs to P2 and is outside the window.
- Steps: 1. Send the cancel request for B1 (through the API, using P1's session).
- Expected: **[BLOCKED by OQ-7]** The requirement does not state who may cancel. Expected behaviour is that B1 is not cancelled. Confirm the rule before marking pass or fail.

**TC-CAN-024 - Cancel request without a logged-in session**
- Preconditions: P1's session expired. A1 is outside the window.
- Steps: 1. Submit the cancellation for A1.
- Expected: **[BLOCKED by OQ-7]** Requirement is silent on unauthenticated access. Expected likely: redirected to login or refused. A1 is not cancelled without login.

**TC-CAN-025 - Session expires during the confirmation step**
- Preconditions: A1 outside the window. Session expires while the confirmation dialog is open.
- Steps: 1. Confirm the cancellation after the session has expired.
- Expected: **[BLOCKED by OQ-10]** Expected likely: the request is refused and A1 stays active. The patient is not told it was cancelled when it was not.

**TC-CAN-026 - Already cancelled appointment cancelled again**
- Preconditions: A1 cancelled in TC-CAN-001. Still outside the window.
- Steps: 1. Attempt to cancel A1 again.
- Expected: **[BLOCKED by OQ-9]** The requirement is silent. The system must not create a second cancellation record or change the outcome silently.

**TC-CAN-027 - Double click on the confirm button**
- Preconditions: A1 outside the window.
- Steps: 1. Click Confirm twice quickly.
- Expected: A1 is cancelled once. There is one cancellation record and no error shown for the legitimate cancellation. (Duplicate-request handling is OQ-9.)

**TC-CAN-028 - Late cancellation shows no cancellation option that would lead to a fee**
- Preconditions: A1 with S = now + 3 h.
- Steps: 1. Open A1 in the appointment list and detail page.
- Expected: The online cancel action is not offered as available. Any phone instruction is shown (wording and number OQ-3). No charge is shown.

**TC-CAN-029 - Phone-only cancellation is not reachable through the online channel**
- Preconditions: A1 with S = now + 3 h.
- Steps: 1. Look for any online route to cancel A1 (buttons, links, reschedule flow, or a "cancel anyway" option).
- Expected: No online route cancels A1. Routes that exist (for example a reschedule flow) are assessed in OQ-11.

## Open questions

1. **Inclusive or exclusive boundary.** Does "up to 24 hours before" allow a cancellation at exactly S minus 24:00:00? Affects TC-CAN-012.
2. **Reference time zone and clock.** Is the 24-hour window measured in the clinic's time zone, the patient's, or the server's? Is it measured in absolute elapsed time across a DST change? Affects TC-CAN-018, TC-CAN-019.
3. **Message and channel when blocked.** What does the patient see when online cancellation is refused: exact wording, the phone number, opening hours, the language? Should the error be a 4xx with a specific code for the API? Affects TC-CAN-020, TC-CAN-022, TC-CAN-028.
4. **Fees.** Is there any charge for a cancellation made by phone after the 24-hour mark, or for a no-show? The requirement only says the online cancellation is free within the window.
5. **Slot after cancellation.** Is the freed slot released immediately and bookable by others? Is it held for a time?
6. **Confirmation and notifications.** Is a confirmation shown, emailed or sent by SMS after an online cancellation? Is the clinic or staff notified?
7. **Who may cancel.** Can the patient only cancel their own appointment? Can a proxy, guardian or staff member cancel for a patient? Is the requirement enforced on the server?
8. **Prepaid or insured appointments.** If the appointment is prepaid, is the refund automatic? Affects TC-CAN-004.
9. **Repeated or already cancelled appointments.** What happens on a second cancellation, a duplicate request, or a request for a past appointment?
10. **Session and timeout.** What happens to an open cancel dialog when the session expires? Does the user get an extended session during the confirmation?
11. **Other online routes.** Does a reschedule or move-to-another-slot flow count as a cancellation? Is it allowed inside the 24-hour window? Is it a cancel-and-rebook?
12. **Re-check on submit.** Is the 24-hour rule evaluated when the cancel screen opens, when the user confirms, or both? Affects TC-CAN-017.
13. **Appointment types.** Does the rule apply to all types (consultation, lab, imaging, telehealth, group or recurring appointments)? For a multi-part or series booking, can one part be cancelled online?
14. **Reason for cancellation.** Is a reason required or optional for online cancellation?
15. **Phone hours.** Is the phone line available at all times? What if the patient calls outside opening hours?
16. **Channels.** Does the rule apply equally in the web app, mobile app, API and partner channels?
17. **Reminders and notifications before start.** Are reminders still sent after cancellation or after a blocked attempt?
18. **No-show policy.** Does the late-cancellation rule have any link to a no-show record?

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-006
- Boundary: TC-CAN-010 to TC-CAN-019 (TC-CAN-012, TC-CAN-018, TC-CAN-019 blocked by open questions)
- Negative: TC-CAN-020 to TC-CAN-029 (TC-CAN-023, TC-CAN-024, TC-CAN-025, TC-CAN-026 blocked by open questions)
