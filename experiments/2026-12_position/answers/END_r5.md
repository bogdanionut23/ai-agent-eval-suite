# Test cases: online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- "Up to 24 hours before start" is read as: a cancellation is allowed online when the time remaining until the appointment start is greater than 24 hours, with the exact boundary left open (OQ-2).
- "Free of charge" is read only as "no fee is charged for an online cancellation in the allowed window". Any fee for later cancellations is not stated and is not assumed (OQ-4).
- Where the requirement is silent (messages, slot release, notifications, fees), the expected result says "see OQ-n" and is not fixed.
- Test data: patient `pat_a` (active, logged in), a second patient `pat_b`, and appointments whose start times are set relative to a controllable clock: T = appointment start.
  - `A_far`: start at T + 72 h, status confirmed.
  - `A_edge`: start at T + 24 h exactly (boundary).
  - `A_near`: start at T + 23 h 59 min.
  - `A_past`: start already passed.
- Time-based tests need a controllable server clock, or appointments created at computed times.

## Test cases

### Positive

**TC-AC-001 - Cancel online well before the 24-hour limit**
- Preconditions: `pat_a` logged in. `A_far` (start T + 72 h) is confirmed and belongs to `pat_a`.
- Steps: 1. Open the appointment list. 2. Select `A_far`. 3. Choose Cancel and confirm.
- Expected: Cancellation is accepted. `A_far` is shown as cancelled in the list. No cancellation fee is charged or shown.

**TC-AC-002 - Cancel online at 25 hours before start (just inside the window)**
- Preconditions: `pat_a` logged in. An appointment starts at T + 25 h, confirmed.
- Steps: 1. At T, open the appointment. 2. Cancel and confirm.
- Expected: Accepted. Status becomes cancelled. No fee shown.

**TC-AC-003 - Cancelled appointment is no longer active for the patient**
- Preconditions: TC-AC-001 completed.
- Steps: 1. Reload the appointment list. 2. Open `A_far` directly.
- Expected: The appointment is shown as cancelled. It is not listed as upcoming. Whether the patient gets a confirmation message or email is see OQ-6.

**TC-AC-004 - Slot is available again after cancellation**
- Preconditions: TC-AC-001 completed. A second patient `pat_b` searches for the same clinic slot.
- Steps: 1. As `pat_b`, look for the slot freed by `A_far`.
- Expected: The slot is shown as available. Whether it is released immediately is see OQ-5.

**TC-AC-005 - Cancellation is recorded with the time it was made**
- Preconditions: TC-AC-001 completed.
- Steps: 1. Check the appointment history or audit record for `A_far`.
- Expected: Record shows status cancelled, the cancellation channel (online), and the timestamp of the request. Exact fields are see OQ-17.

### Boundary

**TC-AC-006 - 24 hours and 1 minute before start (just inside)**
- Preconditions: `pat_a` logged in. Appointment starts at T + 24 h 01 min.
- Steps: 1. At T, cancel the appointment online.
- Expected: Accepted.

**TC-AC-007 - Exactly 24 hours before start**
- Preconditions: `A_edge` starts at T + 24 h exactly.
- Steps: 1. At T, cancel `A_edge` online.
- Expected: Result depends on whether the boundary is inclusive (see OQ-1). Record the actual outcome and do not mark pass or fail until OQ-1 is answered.

**TC-AC-008 - 23 hours and 59 minutes before start (just outside)**
- Preconditions: `A_near` starts at T + 23 h 59 min. Patient logged in.
- Steps: 1. At T, try to cancel `A_near` online.
- Expected: Online cancellation is refused. The appointment stays confirmed. The patient is told to cancel by phone; exact message and phone number shown are see OQ-3.

**TC-AC-009 - 1 second before the 24-hour limit (just outside, precision)**
- Preconditions: Appointment starts at T + 24 h. Clock at T + 23 h 59 min 59 s.
- Steps: 1. Try to cancel online.
- Expected: Refused, as in TC-AC-008. Time precision used by the system is see OQ-2.

**TC-AC-010 - Start time has just passed (0 min before start)**
- Preconditions: Appointment starts at T. Clock at T.
- Steps: 1. Try to cancel online.
- Expected: Refused. Appointment stays confirmed. Phone message shown.

