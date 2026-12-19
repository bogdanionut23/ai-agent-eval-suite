# Test cases: Online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (taken from the requirement text only)

- "Up to 24 hours before its start time" means online cancellation is available while the time left until the start is more than 24 hours. The exact 24:00:00 point is not defined, so cases at that point are marked **[pending OQ-1]**.
- "Later cancellations must be made by phone" is read as: inside the 24-hour window the online channel does not complete a cancellation. What the patient sees instead is not specified (see OQ-6).
- Notation: S = appointment start time, T = time of the cancellation attempt. Time left = S - T.
- Where the requirement is silent, the expected result says "per OQ-n" and no behaviour is invented.
- Test environment needs a controllable clock (or appointments that can be created at chosen offsets from "now").
- Test users: `patient_a` (owner of the appointment), `patient_b` (another patient). Test appointment: `APT-1`, status booked.

## Positive

**TC-CAN-001 - Cancel online well before the cutoff (several days ahead)**
- Preconditions: `patient_a` logged in. `APT-1` booked, S = T + 7 days.
- Steps: 1. Open "My appointments". 2. Select `APT-1`. 3. Choose Cancel online. 4. Confirm.
- Expected: Cancellation is accepted. `APT-1` is shown as cancelled. No charge or fee is applied. The slot is no longer listed as the patient's booked appointment.

**TC-CAN-002 - Cancel online 48 hours before the start**
- Preconditions: `APT-1` booked, S = T + 48:00.
- Steps: As TC-CAN-001.
- Expected: Accepted, free of charge.

**TC-CAN-003 - Cancel online 25 hours before the start**
- Preconditions: `APT-1` booked, S = T + 25:00.
- Steps: As TC-CAN-001.
- Expected: Accepted, free of charge.

**TC-CAN-004 - Cancelled appointment is shown consistently**
- Preconditions: TC-CAN-001 completed.
- Steps: 1. Reload "My appointments". 2. Log out and log in. 3. Open the appointment list on another device or browser.
- Expected: `APT-1` is cancelled everywhere. It is not shown as upcoming or booked.

**TC-CAN-005 - No fee on a free online cancellation**
- Preconditions: `APT-1` booked, S = T + 3 days. Patient's account/invoice view is accessible.
- Steps: 1. Cancel online. 2. Check the account, invoices and payment records.
- Expected: No cancellation charge appears anywhere ("free of charge"). Treatment of a prepaid amount or deposit, if any, is per OQ-9.

## Boundary (24-hour cutoff)

**TC-CAN-006 - 24 hours and 1 minute before the start (just outside the window)**
- Preconditions: `APT-1` booked, S = T + 24:01.
- Steps: Attempt online cancellation.
- Expected: Accepted, free of charge.

**TC-CAN-007 - 24 hours and 1 second before the start**
- Preconditions: `APT-1` booked, S = T + 24:00:01.
- Steps: Attempt online cancellation.
- Expected: Accepted, free of charge. (Precision of the check: per OQ-2.)

**TC-CAN-008 - Exactly 24 hours before the start [pending OQ-1]**
- Preconditions: `APT-1` booked, S = T + 24:00:00.000 (controlled clock).
- Steps: Attempt online cancellation at exactly this moment.
- Expected: Not defined by the requirement ("up to 24 hours" may or may not include the exact point). Record the actual result, confirm it with the product owner. Result must be deterministic on repeated runs. Do not mark pass or fail until OQ-1 is answered.

**TC-CAN-009 - 23 hours 59 minutes before the start (just inside the window)**
- Preconditions: `APT-1` booked, S = T + 23:59.
- Steps: Attempt online cancellation.
- Expected: Online cancellation is not completed. The appointment stays booked. What the patient is shown: per OQ-6.

**TC-CAN-010 - 23 hours 59 minutes 59 seconds before the start**
- Preconditions: `APT-1` booked, S = T + 23:59:59.
- Steps: Attempt online cancellation.
- Expected: Not completed online. Appointment stays booked.

