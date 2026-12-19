# Test cases: online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- "Up to 24 hours before its start time" is read as: an online cancellation made at a moment at least 24 hours before the appointment start is free and is accepted. Whether the exact 24:00:00 mark is included is OQ-2; cases at that mark are TBC.
- "Free of charge" is the only cost rule stated. No fee is assumed for late cancellations or for phone cancellations (OQ-5).
- "Later cancellations must be made by phone" means online cancellation is not accepted after the cut-off. What the user sees on a late attempt is not stated (OQ-4), so those expected results say only "online cancellation is not completed".
- Test patient `pat_a` with appointment `APT-A1` (start S) and `APT-A2` (second appointment, used for late cases). Test patient `pat_b` with `APT-B1` for isolation tests. All appointments are booked, status = booked, unless a case says otherwise.
- Time-based tests need a controllable clock (or appointments created at chosen offsets from "now") in a test environment.

Common preconditions (P0): patient `pat_a` is registered, active and logged in to the patient portal; the appointment list is open.

## Positive

**TC-AC-001 - Cancel an appointment well before the cut-off**
- Preconditions: P0. `APT-A1` is booked, start S = now + 5 days.
- Steps: 1. Open the appointments list. 2. Select `APT-A1`. 3. Choose Cancel. 4. Confirm.
- Expected: The cancellation is accepted. `APT-A1` shows as cancelled. No fee is shown for this cancellation (the requirement states it is free).

**TC-AC-002 - Cancel one minute more than 24 hours before start**
- Preconditions: P0. `APT-A1` start S = now + 24:01:00.
- Steps: 1. Cancel `APT-A1` online. 2. Confirm.
- Expected: Accepted, free. `APT-A1` shows as cancelled.

**TC-AC-003 - Confirmation is shown after a successful cancellation**
- Preconditions: As TC-AC-001.
- Steps: 1. Complete the cancellation.
- Expected: A confirmation is shown that the appointment is cancelled. Exact wording and any reference number are TBC (OQ-6).

**TC-AC-004 - Cancelled appointment stays cancelled after reload and re-login**
- Preconditions: TC-AC-001 passed.
- Steps: 1. Reload the appointments list. 2. Log out, log in again. 3. Open the list.
- Expected: `APT-A1` is still cancelled. It is not listed as booked.

**TC-AC-005 - Slot is released to the clinic after an early cancellation**
- Preconditions: TC-AC-001 passed. A staff user can see the clinic schedule.
- Steps: 1. Open the schedule for the slot of `APT-A1`.
- Expected: The slot is shown as free. Whether another patient can book it immediately is TBC (OQ-8).

**TC-AC-006 - Cancel one of several appointments, others untouched**
- Preconditions: P0. `APT-A1` start = now + 3 days; `APT-A2` start = now + 2 hours (late).
- Steps: 1. Cancel `APT-A1` online. 2. Check `APT-A2`.
- Expected: `APT-A1` is cancelled. `APT-A2` remains booked and unchanged.

**TC-AC-007 - Cancellation does not affect another patient**
- Preconditions: `pat_b` has `APT-B1` booked for the same clinic, start = now + 5 days.
- Steps: 1. As `pat_a`, cancel `APT-A1`. 2. Log in as `pat_b`, open the list.
- Expected: `APT-B1` is still booked for `pat_b`.

## Boundary (24-hour cut-off)

**TC-AC-010 - 24 hours and 1 second before start (just inside the free window)**
- Preconditions: P0. `APT-A1` start = now + 24:00:01.
- Steps: 1. Cancel `APT-A1` online.
- Expected: Accepted, free. `APT-A1` is cancelled.

**TC-AC-011 - Exactly 24:00:00 before start**
- Preconditions: P0. `APT-A1` start = now + 24:00:00.
- Steps: 1. Cancel `APT-A1` online.
- Expected: TBC. Depends on whether the boundary is inclusive and on the time precision (OQ-2). Record the actual result. Do not mark pass or fail until OQ-2 is answered.

