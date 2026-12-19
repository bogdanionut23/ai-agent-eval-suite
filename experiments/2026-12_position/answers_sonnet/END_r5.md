# Test cases: Online appointment cancellation (24-hour cut-off)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Online cancellation is allowed when the time remaining before the appointment start is 24 hours or more. It is the only behaviour the requirement states for that window.
- Online cancellation is not offered when less than 24 hours remain. The requirement says those cancellations "must be made by phone".
- Exactly 24:00:00 before the start is not defined ("up to 24 hours before" is ambiguous). Cases at that point are marked pending OQ-1.
- Anything else is not stated and is listed under Open questions. Where the requirement is silent, the expected result says "per OQ-n". No UI wording, fee, message text or other behaviour is invented.
- Notation: S = appointment start time. "Now" = the time of the cancellation attempt. A controllable clock (or a way to create appointments at chosen offsets) is needed in the test environment.

Common preconditions unless stated otherwise: patient P1 is registered and logged in to the online portal, and has one booked appointment A1 starting at S. Patient P2 is a second registered patient with their own appointment.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-001 | Cancel online well before the cut-off | A1 starts in 7 days | 1. Open "my appointments". 2. Select A1. 3. Cancel it online. | The cancellation is accepted online. A1 is no longer an active booking. No charge is made. |
| TC-CA-002 | Cancel online 48 hours before start | A1 starts in 48 h | Cancel A1 online. | Accepted. No charge. |
| TC-CA-003 | Cancel online 25 hours before start | A1 starts in 25 h | Cancel A1 online. | Accepted. No charge. |
| TC-CA-004 | Cancelled appointment is shown as cancelled | TC-CA-001 passed | 1. Reload the appointments list. 2. Log out and in again. | A1 is shown as cancelled (or no longer listed as upcoming). Status is the same after reload and re-login. Exact wording per OQ-9. |
| TC-CA-005 | No fee is charged for an in-time online cancellation | A1 starts in 3 days; payment method on file or a deposit exists (if the product has them) | 1. Cancel A1 online. 2. Check the account, invoices and payment records. | No charge is created for the cancellation ("free of charge"). Refund of any prepaid amount per OQ-6. |
| TC-CA-006 | Cancel only the chosen appointment | P1 has A1 (in 5 days) and A2 (in 6 days) | Cancel A1 online. | A1 is cancelled. A2 is unchanged. |
| TC-CA-007 | Late cancellation by phone | A1 starts in 10 hours | 1. Check that online cancellation is not available. 2. Cancel by phone through the contact channel. | Phone cancellation is possible. Result of the phone cancellation (status, charge) per OQ-3 and OQ-4. |

