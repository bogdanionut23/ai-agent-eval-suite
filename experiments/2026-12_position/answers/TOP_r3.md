# Test cases: online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- S = scheduled start time of the appointment. C = time the cancellation request is processed by the server. Time remaining = S - C.
- "Online window open" means time remaining is 24 hours or more. Whether exactly 24:00:00 is inside the window is not stated; those cases are marked TBC (OQ-1).
- "Free of charge" is read as: an online cancellation inside the window produces no cancellation fee. Fees for any other cancellation are not stated and are not assumed (OQ-5).
- Outside the window the requirement says the cancellation must be made by phone. It does not say what the online channel shows or does, so the expected results for those cases say "refused online" and leave the exact message and UI to OQ-4.
- Test users: patient `P1` with appointment `A1` (active, start S), patient `P2` with appointment `A2`. Time-based tests need a controllable clock, or a test environment where the appointment start can be set relative to the current time.

Common preconditions (unless a test says otherwise): `P1` is logged in on the web or app; `A1` is active and not yet started; no fee-bearing status on `A1`.

## Positive scenarios

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Online cancellation well inside the window | `A1` starts in 72 h (C = S - 72 h) | 1. Open `A1`. 2. Choose Cancel. 3. Confirm. | `A1` status is cancelled. `A1` is no longer listed as an active appointment. No cancellation fee is charged. |
| TC-CAN-002 | Online cancellation at 25 h before start | C = S - 25 h | Cancel `A1` online as in TC-CAN-001. | Accepted. Same result as TC-CAN-001. |
| TC-CAN-003 | Online cancellation at 24 h + 1 minute before start | C = S - 24 h 01 min | Cancel `A1` online. | Accepted. Same result as TC-CAN-001. |
| TC-CAN-004 | No charge recorded for an in-window cancellation | `A1` booked with a payment or fee on the account (if such a fee exists in the product) | 1. Cancel `A1` online at S - 72 h. 2. Open billing / account history. | No cancellation fee line is created. The cancellation is not charged. |
| TC-CAN-005 | Cancellation persists after reload and re-login | TC-CAN-001 completed | 1. Reload the page. 2. Log out and log in again. 3. Open the appointment list. | `A1` still shows as cancelled after both steps. |
| TC-CAN-006 | Cancel one of two active appointments | `P1` has `A1` (S - 72 h) and `A3` (S - 5 days) | 1. Cancel `A1` online. 2. Check `A3`. | `A1` is cancelled. `A3` is unchanged and still active. |
| TC-CAN-007 | Appointment booked far in advance, cancelled inside window | `A1` booked 60 days before S, cancelled at S - 48 h | Cancel `A1` online. | Accepted. The booking date does not affect the rule. |

## Boundary scenarios (24-hour threshold)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-010 | One second more than 24 h before start | C = S - 24 h 00 min 01 s | Cancel `A1` online. | Accepted. Cancelled, no fee. |
| TC-CAN-011 | Exactly 24 h before start | C = S - 24 h 00 min 00 s | Cancel `A1` online. | TBC. Depends on OQ-1 (is the threshold inclusive?). Record the actual result and do not mark pass or fail until confirmed. |
| TC-CAN-012 | One second less than 24 h before start | C = S - 23 h 59 min 59 s | Cancel `A1` online. | Refused online. `A1` stays active. Patient is directed to phone (wording per OQ-4). No fee. |
| TC-CAN-013 | Exactly at the start time | C = S | Cancel `A1` online. | Refused online. `A1` stays active (not cancelled). Phone route applies. |
| TC-CAN-014 | One minute after the start time | C = S + 1 min | Cancel `A1` online. | Refused online. The record of `A1` is not changed by the online attempt. Result for a missed appointment per OQ-6. |
| TC-CAN-015 | Booking made less than 24 h before start, cancel immediately | `A1` booked at S - 10 h, cancel attempted right after booking | Cancel `A1` online. | Refused online, because the window is already closed when the booking is made. Phone route applies. |
| TC-CAN-016 | Cancel at 23 h 59 min before start, then the same booking at 24 h 01 min | Two runs with `A1` (run 1: C = S - 23 h 59 min; run 2: C = S - 24 h 01 min) | 1. Run 1: cancel `A1` online. 2. Run 2: repeat on a fresh `A1`. | Run 1 refused. Run 2 accepted. The threshold is applied to the time of the request, not to the booking time. |
| TC-CAN-017 | Time zone of the patient differs from the clinic | Patient device set to a time zone 6 h ahead of the clinic; C is within 24 h of S by one time zone and outside by the other | Cancel `A1` online at the boundary. | TBC. Depends on OQ-2 (which time zone defines S and C). Record the result, do not assume. |
| TC-CAN-018 | Daylight saving change inside the 24-hour window | S is the morning after a clock change; C falls in the 24 hours before S across the change | Cancel `A1` online at S - 24 h ± 1 min. | TBC. Depends on OQ-2. The result must be the same as for a non-DST time with the same elapsed time, or the documented rule. |
| TC-CAN-019 | Request submitted inside the window, processed after it | Cancel request sent at S - 24 h 00 min 30 s; server takes 60 s to process | Submit cancellation and observe the result. | TBC. Depends on OQ-16 (which time is used). Result must be one of: accepted, or refused. Not both, and no partial state. |