**TC-CAN-011 - Cutoff passes while the patient is on the cancel screen**
- Preconditions: `APT-1` booked, S = T0 + 24:05. Patient opens the cancel confirmation at T0.
- Steps: 1. Open the cancel confirmation dialog at T0. 2. Wait until T0 + 10 min (time left 23:55). 3. Press Confirm.
- Expected: The server decides using the time of the confirm request. The cancellation is not accepted (time left < 24:00), the appointment stays booked, and the patient is not told it was cancelled. Message wording: per OQ-6.

**TC-CAN-012 - Cancel one minute after booking, appointment starts in less than 24 hours**
- Preconditions: Appointment booked just now for S = T + 5:00.
- Steps: Attempt online cancellation immediately after booking.
- Expected: Not completed online, because the rule is based on time before the start and not on time since booking. Whether a grace period exists after booking: per OQ-10.

**TC-CAN-013 - Appointment starts in a few minutes**
- Preconditions: `APT-1` booked, S = T + 00:05.
- Steps: Attempt online cancellation.
- Expected: Not completed online. Appointment stays booked.

**TC-CAN-014 - Time zone difference between patient and clinic**
- Preconditions: Clinic in time zone A, patient's browser/device set to time zone B (at least 2 hours apart). `APT-1`, S = T + 24:30 in absolute time.
- Steps: 1. Attempt online cancellation. 2. In a second run use S = T + 23:30.
- Expected: The decision is made on absolute elapsed time. 24:30 is accepted; 23:30 is not. Which time zone is authoritative for display: per OQ-3.

**TC-CAN-015 - Daylight-saving change between now and the start**
- Preconditions: Time zone with DST. `APT-1` starts the morning after a clock change, so that wall-clock difference and elapsed time differ by one hour.
- Steps: 1. Attempt cancellation at a moment where the wall-clock difference is 24:30 but real elapsed time is 23:30 (and the reverse in a second run).
- Expected: Behaviour per OQ-3 (elapsed time vs wall-clock time). Must be deterministic and documented.

**TC-CAN-016 - Client clock manipulated**
- Preconditions: `APT-1` booked, S = T + 10:00 (real time). Patient device clock set 3 days back.
- Steps: Attempt online cancellation.
- Expected: Rejected. The decision uses server time, not the client clock.

## Negative

**TC-CAN-017 - Online cancellation inside the window is not possible, whatever the channel (UI)**
- Preconditions: `APT-1` booked, S = T + 12:00.
- Steps: 1. Open the appointment in the web UI. 2. Look for the Cancel control and try to use it.
- Expected: A cancellation cannot be completed online. The appointment stays booked. Whether the control is hidden, disabled or shows a message: per OQ-6.

**TC-CAN-018 - Bypass the UI: cancel request sent directly to the API inside the window**
- Preconditions: `APT-1` booked, S = T + 12:00. Authenticated API client for `patient_a`.
- Steps: Send the cancel request for `APT-1` directly (no UI).
- Expected: Rejected with a 4xx response and a clear reason. `APT-1` stays booked. The rule is enforced on the server, not only in the UI.

**TC-CAN-019 - Replay an old cancel page/link after the cutoff**
- Preconditions: Cancel confirmation page opened at T0 with S = T0 + 30:00. Page kept open.
- Steps: 1. At S - 10:00 (in the window), submit the stale page.
- Expected: Rejected. Appointment stays booked.

**TC-CAN-020 - Cancel an appointment that belongs to another patient**
- Preconditions: `APT-1` belongs to `patient_a`, S = T + 3 days. `patient_b` logged in.
- Steps: 1. As `patient_b`, send a cancel request for `APT-1` (change the appointment ID in the URL or API call).
- Expected: Rejected (403 or 404). `APT-1` is unchanged. No data about `APT-1` is shown to `patient_b`.

**TC-CAN-021 - Not logged in / expired session**
- Preconditions: Session expired.
- Steps: Submit a cancel request.
- Expected: Request refused, login required. Appointment unchanged.