## Boundary (24-hour cut-off)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-010 | 24 h 01 min before start | Now = S minus 24:01 | Cancel A1 online. | Accepted online, no charge. |
| TC-CA-011 | 24 h 00 min 01 s before start | Now = S minus 24:00:01 | Cancel A1 online. | Accepted online, no charge. |
| TC-CA-012 | Exactly 24 h 00 min 00 s before start | Now = S minus 24:00:00 | Cancel A1 online. | Pending OQ-1 (is the 24-hour mark inclusive?). Result must be deterministic and the same on repeated runs. Record the actual outcome; do not mark pass or fail until OQ-1 is answered. |
| TC-CA-013 | 23 h 59 min 59 s before start | Now = S minus 23:59:59 | Try to cancel A1 online. | Online cancellation is not accepted. The patient is not charged and A1 remains booked. The patient is directed to phone cancellation (wording per OQ-5). |
| TC-CA-014 | 23 h 59 min before start | Now = S minus 23:59 | Try to cancel A1 online. | Not accepted online. A1 remains booked. |
| TC-CA-015 | 23 hours before start | Now = S minus 23:00 | Try to cancel online. | Not accepted online. A1 remains booked. |
| TC-CA-016 | 1 hour before start | Now = S minus 1:00 | Try to cancel online. | Not accepted online. A1 remains booked. |
| TC-CA-017 | After the start time | Now = S plus 5 min | Try to cancel online. | Not accepted online. Behaviour for appointments already started or past is otherwise per OQ-7. |
| TC-CA-018 | Cut-off crossing while the page is open | A1 starts at 10:00 next day. Patient opens the cancel confirmation at 09:55 (24:05 before) and confirms at 10:01 (23:59 before) | 1. Open the cancel dialog at 09:55. 2. Wait. 3. Confirm at 10:01. | The server decides on the time of the confirmation. The cancellation is not accepted online. No charge. The patient sees a clear outcome (not a silent failure). Wording per OQ-5. |
| TC-CA-019 | Request submitted just before the cut-off, processed just after | Now = S minus 24:00:00 minus a few ms (use automation) | Submit the cancel request. | Result follows the rule for the time the request is received, or the time it is processed (per OQ-2). Outcome is consistent: the appointment is either cancelled free of charge or still booked, never half-cancelled. |
| TC-CA-020 | Midnight and date boundary | A1 at 00:30 on day D+1; attempt at 00:29 on day D (24:01 before) and 00:31 on day D (23:59 before) | Cancel online at each time, in separate runs. | 00:29 on D accepted. 00:31 on D not accepted. The calculation uses full date and time, not only the date. |
| TC-CA-021 | Daylight-saving change inside the 24-hour window | Time zone with DST; A1 starts the morning after a clock change. Test around S minus 24 h | Attempt cancellation at 23:59 and 24:01 before start, measured in real elapsed time. | Elapsed time is evaluated as 24 hours (not 23 or 25 hours of wall-clock difference). Exact rule per OQ-8. |
| TC-CA-022 | Time zone difference between patient and clinic | Patient's device in a time zone different from the clinic's. Attempt at 24:01 and 23:59 before start | Cancel online at each time. | Cut-off follows the time zone defined in OQ-8, not the device clock. Same result regardless of the device time zone. |
| TC-CA-023 | Appointment starting very soon after booking | Patient books A1 to start in 2 hours | Try to cancel online right after booking. | Not accepted online (less than 24 h before start). Per OQ-10 whether a grace period for newly booked appointments exists. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-030 | Cancel online inside 24 h through the UI | A1 starts in 12 h | Open A1 in the portal. | The online cancel action is hidden, disabled or refused. The patient is told to cancel by phone (wording per OQ-5). A1 remains booked. |
| TC-CA-031 | Late online cancellation via direct API/URL | A1 starts in 12 h | Send the cancel request directly to the endpoint (client check bypassed). | Server rejects it (client error, not 500). A1 remains booked. The rule is enforced on the server, not only in the UI. |
| TC-CA-032 | Client clock manipulated | A1 starts in 12 h; patient's device clock set 3 days back | Try to cancel online. | Rejected: the cut-off uses server time. |
| TC-CA-033 | Stale page: cancel action visible after cut-off | Page loaded at S minus 25 h, left open until S minus 20 h | Click Cancel. | Rejected by the server on current time. Patient sees a clear message. A1 remains booked. |
| TC-CA-034 | Cancel another patient's appointment | P2's appointment A2 exists (in 5 days) | As P1, send a cancel request for A2 (change the ID in the URL or API call). | Rejected (403 or 404). A2 is unchanged. |
| TC-CA-035 | Not logged in | Session expired or logged out | Try to cancel A1 (stale page or direct call). | Refused: login required. A1 remains booked. |
| TC-CA-036 | Cancel an appointment that is already cancelled | A1 already cancelled online | Send the cancel request again (double tab, replay). | No second cancellation, no second effect (no double refund, no second notification as far as defined). No server error. Wording per OQ-9. |
| TC-CA-037 | Cancel a non-existent appointment ID | None | Send a cancel request with an unknown ID. | Rejected (404 or equivalent). No server error. |
| TC-CA-038 | Double click on the confirm button | A1 starts in 3 days | Click "Confirm cancellation" twice quickly. | Exactly one cancellation. No error shown for the legitimate first request. |
| TC-CA-039 | Concurrent cancel from two sessions | A1 starts in 3 days; patient logged in on two devices | Cancel from both at the same moment. | One cancellation takes effect. The other gets a defined result. No inconsistent state. |
| TC-CA-040 | Network failure during cancellation | A1 starts in 3 days; network can be cut | 1. Confirm cancellation. 2. Cut the network mid-request. 3. Reconnect and check A1. | The patient is not left unsure: A1 is either cancelled or still booked, and the state shown matches the server. Retry is possible. |
| TC-CA-041 | Invalid or tampered request data | None | Send cancel requests with a missing, empty, negative or non-numeric appointment ID, and with script or SQL strings. | Rejected with a validation error. No server error. No data of other patients returned. |
| TC-CA-042 | Cancel request for an appointment that has just been changed by staff | A1 rescheduled by the clinic (new start in 10 h) while the patient has the old page open | Cancel A1 from the old page. | The server uses the current start time of A1 (not the old one). Rejected online because less than 24 h remain. |

## Consistency and side effects