**TC-AC-012 - 1 second before the cut-off (just outside)**
- Preconditions: P0. `APT-A2` start = now + 23:59:59.
- Steps: 1. Cancel `APT-A2` online.
- Expected: Online cancellation is not completed. `APT-A2` remains booked. The patient is told that the cancellation must be made by phone (wording per OQ-4).

**TC-AC-013 - Cancel at the start time**
- Preconditions: P0. `APT-A2` start = now (0 seconds before start).
- Steps: 1. Cancel `APT-A2` online.
- Expected: Online cancellation is not completed. `APT-A2` remains booked.

**TC-AC-014 - Cancel one second after the start time**
- Preconditions: P0. `APT-A2` start was one second ago.
- Steps: 1. Cancel `APT-A2` online.
- Expected: Online cancellation is not completed. Handling of an appointment that has already started is TBC (OQ-9).

**TC-AC-015 - Appointment booked less than 24 hours before its start**
- Preconditions: P0. `APT-A2` is booked now, start = now + 6 hours.
- Steps: 1. Immediately try to cancel `APT-A2` online.
- Expected: Online cancellation is not completed. Phone instruction shown (see OQ-4).

**TC-AC-016 - Request form opened early, confirmed late**
- Preconditions: P0. `APT-A2` start = now + 24:30:00.
- Steps: 1. Open the cancel dialog. 2. Wait until start minus 23:59:00. 3. Click Confirm.
- Expected: TBC. The rule is about the moment of cancellation, so the expected result is rejected, but which moment counts (form opened, click, or server receipt) is OQ-3. Record the actual result.

**TC-AC-017 - Time zone: patient in a different zone from the clinic**
- Preconditions: Patient's device set to a zone 8 hours from the clinic. `APT-A2` start = clinic local 10:00 on day D. Current absolute time = start minus 23:59 (absolute).
- Steps: 1. Cancel `APT-A2` online at that moment.
- Expected: The cut-off is computed from the absolute start instant, so the cancellation is not completed. The zone used for the rule is TBC (OQ-1).

**TC-AC-018 - Clock change (DST) inside the 24-hour window**
- Preconditions: Clinic in a zone with DST. Start S is 20 hours after a DST change. Current time = S minus 24:30 in elapsed time.
- Steps: 1. Cancel online.
- Expected: TBC (OQ-1). The measure (elapsed time or wall-clock time) must be defined and then tested. Record the actual result.

## Negative: late cancellations and unauthorised attempts

**TC-AC-020 - Late cancellation attempt is refused online (1 hour before start)**
- Preconditions: P0. `APT-A2` start = now + 1 hour.
- Steps: 1. Open `APT-A2`. 2. Attempt to cancel online. 3. Confirm.
- Expected: Online cancellation is not completed. `APT-A2` remains booked. The patient is informed that the cancellation must be made by phone. The phone number shown is TBC (OQ-7).

**TC-AC-021 - Cancel option for a late appointment**
- Preconditions: As TC-AC-020.
- Steps: 1. Open `APT-A2` and look for the cancel control.
- Expected: The control is hidden or disabled, or it is shown with a message that the cancellation must be made by phone. Which of these applies is TBC (OQ-4).

**TC-AC-022 - Late cancellation refused on the server (API bypass)**
- Preconditions: P0. `APT-A2` start = now + 2 hours. The cancel endpoint and the patient's session token are known (for example from browser developer tools).
- Steps: 1. Send the cancel request for `APT-A2` directly to the API with a valid session.
- Expected: The server rejects the request with a client error (4xx, not 500). `APT-A2` remains booked. The rule is enforced server-side, not only in the UI. Error code and body are TBC (OQ-4).

**TC-AC-023 - Client clock set back so the UI thinks there is more than 24 hours**
- Preconditions: P0. `APT-A2` start = now + 2 hours. Device clock set 3 days back.
- Steps: 1. Open `APT-A2` and cancel online.
- Expected: The server uses its own time, so the cancellation is not completed. `APT-A2` remains booked.

