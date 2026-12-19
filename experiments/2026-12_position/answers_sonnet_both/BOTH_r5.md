# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- "Up to 24 hours before its start time" is read as: the cancellation moment is at or before (start time minus 24:00:00). Whether exactly 24:00:00 is inside the window is not stated and is covered by OQ-1; the case at the exact boundary is marked pending.
- "Later cancellations must be made by phone" is read as: online cancellation is not available inside the last 24 hours. What the patient sees, and what happens by phone, is not defined (OQ-5, OQ-6).
- The requirement says nothing about cost beyond "free of charge" for online cancellation. No fee, penalty or refund behaviour is assumed anywhere (OQ-4).
- Exact UI wording, button labels, messages and emails are not defined. Expected results say "a message is shown" and the text is an open question (OQ-9).
- Time-based tests need a controllable clock (or appointments created at a known offset from "now"). Times below are expressed relative to the appointment start S.

## Common preconditions (P0)

- Patient P1 has an account, is logged in, and has an appointment A1 with status "booked/active" that belongs to P1.
- Patient P2 is a second account, used for isolation tests.
- Server time is the reference clock unless stated otherwise (OQ-2).

## 1. Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Cancel online well before the window closes (several days ahead) | P0. A1 starts in 5 days. | 1. Open "My appointments". 2. Select A1. 3. Choose Cancel online. 4. Confirm (if a confirmation step exists). | Cancellation succeeds online. A1 is no longer active (status per OQ-8). No fee is charged. |
| TC-CAN-002 | Cancel online 48 hours before start | P0. Now = S - 48:00. | Cancel A1 online. | Cancellation succeeds. No fee. |
| TC-CAN-003 | Cancel online 25 hours before start | P0. Now = S - 25:00. | Cancel A1 online. | Cancellation succeeds. No fee. |
| TC-CAN-004 | Cancel online 24 hours and 1 minute before start | P0. Now = S - 24:01. | Cancel A1 online. | Cancellation succeeds. No fee. |
| TC-CAN-005 | Cancelled appointment no longer shown as active | P0. TC-CAN-001 passed. | 1. Reload "My appointments". 2. Log out, log in, check again. | A1 is not listed as an upcoming active appointment (whether it appears as "cancelled" is OQ-8). State persists after reload and re-login. |
| TC-CAN-006 | Cancelling one appointment does not affect others | P0. P1 has A1 and A2 (both more than 24 h ahead). | Cancel A1 online. | A1 cancelled. A2 remains active and unchanged. |
| TC-CAN-007 | Charge check: no fee on in-window cancellation | P0. Appointment A1 with a known price or deposit, if any exists (OQ-4). Now = S - 3 days. | Cancel A1 online. Check billing/payment records. | No cancellation fee is created. Whether a prepaid amount is refunded is pending OQ-4. |
| TC-CAN-008 | Cancel from different clients | P0. A1 more than 24 h ahead. | Repeat TC-CAN-001 on each supported client (web desktop, mobile web, app if it exists). | Same result on every client. |

## 2. Boundary (24-hour limit)

Let S be the appointment start time and C the moment the patient submits the cancellation.

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-009 | C = S - 24:01 (one minute before the limit) | P0 | Submit cancellation at S - 24:01. | Accepted, free of charge. |
| TC-CAN-010 | C = S - 24:00:01 (one second before the limit) | P0. Clock controllable to the second. | Submit at S - 24:00:01. | Accepted, free of charge. |
| TC-CAN-011 | C = S - 24:00:00 exactly | P0. Clock controllable to the second. | Submit at exactly S - 24:00:00. | Pending OQ-1 (is the boundary inclusive?). Result must be deterministic and repeatable. Do not mark pass or fail until clarified. |
| TC-CAN-012 | C = S - 23:59:59 (one second after the limit) | P0. | Try to cancel online at S - 23:59:59. | Online cancellation is not possible (rejected or not offered). Appointment stays active. |
| TC-CAN-013 | C = S - 23:59 (one minute after the limit) | P0. | Try to cancel online. | Online cancellation is not possible. Appointment stays active. |
| TC-CAN-014 | Cancel at S - 12:00 | P0. | Try to cancel online. | Not possible online. Appointment stays active. |
| TC-CAN-015 | Cancel at S - 1 minute | P0. | Try to cancel online. | Not possible online. Appointment stays active. |
| TC-CAN-016 | Cancel after the start time (appointment in progress or just started) | P0. Now = S + 5 min. | Try to cancel online. | Not possible online. Behaviour of no-show or phone handling is pending OQ-7. |
| TC-CAN-017 | Cancel long after the start (past appointment) | P1 has a past appointment (S - 2 days). | Open the appointment and look for a cancel option. | Cancellation is not offered or is rejected. No state change. |
| TC-CAN-018 | Window closes while the confirmation dialog is open | P0. Now = S - 24:02. | 1. Click Cancel and keep the confirmation dialog open. 2. Wait until S - 23:59. 3. Confirm. | Result is deterministic: the system decides by the time of the final submit or of the first click (pending OQ-3). It must not leave a half-cancelled state or charge a fee. |
| TC-CAN-019 | Window closes while the page is stale | P0. "My appointments" page loaded at S - 25:00 and left open. | 1. At S - 23:00, click Cancel on the stale page. | Server re-checks the time and rejects the cancellation. The stale page does not bypass the rule. |
| TC-CAN-020 | Time zone: patient and server in different zones | P0. Patient device is in a time zone different from the server or clinic. Appointment at a known local time at the clinic. | Cancel near the 24-hour mark, measured against the clinic time. | The 24-hour calculation uses the zone defined in OQ-2. Result is identical regardless of the patient's device zone, once defined. |
| TC-CAN-021 | DST change inside the 24-hour window | P0. Appointment starts the day after a DST change, so "24 hours before" falls across the change. | Cancel at 24h elapsed real time before S and at 24h on the local wall clock. | Pending OQ-2. The rule must use one consistent definition (elapsed hours vs wall-clock). Record the actual result. |
| TC-CAN-022 | Appointment at midnight or just after | P0. S = 00:05 on day D. | Cancel at 00:04 on day D-1 and at 00:06 on day D-1. | First accepted (more than 24 h before), second rejected online. Date change is not mistaken for 24 hours. |
| TC-CAN-023 | Client clock manipulated | P0. Patient device clock set 2 days back; real time = S - 10:00. | Try to cancel online. | Rejected. Server time decides, not the client clock. |