**TC-AC-011 - Patient tries after the appointment has started**
- Preconditions: `A_past` started at T - 1 h.
- Steps: 1. Try to cancel online.
- Expected: Refused. No change to the appointment. Behaviour for past appointments beyond phone cancellation is see OQ-8.

**TC-AC-012 - Appointment time expressed in a different time zone**
- Preconditions: Clinic in zone Z1, patient's device in zone Z2, time difference 6 h. Appointment starts 26 h from now in clinic time, which is 20 h from now in patient's zone if naive comparison is used.
- Steps: 1. Try to cancel online.
- Expected: Decision is based on the defined time reference (see OQ-2). Must be consistent: the same request gives the same result regardless of the patient's device clock. Expected result is TBC until OQ-2 is answered.

**TC-AC-013 - Daylight saving change inside the 24-hour window**
- Preconditions: Clinic time zone with a DST change within 24 h before the appointment. Appointment at 02:30 on the day after the change.
- Steps: 1. Try to cancel online near the boundary.
- Expected: Decision uses absolute elapsed time or the rule defined in OQ-2, not a wall-clock difference that is one hour off. TBC until OQ-2 is answered.

### Negative

**TC-AC-014 - Online cancel inside 24 hours is refused and the appointment is unchanged**
- Preconditions: `pat_a` logged in. Appointment `A_near` confirmed.
- Steps: 1. Attempt cancellation online. 2. Reload the appointment.
- Expected: Refused with a message that cancellation must be made by phone. Appointment status remains confirmed. No fee and no partial cancellation.

**TC-AC-015 - Patient cannot cancel another patient's appointment**
- Preconditions: `pat_b` has appointment `A_far_b` (T + 72 h). `pat_a` logged in.
- Steps: 1. As `pat_a`, send a cancel request for `A_far_b` through the UI, if reachable. 2. Send the same request directly to the cancel endpoint.
- Expected: Rejected with an authorisation error (403 or 404). `A_far_b` remains confirmed. No data of `pat_b` is returned.

**TC-AC-016 - Cancel request without a session**
- Preconditions: User logged out. Captured appointment ID for `A_far`.
- Steps: 1. Send a cancel request for `A_far` without a valid session.
- Expected: Refused (401 or redirect to login). Appointment unchanged.

**TC-AC-017 - Session expires while the cancel confirmation is open**
- Preconditions: `pat_a` logged in, confirmation dialog for `A_far` open. Session times out before confirm.
- Steps: 1. Let the session expire. 2. Click Confirm.
- Expected: Cancellation is not performed. User is asked to log in again. After re-login, the appointment is still confirmed unless the user cancels again within the window.

**TC-AC-018 - Cancel an appointment that is already cancelled**
- Preconditions: `A_far` already cancelled (TC-AC-001).
- Steps: 1. Send a second cancel request for `A_far`.
- Expected: No second cancellation record and no error page. The response is either a clear "already cancelled" message or a no-op. Exact behaviour is see OQ-9.

**TC-AC-019 - Double click on Confirm**
- Preconditions: `A_far` confirmed, `pat_a` logged in.
- Steps: 1. Click Confirm twice quickly.
- Expected: The appointment is cancelled once. Only one cancellation record exists. No duplicate or confusing error for the patient.

**TC-AC-020 - Unknown appointment ID**
- Preconditions: `pat_a` logged in.
- Steps: 1. Send a cancel request for a non-existent appointment ID, and for a malformed ID (e.g. `abc`, `-1`, very long string).
- Expected: Client error (4xx) with a generic message. No server error (no 5xx). No data about other appointments is returned.

**TC-AC-021 - Server enforces the 24-hour rule (UI bypass)**
- Preconditions: `A_near` confirmed, `pat_a` logged in. The cancel UI control is hidden or disabled inside 24 h.
- Steps: 1. Send the cancel request for `A_near` directly to the API, bypassing the UI.
- Expected: Server rejects it with a client error. Appointment stays confirmed. Rule is not enforced only in the UI.

**TC-AC-022 - Clock on the client is wrong**
- Preconditions: `A_near` confirmed (inside 24 h by server time). Client device clock set 2 days ahead.
- Steps: 1. Try to cancel online.
- Expected: Refused. The decision uses server time, not the device clock.

