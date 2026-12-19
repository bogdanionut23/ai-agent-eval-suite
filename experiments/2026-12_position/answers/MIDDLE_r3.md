# Test cases: online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)
- "Up to 24 hours before" is read as: an online cancellation is allowed while the time remaining until the appointment start is 24 hours or more. The exact boundary (exactly 24:00) is marked OQ-2 and not assumed.
- "Free of charge" means no cancellation fee is charged for an online cancellation within the window. The fee amount for late cancellations is not specified (OQ-5).
- The phone channel is outside the system under test. For online attempts after the cut-off, the test checks that the system refuses the cancellation and tells the patient to call. It does not test the phone process itself.
- Test patient: `patient_a`, with an active appointment A1 at a fixed start time S. Second patient `patient_b` with appointment B1 is used for isolation tests.
- Time-based tests need a controllable clock, or appointments created at known offsets from the current time.

## Test cases

### Positive

**TC-CAN-001 - Cancel online well before the cut-off**
- Preconditions: `patient_a` logged in. Appointment A1 starts in 5 days, status booked.
- Steps: 1. Open A1 in "My appointments". 2. Choose Cancel. 3. Confirm.
- Expected: A1 is cancelled. Status shows cancelled. No fee is shown or charged. Confirmation message is shown. Slot is released.

**TC-CAN-002 - Cancel online at 25 hours before start (inside the window)**
- Preconditions: A1 starts at S. Current time is S - 25:00.
- Steps: 1. Cancel A1 online. 2. Confirm.
- Expected: Cancellation accepted. No fee.

**TC-CAN-003 - Cancellation is visible to the patient and to the clinic**
- Preconditions: TC-CAN-001 completed.
- Steps: 1. Check patient's appointment list. 2. Check the clinic's schedule for that day.
- Expected: Both show A1 as cancelled. The slot is shown as free.

**TC-CAN-004 - Cancellation confirmation contains the appointment details**
- Preconditions: As TC-CAN-001.
- Steps: 1. Cancel A1. 2. Read the confirmation (on screen and in the email, if an email is sent).
- Expected: Confirmation shows the date and time of A1 and that it is cancelled. Whether an email is sent is per OQ-6.

**TC-CAN-005 - Slot can be booked again after cancellation**
- Preconditions: TC-CAN-001 completed.
- Steps: 1. Book the same slot as a different patient.
- Expected: Booking succeeds.

### Negative

**TC-CAN-006 - Online cancellation refused at 23:59 before start**
- Preconditions: A1 starts at S. Current time is S - 23:59.
- Steps: 1. Try to cancel A1 online.
- Expected: Cancellation is refused. A1 stays booked. No fee is charged. The message tells the patient to cancel by phone and gives the way to do so (exact text per OQ-4).

**TC-CAN-007 - Online cancellation refused after the start time**
- Preconditions: Current time is S + 00:10 (appointment already started or missed).
- Steps: 1. Try to cancel A1 online.
- Expected: Refused, with the phone instruction. Status unchanged.

**TC-CAN-008 - Online cancel button hidden or disabled inside the last 24 hours**
- Preconditions: A1 starts in 10 hours.
- Steps: 1. Open A1 in "My appointments".
- Expected: The online Cancel action is not available, or is disabled with a message to call. The patient is not led into a failing flow.

**TC-CAN-009 - Direct API call bypasses the UI inside the last 24 hours**
- Preconditions: A1 starts in 10 hours. Patient has a valid session.
- Steps: 1. Send the cancel request for A1 directly to the API, without using the UI.
- Expected: Server refuses with a client error (4xx), not a 5xx. A1 stays booked. The rule is enforced on the server, not only in the UI.

**TC-CAN-010 - Cancel another patient's appointment**
- Preconditions: `patient_a` logged in. B1 belongs to `patient_b`, starts in 5 days.
- Steps: 1. Send a cancel request for B1 as `patient_a` (UI if possible, otherwise via API).
- Expected: Refused with an authorization error (403 or 404). B1 stays booked.

**TC-CAN-011 - Cancel an already cancelled appointment**
- Preconditions: A1 cancelled in TC-CAN-001.
- Steps: 1. Send a cancel request for A1 again.
- Expected: Refused or no-op with a clear message. No second fee, no error page, no change in state.

**TC-CAN-012 - Unauthenticated cancel request**
- Preconditions: Session expired or not logged in. A1 starts in 5 days.
- Steps: 1. Send a cancel request for A1 without a valid session.
- Expected: Refused (401 or redirect to login). A1 stays booked.

**TC-CAN-013 - Double click on Cancel**
- Preconditions: A1 starts in 5 days.
- Steps: 1. Click Cancel twice quickly.
- Expected: A1 is cancelled once. One confirmation. No duplicate records and no error for the patient.

**TC-CAN-014 - Cancel request fails on the server**
- Preconditions: A1 starts in 5 days. Simulate a server or network failure during the request.
- Steps: 1. Click Cancel. 2. Let the failure happen.
- Expected: The patient sees an error. The appointment is not shown as cancelled when it is not. The patient can retry, and the outcome is consistent after the retry.

