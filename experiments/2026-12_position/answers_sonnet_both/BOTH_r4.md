# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Let S = appointment start time. The cutoff is C = S minus 24:00:00.
- "Up to 24 hours before" is read as: online cancellation is allowed when the time remaining is 24 hours or more. Whether exactly 24:00:00 is inside or outside is NOT stated, so those cases are marked pending OQ-1.
- "Later cancellations must be made by phone" is read as: when less than 24 hours remain, online cancellation is not available. What the patient sees instead is NOT stated (OQ-5).
- Where the requirement is silent, the expected result says "per OQ-n". No fee amounts, messages, refund, notification or phone-flow behaviour are invented.
- Time-based tests need a controllable clock, or appointments created at known offsets from "now". The time zone used for the 24-hour comparison is an open question (OQ-2). Unless stated otherwise, patient, server and clinic are in the same time zone.

Common preconditions (P0): the patient has an account, is logged in, and has at least one booked appointment (status "booked") that belongs to them. The test clock is controllable.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-001 | Cancel online well before the cutoff | P0. Appointment at S = now + 7 days. | 1. Open "My appointments". 2. Select the appointment. 3. Choose Cancel. 4. Confirm (if a confirmation step exists, OQ-6). | The cancellation is accepted online. The appointment no longer appears as booked (status per OQ-7). No fee is charged ("free of charge"). |
| TC-CA-002 | Cancel online 48 hours before start | P0. S = now + 48 h. | Cancel online. | Accepted. No fee. |
| TC-CA-003 | Cancel online 24 hours and 1 minute before start | P0. S = now + 24:01. | Cancel online. | Accepted. No fee. |
| TC-CA-004 | Cancelled appointment is reflected everywhere the patient looks | P0. TC-CA-001 passed. | 1. Reload "My appointments". 2. Log out and in. 3. Check any other place the appointment is shown (calendar, confirmation page). | The appointment is shown as cancelled (or not shown) consistently. Exact display per OQ-7. |
| TC-CA-005 | Several appointments, cancel only one | P0. Two appointments, both more than 24 h away. | Cancel appointment A. | Only A is cancelled. B remains booked and unchanged. |
| TC-CA-006 | No charge for a free cancellation | P0. S = now + 3 days; the account has a payment method or a prepaid amount (if applicable). | Cancel online. Check the account, invoices and payment records. | No charge is created by the cancellation. Treatment of any prior payment or deposit per OQ-8. |

