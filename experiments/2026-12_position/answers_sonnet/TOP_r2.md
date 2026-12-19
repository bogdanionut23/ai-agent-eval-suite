# Test cases: Online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- "Up to 24 hours before its start time" means the online cancel option is available while the remaining time to the start is 24:00 or more. Behaviour at exactly 24:00:00 is NOT stated, so those cases are marked pending OQ-1.
- Online cancellation is free of charge. What happens to cancellations made by phone inside 24 hours (fee or no fee) is not stated (OQ-4).
- Wording of messages, the phone number shown, and the post-cancellation flow are not specified. Expected results say "a message is shown" and the text is an open question.
- T = appointment start time. "Remaining time" = T minus the current server time.
- Test data: patient P1 (logged in) with booked appointments at various offsets from now. Time-based cases need a controllable clock or the ability to create appointments at exact offsets.
- Common preconditions (P0): P1 is registered, logged in, and on the "My appointments" page. P1 owns the appointment under test.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-001 | Cancel online well before the cutoff | P0. Appointment starts in 7 days. | 1. Open the appointment. 2. Choose Cancel. 3. Confirm (if a confirmation step exists). | The appointment is cancelled. It no longer appears as active. No charge is made. |
| TC-CA-002 | Cancel online 48 hours before | P0. Appointment starts in 48 h. | Same as TC-CA-001. | Cancelled online, no charge. |
| TC-CA-003 | Cancel online just above the cutoff (24 h 01 min) | P0. Remaining time is 24:01. | Cancel online. | Cancelled, no charge. |
| TC-CA-004 | Cancelled slot status | P0. TC-CA-001 passed. | 1. Reopen the appointment list. 2. Open the cancelled appointment. | The appointment is shown as cancelled (or removed from the active list, see OQ-8). It cannot be cancelled a second time. |
| TC-CA-005 | Cancel one of several appointments | P0. P1 has appointments A and B, both more than 24 h away. | Cancel A online. | Only A is cancelled. B is unchanged. |
| TC-CA-006 | Free of charge confirmed in records | P0. Paid or prepaid appointment, if payment exists (OQ-4). | 1. Cancel online at more than 24 h. 2. Check the invoice, the payment record and the account balance. | No cancellation fee is created. Refund of any prepayment per OQ-5. |

