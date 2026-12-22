# Test cases: online cancellation of a patient appointment (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (literal reading only, nothing invented)

- "Up to 24 hours before its start time" is read as: an online cancellation is accepted while the time remaining before the appointment start is 24 hours or more. Whether exactly 24:00:00 counts as inside is OQ-1; the case is marked [OQ-1].
- "Free of charge" is tested only for an online cancellation inside the window: no cancellation fee is charged. Anything about money outside that case is OQ-3.
- The requirement does not say what the patient sees, what the error text is, or how a phone cancellation is handled. No wording or channel is assumed; those points are open questions.
- Test data: patient P1 (active account, logged in) with appointments A1, A2 and so on. "T-24h" means 24 hours before the appointment start time S of that appointment. Patient and clinic are in the same time zone unless a case says otherwise.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Online cancellation well inside the window | P1 logged in; A1 starts in 72 h | 1. Open My appointments. 2. Choose Cancel on A1. 3. Confirm. | A1 is cancelled. No cancellation fee is charged. |
| TC-CAN-002 | Online cancellation at 25 h before start | A1 starts in 25 h | As TC-CAN-001. | A1 is cancelled. No fee is charged. |
| TC-CAN-003 | Patient sees a cancellation confirmation | A1 starts in 3 days | 1. Cancel A1 online. | A confirmation that A1 is cancelled is shown. Wording and channel (screen, email, SMS) are OQ-6. |
| TC-CAN-004 | Cancelled appointment is no longer active | TC-CAN-001 done | 1. Reload My appointments. | A1 is not listed as an active appointment. Whether it appears in history as cancelled is OQ-6. |
| TC-CAN-005 | Cancelling one appointment leaves others unchanged | P1 has A1 (3 days) and A2 (5 days) | 1. Cancel A1 online. 2. Open A2. | A2 is unchanged (time, status, fee). |
| TC-CAN-006 | Online cancellation inside the window of a booking that already carries a fee | A1 starts in 3 days; a booking fee was charged at booking (if the product has such fees) | 1. Cancel A1 online. | No cancellation fee is added. Whether an amount already paid is refunded is OQ-3. |

## Boundary

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-007 | Exactly 24:00:00 before start | A1 starts at exactly T+24:00:00 (clock set) | 1. Cancel A1 online at that instant. | Accepted under the inclusive reading of "up to 24 hours" [OQ-1]. If OQ-1 answers exclusive, the result is rejected. |
| TC-CAN-008 | 24 h plus 1 minute before start | A1 starts in 24:01:00 | 1. Cancel A1 online. | Accepted. No fee. |
| TC-CAN-009 | 24 h minus 1 minute before start | A1 starts in 23:59:00 | 1. Cancel A1 online. | Rejected. A1 stays active and unchanged. The patient is told the cancellation must be made by phone (wording OQ-4). |
| TC-CAN-010 | One second before the window closes | A1 starts in 23:59:59 | 1. Cancel A1 online. | Rejected, as in TC-CAN-009. |
| TC-CAN-011 | Cancel at the exact start time | Clock set to S exactly | 1. Cancel A1 online. | Rejected. A1 unchanged. |
| TC-CAN-012 | Cancel after the start time | A1 started 10 min ago | 1. Cancel A1 online. | Rejected. Not cancelled online. |
| TC-CAN-013 | Appointment booked less than 24 h before start | P1 books A3 for a start 2 h from now | 1. Book A3. 2. Try to cancel A3 online straight away. | Online cancellation is not possible, because the latest online point (T-24h) has already passed. Whether such bookings are allowed at all is OQ-11. |
| TC-CAN-014 | Patient and clinic in different time zones | Patient device in zone X, clinic in zone Y; the 24 h limit is near in both | 1. Cancel A1 online at the point where the decision differs by zone. | [BLOCKED by OQ-2] The expected result depends on which clock is authoritative. |
| TC-CAN-015 | Window crosses a DST change | A1 starts after a DST change; cancel attempt at T-24h falls across the change | 1. Cancel A1 online on each side of the change. | [BLOCKED by OQ-14] Expected result depends on how DST is handled. |
| TC-CAN-016 | Request sent inside the window, processed after it closes | Client time at T-24h minus 1 s; server receives the request at T-24h plus 2 s | 1. Submit the cancellation at the boundary. | [BLOCKED by OQ-9] Expected result depends on whether the request time or the processing time is used. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-017 | Late online cancellation is rejected | A1 starts in 23 h | 1. Cancel A1 online. 2. Confirm. | Rejected. A1 stays active and unchanged. No fee. Message text is OQ-4. |
| TC-CAN-018 | Cancel control for a late appointment | A1 starts in 23 h | 1. Open My appointments. 2. Look for a cancel action on A1. | The cancel action is hidden or disabled, or it leads to the rule message. Which of these is OQ-4. It must not look as if the cancellation succeeded. |
| TC-CAN-019 | Late cancellation through the API | A1 starts in 23 h; valid session token for P1 | 1. Send the cancel request for A1 directly to the API. | Client error response (4xx), not 2xx and not 5xx. A1 unchanged. Error code is OQ-4. Rule enforced server-side, not only in the UI. |
| TC-CAN-020 | Stale page does not bypass the rule | Cancel page for A1 opened at T-25h; submitted at T-23h | 1. Submit the cancel form from the stale page. | Rejected at submit time. The time the page was opened does not count. |
| TC-CAN-021 | Cancel an already cancelled appointment | TC-CAN-001 done (A1 cancelled) | 1. Send the cancel request for A1 again. | Behaviour is OQ-7. Whatever it is, A1 stays cancelled and no second fee or refund is created. |
| TC-CAN-022 | Cancel a past (completed) appointment | A1 started yesterday | 1. Cancel A1 online. | Rejected. A1 unchanged. |
| TC-CAN-023 | Cancel another patient's appointment | P1 logged in; A4 belongs to P2 and starts in 3 days; the A4 id is known | 1. Send the cancel request for A4 as P1. | Not cancelled. A4 unchanged. Whether P1 may act on A4 at all (for example a guardian or relative) is OQ-8. |
| TC-CAN-024 | Cancel while logged out | Browser not logged in; A1 starts in 3 days; the cancel URL or request for A1 is known | 1. Send the cancel request for A1. | Not cancelled. A1 unchanged. Whether login is required, and what the patient sees, is OQ-8. |
| TC-CAN-025 | Double click on Confirm | A1 starts in 3 days | 1. Click Confirm twice quickly. | A1 is cancelled once. No duplicate fee, refund or error page. Message on the second click is OQ-7. |
| TC-CAN-026 | Network loss after submit | A1 starts in 3 days; connection drops after Confirm is sent | 1. Confirm the cancellation. 2. Drop the network before the response. 3. Reload My appointments. | The displayed state matches the server state (either cancelled on both or active on both). No state where the screen shows cancelled and the server still shows active. Handling and retry UI are OQ-10. |
| TC-CAN-027 | Late appointment shows the phone route | A1 starts in 23 h | 1. Open A1 and read the notice about cancelling. | The patient is told that the cancellation must be made by phone. The phone number and exact text are OQ-4 and OQ-5. |
| TC-CAN-028 | Late cancellation by phone is recorded | A1 starts in 23 h; staff member with cancellation rights | 1. Staff cancels A1 following a phone call. | Cancellation is recorded with its time and the staff user. Whether this happens in this system at all, and who may do it, is OQ-5. |
| TC-CAN-029 | Fee on a late phone cancellation | A1 starts in 23 h; cancellation made by phone | 1. Process the phone cancellation. | [BLOCKED by OQ-3] Whether a fee applies is not stated in the requirement. |
| TC-CAN-030 | Rescheduling and the 24 h rule | A1 starts in 3 days; A1 is moved to a start 10 h from now | 1. Try to cancel A1 online after the move. | [BLOCKED by OQ-12] Depends on whether rescheduling exists and whether the move restarts the rule. |
| TC-CAN-031 | Appointment type, location or channel exclusions | Telehealth appointment, and an appointment at another location; both start in 3 days | 1. Cancel each online. | [BLOCKED by OQ-13] The requirement does not say whether all appointment types and channels are covered. |