## Boundary (24-hour cutoff)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CB-001 | 24:01 before start (just before the cutoff) | P0. S = now + 24:01:00. | Cancel online. | Accepted, free of charge. |
| TC-CB-002 | 24:00:00 before start (exactly at the cutoff) | P0. Clock set so remaining time is exactly 24:00:00.000 at the moment of the request. | Cancel online. | Pending OQ-1 (is exactly 24 h inside the free window?). Result must be deterministic and repeatable. Do not mark pass or fail until OQ-1 is answered. |
| TC-CB-003 | 23:59:59 before start (one second after the cutoff) | P0. Remaining time 23:59:59. | Try to cancel online. | Online cancellation is not possible. The patient is not able to cancel free of charge online. What is shown (message, phone number) per OQ-5. |
| TC-CB-004 | 23:59 before start (one minute after the cutoff) | P0. Remaining time 23:59:00. | Try to cancel online. | Online cancellation is not possible (later cancellations must be made by phone). Appointment remains booked. |
| TC-CB-005 | 12 hours before start | P0. S = now + 12 h. | Try to cancel online. | Not possible online. Appointment remains booked. |
| TC-CB-006 | 1 minute before start | P0. S = now + 1 min. | Try to cancel online. | Not possible online. Appointment remains booked. |
| TC-CB-007 | Appointment start time is now or in the past | P0. S = now, and a second one with S = now minus 1 h (if the status still permits). | Try to cancel online. | Not possible online. Anything beyond that (for example no-show handling) per OQ-9. |
| TC-CB-008 | Time passes the cutoff while the cancel page is open | P0. S = now + 24:05. Patient opens the cancel confirmation at 24:05 remaining. | 1. Wait or advance the clock 10 minutes (remaining 23:55). 2. Confirm the cancellation. | The decision is made on the time of the confirmation request, not of the page load: the cancellation is rejected and the appointment stays booked. The patient is informed (wording per OQ-5). The system must not accept the cancellation as free based on a stale page. |
| TC-CB-009 | Cutoff measured to the minute or the second | P0. S = 10:00:30 (if seconds are allowed in start times), request at 10:00:00 the previous day (remaining 24:00:30), then at 10:00:31 (remaining 23:59:59). | Try to cancel online in each case. | First accepted. Second rejected. Precision of the comparison per OQ-3. |
| TC-CB-010 | Appointment starting just after midnight | P0. S = 00:05 on day D+1; request at 00:04 on day D (remaining 24:01), then at 00:06 on day D (remaining 23:59). | Try to cancel online in each case. | Accepted at 24:01 remaining. Rejected at 23:59 remaining. The rule is based on elapsed time, not on calendar days. |
| TC-CB-011 | Daylight saving time change between request and appointment | P0. Time zone with DST. S is 24 h 30 min of wall-clock time after the request, but the DST change falls in between (so real elapsed time is 23:30 or 25:30). | Try to cancel online. | Pending OQ-4: "24 hours" as elapsed time or as wall-clock time. Result must follow the documented rule. |
| TC-CB-012 | Time zone difference between patient and clinic | P0. Patient device time zone differs from the clinic time zone by several hours. S just over 24 h away in clinic time, but less than 24 h away if the wrong zone is used. | Try to cancel online. | Pending OQ-2. Result must be based on the defined reference time zone and be the same regardless of the patient's device time zone. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CN-001 | Late cancellation is not available online (UI) | P0. S = now + 5 h. | 1. Open the appointment details. 2. Look for the Cancel option. | Online cancellation cannot be completed. Whether the button is hidden, disabled, or shown with a message is per OQ-5. |
| TC-CN-002 | Late cancellation attempted directly through the API or a saved URL | P0. S = now + 5 h. | Send the cancel request directly (API call, or a cancel URL kept from an earlier page load) without using the UI. | The server rejects the request with a client error (not 500). The appointment stays booked. The 24-hour rule is enforced server-side, not only in the UI. |
| TC-CN-003 | Tampered client time | P0. S = now + 5 h. Set the patient device clock back by 2 days. | Try to cancel online. | Rejected. The rule uses server time, not device time. |
| TC-CN-004 | Late cancellation does not create a partial state | P0. S = now + 5 h. | Attempt the online cancel and check appointment status, slot availability, account balance and any notifications. | Nothing changes: appointment still booked, slot still held, no fee, no cancelled status. |
| TC-CN-005 | Patient cannot cancel another patient's appointment | P0. Patient A and B each have an appointment more than 24 h away. | As patient A, send a cancel request for B's appointment (change the appointment ID). | Rejected (403 or 404). B's appointment unchanged. |
| TC-CN-006 | Cancel while not logged in or with an expired session | Session expired. S = now + 3 days. | Try to cancel (stale page or direct request). | Rejected, login required. The appointment is unchanged. |
| TC-CN-007 | Cancel an already cancelled appointment | P0. Appointment cancelled earlier (TC-CA-001). | Send the cancel request again (stale page, double click, API). | No second cancellation effect, no error page, no duplicate fee or duplicate message. Exact response per OQ-7. |
| TC-CN-008 | Double click or repeated submit on Cancel | P0. S = now + 3 days. | Click Confirm twice quickly. | One cancellation only. No duplicate side effects. |
| TC-CN-009 | Concurrent cancellation from two sessions | P0. S = now + 3 days. Two sessions of the same patient. | Confirm the cancellation in both at the same time. | One succeeds. The other is handled gracefully (already cancelled). No error page or inconsistent state. |
| TC-CN-010 | Cancellation of an appointment that was rescheduled or changed by the clinic | P0. The clinic moves the appointment so that S is now more than 24 h (and, in a second case, less than 24 h) away. | Try to cancel online in each case. | The rule is applied to the current start time, not the original one. (Whether rescheduling is in scope per OQ-10.) |
| TC-CN-011 | Phone-only message does not leak other data | P0. S = now + 5 h. | Open the appointment details and read what is shown for late cancellation. | If contact details are shown, they are only those of the clinic. No data of other patients. (Content per OQ-5.) |
| TC-CN-012 | Network failure during the cancel request | P0. S = now + 3 days. Network can be cut. | 1. Confirm the cancellation. 2. Cut the network mid-request. 3. Reconnect and reload. | The patient sees either a clear error or the correct final status. The appointment is not left in an inconsistent state. A retry works and does not create a duplicate effect. |