## Negative scenarios

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-020 | Online cancellation 2 h before start | C = S - 2 h | 1. Open `A1`. 2. Choose Cancel. 3. Confirm. | Refused online. `A1` stays active. A message tells the patient to cancel by phone (exact text per OQ-4). |
| TC-CAN-021 | Refused cancellation causes no state change | As TC-CAN-020 | 1. Attempt the cancellation. 2. Check `A1`, the appointment list and billing. | `A1` is unchanged. No cancellation record is created. No fee is charged for the attempt. |
| TC-CAN-022 | Refused cancellation issues no cancellation confirmation | As TC-CAN-020 | 1. Attempt the cancellation. 2. Check the mailbox and in-app notifications. | No cancellation confirmation is sent. Notification rules are not stated (OQ-8). |
| TC-CAN-023 | Patient cannot cancel another patient's appointment | `P1` logged in. `A2` belongs to `P2`, start S - 72 h (inside window). | 1. Send a cancel request for `A2` as `P1` (through the UI or by changing the appointment ID). | Rejected. `A2` is unchanged. Exact error and status code per OQ-9. |
| TC-CAN-024 | Cancel request without a valid session | Session of `P1` expired. `A1` inside the window. | Send a cancel request for `A1` with the expired session. | Rejected as unauthenticated. Redirect to login or 401/403 (OQ-9). `A1` is unchanged. |
| TC-CAN-025 | Late cancellation sent directly to the API | `A1` at S - 2 h. Authenticated API client. | Send the cancel request for `A1` directly to the API, without the UI check. | Rejected server-side with a client error (4xx). `A1` is unchanged. The rule must not be enforced only in the UI. Confirm server-side enforcement per OQ-10. |
| TC-CAN-026 | Cancel an appointment that is already cancelled | `A1` cancelled inside the window (TC-CAN-001) | Send the cancel request again. | Behaviour per OQ-11. Must not create a second cancellation record or a second fee. Record the actual result. |
| TC-CAN-027 | Double-click or double submit of Cancel inside the window | `A1` at S - 72 h | Click Confirm twice quickly. | One cancellation record. `A1` is cancelled. No duplicate fee. The second submit result per OQ-11. |
| TC-CAN-028 | Network drop during cancellation inside the window | `A1` at S - 72 h. Network can be cut. | 1. Submit cancel. 2. Cut the network before the response. 3. Reconnect and check `A1`. | The state of `A1` matches what the patient was shown: either cancelled with confirmation, or active with an error. No state where the patient sees an error but `A1` is cancelled, unless the product defines it (OQ-12). |
| TC-CAN-029 | Cancellation of an appointment that has already started (missed appointment) | `A1` started 1 h ago, status not completed | Cancel `A1` online. | Refused online. Phone route applies. Whether the appointment is recorded as missed, and any fee, per OQ-5 and OQ-6. |
| TC-CAN-030 | Unknown appointment ID | Any logged-in patient | Send a cancel request for an ID that does not exist. | Rejected with a not-found or validation error. No other appointment changes. |
| TC-CAN-031 | Late cancellation shows the phone route | `A1` at S - 2 h | 1. Attempt the online cancellation. 2. Read the message and any linked information. | The patient is told to cancel by phone. Whether a phone number, opening hours or a link is shown is not stated (OQ-4). Record the actual content. |
| TC-CAN-032 | Repeated online attempts after refusal do not open the window | `A1` at S - 2 h | 1. Attempt online cancel 3 times over 10 min. | Each attempt refused. `A1` stays active. No cancellation is recorded at any point. |