## 3. Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-024 | Online cancellation inside the last 24 hours is blocked | P0. Now = S - 10:00. | 1. Open A1. 2. Look for a cancel option or try to cancel. | Online cancellation is not completed. A message tells the patient that the cancellation must be made by phone (exact wording and whether it shows a phone number: OQ-5, OQ-9). A1 stays active. |
| TC-CAN-025 | Direct API call to cancel inside the last 24 hours | P0. Now = S - 10:00. Authenticated API client. | Send the cancel request for A1 directly, bypassing the UI. | Server rejects with a 4xx error. A1 stays active. The rule is not enforced only in the UI. |
| TC-CAN-026 | Cancel button hidden vs visible in the UI after the limit | P0. Now = S - 10:00. | Open the appointment details. | The UI does not let the patient cancel online. Whether the button is hidden or disabled is pending OQ-5. |
| TC-CAN-027 | Cancel another patient's appointment | P0. P2 has appointment A2. | Logged in as P1, send a cancel request for A2 (change the ID in URL or API). | Rejected (403 or 404). A2 unchanged. |
| TC-CAN-028 | Cancel without being logged in | Session expired or logged out. | Send the cancel request for A1. | Rejected (login required, 401/403). A1 unchanged. |
| TC-CAN-029 | Cancel an appointment that is already cancelled | P0. A1 already cancelled. | Send the cancel request for A1 again. | No second cancellation, no duplicate fee, no server error. Message per OQ-8/OQ-9. |
| TC-CAN-030 | Non-existent appointment ID | P0. | Send cancel for a non-existent ID, a negative number, a string, and an SQL/script string. | Rejected with a client error, not a 500. No data of other appointments is exposed. |
| TC-CAN-031 | Double click on Confirm | P0. A1 more than 24 h ahead. | Click Confirm twice quickly. | A1 is cancelled once. No duplicate cancellation record, no duplicate email, no error shown for a legitimate action. |
| TC-CAN-032 | Concurrent cancellations from two sessions | P0. P1 logged in on two devices. | Cancel A1 from both devices at the same time. | Exactly one cancellation is processed. The second request gets a defined "already cancelled" response. No inconsistent state. |
| TC-CAN-033 | Network failure during cancellation | P0. A1 more than 24 h ahead. Network can be cut. | 1. Click Confirm. 2. Disconnect the network before the response arrives. 3. Reconnect and check A1. | The patient sees an error or can retry. A1 is either cleanly cancelled or cleanly active, never half-done. No fee. |
| TC-CAN-034 | Cancel an appointment that is not in an active state (for example completed or rescheduled) | P1 has an appointment with another status. | Try to cancel it. | Not cancellable. State unchanged. Which statuses exist is pending OQ-8. |
| TC-CAN-035 | Cancellation with a stale appointment (changed by the clinic) | P0. The clinic moves A1 from S to S + 3 days after the page was loaded. | Cancel on the stale page. | The server uses the current start time for the 24-hour check. The result is consistent with the current start time. |

