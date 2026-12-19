# Test cases: Online appointment cancellation (up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (taken from the requirement text only)

- The cutoff is start time minus 24 hours. A cancellation made earlier than that is allowed online and is free of charge.
- A cancellation made later than the cutoff is not allowed online and must be made by phone.
- "Up to 24 hours before" is read as inclusive at 24:00:00 exactly. This is NOT confirmed (see OQ-1). Cases that depend on it are marked [pending OQ-n].
- Where the requirement is silent (messages, fees for phone cancellations, time zone, rescheduling, refunds, notifications), the expected result says "per OQ-n". No behaviour is invented.
- T = appointment start time. C = cancellation attempt time. Remaining time = T - C.
- The test environment needs a controllable clock, or appointments created with start times relative to now, so the 24-hour window can be tested.

Common preconditions (P0): patient P1 has an account, is logged in, and has a booked appointment A1 in status "booked". Online cancellation is available in the patient portal.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-001 | Cancel well before the cutoff (several days) | P0. A1 starts in 7 days. | 1. Open "My appointments". 2. Select A1. 3. Cancel online. 4. Confirm. | Cancellation succeeds. A1 is no longer active. No charge is applied. |
| TC-CA-002 | Cancel 48 hours before start | P0. A1 starts in 48 h. | Cancel A1 online. | Cancellation succeeds, free of charge. |
| TC-CA-003 | Cancel 25 hours before start | P0. A1 starts in 25 h. | Cancel A1 online. | Cancellation succeeds, free of charge. |
| TC-CA-004 | No fee is applied on a valid online cancellation | P0. A1 starts in 3 days. | 1. Cancel A1 online. 2. Check the patient's account, invoices and payment history. | No charge, fee or penalty is created for the cancellation. |
| TC-CA-005 | Cancelled appointment is shown as cancelled | P0. A1 cancelled per TC-CA-001. | 1. Reload the appointment list. 2. Log out and log in again. | A1 is shown as cancelled (or removed from active appointments, per OQ-6). The state persists. |
| TC-CA-006 | Cancelled slot becomes available again | P0. A1 cancelled per TC-CA-001. | Check the booking calendar as another patient. | Slot availability follows the product rule (per OQ-7). No inconsistent state. |
| TC-CA-007 | Cancel one of several appointments | P0. P1 has appointments A1 (in 5 days) and A2 (in 6 days). | Cancel A1 only. | A1 is cancelled. A2 is unchanged and still booked. |

