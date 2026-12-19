# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Online cancellation is allowed while the time remaining before the appointment start is 24 hours or more. It is free of charge.
- Inside the 24-hour window, online cancellation must not be possible. The patient has to cancel by phone.
- "T" is the appointment start time. "Cutoff" is T minus 24:00:00.
- Where the requirement is silent, the expected result says "per OQ-n" and no behaviour is invented. Cases marked **[Blocked by OQ-n]** cannot be finalised until the question is answered.
- Test environment needs a controllable clock (or appointments created at known offsets from now) so that the 24-hour boundary can be tested precisely.
- Test data: patient P1 (logged in, owns appointments), patient P2 (a different patient), appointment A1 starting at T.

## Positive

**TC-CAN-001 - Cancel online well before the cutoff (for example 72 hours before)**
- Preconditions: P1 logged in. A1 is booked and starts in 72 hours.
- Steps: 1. Open the appointment list. 2. Select A1. 3. Choose Cancel. 4. Confirm (if a confirmation step exists, see OQ-6).
- Expected: A1 is cancelled. No charge or fee is applied to P1 (free of charge). A1 is no longer shown as an active appointment (how it is shown: per OQ-6).

**TC-CAN-002 - Cancel online 25 hours before start**
- Preconditions: A1 starts in 25 hours.
- Steps: 1. Cancel A1 online.
- Expected: Cancellation succeeds, no fee.

**TC-CAN-003 - Cancel online shortly before the cutoff (24 hours 1 minute before start)**
- Preconditions: A1 starts in 24:01:00.
- Steps: 1. Cancel A1 online.
- Expected: Cancellation succeeds, no fee.

**TC-CAN-004 - Cancel online exactly 24 hours before start**
- Preconditions: A1 starts in exactly 24:00:00.
- Steps: 1. Cancel A1 online.
- Expected: Per OQ-1 (requirement says "up to 24 hours before", which is most likely inclusive, but this is not confirmed). Record the actual outcome. **[Blocked by OQ-1]**

**TC-CAN-005 - Cancelled slot and the patient's records are consistent**
- Preconditions: A1 cancelled online as in TC-CAN-001.
- Steps: 1. Open the appointment list and the appointment history. 2. Check the patient's billing or account balance.
- Expected: A1 appears as cancelled (not deleted silently, not still active). Billing shows no charge for A1. Whether the slot is released for other patients: per OQ-7.

**TC-CAN-006 - Cancel one of several appointments**
- Preconditions: P1 has A1 (in 72 hours) and A2 (in 5 days).
- Steps: 1. Cancel A1 online.
- Expected: Only A1 is cancelled. A2 is unchanged.

## Boundary (24-hour cutoff)

**TC-CAN-007 - 24 hours 1 second before start**
- Preconditions: A1 starts at T. Clock set to T - 24:00:01.
- Steps: 1. Cancel A1 online.
- Expected: Cancellation succeeds, no fee.

**TC-CAN-008 - Exactly 24:00:00 before start**
- Preconditions: Clock set to T - 24:00:00.000.
- Steps: 1. Cancel A1 online.
- Expected: Per OQ-1 (inclusive or exclusive). The result must be deterministic and the same on repeated runs. **[Blocked by OQ-1]**

**TC-CAN-009 - 23 hours 59 minutes 59 seconds before start**
- Preconditions: Clock set to T - 23:59:59.
- Steps: 1. Try to cancel A1 online.
- Expected: Online cancellation is not possible. The patient is told (or can see) that cancellation must be made by phone. Exact wording: per OQ-3. A1 remains active, no fee is created by the attempt.

**TC-CAN-010 - 23 hours before start**
- Preconditions: Clock set to T - 23:00:00.
- Steps: 1. Try to cancel A1 online.
- Expected: Same as TC-CAN-009.

**TC-CAN-011 - 1 minute before start**
- Preconditions: Clock set to T - 00:01:00.
- Steps: 1. Try to cancel A1 online.
- Expected: Online cancellation is not possible. Cancellation by phone is the only route given by the requirement.