**TC-CAN-022 - Cancel an appointment that is already cancelled**
- Preconditions: `APT-1` already cancelled online, S still more than 24 h away.
- Steps: Send the cancel request again (stale page or API).
- Expected: No second cancellation, no error page or crash, no fee. Response wording and status code: per OQ-7.

**TC-CAN-023 - Cancel an appointment whose start time has already passed**
- Preconditions: `APT-1` with S = T - 2:00 (past).
- Steps: Attempt online cancellation (UI if available, and API).
- Expected: Not cancelled online. Further handling (no-show, fee, status): per OQ-8.

**TC-CAN-024 - Cancel an appointment that does not exist**
- Steps: Send a cancel request for a non-existing ID, a malformed ID, and an empty ID.
- Expected: Client error (4xx), no server error (5xx), no information leaked.

**TC-CAN-025 - Cancel request without confirmation**
- Preconditions: `APT-1` booked, S = T + 3 days.
- Steps: 1. Choose Cancel. 2. On the confirmation dialog choose "No" or close the dialog.
- Expected: Nothing is cancelled. Appointment stays booked. (Existence of a confirmation dialog: per OQ-11.)

**TC-CAN-026 - Double submission of the cancel request**
- Preconditions: `APT-1` booked, S = T + 3 days.
- Steps: 1. Click Confirm twice quickly (or send two parallel requests).
- Expected: Exactly one cancellation is recorded. No duplicate notification or fee. Patient sees a consistent final state.

**TC-CAN-027 - Network failure during the cancel request**
- Preconditions: `APT-1` booked, S = T + 3 days. Network can be cut.
- Steps: 1. Confirm cancellation. 2. Cut the network before the response arrives. 3. Reconnect and open "My appointments".
- Expected: The patient is not left with an unclear state. `APT-1` is either clearly cancelled or clearly still booked, and the UI shows the true state.

**TC-CAN-028 - Concurrent change: cancel online while the clinic changes the appointment**
- Preconditions: `APT-1` booked, S = T + 3 days. Clinic staff move `APT-1` to S = T + 10:00 at the same time the patient confirms the cancellation.
- Steps: Run both actions at the same time.
- Expected: The final result is consistent: the cancellation is judged against the start time that is valid when it is processed. No partial state. (Rescheduling by the clinic: per OQ-12.)

**TC-CAN-029 - Injection in appointment identifier**
- Steps: Send the cancel request with an ID such as `' OR 1=1 --` or `1; DROP TABLE appointments`.
- Expected: Rejected safely. No SQL error, no other appointment cancelled.

## Other / cross-checks

**TC-CAN-030 - Several appointments: only the selected one is cancelled**
- Preconditions: `patient_a` has `APT-1` (S = T + 3 days) and `APT-2` (S = T + 4 days).
- Steps: Cancel `APT-1` online.
- Expected: Only `APT-1` is cancelled. `APT-2` stays booked.

**TC-CAN-031 - Two appointments with different times: one inside, one outside the window**
- Preconditions: `APT-1` S = T + 30:00, `APT-2` S = T + 10:00.
- Steps: Try to cancel both online.
- Expected: `APT-1` is cancelled. `APT-2` is not.

**TC-CAN-032 - Online channels give the same result**
- Preconditions: `APT-1` S = T + 23:00, and another with S = T + 25:00.
- Steps: Try cancelling on the web site, in the mobile app and in a mobile browser (those that exist).
- Expected: Same outcome on every online channel: 25:00 accepted, 23:00 not accepted.

**TC-CAN-033 - Phone cancellation inside the window is possible**
- Preconditions: `APT-1` booked, S = T + 12:00. A clinic phone line and a staff member (or the process for phone cancellation) are available.
- Steps: 1. Patient calls the clinic and asks to cancel `APT-1`.
- Expected: The appointment can be cancelled by phone. The patient does not have to use the online channel. (Identity check, fee and recording of the cancellation: per OQ-4, OQ-5.)

**TC-CAN-034 - Phone cancellation outside the window**
- Preconditions: `APT-1` booked, S = T + 3 days.
- Steps: Patient cancels by phone.
- Expected: Not defined by the requirement. Record the actual behaviour. See OQ-5.