## Boundary (24-hour cutoff)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-008 | 24 h 01 min before start (one minute above the cutoff) | P0. C = T - 24:01. | Cancel A1 online. | Cancellation succeeds, free of charge. |
| TC-CA-009 | 24 h 00 min 01 s before start (one second above) | P0. C = T - 24:00:01. | Cancel A1 online. | Cancellation succeeds, free of charge. |
| TC-CA-010 | Exactly 24 h 00 min 00 s before start | P0. C = T - 24:00:00.000. | Cancel A1 online. | Not defined by the requirement. "Up to 24 hours before" suggests allowed, but inclusive or exclusive must be confirmed [pending OQ-1]. Record the actual result. The result must be the same on repeated runs. |
| TC-CA-011 | 23 h 59 min 59 s before start (one second below) | P0. C = T - 23:59:59. | Try to cancel A1 online. | Online cancellation is not possible. The patient is directed to cancel by phone (message wording per OQ-3). A1 stays booked. |
| TC-CA-012 | 23 h 59 min before start (one minute below) | P0. C = T - 23:59. | Try to cancel A1 online. | Online cancellation is rejected. A1 stays booked. |
| TC-CA-013 | 12 hours before start | P0. A1 starts in 12 h. | Try to cancel A1 online. | Online cancellation is not possible. A1 stays booked. |
| TC-CA-014 | 1 minute before start | P0. A1 starts in 1 min. | Try to cancel A1 online. | Online cancellation is not possible. A1 stays booked. |
| TC-CA-015 | After the appointment start time | P0. A1 started 10 min ago (in the past). | Try to cancel A1 online. | Online cancellation is not possible. Behaviour for appointments already started (no-show handling, phone cancellation) per OQ-8. |
| TC-CA-016 | Cutoff shown to the patient crosses midnight | P0. A1 starts at 09:00 on day D+1. | 1. At D 09:01 try to cancel. 2. At D 08:59 try to cancel (separate run). | At D 08:59 (24:01 before start): allowed. At D 09:01 (23:59 before start): rejected. The cutoff is based on elapsed time, not on calendar days. |
| TC-CA-017 | Appointment early in the morning | P0. A1 starts at 07:30. | Cancel at 07:29 the previous day (24:01 before) and at 07:31 the previous day (23:59 before), in separate runs. | First allowed, second rejected. |
| TC-CA-018 | Time zone and daylight saving boundary | Patient or clinic in a time zone with DST. A1 starts the day after a clock change. | Attempt cancellation at 24:01 and 23:59 before start (in elapsed time) across the clock change. | Which time zone applies and how DST affects "24 hours" is not defined [pending OQ-2]. The result must be consistent and based on one documented reference. |
| TC-CA-019 | Patient and clinic in different time zones | Patient in a time zone different from the clinic. | Attempt cancellation at 23:59 before start and at 24:01 before start as seen in the clinic time. | The cutoff follows the documented time zone [pending OQ-2]. The time shown to the patient is consistent with the one used for the rule. |
| TC-CA-020 | Cutoff changes while the cancel page is open | P0. A1 starts in 24 h 05 min. | 1. Open the cancel confirmation at T - 24:05. 2. Wait until T - 23:55. 3. Confirm the cancellation. | The rule is evaluated when the cancellation is confirmed (server time), so the request is rejected [pending OQ-4]. The patient is not told the cancellation succeeded. A1 stays booked. |
| TC-CA-021 | Server time is used, not client time | P0. A1 starts in 10 h. Client device clock set back by 2 days. | Try to cancel A1 online. | Rejected. The cutoff is checked with server time. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-022 | Online cancel action for a late appointment is not offered or is blocked | P0. A1 starts in 5 h. | Open A1 in the portal. | The online cancel action is hidden or disabled, or it is rejected on use (UI behaviour per OQ-3). It is never executed. |
| TC-CA-023 | Late cancellation via direct API request | P0. A1 starts in 5 h. Access to the request layer. | Send the cancel request for A1 directly to the API. | The server rejects it with a client error (4xx, not 500). A1 stays booked. The rule is not enforced only in the UI. |
| TC-CA-024 | Cancel request with a tampered client value | P0. A1 starts in 5 h. | Modify the request to send a fake "now" or a fake start time. | The server ignores client-supplied times. The request is rejected. |
| TC-CA-025 | Cancel an appointment of another patient | Patients P1 and P2, each with an appointment. | As P1, send a cancel request for P2's appointment ID (even if outside the 24-hour window and inside it). | Rejected (403 or 404). P2's appointment is unchanged. |
| TC-CA-026 | Cancel while not logged in or with an expired session | A1 exists, starts in 5 days. Session expired. | Send the cancel request. | Rejected with an authentication error. A1 stays booked. |
| TC-CA-027 | Cancel an already cancelled appointment | A1 already cancelled online. | 1. Send the cancel request for A1 again (UI via stale page, or API). | No second cancellation, no error page, no duplicate record, no charge. Message per OQ-6. |
| TC-CA-028 | Double submission of the cancel action | P0. A1 starts in 3 days. | Click Confirm twice quickly. | One cancellation only. No error shown to the patient for the legitimate request and no duplicate notification (per OQ-9). |
| TC-CA-029 | Cancel an appointment with a non-existent ID | Logged in patient. | Send a cancel request with an ID that does not exist. | Rejected with a not-found error. No server error. |
| TC-CA-030 | Cancel an appointment that has already taken place | A1 start time is in the past, status completed. | Try to cancel online. | Rejected. Completed appointment is not changed. |
| TC-CA-031 | Declining the confirmation | P0. A1 starts in 3 days. | 1. Start the cancellation. 2. Decline or close the confirmation step. | A1 stays booked. Nothing is changed. (Whether there is a confirmation step is per OQ-3.) |
| TC-CA-032 | Network interruption during cancellation | P0. A1 starts in 3 days. | 1. Confirm the cancellation. 2. Cut the network before the response. 3. Reconnect and reload. | The appointment state is clear: either cancelled or still booked, never half-cancelled. The patient is not charged. |
| TC-CA-033 | Concurrent cancellation from two sessions | P0. A1 starts in 3 days. Two sessions for P1. | Confirm cancellation in both sessions at the same moment. | Exactly one cancellation is recorded. The other is handled without error or duplicate effects. |
| TC-CA-034 | Concurrent cancellation near the cutoff | P0. A1 starts in 24 h 00 min 10 s. | Submit the cancellation so it reaches the server about 10 s before and after the cutoff (automation). | Outcome is deterministic: allowed before the cutoff and rejected after. No state that is both cancelled and rejected. |

## Phone cancellation (late cancellations)

The requirement states only that later cancellations must be made by phone. Everything about how the phone process works is not defined (see OQ-5), so the cases below only verify what is stated and the interface between online and phone.

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-035 | Patient is told to use the phone for a late cancellation | P0. A1 starts in 5 h. | Try to cancel online. | The patient is informed that online cancellation is no longer possible and that the cancellation must be made by phone. Content of the message (phone number, opening hours) per OQ-3. |
| TC-CA-036 | Late cancellation by phone is possible | P0. A1 starts in 5 h. | A clinic staff member cancels A1 by phone on the patient's request. | The appointment is cancelled. Whether it is free of charge is not defined (per OQ-5). |
| TC-CA-037 | Appointment state after a phone cancellation | A1 cancelled by phone. | Check the portal. | A1 is shown as cancelled in the portal. State matches the phone cancellation (per OQ-6). |
| TC-CA-038 | Phone cancellation outside the 24-hour window | A1 starts in 5 days. | Cancel A1 by phone instead of online. | Not restricted by the requirement. Behaviour and fees per OQ-5. |
| TC-CA-039 | Patient with no phone number on the clinic side | P0. A1 starts in 5 h. | View the information shown after the online rejection. | The patient can find a way to reach the clinic (per OQ-3). The page does not dead-end. |