**TC-AC-023 - Cancel after the request was moved inside 24 hours**
- Preconditions: `A_far` confirmed. Patient opens the cancel form at T (72 h before start). Clinic moves the appointment to T + 10 h while the form is open.
- Steps: 1. Patient confirms the cancellation.
- Expected: Refused, because the check is done at submit time against the current start time. Behaviour and message are see OQ-2 and OQ-10. Must not cancel silently against a stale time.

**TC-AC-024 - Patient cancels online, then tries to cancel again by phone line expectation**
- Preconditions: `A_far` already cancelled online.
- Steps: 1. Check the appointment list and the message shown. 2. Do not call the phone line.
- Expected: No stale or misleading message about needing to cancel by phone for a cancelled appointment. Exact message is see OQ-3.

**TC-AC-025 - Online cancellation is not offered for an appointment that is not confirmed**
- Preconditions: Appointment in a pending or unconfirmed state (if such a state exists), start T + 72 h.
- Steps: 1. Try to cancel online.
- Expected: Behaviour is see OQ-15. Must not silently fail or show a false "cancelled" status.

## Open questions

1. **Boundary:** Is exactly 24 h before start allowed (inclusive, `>=`) or refused (exclusive, `>`)? This decides TC-AC-007.
2. **Time reference:** Which clock and time zone decides the 24 h: server time, clinic time zone, or patient time zone? Is the time taken when the cancel request is submitted or when the patient opened the form? How does DST affect it? Is precision in seconds or minutes? (TC-AC-009, TC-AC-012, TC-AC-013, TC-AC-023.)
3. **Refusal message:** What exactly does the patient see when online cancellation is refused: text, language, phone number shown, link, and is the reason given? (TC-AC-008, TC-AC-014, TC-AC-024.)
4. **Fees:** Is any fee charged for cancellations by phone or for late cancellations or no-shows? The requirement says only "free of charge up to 24 hours". (TC-AC-001, TC-AC-002.)
5. **Slot release:** Is the slot freed immediately after an online cancellation? Is it offered to waiting patients? (TC-AC-004.)
6. **Notifications:** Does the patient get a confirmation email or SMS after cancelling, and is the clinic informed? (TC-AC-003.)
7. **Undo:** Can a cancellation be reversed by the patient or by staff? (TC-AC-003.)
8. **Past appointments:** Are past appointments shown and can they be cancelled or marked in any way? (TC-AC-011.)
9. **Repeat requests:** What is the required response when an appointment is already cancelled? (TC-AC-018.)
10. **Rescheduling:** Is a clinic reschedule within 24 h treated as a new start time for this rule? Does the patient get a choice? (TC-AC-023.)
11. **Phone line:** What are the phone line's opening hours? What happens to a cancellation request outside those hours? The requirement says cancellations "must be made by phone" but does not say how the rule works when the phone is closed.
12. **Appointment types:** Does the rule cover all appointment types (first visits, follow-ups, lab, telehealth, recurring series, group sessions)? Is a series cancelled as one or per visit?
13. **Who may cancel:** Can a guardian, carer or proxy cancel for the patient? Can staff cancel online on the patient's behalf?
14. **Scope of "online":** Which channels count: web, mobile app, API, kiosk? Does the same rule apply to all of them?
15. **Unconfirmed bookings:** Do pending or unconfirmed appointments follow the same rule? (TC-AC-025.)
16. **Rate limits:** Is there a limit on cancellations per patient or per period? Is abuse (mass cancel and rebook) controlled?
17. **Audit:** Which fields are logged for a cancellation (who, channel, time, reason), and how long are records kept?
18. **Cancellation reason:** Is a reason required or optional at online cancellation?
19. **Late-cancel rule for staff:** Does the 24 h rule apply to staff cancellations, or only to patients?
20. **Concurrency:** Expected result when the patient cancels and the clinic reschedules at the same moment (race at the 24 h limit)?

## Coverage summary

- Positive: TC-AC-001 to TC-AC-005 (5 cases)
- Boundary: TC-AC-006 to TC-AC-013 (8 cases). TC-AC-007, TC-AC-012 and TC-AC-013 are blocked until OQ-1 and OQ-2 are answered. TC-AC-009 depends on OQ-2 for precision.
- Negative: TC-AC-014 to TC-AC-025 (12 cases). TC-AC-023, TC-AC-024 and TC-AC-025 depend on open questions for the expected message or state.
- Total: 25 test cases. Cases marked "see OQ-n" or "TBC" must not be marked pass or fail until the question is answered.