### Boundary

**TC-CAN-015 - Exactly 24:01 before start (one minute inside)**
- Preconditions: Current time is S - 24:01.
- Steps: 1. Cancel A1 online.
- Expected: Accepted, no fee.

**TC-CAN-016 - Exactly 24:00 before start**
- Preconditions: Current time is S - 24:00:00.
- Steps: 1. Cancel A1 online.
- Expected: TBC, see OQ-2. Record the result and confirm with the product owner before marking pass or fail.

**TC-CAN-017 - Exactly 23:59 before start (one minute outside)**
- Preconditions: Current time is S - 23:59.
- Steps: 1. Cancel A1 online.
- Expected: Refused with the phone instruction (same as TC-CAN-006, boundary check).

**TC-CAN-018 - Exactly at the start time**
- Preconditions: Current time is S - 00:00:00.
- Steps: 1. Cancel A1 online.
- Expected: Refused with the phone instruction.

**TC-CAN-019 - Request sent at 24:00:01 before start, processed after the cut-off**
- Preconditions: Patient opens the cancel form at S - 24:00:01. Patient confirms at S - 23:59:50.
- Steps: 1. Open the cancel form at S - 24:00:01. 2. Wait until S - 23:59:50. 3. Confirm.
- Expected: The rule is checked at the moment the request is processed (server time) and the result is consistent: either the cancellation is refused with the phone instruction, or it is accepted and the patient is shown the cancellation. No partial state. The rule to apply is confirmed in OQ-1.

**TC-CAN-020 - Start time in a different time zone from the patient**
- Preconditions: Clinic is in one time zone, patient's device is in another, with a 24-hour window that crosses the difference.
- Steps: 1. Compare the displayed start time with the time used for the cut-off check.
- Expected: The window is measured from the actual start instant. It is not shifted by the time zone of the device. Time zone reference per OQ-3.

**TC-CAN-021 - Daylight saving change inside the window**
- Preconditions: A1 starts after a DST change, and the 24-hour window spans that change.
- Steps: 1. Try to cancel exactly 23:59 and 24:01 before start (in separate runs).
- Expected: Results match the rule with absolute elapsed time. The result is the same as for a window without a DST change.

**TC-CAN-022 - Appointment booked less than 24 hours before start**
- Preconditions: Patient books A2 at S - 10:00 (inside the window at the time of booking).
- Steps: 1. Immediately try to cancel A2 online.
- Expected: Refused with the phone instruction. The patient cannot cancel online a booking made inside the window.

## Open questions (requirement is ambiguous or incomplete; behaviour not invented)

1. **Check time.** Is the 24-hour rule checked when the patient opens the cancel form, when the patient confirms, or when the server processes the request? See TC-CAN-019.
2. **Boundary at exactly 24 hours.** Is cancellation at exactly 24:00 before start allowed (inclusive) or refused (exclusive)? See TC-CAN-016.
3. **Time zone.** Which time zone is the reference for the start time and for the 24-hour window: clinic, patient or server? Is the window based on absolute elapsed time?
4. **Messages.** What are the exact texts for refused cancellations, and do they include the phone number and opening hours of the clinic? Are messages localised?
5. **Fees.** Is there a fee for late cancellation by phone, and how is it charged? Is a "free" cancellation online ever charged in other cases (for example a no-show)?
6. **Notifications.** Is a cancellation email or SMS sent to the patient and to the clinic? Is it sent on online cancellation only, or also on phone cancellation?
7. **Phone cancellations.** How does the clinic record a cancellation made by phone? Does the system have to show it as cancelled, and is the slot released at the same time? Is this in scope for the system or only for the clinic process?
8. **Appointments booked inside the window.** Can a patient cancel online an appointment booked less than 24 hours before start? See TC-CAN-022.
9. **Who may cancel.** Can a carer, a guardian or a clinic employee cancel on the patient's behalf online? Is there a different rule for them?
10. **Appointment types.** Does the rule apply to all appointment types (for example video, follow-up, group, procedures)? Are some types excluded?
11. **Rescheduling.** Is rescheduling online inside the last 24 hours allowed, or only cancellation?
12. **Cancellation reasons.** Is a reason required? Is it stored?
13. **Audit and history.** Must the cancellation be logged with the time, channel (online or phone) and user?
14. **Reminders.** When a reminder is sent, does it mention the cancellation rule?
15. **Concurrency.** Expected behaviour when the clinic and the patient change the same appointment at the same time?

## Coverage summary
- Positive: TC-CAN-001 to TC-CAN-005
- Negative: TC-CAN-006 to TC-CAN-014
- Boundary: TC-CAN-015 to TC-CAN-022 (TC-CAN-016 and TC-CAN-019 are blocked until OQ-1 and OQ-2 are answered; TC-CAN-020 and TC-CAN-021 depend on OQ-3)