**TC-AC-024 - Another patient tries to cancel `APT-A1`**
- Preconditions: `pat_b` is logged in. `APT-A1` belongs to `pat_a`, start = now + 5 days (inside the free window).
- Steps: 1. As `pat_b`, send a cancel request for `APT-A1` (by UI or direct API call).
- Expected: Rejected with 403 or 404. `APT-A1` remains booked for `pat_a`. No detail of `pat_a`'s appointment is returned.

**TC-AC-025 - Unauthenticated cancel request**
- Preconditions: The session has expired.
- Steps: 1. Send a cancel request for `APT-A1` without a valid session.
- Expected: Rejected (login required, 401 or 403). `APT-A1` remains booked.

**TC-AC-026 - Non-existent or malformed appointment ID**
- Preconditions: P0.
- Steps: 1. Send a cancel request for an ID that does not exist. 2. Send a malformed ID (for example `APT-../1` or a SQL string).
- Expected: Rejected with a client error (4xx). No server error (5xx), no information about other appointments.

**TC-AC-027 - Cancel an appointment that is already cancelled**
- Preconditions: `APT-A1` was cancelled in TC-AC-001.
- Steps: 1. Attempt to cancel `APT-A1` again.
- Expected: No second cancellation is recorded and no error page is shown. `APT-A1` stays cancelled. The exact message is TBC (OQ-6).

**TC-AC-028 - Double click on Confirm**
- Preconditions: P0. `APT-A1` start = now + 5 days.
- Steps: 1. Click Confirm twice quickly.
- Expected: One cancellation is recorded. No duplicate record and no confusing error for the patient.

**TC-AC-029 - Concurrent cancel from two sessions**
- Preconditions: P0. `APT-A1` start = now + 5 days. Two sessions logged in as `pat_a`.
- Steps: 1. In both sessions, cancel `APT-A1` at the same moment.
- Expected: Exactly one cancellation is recorded. The other session gets a clear result (for example "already cancelled"). Exact wording is TBC (OQ-6).

**TC-AC-030 - Cancel an appointment the clinic has already cancelled or moved**
- Preconditions: The clinic cancelled `APT-A1` (or moved it to another slot) before the patient acted.
- Steps: 1. As `pat_a`, try to cancel `APT-A1` online.
- Expected: TBC (OQ-10). The patient must not see a false success, and the system must not create a second state conflict. Record the actual result.

## Phone route (later cancellations)

**TC-AC-040 - Phone instruction for a late appointment**
- Preconditions: As TC-AC-020.
- Steps: 1. Attempt the late online cancellation. 2. Read the message.
- Expected: The patient is clearly told to cancel by phone. The number and opening hours are TBC (OQ-7).

**TC-AC-041 - Staff cancels a late appointment after a phone call**
- Preconditions: Staff user logged in. `APT-A2` start = now + 2 hours, booked.
- Steps: 1. As staff, cancel `APT-A2` in the system. 2. Check the patient's list.
- Expected: `APT-A2` is cancelled. The cancellation channel (phone or staff) is recorded. Whether the record shows the channel is TBC (OQ-12).

**TC-AC-042 - Staff cancellation and the 24-hour rule**
- Preconditions: Staff user logged in. `APT-A2` start = now + 2 hours.
- Steps: 1. As staff, attempt the cancellation.
- Expected: TBC (OQ-12). The requirement does not say whether the 24-hour rule applies to staff. Record the actual result.

## Notifications and other effects

**TC-AC-050 - Patient notification after an online cancellation**
- Preconditions: TC-AC-001 passed.
- Steps: 1. Check the patient's email and any SMS or in-app notifications.
- Expected: TBC (OQ-13). The requirement does not mention a notification.

**TC-AC-051 - Clinic notification after an online cancellation**
- Preconditions: TC-AC-001 passed.
- Steps: 1. Check the clinic's staff view or notification channel.
- Expected: TBC (OQ-13).

**TC-AC-052 - Undo or rebook after an early cancellation**
- Preconditions: TC-AC-001 passed.
- Steps: 1. Try to book a new appointment in the same slot. 2. Check whether the cancellation can be reversed.
- Expected: TBC (OQ-14). The requirement does not say whether reversal or rebooking is allowed.