**TC-CAN-035 - Phone cancellation is reflected online**
- Preconditions: `APT-1` cancelled by phone (TC-CAN-033).
- Steps: Patient opens "My appointments" online.
- Expected: `APT-1` is shown as cancelled and not as upcoming. (Whether it is shown at all: per OQ-13.)

**TC-CAN-036 - Slot becomes available after online cancellation**
- Preconditions: `APT-1` S = T + 3 days. Another patient searches for slots with the same doctor/time.
- Steps: 1. Cancel `APT-1`. 2. Search for available slots.
- Expected: Behaviour per OQ-14 (the requirement does not say whether the slot is released).

**TC-CAN-037 - Accessibility and usability of the cancel flow**
- Steps: Walk the cancel flow with keyboard only and a screen reader, and at mobile width.
- Expected: The Cancel control is reachable and labelled. Result messages are announced. Flow is usable on mobile.

## Open questions (requirement is silent or ambiguous; behaviour not assumed)

1. **OQ-1 - Exact boundary.** Is a cancellation exactly 24:00:00 before the start still allowed online ("up to 24 hours" inclusive), or only when strictly more than 24 hours remain? (TC-CAN-006 to TC-CAN-010.)
2. **OQ-2 - Time precision.** Is the check done to the second, minute or hour? Is the time of the request, of the page load or of the confirmation used?
3. **OQ-3 - Time zone and DST.** Which time zone defines the start time and the cutoff (clinic, patient, server)? Is the 24 hours measured in elapsed time or wall-clock time across a DST change?
4. **OQ-4 - Phone process.** Who takes phone cancellations, during which opening hours, and how is the caller identified? What if the clinic is closed and the appointment is within 24 hours (for example an early-morning appointment, a weekend)?
5. **OQ-5 - Fees and rules for phone cancellations.** "Free of charge" is stated for online cancellation only. Is a phone cancellation inside 24 hours free or charged? Is a no-show or late cancellation charged? Can a patient also cancel by phone outside the window?
6. **OQ-6 - User-facing behaviour inside the window.** What does the patient see when the online cancel is no longer possible: hidden control, disabled control, or message with the clinic phone number? What are the exact texts and languages?
7. **OQ-7 - Repeated cancel.** What should the response be if the appointment is already cancelled?
8. **OQ-8 - Past appointments and no-shows.** Can a past appointment be cancelled at all? How is a no-show recorded?
9. **OQ-9 - Payments.** Does "free of charge" imply that a prepayment or deposit exists? Is it refunded on online cancellation, how fast, and to which payment method?
10. **OQ-10 - Recently booked appointments.** Is there a grace period for cancelling right after booking when the start is less than 24 hours away?
11. **OQ-11 - Confirmation step.** Is a confirmation dialog or reason for cancellation required or optional?
12. **OQ-12 - Rescheduling.** Can the patient reschedule online, and does the same 24-hour rule apply? What happens to the cutoff when the clinic moves the appointment?
13. **OQ-13 - Records.** How is a cancelled appointment shown in history (visible, hidden, with status and date)? Is the cancellation channel (online/phone) and time logged for audit?
14. **OQ-14 - Slot release.** Is the freed slot offered to other patients immediately, or is a waiting list used?
15. **OQ-15 - Notifications.** Are the patient and clinic (doctor) notified of the cancellation by email, SMS or push? In what language and with which content?
16. **OQ-16 - Appointment types.** Does the rule apply to all appointment types (first visit, video call, procedure, group session), all doctors, and all locations, or can some be excluded?
17. **OQ-17 - Who can cancel.** Can a parent, carer or other authorised person cancel for a patient? Can clinic staff or the doctor cancel, and does the 24-hour rule apply to them?
18. **OQ-18 - Series.** Is there support for recurring appointments, and does a cancellation apply to one or to the whole series?
19. **OQ-19 - Limits.** Is there a limit on the number of cancellations per patient or per period?
20. **OQ-20 - Data and performance.** Is the cancellation recorded within a specific time, and is there any non-functional expectation (response time, availability of the online function near the cutoff)?