## Open questions (behaviour not stated by the requirement, not assumed above)

1. **OQ-1, exact cutoff:** At exactly 24:00:00 before the start, is online cancellation still allowed ("up to 24 hours before" suggests yes) or not? Is the comparison "at least 24 h" or "more than 24 h"?
2. **OQ-2, time zone:** Which time zone defines the start time and the comparison: the clinic's, the patient's current one, or the server's (UTC)?
3. **OQ-3, precision:** Is the comparison made to the second or to the minute? Are appointment start times always on full minutes?
4. **OQ-4, DST:** Is "24 hours" 24 hours of elapsed time, or the same wall-clock time on the previous day? How are DST change days treated?
5. **OQ-5, late cancellation experience:** What does the patient see when less than 24 hours remain: no Cancel button, a disabled button, or a message with the phone number? What is the exact wording and languages? Are the clinic phone number and opening hours shown?
6. **OQ-6, confirmation and reason:** Is there a confirmation step or a reason field when cancelling? Is a reason mandatory?
7. **OQ-7, resulting status and visibility:** What is the status of a cancelled appointment (cancelled, deleted)? Does it stay visible in the history? Can it be restored or re-booked by the patient?
8. **OQ-8, payments:** "Free of charge" is stated, but is anything charged for later cancellations (by phone)? Are deposits or prepayments refunded on a free cancellation, and how fast?
9. **OQ-9, after the start time:** Can the patient cancel at all after the appointment has started or passed (phone, no-show treatment)? Is there any consequence such as a no-show fee or a restriction on future bookings?
10. **OQ-10, changes to the appointment:** Is rescheduling an online option, and does the same 24-hour rule apply? Is the cutoff recalculated when the clinic changes the start time?
11. **OQ-11, phone cancellations:** Is the phone cancellation free or chargeable? Who is allowed to perform it (reception only, or any staff)? Must the 24-hour rule be applied again by the person on the phone?
12. **OQ-12, who can cancel:** Can a parent, guardian, caregiver or proxy cancel for a patient? Can the clinic or the doctor cancel, and does the rule apply to them? Do guest bookings without an account have an online cancel option?
13. **OQ-13, appointment types:** Does the rule apply to all appointment types (first visit, follow-up, telehealth, procedures, group sessions) and all clinics or doctors, or can some have different windows?
14. **OQ-14, notifications:** Is a confirmation sent to the patient (email, SMS, push) after cancelling? Is the clinic or doctor notified? Is the freed slot made available to other patients immediately?
15. **OQ-15, multiple appointments:** Can several appointments be cancelled at once (bulk cancel)? Is the cutoff then applied per appointment?
16. **OQ-16, limits and abuse:** Is there a limit on the number of cancellations per patient or period? Any consequence for repeated cancellations?
17. **OQ-17, audit:** Must cancellations (and rejected late attempts) be logged, with time and channel?
18. **OQ-18, channels and non-functional:** Does the rule apply on web, mobile app and API alike? Are there accessibility (keyboard, screen reader) or response-time expectations for the cancel flow?

## Coverage summary

- Positive: TC-CA-001 to TC-CA-006
- Boundary: TC-CB-001 to TC-CB-012 (TC-CB-002, TC-CB-009, TC-CB-011 and TC-CB-012 depend on OQ-1 to OQ-4)
- Negative: TC-CN-001 to TC-CN-012
- Cases whose expected result depends on an open question: TC-CA-004, TC-CA-006, TC-CB-002, TC-CB-003, TC-CB-007, TC-CB-009, TC-CB-011, TC-CB-012, TC-CN-001, TC-CN-007, TC-CN-010, TC-CN-011. They should be finalised once the questions are answered.