## Boundary (24-hour cutoff)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-010 | 24 h 01 min before start | P0. Remaining time 24:01. | Try to cancel online. | Online cancellation is available and succeeds. |
| TC-CA-011 | Exactly 24 h 00 min 00 s before start | P0. Remaining time exactly 24:00:00 (use a controlled clock). | Try to cancel online. | Pending OQ-1 (inclusive or exclusive). "Up to 24 hours" suggests allowed, but this is not confirmed. Record the actual result; it must be deterministic. |
| TC-CA-012 | 23 h 59 min 59 s before start | P0. Remaining time 23:59:59. | Try to cancel online. | Online cancellation is not available. The user is told to cancel by phone (see OQ-3 for the text). The appointment stays active. |
| TC-CA-013 | 23 h 59 min before start | P0. Remaining time 23:59. | Try to cancel online. | Same as TC-CA-012. |
| TC-CA-014 | 12 hours before start | P0. Remaining time 12:00. | Try to cancel online. | Not available online. Phone instruction shown. |
| TC-CA-015 | 1 minute before start | P0. Remaining time 0:01. | Try to cancel online. | Not available online. |
| TC-CA-016 | At exactly the start time | P0. Remaining time 0:00. | Try to cancel online. | Not available online. Behaviour of phone cancellation at this point: OQ-6. |
| TC-CA-017 | After the start time (appointment in the past) | P0. Appointment started 10 min ago. | Try to cancel online. | Not available. No state change. Whether it counts as "later cancellation by phone" or as a no-show is OQ-6. |
| TC-CA-018 | Cutoff crossed while the page is open | P0. Remaining time 24:05. Appointment page open and the Cancel button visible. | 1. Wait until remaining time is 23:55 without reloading. 2. Click Cancel and confirm. | The server rejects the cancellation (cutoff checked at submit time, not at page load). The user sees an error and the phone instruction. The appointment stays active. Pending OQ-2 (which moment counts: opening or submitting). |
| TC-CA-019 | Cancel started before the cutoff, confirmed after it | P0. Remaining time 24:02. Cancel dialog opened. | 1. Wait until remaining time is 23:58. 2. Confirm the cancel. | Result per OQ-2. Must be consistent: no state where the appointment is cancelled but shown as active, or the reverse. |
| TC-CA-020 | Cutoff and time zone | Patient's device time zone differs from the clinic's. Appointment 24 h 30 min away in absolute time. | 1. Open the page from the patient's time zone. 2. Cancel online. 3. Repeat at 23 h 30 min. | The 24-hour calculation uses absolute elapsed time against the defined reference zone (OQ-7). Same result regardless of the device time zone. |
| TC-CA-021 | Cutoff across a daylight-saving change | Appointment start time and the current time are on different sides of a DST change; wall-clock difference is 24 h but real elapsed time is 23 h or 25 h. | Try to cancel online. | Pending OQ-7. Elapsed real time vs wall-clock time must be defined and applied consistently. |
| TC-CA-022 | Appointment right after midnight | Appointment at 00:15 tomorrow; now is 00:10 today (24 h 05 min before). | Cancel online. | Allowed. Day boundaries do not matter; only the 24-hour difference counts. |
| TC-CA-023 | Appointment that was rescheduled | P0. Appointment moved from 3 days away to 10 hours away. | Try to cancel online. | Rule uses the current (new) start time. Online cancellation not available. Pending OQ-9 for whether rescheduling is allowed and which time counts. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-030 | Online cancel UI inside 24 h | P0. Remaining time 10 h. | Open the appointment. | The online Cancel option is hidden or disabled. A clear indication that cancellation must be done by phone is shown (wording and phone number: OQ-3). |
| TC-CA-031 | Direct API call after cutoff | P0. Remaining time 10 h. A way to call the cancel endpoint directly. | Send the cancel request for the appointment, bypassing the UI. | Server rejects it (4xx) with a clear reason. The appointment stays active. The rule is enforced server-side, not only in the UI. |
| TC-CA-032 | Tampered client clock | P0. Remaining time 10 h. Device clock set back by 2 days. | Try to cancel online. | Rejected. Server time is used, not client time. |
| TC-CA-033 | Cancel another patient's appointment | P1 and P2 exist. Appointment belongs to P2, more than 24 h away. | As P1, call the cancel endpoint with P2's appointment ID (change the ID in the URL or request). | Rejected (403 or 404). P2's appointment unchanged. |
| TC-CA-034 | Unauthenticated cancel | Session expired or logged out. | Try to cancel (stale page or direct call). | Refused (login required or 401/403). Nothing is cancelled. |
| TC-CA-035 | Cancel an already cancelled appointment | P0. Appointment cancelled earlier. | Send the cancel request again (double submit or replay). | No second cancellation, no error page, no duplicate notification or fee. The state stays "cancelled". |
| TC-CA-036 | Double click on Confirm | P0. Appointment 3 days away. | Click Confirm twice quickly. | One cancellation only. No error shown for the legitimate first action. |
| TC-CA-037 | Cancel a non-existent appointment ID | P0. | Call the cancel endpoint with an unknown ID, a negative number and a non-numeric value. | Rejected with a validation or not-found error. No server error (5xx). |
| TC-CA-038 | Abort the confirmation | P0. Appointment 3 days away. | 1. Click Cancel. 2. Dismiss the confirmation dialog. | Nothing changes. The appointment is still active. |
| TC-CA-039 | Failure during cancellation | P0. Simulate a server error or dropped connection at submit. | Cancel online. | A clear error is shown. The appointment is not left half-cancelled. Retry possible. |
| TC-CA-040 | Cancel an appointment already used or in another state | Appointment status is completed, no-show, or already in progress (if such states exist). | Try to cancel online. | Not possible. The behaviour must be defined (OQ-8). |
| TC-CA-041 | Injection in request parameters | P0. | Send the cancel request with `' OR 1=1 --` or a script string in the appointment ID or any free-text reason field. | Rejected or safely handled. No other appointment is cancelled. No script runs. |

## Phone cancellation (the requirement states only that later cancellations "must be made by phone")

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-050 | Phone cancellation inside 24 h is possible | P0. Remaining time 10 h. Clinic phone line open. | Call the clinic and ask to cancel. | The staff member can cancel the appointment. The status in the patient's online view updates (timing: OQ-8). |
| TC-CA-051 | Phone cancellation at more than 24 h | P0. Remaining time 3 days. | Call and ask to cancel. | The requirement does not say whether phone cancellation is allowed outside the cutoff. Record the actual behaviour (OQ-10). |
| TC-CA-052 | Information about the phone option is shown | P0. Remaining time 10 h. | Open the appointment. | The patient sees how to cancel by phone (number, hours, OQ-3). |
| TC-CA-053 | Phone cancellation when the clinic is closed | P0. Remaining time 10 h, and it is outside phone opening hours. | Check what the patient can do. | Pending OQ-11. Requirement says cancellation "must" be by phone but defines no alternative when nobody answers. |
| TC-CA-054 | Charge for late (phone) cancellation | P0. Remaining time 10 h. | Cancel by phone. Check the invoice and the payment record. | Pending OQ-4. "Free of charge" is stated only for online cancellation up to 24 h; whether a fee applies after that is not specified. |