**TC-CAN-012 - Appointment already started or in the past**
- Preconditions: Clock set to T + 5 min (appointment in progress), then T + 1 day.
- Steps: 1. Try to cancel A1 online.
- Expected: Online cancellation is not possible. What the patient sees and whether phone cancellation applies to past appointments: per OQ-8.

**TC-CAN-013 - Window opens and closes while the page is open**
- Preconditions: A1 starts in 24:05:00. The patient has the appointment page open (Cancel is available).
- Steps: 1. Wait until T - 23:55:00 without reloading. 2. Click Cancel and confirm.
- Expected: The server rejects the cancellation, because the 24-hour rule is checked at the moment of the request, not when the page was loaded. The patient is informed. A1 is still active, and no fee is charged.

**TC-CAN-014 - Confirmation dialog open across the cutoff**
- Preconditions: A1 starts in 24:01:00. The patient clicks Cancel and the confirmation dialog is shown (if a confirmation step exists, see OQ-6).
- Steps: 1. Wait 2 minutes. 2. Confirm.
- Expected: The cutoff is evaluated at the time of confirmation. The request is rejected, and the patient is informed. Result must be consistent and documented. **[Blocked by OQ-6]**

**TC-CAN-015 - Cutoff across a daylight saving time change**
- Preconditions: A1 starts on the morning after a DST change (23-hour or 25-hour day in the clinic's time zone).
- Steps: 1. Try to cancel at 24 elapsed hours before T, and 1 minute either side of it.
- Expected: Per OQ-2 (is "24 hours" 24 elapsed hours or "same wall-clock time the day before"). The result must follow the defined rule. **[Blocked by OQ-2]**

**TC-CAN-016 - Time zone difference between patient and clinic**
- Preconditions: Patient's device in a different time zone from the clinic. A1 starts at T (clinic time).
- Steps: 1. Try to cancel at times around T - 24:00 measured in clinic time, then in patient time.
- Expected: Per OQ-2 (which time zone and clock decide). The cutoff must not change when the patient changes the device time zone. **[Blocked by OQ-2]**

**TC-CAN-017 - Appointment starting just after midnight**
- Preconditions: A1 starts at 00:10. 
- Steps: 1. Try to cancel at 00:09 the day before, then at 00:11 the day before.
- Expected: 00:09 the day before is inside the free window (24:01 before start): accepted. 00:11 the day before is inside the 24-hour window: rejected online. The cutoff is based on the time difference, not on the calendar date.

## Negative

**TC-CAN-018 - Online cancellation blocked inside the window shows the phone route**
- Preconditions: A1 starts in 10 hours.
- Steps: 1. Open A1 in the patient portal.
- Expected: Online cancellation is not offered or does not succeed. The requirement says later cancellations must be made by phone. What is shown (a disabled button, a hidden button, a message, a phone number): per OQ-3.

**TC-CAN-019 - Bypass the UI: cancel inside the window via direct API call**
- Preconditions: A1 starts in 10 hours. Valid session of P1.
- Steps: 1. Send the cancel request directly to the API (or enable the hidden or disabled button through the browser tools).
- Expected: The server rejects the request with a 4xx error. A1 stays active. The rule is enforced server-side, not only in the UI.

**TC-CAN-020 - Tampered client time**
- Preconditions: A1 starts in 10 hours. Device clock set 3 days back.
- Steps: 1. Try to cancel A1 online.
- Expected: Rejected. The cutoff uses server time, not the client clock.

**TC-CAN-021 - Cancel another patient's appointment**
- Preconditions: A1 belongs to P1 (starts in 72 hours). P2 logged in.
- Steps: 1. As P2, send a cancel request for A1 (by ID, via API or URL).
- Expected: Rejected (403 or 404). A1 stays active.

**TC-CAN-022 - Cancel when not logged in or when the session has expired**
- Preconditions: Session expired.
- Steps: 1. Send the cancel request for A1 (72 hours ahead).
- Expected: Rejected (login required, 401 or 403). A1 stays active.

**TC-CAN-023 - Cancel an appointment that is already cancelled**
- Preconditions: A1 cancelled (TC-CAN-001).
- Steps: 1. Send the cancel request for A1 again (stale page, second tab, or API).
- Expected: No second cancellation and no error page. Message wording: per OQ-6. No duplicate notification or double fee or refund.

**TC-CAN-024 - Cancel a non-existent appointment ID**
- Steps: 1. Send the cancel request for an ID that does not exist.
- Expected: Rejected (404 or equivalent). No server error (no 500).

**TC-CAN-025 - Double click on Confirm**
- Preconditions: A1 starts in 72 hours.
- Steps: 1. Double-click Confirm quickly.
- Expected: Exactly one cancellation is recorded. No error and no duplicate notification.

**TC-CAN-026 - Cancel from two sessions at the same moment**
- Preconditions: A1 starts in 72 hours. P1 logged in on two devices.
- Steps: 1. Confirm the cancellation on both at the same time.
- Expected: Exactly one succeeds. The other gets a consistent "already cancelled" result. The final state is one cancelled appointment.

**TC-CAN-027 - Cancellation request and reschedule or edit race**
- Preconditions: A1 starts in 25 hours. Staff changes the A1 start time to 10 hours from now while the patient clicks Cancel.
- Steps: 1. Patient confirms the cancellation after the change.
- Expected: Result follows the start time stored on the server at the moment of the request (rejected, because 10 hours remain). No inconsistent state. Whether staff changes are in scope: per OQ-9.

**TC-CAN-028 - Network or server failure during cancellation**
- Preconditions: A1 starts in 72 hours. The network can be interrupted.
- Steps: 1. Click Confirm. 2. Cut the connection before the response arrives. 3. Reconnect and check A1.
- Expected: A1 is either clearly cancelled or clearly still active. No half-cancelled state and no fee. The patient can see the real state and retry.

**TC-CAN-029 - Injection in any cancellation parameter**
- Steps: 1. Send the cancel request with an appointment ID of `1 OR 1=1`, `' OR 1=1 --` and `<script>alert(1)</script>` (and a reason field if one exists, see OQ-6).
- Expected: Rejected as invalid. No other appointment is affected. No script runs and no server error.

## Free of charge and side effects

**TC-CAN-030 - No fee for a cancellation inside the free window**
- Preconditions: A1 starts in 48 hours.
- Steps: 1. Cancel online. 2. Check invoices, account balance and payment records.
- Expected: No cancellation fee, and nothing is charged to the patient. If a deposit or prepayment existed: per OQ-4.

**TC-CAN-031 - Number of free cancellations**
- Preconditions: P1 has cancelled several appointments online in a short period (for example 5 in one day or 10 in one month).
- Steps: 1. Cancel another appointment more than 24 hours before the start.
- Expected: Per OQ-5 (the requirement does not say whether there is a limit). Verify the system follows the documented rule. If no limit exists, the cancellation is free. **[Blocked by OQ-5]**

**TC-CAN-032 - Confirmation to the patient**
- Preconditions: A1 cancelled online.
- Steps: 1. Check the patient's email, SMS or in-app messages.
- Expected: Per OQ-6 (whether a confirmation is required). If sent, it must name the correct appointment and show no fee.

**TC-CAN-033 - Clinic side reflects the cancellation**
- Preconditions: A1 cancelled online.
- Steps: 1. Check the clinic's schedule and the doctor's calendar.
- Expected: A1 is shown as cancelled in the clinic system. Whether the slot is released for rebooking: per OQ-7. Staff notification: per OQ-6.

**TC-CAN-034 - Appointment not cancelled by the blocked attempt**
- Preconditions: A1 starts in 10 hours.
- Steps: 1. Attempt an online cancellation (rejected). 2. Check A1, billing and the clinic schedule.
- Expected: A1 is still active and shown as booked. No fee and no cancellation record have been created by the failed attempt.

## Scope and access

**TC-CAN-035 - Different appointment types**
- Preconditions: Appointments of several types exist (for example first visit, follow-up, video consultation, procedure, if they exist).
- Steps: 1. Cancel each type 48 hours before start. 2. Try again 10 hours before start.
- Expected: Per OQ-10 (the requirement does not say whether the rule is the same for all types). Verify against the documented rule. **[Blocked by OQ-10]**

**TC-CAN-036 - Cancelling on behalf of a dependant**
- Preconditions: A parent or guardian account manages a child's appointment (if supported).
- Steps: 1. Cancel the child's appointment 48 hours before start.
- Expected: Per OQ-11 (who counts as "a patient"). **[Blocked by OQ-11]**

**TC-CAN-037 - Same rule on all online channels**
- Steps: 1. Repeat TC-CAN-001, TC-CAN-007 and TC-CAN-009 on the web portal, the mobile web version and the mobile app (those that exist).
- Expected: Same outcome on each channel. The 24-hour rule is not applied differently per channel.

**TC-CAN-038 - Accessibility of the cancellation flow**
- Steps: 1. Complete TC-CAN-001 with the keyboard only and with a screen reader. 2. Check error messages inside the window (TC-CAN-009).
- Expected: Controls are labelled, the confirmation and the error are announced, and the phone route is readable. Specific accessibility requirements: per OQ-12.

## Open questions

The requirement is silent on the points below. No expected result above states them as fact.

1. **OQ-1 - Exact boundary.** "Up to 24 hours before" is it inclusive (cancelling at exactly 24:00:00 is allowed) or exclusive? What time precision applies (minutes or seconds)?
2. **OQ-2 - Clock and time zone.** Which time zone and which clock decide the 24 hours (clinic, patient, server)? Are 24 hours counted as elapsed time or as the same wall-clock time on the previous day (relevant at DST changes)?
3. **OQ-3 - What the patient sees after the window closes.** Is the Cancel button hidden, disabled, or does it show a message with the clinic's phone number? What is the exact wording, and in which languages? Are opening hours of the phone line shown?
4. **OQ-4 - Payments.** Is there any prepayment, deposit or insurance claim for an appointment? If so, is it refunded automatically on a free cancellation? "Free of charge" is stated only for the cancellation itself.
5. **OQ-5 - Limits.** Is there a limit on free cancellations per patient (for example repeated cancellations or no-show history)?
6. **OQ-6 - Flow details.** Is there a confirmation step, a required or optional cancellation reason, a confirmation email or SMS, and a notification to the clinic staff? How is a cancelled appointment displayed afterwards (history, status label)?
7. **OQ-7 - Slot release.** Is the cancelled slot immediately offered to other patients? Is there a waiting list?
8. **OQ-8 - Past and in-progress appointments.** What is shown for appointments that already started or are in the past? Does the phone route still apply?
9. **OQ-9 - Changes by the clinic.** If the clinic moves the appointment, is the 24-hour window recalculated from the new start time? What if the clinic itself cancels or reschedules?
10. **OQ-10 - Appointment types and locations.** Does the same rule apply to all appointment types (video, procedures, first visits), doctors, departments and locations? Are there exceptions (for example emergency, surgery)?
11. **OQ-11 - Who can cancel.** Can a guardian, caregiver or proxy cancel for a patient? Can clinic staff cancel on the patient's behalf online?
12. **OQ-12 - Non-functional.** Response-time, availability and accessibility requirements for the cancellation function.
13. **OQ-13 - Phone cancellation.** Is a late cancellation by phone free or charged? Is it handled by the same rule inside the window, and is it recorded in the same system? The requirement only says it "must be made by phone".
14. **OQ-14 - Rescheduling.** Does the 24-hour rule also apply to rescheduling (moving an appointment) online? The requirement mentions only cancellation.
15. **OQ-15 - Audit and data.** Must cancellations (and rejected attempts) be logged with a timestamp and the acting user? How long are cancelled appointments kept?

## Coverage summary

- Positive: TC-CAN-001 to 006 (TC-CAN-004 blocked by OQ-1)
- Boundary: TC-CAN-007 to 017 (TC-CAN-008, 014, 015, 016 blocked by OQ-1, OQ-2 or OQ-6)
- Negative: TC-CAN-018 to 029
- Free of charge and side effects: TC-CAN-030 to 034 (TC-CAN-031 blocked by OQ-5)
- Scope and access: TC-CAN-035 to 038 (TC-CAN-035 and 036 blocked by OQ-10 and OQ-11)
- Total: 38 test cases. Cases that depend on an open question carry an "OQ-n" reference or the "Blocked" marker and should not be marked pass or fail until the question is answered.