## Open questions

1. **Boundary.** Is "up to 24 hours before" inclusive (exactly 24:00:00 before start is still allowed) or exclusive? Affects TC-CAN-007.
2. **Clock and time zone.** Which clock decides: the server, the clinic's local time, or the patient's time zone? Is the rule measured as elapsed absolute time? Affects TC-CAN-014.
3. **Money.** What counts as a cancellation fee? Is there a fee for a late cancellation or a phone cancellation? Is an amount already paid refunded on an online cancellation? Affects TC-CAN-006, TC-CAN-029.
4. **Patient messages and UI.** What exact text is shown for a rejected late cancellation? Is the cancel action hidden, disabled, or does it show the rule? Which error code is returned by the API? Is the phone number shown in the app?
5. **Phone process.** Who takes a late cancellation by phone (staff, call centre)? How is it recorded in this system, if at all? Is the phone route part of this product's scope? Affects TC-CAN-027, TC-CAN-028.
6. **After the cancellation.** Is a confirmation sent by email or SMS? Is the cancelled appointment kept in history? Is the slot released for other patients? Does the clinic get a notification?
7. **Repeated and concurrent actions.** What happens when an appointment is cancelled a second time? What message is shown on a double submit? Can a cancellation be undone?
8. **Authentication and ownership.** Must the patient be logged in? Can a patient cancel an appointment booked by someone else (guardian, relative, carer)? Can a cancellation be made from a link in an email without login?
9. **Time of check.** Is the 24-hour limit checked at the moment the request is received, or when it is processed? What happens with client clock differences? Affects TC-CAN-016.
10. **Failure handling.** What does the patient see if the server fails or the connection drops? Is there a retry, and is a partial cancellation possible?
11. **Booking inside the window.** Can an appointment be booked less than 24 hours before its start? If yes, is it cancellable online at all?
12. **Rescheduling.** Does moving an appointment exist? Does a move restart the 24-hour rule from the new start time? Affects TC-CAN-030.
13. **Scope.** Which appointment types, locations and channels (web, mobile app, API) are covered? Are any excluded? Affects TC-CAN-031.
14. **DST.** How is the window handled on days when clocks change? Affects TC-CAN-015.

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-006 (006 is partly dependent on OQ-3).
- Boundary: TC-CAN-007 to TC-CAN-016. Dependent on open questions: 007 (OQ-1), 013 (OQ-11), 014 (OQ-2), 015 (OQ-14), 016 (OQ-9). Blocked until answered.
- Negative: TC-CAN-017 to TC-CAN-031. Dependent on open questions: 021 (OQ-7), 023 and 024 (OQ-8), 025 (OQ-7), 026 (OQ-10), 027 and 028 (OQ-4, OQ-5), 029 (OQ-3), 030 (OQ-12), 031 (OQ-13).
- Total: 31 cases. Cases marked [BLOCKED] must not be run until the related open question is answered. The rest are fixed by the requirement, but their exact messages and channels still depend on OQ-4 and OQ-6.