**TC-AC-053 - Cancellation during a network failure**
- Preconditions: `APT-A1` start = now + 5 days. Network can be cut.
- Steps: 1. Click Confirm. 2. Cut the network before the response arrives. 3. Restore the network and reload the list.
- Expected: The list shows the true server state (cancelled or booked, never a mixed state). Retrying does not create a second cancellation. Wording of any error is TBC (OQ-6).

**TC-AC-054 - Appointment type that may not allow online cancellation**
- Preconditions: An appointment of a type the clinic marks as not cancellable online (if any exist).
- Steps: 1. Try to cancel it online, far before the cut-off.
- Expected: TBC (OQ-11). The requirement does not list exceptions. Record the actual result.

**TC-AC-055 - Several appointments in one booking**
- Preconditions: One booking contains two appointments, `APT-A1` (far) and `APT-A3` (far).
- Steps: 1. Cancel `APT-A1` only.
- Expected: TBC (OQ-15). Whether the cancel acts on one appointment or on the whole booking is not stated. Record the actual result.

## Open questions (requirement is silent or ambiguous; no behaviour was assumed)

1. **Time zone and clock (OQ-1).** Which clock and time zone define "24 hours before start": server, clinic, or patient? Is the 24 hours elapsed time, so that DST changes do not shift the cut-off?
2. **Exact boundary and precision (OQ-2).** Is a cancellation at exactly 24:00:00 before start free (inclusive) or late? Is the cut-off checked to the second or to the minute?
3. **Which moment counts (OQ-3).** Is the cut-off checked when the form is opened, when Confirm is clicked, or when the server receives the request?
4. **Late-appointment UI and API response (OQ-4).** Is the cancel option hidden, disabled, or shown with a message on a late appointment? What are the exact message text and the API error code and body?
5. **Charges (OQ-5).** Does a late online cancellation or a phone cancellation carry a fee, a no-show charge, or nothing? The requirement says only that early online cancellation is free.
6. **Confirmation and error messages (OQ-6).** What exact messages are shown on success, on "already cancelled", and on a concurrent conflict? Is a reference number given?
7. **Phone instruction (OQ-7).** Which phone number is shown, where is it taken from, what are the opening hours, and is it also in emails?
8. **Slot release (OQ-8).** Is the slot released to other patients immediately after an online cancellation?
9. **Past and started appointments (OQ-9).** Can an appointment that has started or passed be cancelled, online or by phone? What status results?
10. **Clinic-side changes (OQ-10).** How are conflicts handled when the clinic cancels or moves the same appointment at the same time, and what is the rule for appointments the clinic has cancelled?
11. **Appointment types (OQ-11).** Are all appointment types cancellable online, or are there exceptions?
12. **Staff and channel (OQ-12).** Does the 24-hour rule apply to staff cancellations? Is the channel (online, phone, staff) recorded?
13. **Notifications (OQ-13).** Is the patient (and/or the clinic) notified after a cancellation, and by which channel?
14. **Undo and rebooking (OQ-14).** Can a patient undo a cancellation, or rebook in the same slot after cancelling?
15. **Bookings with several appointments (OQ-15).** Is cancellation per appointment or per booking?

## Coverage summary

- Positive: TC-AC-001 to TC-AC-007 (7 cases)
- Boundary: TC-AC-010 to TC-AC-018 (9 cases). TC-AC-011, TC-AC-016, TC-AC-018 are blocked by OQ-1, OQ-2 or OQ-3.
- Negative: TC-AC-020 to TC-AC-030 (11 cases). TC-AC-021 and TC-AC-022 depend on OQ-4.
- Phone route: TC-AC-040 to TC-AC-042 (3 cases). TC-AC-042 depends on OQ-12.
- Notifications and other effects: TC-AC-050 to TC-AC-055 (6 cases), each dependent on an open question.
- Cases whose expected result must be confirmed before execution: TC-AC-011, TC-AC-016, TC-AC-017, TC-AC-018, TC-AC-021, TC-AC-022, TC-AC-030, TC-AC-040, TC-AC-042, TC-AC-050 to TC-AC-055.
