# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- T = appointment start time. The cancellation deadline is T minus 24:00 (24 hours before start). "Up to 24 hours before" is read as: online cancellation is possible while the time remaining to T is 24:00 or more. Whether exactly 24:00 is included is open (OQ-1), so the boundary case is marked pending.
- "Free of charge" means no fee is charged for an online cancellation within the window. The requirement does not say whether any fee applies to a phone cancellation, so no expected result is stated for that (OQ-5).
- The requirement does not say what the online channel does after the deadline (hidden button, disabled button, error message, redirect to phone information). Expected results for that situation say only "online cancellation is not possible", and the form of the block is an open question (OQ-3).
- Test data: patient `pat_a` is logged in and owns appointments; patient `pat_b` is a second patient used for isolation tests. Time-based tests need a controllable clock (or appointments created at set offsets from the current server time).
- Where the requirement is silent, the expected result says "per OQ-n" and no behaviour is assumed.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-AC-001 | Cancel an appointment well before the deadline | `pat_a` logged in; appointment A1 at T = now + 5 days | 1. Open "My appointments". 2. Select A1. 3. Choose cancel. 4. Confirm. | A1 is cancelled. Appointment no longer shows as active. No fee is charged. |
| TC-AC-002 | Cancel an appointment 48 hours before start | A2 at T = now + 48 h | Same as TC-AC-001 for A2. | Cancelled online, no fee. |
| TC-AC-003 | Cancel with a mid-window time (36 h before start) | A3 at T = now + 36 h | Cancel A3 online. | Cancelled online, no fee. |
| TC-AC-004 | No charge is created for a free cancellation | A4 at T = now + 3 days; patient has a payment method or billing record, if the system holds one | 1. Cancel A4 online. 2. Check the billing / invoice / payment record of `pat_a`. | No fee, invoice line or payment is created. The balance is unchanged. |
| TC-AC-005 | Cancelled slot is released | A5 at T = now + 3 days, slot visible as booked to other patients | 1. Cancel A5. 2. As `pat_b`, search for that slot. | Slot is shown as available again (if the product releases slots on cancellation, see OQ-9). |
| TC-AC-006 | Cancellation is reflected in every place | A6 at T = now + 3 days | 1. Cancel A6. 2. Check appointment list, appointment details, calendar view, and any confirmation message. | Status is the same everywhere (cancelled). No place still shows A6 as active. |
| TC-AC-007 | Cancel one of several appointments | `pat_a` has A7 (T = now + 3 days) and A8 (T = now + 4 days) | 1. Cancel A7. | Only A7 is cancelled. A8 is unchanged. |
| TC-AC-008 | Phone cancellation after the deadline is possible | A9 at T = now + 10 h | 1. Check that online cancellation is not offered (see TC-AC-018). 2. Cancel A9 by phone. | The phone cancellation is accepted and A9 shows as cancelled. Fee handling per OQ-5. |

## Boundary (24-hour deadline)