## Notifications and side effects

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-060 | Confirmation after cancellation | P0. Appointment 3 days away. | Cancel online. | The patient gets a confirmation on screen. Email or SMS confirmation: pending OQ-12. |
| TC-CA-061 | The slot becomes available again | P0. Appointment 3 days away. | 1. Cancel online. 2. As another patient, search for that slot. | Pending OQ-13 (is the slot released?). If yes, it appears as bookable exactly once. |
| TC-CA-062 | Practitioner or clinic notified | P0. | Cancel online. | Pending OQ-12. Check the clinic's schedule view is consistent with the cancellation. |
| TC-CA-063 | Recurring or linked appointments | Appointment is part of a series, if series exist. | Cancel one online. | Pending OQ-14. Whether one or all occurrences are cancelled. |

## Open questions (behaviour not defined by the requirement; not assumed above)

1. OQ-1: Is the cutoff inclusive? At exactly 24:00:00 before the start, can the patient still cancel online? ("Up to 24 hours" is ambiguous at the exact limit.) What is the time precision (seconds, minutes)?
2. OQ-2: Which moment counts: when the patient opens the cancel page, when they click Cancel, or when they confirm? What if the cutoff passes while the page or the dialog is open?
3. OQ-3: What exactly does the patient see after the cutoff: hidden or disabled button, message text, phone number, opening hours? In which languages?
4. OQ-4: "Free of charge" implies a fee may exist in other cases. Is there a fee for late cancellation (by phone or no-show)? Does the fee depend on the appointment type or on the patient?
5. OQ-5: If the appointment was paid or a deposit was taken, is it refunded fully and when? Does insurance billing or a pre-authorisation need to be reversed?
6. OQ-6: What happens at or after the start time: can the clinic cancel by phone, or is it a no-show? Is "later" limited by a lower bound?
7. OQ-7: Which time zone and clock define the 24 hours (server, clinic location, patient)? How are daylight-saving changes handled: elapsed real time or wall-clock time?
8. OQ-8: What status does a cancelled appointment get, and is it still visible to the patient? How fast does a phone cancellation appear in the online view? Which other statuses (completed, no-show, in progress, checked in) block cancellation?
9. OQ-9: Can an appointment be rescheduled online? Does the 24-hour rule apply to rescheduling, and which start time counts after a change?
10. OQ-10: Is phone cancellation also allowed earlier than 24 h, or only for later cancellations? Is the clinic free to refuse a phone cancellation?
11. OQ-11: What happens if the patient cannot reach the clinic by phone (closed, busy, out-of-hours)? Is there another channel, such as email, chat or an after-hours service?
12. OQ-12: Who is notified on cancellation (patient, practitioner, clinic) and through which channel? Is the cancellation logged or audited, including who cancelled and how (online or phone)?
13. OQ-13: Is the freed slot offered to other patients, or to a waiting list, immediately?
14. OQ-14: Do recurring series, group appointments, or appointments for dependents (child, relative booked by a guardian) follow the same rule? Who may cancel on behalf of whom?
15. OQ-15: Do special appointment types (surgery, telehealth, vaccination campaigns, first visit) have a different cancellation period?
16. OQ-16: Is a reason for cancellation required or optional? Is there a confirmation step?
17. OQ-17: Does the rule apply to all channels (web, mobile app, patient portal, API partners, kiosk)? Do the other channels show the same state?
18. OQ-18: Are there non-functional expectations (response time, concurrency when many patients cancel at once, accessibility of the cancel flow)?

## Coverage summary

- Positive: TC-CA-001 to 006
- Boundary: TC-CA-010 to 023 (TC-CA-011, 018, 019, 021 and 023 pending open questions)
- Negative: TC-CA-030 to 041
- Phone: TC-CA-050 to 054 (051, 053, 054 pending open questions)
- Side effects: TC-CA-060 to 063 (all pending open questions)