## Display and communication

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-040 | Deadline is visible to the patient | P0. A1 starts in 5 days. | Open A1 details and the cancel dialog. | If the product displays the deadline, it equals start time minus 24 hours in the displayed time zone. If nothing is displayed, record it (per OQ-3). |
| TC-CA-041 | Confirmation of cancellation | P0. A1 cancelled online. | Check the screen, the email and any SMS. | Whether confirmation is sent is not defined (per OQ-9). If sent, it states the right appointment and that no fee applies. |
| TC-CA-042 | Cancelled appointment in all views | A1 cancelled online. | Check the list, the calendar, reminders and the clinic-side schedule. | A1 is consistent everywhere. No reminder is sent for the cancelled appointment (per OQ-9). |
| TC-CA-043 | Accessibility and mobile | P0. | Walk the cancellation flow using keyboard only, a screen reader and a mobile viewport. | The flow is usable. The rejection message and the phone instruction are announced and readable (per OQ-10). |

## Open questions (requirement silent or ambiguous; behaviour not invented)

1. OQ-1: Is the cutoff inclusive or exclusive? Can a patient cancel online at exactly 24:00:00 before the start? "Up to 24 hours before" does not say. Affects TC-CA-010.
2. OQ-2: Which time zone defines the start time and the cutoff (clinic, patient, server)? How are daylight saving changes handled? Is "24 hours" elapsed time or 24 hours on the clock? Affects TC-CA-016, 018, 019.
3. OQ-3: What exactly does the patient see for a late cancellation: is the online action hidden, disabled or rejected after clicking? What is the message, does it contain the clinic phone number and opening hours, and in which languages? Is there a confirmation step before the online cancellation? Affects TC-CA-011, 022, 031, 035, 039, 040.
4. OQ-4: When is the 24-hour rule evaluated: when the page is opened, or when the cancellation is submitted? What happens if the cutoff passes while the patient is on the confirmation page? Affects TC-CA-020, 034.
5. OQ-5: How does the phone cancellation work: who may cancel (patient, staff on request), is identity checked, is it free of charge or is there a fee for late cancellations, and is there a limit (for example no cancellation after the start time or on the same day)? "Free of charge" is stated for the online case only. Affects TC-CA-036, 038.
6. OQ-6: What status does a cancelled appointment get, and is it kept in the history or removed? Can it be reactivated? What message is shown when cancelling something already cancelled? Affects TC-CA-005, 027, 037.
7. OQ-7: Is the freed slot released immediately for other patients? Is there a waiting list? Affects TC-CA-006.
8. OQ-8: What happens for an appointment that has already started or passed: no-show handling, fee, cancellation by phone? Affects TC-CA-015.
9. OQ-9: Is a confirmation (email, SMS, push) sent to the patient or to the clinic after cancellation? Are reminders cancelled? Is the action logged or audited? Affects TC-CA-028, 041, 042.
10. OQ-10: Are there accessibility, performance or browser/platform requirements (web, iOS, Android)? Affects TC-CA-043.
11. OQ-11: Does the rule apply to all appointment types, doctors, departments and channels (for example video consultations, first visits, procedures, group sessions), or are some excluded or have different periods?
12. OQ-12: Who may cancel online: the patient only, or also a representative or guardian (for example a parent for a child)? Can the clinic cancel on behalf of the patient?
13. OQ-13: What about appointments that were already paid or prepaid, or covered by insurance? "Free of charge" is stated, but whether a deposit or prepayment is refunded, and how fast, is not.
14. OQ-14: Is rescheduling in scope? Is changing the time of an appointment treated as a cancellation and subject to the same 24-hour rule?
15. OQ-15: Is there a limit on the number of cancellations per patient (for example repeated cancellations leading to restrictions)?
16. OQ-16: Is a cancellation reason required or optional?
17. OQ-17: Is the appointment start time a fixed time or can the clinic change it after booking? If the clinic moves the appointment, does the 24-hour period run from the new time?

## Coverage summary

- Positive: TC-CA-001 to TC-CA-007
- Boundary: TC-CA-008 to TC-CA-021 (TC-CA-010, 018, 019, 020 are pending open questions)
- Negative: TC-CA-022 to TC-CA-034
- Phone and late cancellation: TC-CA-035 to TC-CA-039 (outcomes mostly pending OQ-3 and OQ-5)
- Display and communication: TC-CA-040 to TC-CA-043
- Total: 43 test cases. Cases whose expected result depends on an open question are marked and should not be finalised until the question is answered.