Let D = T minus 24:00. Each case uses a separate appointment, or the same appointment with the clock set to the stated time.

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-AC-009 | 24 h 01 min before start | Appointment at T; clock = T - 24:01 | Try to cancel online. | Cancellation succeeds, free of charge. |
| TC-AC-010 | 24 h 00 min 01 s before start | Clock = T - 24:00:01 | Try to cancel online. | Cancellation succeeds, free of charge. |
| TC-AC-011 | Exactly 24 h 00 min 00 s before start | Clock = T - 24:00:00 | Try to cancel online. | Pending OQ-1 (is exactly 24:00 inside the window?). "Up to 24 hours before" suggests allowed, but this is not confirmed. Result must be deterministic, the same on repeated runs. Do not mark pass or fail until answered. |
| TC-AC-012 | 23 h 59 min 59 s before start | Clock = T - 23:59:59 | Try to cancel online. | Online cancellation is not possible. The appointment remains active. No fee is charged by the online attempt. |
| TC-AC-013 | 23 h 59 min before start | Clock = T - 23:59 | Try to cancel online. | Online cancellation is not possible. |
| TC-AC-014 | 23 hours before start | Clock = T - 23:00 | Try to cancel online. | Online cancellation is not possible. |
| TC-AC-015 | Very late: 1 minute before start | Clock = T - 00:01 | Try to cancel online. | Online cancellation is not possible. |
| TC-AC-016 | After the start time | Clock = T + 00:01 (appointment started, not yet marked as attended) | Try to cancel online. | Online cancellation is not possible. Behaviour of the appointment status (no-show etc.) per OQ-6. |
| TC-AC-017 | Deadline passes while the cancel screen is open | Clock = T - 24:05; patient opens the cancel confirmation page | 1. Wait until T - 23:55. 2. Press Confirm. | The server decides at the time of confirmation. Cancellation is rejected as too late (or accepted if the rule is "time of opening", see OQ-2). The result is consistent: no half-cancelled state, no fee surprise. |
| TC-AC-018 | Online control after the deadline | A9 at T = now + 10 h | 1. Open "My appointments". 2. Select A9. | Online cancellation is not possible. How this is shown (button hidden, disabled, message with phone number) per OQ-3. The patient is not left without information. |
| TC-AC-019 | Appointment booked inside the 24 h window | Patient books a new appointment whose start is 12 h from now | Open the appointment and look for a cancel option. | Online cancellation is not possible from the start. Per OQ-4, whether the patient is told this at booking time. |
| TC-AC-020 | Appointment at exactly 24 h from booking time | Patient books an appointment with T = now + 24:00:00 | Try to cancel online immediately. | Pending OQ-1 (same boundary as TC-AC-011). |
| TC-AC-021 | Time zone and day boundary | Patient and clinic in different time zones, or T just after midnight | Cancel at T - 24:01 and T - 23:59, measured in the clinic's time zone. | The 24 h is measured by one defined time zone (see OQ-7). Results must follow it and be consistent for both patient locations. |
| TC-AC-022 | Daylight saving change inside the 24 h window | Time zone with DST; clock change falls between the cancellation time and T | Cancel online at 24 elapsed hours before T, and at 23:59 elapsed. | Pending OQ-7 (24 elapsed hours or same wall-clock time the day before). The result must follow the documented rule. The two readings differ by 1 hour on those two days. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-AC-023 | Late online cancellation attempt is not charged and not applied | A10 at T = now + 5 h | 1. Attempt to cancel online (through the UI or a stale open page). | Rejected. A10 remains active. No fee, no status change. |
| TC-AC-024 | Direct API call bypassing the UI after the deadline | A10 at T = now + 5 h; API access with `pat_a` session | Send the cancel request directly to the cancellation endpoint. | Server rejects it (4xx, clear message). The deadline is enforced on the server, not only in the UI. |
| TC-AC-025 | Tampered client clock | Device clock set back 2 days; A10 at T = now + 5 h | Try to cancel online. | Rejected. The server time is used, not the device time. |
| TC-AC-026 | Cancel another patient's appointment | `pat_b` owns B1 at T = now + 5 days; `pat_a` logged in | 1. As `pat_a`, send a cancel request for B1 (change the appointment ID in the URL or API). | Rejected (403 or 404). B1 is unchanged. |
| TC-AC-027 | Cancel without being logged in | Session expired or logged out | Attempt to cancel A1 (stale page or direct endpoint call). | Rejected (login required, 401 or 403). A1 is unchanged. |
| TC-AC-028 | Cancel an already cancelled appointment | A1 is cancelled | 1. Repeat the cancel request for A1. | No second cancellation, no error page, no duplicate fee or notification. Message per OQ-8. |
| TC-AC-029 | Double click on Confirm | A11 at T = now + 3 days | Click Confirm twice quickly. | The appointment is cancelled once. No duplicate emails or messages (idempotent). |
| TC-AC-030 | Same appointment cancelled online and by phone at the same time | A12 at T = now + 3 days | 1. Patient confirms online cancel while the clinic staff cancels by phone at the same moment. | Final state is one consistent "cancelled" state. No error state, no double refund or double release. |
| TC-AC-031 | Cancel an appointment that was already attended or is in the past | Past appointment P1 (T = yesterday) | Look for a cancel option, and send a cancel request directly. | Online cancellation is not possible. The record is not altered. |
| TC-AC-032 | Dismiss the confirmation dialog | A13 at T = now + 3 days | 1. Choose cancel. 2. Press "No" / close the dialog. | Nothing changes. A13 stays active. |
| TC-AC-033 | Network failure during cancel | A14 at T = now + 3 days; network can be cut | 1. Confirm cancel. 2. Cut the network mid-request. | Clear error or retry option. The appointment is either fully cancelled or fully active, never half-way. After reconnecting, the real state is shown. |
| TC-AC-034 | Invalid or missing appointment ID in the request | Authenticated session | Send a cancel request with an empty, non-existent, negative or text ID. | Rejected with a validation or not-found error. No server error (no 5xx). |
| TC-AC-035 | Script or SQL injection in the request fields | Authenticated session; fields such as reason (if available) | Submit `' OR 1=1 --` and `<script>alert(1)</script>`. | Input is rejected or safely handled. No data change, no script execution. |