These cases only check consistency of what the product already does. The requirement itself does not define notifications, slot release or fees (see open questions).

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-050 | Status is consistent across channels | A1 cancelled online | Check the portal, the clinic's internal schedule and any patient-facing view. | A1 shows the same state everywhere. Which channels exist per OQ-11. |
| TC-CA-051 | Cancelled slot availability | A1 cancelled online | Check whether the slot appears as bookable. | Per OQ-6. Result must be consistent between views. |
| TC-CA-052 | Confirmation of cancellation | A1 cancelled online | Check what the patient receives (screen, email, SMS). | Per OQ-9. Whatever is shown or sent states the correct appointment and time. |
| TC-CA-053 | Audit trail | A1 cancelled online | Check the record of the cancellation. | Per OQ-12. At minimum the record shows who cancelled, when, and by which channel (online or phone), if recorded. |
| TC-CA-054 | Access for different patient types | Minor patient with guardian account; patient booked by clinic staff on their behalf (if supported) | Cancel online as the account holder. | Per OQ-13. Rule behaves the same as for P1 where those cases are in scope. |
| TC-CA-055 | Cut-off applies to all online channels | Web, mobile app, patient portal links in emails (those that exist) | Repeat TC-CA-011 and TC-CA-013 on each channel. | Same result on every channel. |
| TC-CA-056 | Accessibility and usability of the cancel flow | A1 starts in 3 days | Walk through the flow with keyboard only, screen reader and a mobile viewport. | Flow can be completed. Fields and the confirmation are labelled and announced. Per OQ-14 for requirements. |

## Open questions (the requirement is silent; no behaviour is assumed)

1. OQ-1: Is the limit inclusive? "Up to 24 hours before" could mean that at exactly 24:00:00 the patient can still cancel online (24 h or more remaining), or that it is already too late. Affects TC-CA-012.
2. OQ-2: Which time counts for the check: the moment the patient opens the cancel dialog, the moment the request is submitted, or the moment the server processes it? Affects TC-CA-018 and TC-CA-019.
3. OQ-3: What happens on phone cancellation inside 24 hours? Does the patient have to cancel by phone only (is a phone cancellation then free of charge, or is a fee charged)? The requirement only says "free of charge" for the online case and "must be made by phone" for the later case. Affects TC-CA-007.
4. OQ-4: Is there any fee, penalty or no-show rule for cancellations inside 24 hours, or for not attending? If so, how much and how is it charged?
5. OQ-5: What exactly does the patient see when online cancellation is no longer possible (message text, phone number, opening hours of the phone line, language)? Is the cancel button hidden or disabled?
6. OQ-6: If a payment, deposit or insurance claim exists for the appointment, is it refunded or released on online cancellation, and when? Is the freed slot offered to other patients immediately?
7. OQ-7: What happens for appointments that have already started or are in the past? Can they be marked as missed or cancelled, and by whom?
8. OQ-8: Which time zone is used for the start time and for the 24 hours (clinic, patient, server)? Is the 24 hours measured in elapsed time or in calendar/wall-clock time across a DST change?
9. OQ-9: Is a confirmation (screen, email, SMS) required after online cancellation? What status text is shown for a cancelled appointment? What is shown if the cancel request is repeated?
10. OQ-10: Is there an exception for newly booked appointments (a grace period after booking), or for appointments booked less than 24 hours before start?
11. OQ-11: Through which channels can a patient cancel online (web portal, mobile app, link in an email or SMS)? Do all of them follow the same rule?
12. OQ-12: Must cancellations be logged (who, when, channel, reason)? Is a cancellation reason requested?
13. OQ-13: Who can cancel: only the patient, or also a guardian, a representative or clinic staff on the patient's behalf? Does the rule differ per user type?
14. OQ-14: Are there non-functional or accessibility requirements for the flow (response time, screen-reader support, supported browsers and devices)?
15. OQ-15: Does the rule differ per appointment type, specialty, clinic or provider (for example surgery, first visit, telemedicine, group sessions)? Can individual appointments be exempt?
16. OQ-16: Can an appointment be rescheduled online instead of cancelled, and does the same 24-hour rule apply to rescheduling? The requirement mentions only cancellation.
17. OQ-17: Is the cancellation reversible (can the patient undo it, or re-book the same slot)?
18. OQ-18: What happens to linked items: recurring appointments in a series, reminders already scheduled, waiting-list entries, referrals or prescriptions tied to the appointment?

## Coverage summary

- Positive: TC-CA-001 to 007
- Boundary: TC-CA-010 to 023 (TC-CA-012 is blocked pending OQ-1; TC-CA-018, 019, 021, 022 depend on OQ-2 and OQ-8)
- Negative: TC-CA-030 to 042
- Consistency and side effects: TC-CA-050 to 056 (depend on open questions OQ-6, 9, 11 to 14)