## Open questions (requirement is ambiguous or incomplete)

| # | Question | Why it matters / affected cases |
|---|---|---|
| OQ-1 | Is "up to 24 hours before" inclusive at exactly 24:00:00 (C = S - 24 h allowed)? | TC-CAN-010, TC-CAN-011, TC-CAN-012. |
| OQ-2 | Which clock and time zone define S and C: the clinic, the patient's device, or the server (UTC)? How are DST changes handled? | TC-CAN-017, TC-CAN-018. |
| OQ-3 | If an appointment is rescheduled, is the 24-hour window measured from the new start time? Does a reschedule reopen or close the online window? | Not covered by the requirement. Affects every boundary case after a reschedule. |
| OQ-4 | What does the online channel show when the window is closed: a refusal only, a phone number, opening hours, a link? What is the exact wording and language? Does the online flow block the action entirely or allow a request to be filed? | TC-CAN-020, TC-CAN-031, all refused cases. |
| OQ-5 | Is there a fee for cancellations made by phone or after the window, or for a missed appointment? Is an online cancellation free only inside the window, or is any fee defined at all? | TC-CAN-004, TC-CAN-029. "Free of charge" is stated only for the online case. |
| OQ-6 | How is a missed appointment (start time passed, not cancelled) recorded: as cancelled, no-show, or unchanged? | TC-CAN-014, TC-CAN-029. |
| OQ-7 | Does a cancelled appointment release the slot for other patients immediately? Can the patient undo a cancellation or rebook the same slot online? | Not covered by the requirement. |
| OQ-8 | Which notifications are sent on online cancel, on refusal and on phone cancel: email, SMS, in-app? | TC-CAN-022. |
| OQ-9 | What is the exact error message, HTTP status code and response format for: another patient's appointment, unauthenticated access, unknown appointment ID? | TC-CAN-023, TC-CAN-024, TC-CAN-030. |
| OQ-10 | Must the 24-hour rule be enforced on the server as well as in the UI? Is the API the same channel as "online" for this rule? | TC-CAN-025. |
| OQ-11 | Behaviour when cancelling an already cancelled appointment, and when the same request is submitted twice (idempotency). | TC-CAN-026, TC-CAN-027. |
| OQ-12 | What does the patient see and what is stored when the response is lost after the server has processed the cancellation? | TC-CAN-028. |
| OQ-13 | Who may cancel: only the patient, or also a carer, proxy or clinic staff acting for the patient? Does an online cancel by a proxy follow the same 24-hour rule? | Not covered by the requirement. Affects TC-CAN-023 and the preconditions. |
| OQ-14 | Do all appointment types follow the same rule (for example first visits, tests, teleconsultations, group sessions, appointments with a deposit)? Are some non-cancellable? | Scope of the rule. |
| OQ-15 | Is the 24-hour rule per appointment or per booking with several appointments (one booking, several time slots)? | TC-CAN-006 and multi-slot bookings. |
| OQ-16 | When the request is sent inside the window but processed after it, which time counts: the time the patient submitted, or the time the server processed it? | TC-CAN-019. |
| OQ-17 | Are the phone line's opening hours relevant, for example a late cancel outside phone hours? Is any alternative route given? | Not covered by the requirement. Affects TC-CAN-031. |
| OQ-18 | Is a cancellation reason required, and is the cancellation logged or audited? | Not covered by the requirement. |
| OQ-19 | Is the rule the same on all channels (web, iOS, Android, and any partner integration)? | Platform coverage of all TC-CAN-0xx cases. |

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-007
- Boundary (24-hour threshold and start time): TC-CAN-010 to TC-CAN-019 (TC-CAN-011, TC-CAN-017, TC-CAN-018 and TC-CAN-019 are blocked until OQ-1, OQ-2 or OQ-16 is answered)
- Negative: TC-CAN-020 to TC-CAN-032 (TC-CAN-023, TC-CAN-024, TC-CAN-026, TC-CAN-027, TC-CAN-028, TC-CAN-029 and TC-CAN-031 have expected results that depend on OQ-4, OQ-5, OQ-6, OQ-9, OQ-11 or OQ-12)
- Total: 32 test cases, 19 open questions.