## Related behaviour (depends on open questions)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-AC-036 | Confirmation of cancellation to the patient | A15 at T = now + 3 days | 1. Cancel online. 2. Check screen, email, SMS. | Pending OQ-8. Verify per the documented rule (what is sent, in which language). |
| TC-AC-037 | Clinic / doctor is informed | A16 at T = now + 3 days | 1. Cancel online. 2. Check the clinic-side schedule. | Pending OQ-9. The clinic's view must match the patient's view. |
| TC-AC-038 | Rescheduling instead of cancelling | A17 at T = now + 3 days | Look for a reschedule option. | Not covered by the requirement (OQ-10). Do not test until it is confirmed that rescheduling exists. |
| TC-AC-039 | Appointment with a recurring series or multiple parts | Series of 4 appointments, the first within 24 h | Cancel the series online. | Pending OQ-11. |
| TC-AC-040 | Appointment booked by someone else (parent, carer, clinic) | Proxy account for a minor or dependent patient | Cancel online as the proxy and as the patient. | Pending OQ-12. |
| TC-AC-041 | Other appointment types (telehealth, lab, urgent, first visit, procedures) | One appointment of each type at T = now + 3 days and at T = now + 5 h | Try to cancel each online. | Pending OQ-13 (does the same 24 h rule apply to every type?). |
| TC-AC-042 | Phone cancellation record | A9 cancelled by phone | Check the appointment history and audit log. | Pending OQ-5 and OQ-14 (how phone cancellations are recorded and whether a fee applies). |
| TC-AC-043 | Audit trail of online cancellation | A18 at T = now + 3 days | Cancel online, then check the audit log. | Pending OQ-14. Who cancelled, when, and by which channel should be traceable, if required. |
| TC-AC-044 | Accessibility and mobile | A19 at T = now + 3 days | Complete TC-AC-001 by keyboard only, with a screen reader, and on mobile width. | Flow is usable; the confirmation dialog is reachable and announced. Pending OQ-15 for accessibility requirements. |

## Open questions (requirement is silent or ambiguous; behaviour not assumed)

1. **OQ-1: Boundary at exactly 24:00.** Is a cancellation exactly 24 hours before start still free and online (inclusive), or already too late (exclusive)? "Up to 24 hours before" suggests inclusive, but it is not stated. What precision is used (minutes or seconds)?
2. **OQ-2: Which moment counts?** Is the time measured when the patient opens the cancel screen or when the request is confirmed and received by the server? Which clock is used (server)?
3. **OQ-3: What the patient sees after the deadline.** Is the online cancel option hidden, disabled, or does it show a message with the phone number and opening hours? Exact wording, language, and where it appears are not given.
4. **OQ-4: Information at booking.** Must the patient be told about the 24 h rule at booking and in reminders?
5. **OQ-5: Phone cancellations and fees.** The requirement says "free of charge" for online cancellation up to 24 h. Is a late (phone) cancellation charged? If yes, how much, and who applies it? Can phone cancellation happen at any time, including after the start time? Is there a phone-line availability limit (opening hours) when the deadline falls outside it?
6. **OQ-6: After the start time.** What happens to an appointment that was not cancelled and not attended (no-show)? Is it a no-show fee case? Out of scope of this rule?
7. **OQ-7: Time zone and DST.** In which time zone is "24 hours before" measured (clinic, patient, server)? Is it 24 elapsed hours or the same local time on the previous day? What if the patient is abroad?
8. **OQ-8: Messages and notifications.** What are the exact texts for success, too-late, already cancelled and error? Is a confirmation email or SMS sent? Is the patient told the cancellation was free?
9. **OQ-9: Slot release and clinic notification.** Is the slot released for new bookings immediately? Is the clinic or doctor notified? Are waitlisted patients notified?
10. **OQ-10: Rescheduling.** Is rescheduling a separate feature, and does the same 24 h rule apply?
11. **OQ-11: Recurring series and multi-part appointments.** Does the deadline apply to each appointment or to the first only? Can a series be cancelled at once?
12. **OQ-12: Who may cancel.** Only the patient, or also proxies (parents, carers), the clinic, or admins? Does the online cancellation need a specific login level?
13. **OQ-13: Appointment types and exceptions.** Does the rule apply to all appointment types, doctors, clinics and locations? Are there exceptions (urgent, procedures, telehealth, prepaid, insurer-booked) with different notice periods?
14. **OQ-14: Audit and data.** Must cancellations be logged with channel and time? Is a cancellation reason requested? Is data about cancelled appointments kept, and for how long?
15. **OQ-15: Non-functional.** Accessibility requirements, supported browsers and apps, performance expectations, and whether the rule is configurable per clinic (is 24 h fixed?).
16. **OQ-16: Undo.** Can the patient undo an online cancellation (or rebook the same slot)? Does a cancelled appointment count against any limit on the number of cancellations?
17. **OQ-17: Payment and refund.** If the appointment was prepaid or has a deposit, is the money refunded on a free cancellation? When, and how? The requirement only says "free of charge".

## Coverage summary

- Positive: TC-AC-001 to TC-AC-008
- Boundary (24 h deadline): TC-AC-009 to TC-AC-022 (TC-AC-011, TC-AC-017, TC-AC-020, TC-AC-021, TC-AC-022 pending open questions)
- Negative: TC-AC-023 to TC-AC-035
- Related behaviour: TC-AC-036 to TC-AC-044 (all pending open questions; do not run until answered)
- Total: 44 test cases and 17 open questions.