## 4. Consistency and side effects (only what can be checked without inventing behaviour)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-036 | Cancelled state visible to the clinic side | P0. TC-CAN-001 done. | Check the clinic or staff view for A1. | A1 is shown as cancelled (or removed) in the same way as other cancellations. Details pending OQ-8. |
| TC-CAN-037 | Time slot becomes bookable again | P0. A1 cancelled. | Another patient searches for the slot of A1. | Pending OQ-10 (the requirement does not say the slot is released). Record the actual behaviour. |
| TC-CAN-038 | Confirmation of cancellation | P0. TC-CAN-001 done. | Check the screen, email and SMS. | Pending OQ-9. The requirement does not require a confirmation. If one is sent, it must show the correct appointment and be sent once. |
| TC-CAN-039 | Cancellation event logged | P0. | Cancel A1 and check the audit log. | Pending OQ-11. If logging exists, it has the right user, appointment and time. |
| TC-CAN-040 | Display of the 24-hour rule to the patient | P0. | Open the appointment details and the cancellation dialog. | Pending OQ-5. If the rule is displayed, the text must match the requirement (24 hours, online vs phone). |
| TC-CAN-041 | Accessibility and mobile | P0. | Cancel A1 with keyboard only, a screen reader, and on a mobile viewport. | The flow is usable and errors (including the "call us" message) are announced. |

## 5. Open questions (the requirement is silent; no behaviour was assumed)

1. **OQ-1, exact boundary.** Is a cancellation at exactly 24:00:00 before the start allowed online ("up to 24 hours" inclusive) or not? What time precision is used (minutes or seconds)? Affects TC-CAN-009 to 013.
2. **OQ-2, time zone and DST.** Which clock and zone measure the 24 hours: server, clinic location, or patient's device? Is "24 hours" elapsed time or the same wall-clock time on the previous day (relevant on DST change days)? Affects TC-CAN-020, 021, 022, 023.
3. **OQ-3, moment of decision.** Is the 24-hour check made when the patient opens the cancel dialog, or when the cancellation is submitted? Affects TC-CAN-018, 019.
4. **OQ-4, "free of charge".** Is there any fee for cancellations inside the 24 hours (by phone or at all)? Are fees, deposits or prepayments part of the product? If a prepayment exists, is it refunded on a free cancellation? The requirement only says online cancellation is free up to 24 hours, not what happens later.
5. **OQ-5, what the patient sees inside the last 24 hours.** Is the cancel button hidden, disabled, or shown with a message? Is a phone number shown? Is the rule explained anywhere in the UI?
6. **OQ-6, phone cancellation.** Is phone cancellation in scope of this system (who records it, can it be done at any time, any limits)? Does the same 24-hour limit or different rules apply to it?
7. **OQ-7, no-show and after start.** What happens when a patient does not attend or cancels after the start time? Is that treated as a late cancellation or a no-show, with any consequence?
8. **OQ-8, appointment statuses.** Which statuses exist (booked, confirmed, completed, rescheduled, cancelled) and which can be cancelled? Is a cancelled appointment kept in the history as "cancelled"? What is the response to cancelling it twice?
9. **OQ-9, messages and notifications.** What are the exact messages for success, for "too late, please call", and for errors? Is a confirmation sent (screen, email, SMS), in which languages, and to whom?
10. **OQ-10, slot release and waiting list.** Is the slot released for other patients after cancellation? Is a waiting list notified?
11. **OQ-11, audit and data.** Is a cancellation reason requested or stored? Are cancellations logged for audit?
12. **OQ-12, who may cancel.** Only the patient, or also a legal guardian or a proxy booking for a minor or dependant? Can a clinic staff member cancel online on behalf of a patient and does the 24-hour rule apply to them?
13. **OQ-13, scope of appointments.** Does the rule apply to all appointment types (first visit, follow-up, video, treatment, procedures with different rules), all clinics and all doctors, or can some be exempt?
14. **OQ-14, recurring and multi-part appointments.** Can a series or a multi-slot booking be cancelled as a whole or one by one? Is the 24-hour limit measured from the first occurrence or each one?
15. **OQ-15, rescheduling.** Is rescheduling online covered by the same rule? The requirement mentions cancellation only.
16. **OQ-16, repeat or abuse.** Is there a limit on the number of cancellations per patient or a rate limit?
17. **OQ-17, non-functional.** Expected response time for the cancellation and availability expectations are not stated.

## Coverage summary

- Positive: TC-CAN-001 to 008
- Boundary: TC-CAN-009 to 023 (TC-CAN-011, 018, 020, 021 depend on open questions)
- Negative: TC-CAN-024 to 035
- Consistency and side effects: TC-CAN-036 to 041 (most are pending OQ-8 to OQ-11)
- Cases whose expected result cannot be fixed until a question is answered: TC-CAN-007 (OQ-4), 011 (OQ-1), 016 (OQ-7), 018 (OQ-3), 020 and 021 (OQ-2), 026 (OQ-5), 034 (OQ-8), 037 to 040 (OQ-5, 9, 10, 11)
