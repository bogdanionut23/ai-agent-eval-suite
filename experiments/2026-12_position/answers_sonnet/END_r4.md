# Test cases: Online appointment cancellation (free up to 24 hours before start, later by phone)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- "Up to 24 hours before its start time" means the online cancel option is available while the time remaining until the appointment start is 24:00:00 or more. Whether exactly 24:00:00 is inside or outside is NOT defined (OQ-2). Cases at that exact moment are marked "pending OQ-2".
- "Free of charge" is tested only as: no fee is shown and none is charged for an online cancellation inside the window.
- The requirement does not say what happens to an online cancellation attempt inside the 24 hours, other than "must be made by phone". The expected result for those cases is limited to: the online cancellation is not completed and the appointment stays booked. Wording, redirect, phone number display and fee are open questions.
- Behaviour for the phone cancellation itself (fee, who handles it, confirmation) is not defined. It is not invented below.
- Time-based tests need a controllable clock or test appointments created at known start times. "S" = appointment start time. "Now" = server time at the moment of the action (time zone per OQ-1).

Common preconditions (P0): patient P1 is registered and logged in. P1 has a booked appointment A1 with a known start time S. P1 has the permission to manage their own appointments online.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-001 | Cancel online well before the cut-off | P0. S = Now + 7 days. | 1. Open "My appointments". 2. Select A1. 3. Choose Cancel. 4. Confirm. | The cancellation is accepted online. A1 is no longer shown as booked. No fee is shown or charged. |
| TC-CA-002 | Cancel online 48 hours before start | P0. S = Now + 48 h. | Same as TC-CA-001. | Cancellation accepted, no fee. |
| TC-CA-003 | Cancel online 25 hours before start | P0. S = Now + 25 h. | Same as TC-CA-001. | Cancellation accepted, no fee. |
| TC-CA-004 | Cancellation status is visible after the action | P0. TC-CA-001 completed. | 1. Reload "My appointments". 2. Log out and in again. 3. Check A1. | A1 is shown consistently as cancelled (or no longer in the upcoming list). Display wording per OQ-8. |
| TC-CA-005 | Cancelled slot is no longer attributed to the patient | P0. TC-CA-001 completed. | 1. Check P1's upcoming appointments. 2. Check the appointment on the clinic/provider side, if a view exists. | A1 does not count as an active appointment for P1. Whether the slot becomes available to other patients: see OQ-9 (not asserted). |
| TC-CA-006 | Cancel one of several appointments | P0. P1 has A1 (S = Now + 5 days) and A2 (S = Now + 6 days). | 1. Cancel A1 online. | Only A1 is cancelled. A2 stays booked. |
| TC-CA-007 | Cancel an appointment for a patient with a single upcoming appointment, then book a new one | P0. A1 cancelled (TC-CA-001). | 1. Book a new appointment A3. | Booking works normally. The earlier cancellation does not block booking (any rule that limits rebooking would be in OQ-9). |

## Boundary (24-hour cut-off)

Let C = S minus 24:00:00 (the cut-off moment).

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-008 | One minute before the cut-off | P0. Now = C minus 1 min (remaining 24 h 01 min). | 1. Cancel A1 online. | Cancellation accepted, no fee. |
| TC-CA-009 | One second before the cut-off | P0. Now = C minus 1 s (remaining 24:00:01). | 1. Cancel A1 online. | Cancellation accepted, no fee. |
| TC-CA-010 | Exactly at the cut-off (24:00:00 remaining) | P0. Now = C exactly (use a controllable clock). | 1. Cancel A1 online. | Pending OQ-2 (is "up to 24 hours" inclusive?). Outcome must be deterministic and the same on repeated runs. Record the actual result. Do not mark pass or fail until OQ-2 is answered. |
| TC-CA-011 | One second after the cut-off | P0. Now = C + 1 s (remaining 23:59:59). | 1. Try to cancel A1 online. | Online cancellation is not completed. A1 remains booked. (Message, phone number shown, or fee: per OQ-4, OQ-5.) |
| TC-CA-012 | One minute after the cut-off | P0. Now = C + 1 min (remaining 23 h 59 min). | 1. Try to cancel A1 online. | Online cancellation is not completed. A1 remains booked. |
| TC-CA-013 | 23 hours before start | P0. S = Now + 23 h. | 1. Try to cancel A1 online. | Online cancellation is not completed. A1 remains booked. |
| TC-CA-014 | One hour before start | P0. S = Now + 1 h. | 1. Try to cancel A1 online. | Online cancellation is not completed. A1 remains booked. |
| TC-CA-015 | Appointment starting right now (remaining 0) | P0. Now = S. | 1. Try to cancel A1 online. | Online cancellation is not completed. Whether any cancellation is possible at all is not defined (OQ-6). |
| TC-CA-016 | Appointment already in the past | P0. S = Now minus 1 h. | 1. Try to cancel A1 online. | Online cancellation is not completed. Behaviour for past appointments (no-show, missed) is not defined (OQ-6). |
| TC-CA-017 | The Cancel option as the cut-off passes while the page is open | P0. Now = C minus 2 min. A1 details page is open with the Cancel button visible. | 1. Wait until Now = C + 1 min without reloading. 2. Press Cancel and confirm. | The server decides on current time: the cancellation is rejected, A1 stays booked, and the patient is not told it was cancelled. No inconsistent state between the page and the stored status. |
| TC-CA-018 | Confirmation dialog opened before the cut-off, confirmed after it | P0. Now = C minus 1 min. | 1. Press Cancel (confirmation dialog opens). 2. Wait until Now = C + 1 min. 3. Confirm. | Result is deterministic: the time that counts (when the dialog was opened or when the request is processed) is not defined (OQ-3). Record the actual result. The patient must not be shown "cancelled" while the system keeps the appointment, or the reverse. |
| TC-CA-019 | Last minute request that is processed after the cut-off | P0. Request sent at C minus 1 s with a network delay so the server receives it at C + 1 s. | 1. Send the cancel request. | Pending OQ-3 (request time or processing time). Result must be consistent in UI, stored status and any confirmation. |
| TC-CA-020 | Appointment on the next day at the same time of day | P0. Booked for tomorrow 10:00. Now = today 10:00 (exactly 24 h) and then today 10:01. | 1. Try to cancel at each time. | 10:00: pending OQ-2. 10:01: online cancellation not completed. |
| TC-CA-021 | Appointment shortly after midnight, 24 hours back crosses midnight | P0. S = 00:30 on day D. Now = 00:29 on day D-1, then 00:31 on day D-1. | 1. Try to cancel at each time. | 00:29 D-1: accepted (more than 24 h left). 00:31 D-1: online cancellation not completed. The rule counts 24 hours, not calendar days. |
| TC-CA-022 | Daylight saving change between now and the appointment | P0. Time zone with DST. The clocks change between Now and S. Test with S that is 24 h of elapsed time away and 24 h of wall-clock time away (these differ by 1 h). | 1. Try to cancel at both moments. | Pending OQ-1 (is "24 hours" elapsed time or wall-clock time). Result must be deterministic and documented. |
| TC-CA-023 | Patient and clinic in different time zones | P0. Patient's device time zone differs from the clinic time zone by several hours. S is shortly before or after C. | 1. Try to cancel online from the patient's device. | The result follows the single reference time zone (OQ-1). The device time zone and device clock do not change the result. |
| TC-CA-024 | Appointment booked less than 24 hours before its start | P0. Appointment A4 created at Now with S = Now + 5 h. | 1. Try to cancel A4 online immediately. | Online cancellation is not completed (less than 24 h to start). Whether the booking itself is allowed this late is not defined (OQ-7). |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-025 | Online cancel attempt inside 24 hours is not applied | P0. S = Now + 10 h. | 1. Open A1. 2. Check the Cancel control. 3. If it is available, press it and confirm. | Online cancellation is not completed and A1 stays booked. Whether the control is hidden, disabled, or shows a message is per OQ-4. |
| TC-CA-026 | No charge is created for an attempt inside 24 hours | P0. S = Now + 10 h. Patient has a stored payment method (if the product has payments). | 1. Try to cancel A1 online. 2. Check billing/payment records. | No cancellation fee or other charge results from the online attempt. (What a late cancellation by phone costs is not defined, OQ-5.) |
| TC-CA-027 | Server-side enforcement (bypass the UI) | P0. S = Now + 10 h. A way to send requests directly (API client or edited page). | 1. Send the cancel request for A1 directly to the cancellation endpoint. | The server rejects it with a client error (not a 5xx). A1 stays booked. The 24-hour rule is not enforced only in the browser. |
| TC-CA-028 | Tampered client time or tampered request time field | P0. S = Now + 10 h. Device clock set 3 days back, or a timestamp parameter in the request changed. | 1. Try to cancel A1 online. | Rejected. The decision uses server time. |
| TC-CA-029 | Cancel an appointment of another patient | P0. Another patient P2 has an appointment A5 with S = Now + 5 days. | 1. As P1, send a cancel request with the identifier of A5. | Rejected (403 or 404). A5 stays booked. |
| TC-CA-030 | Cancel without being logged in | Session expired or logged out. A1 exists. | 1. Try to open the cancel action or send the request directly. | Login is required. No cancellation happens. |
| TC-CA-031 | Cancel an already cancelled appointment | P0. A1 already cancelled online. | 1. Send the cancel request for A1 again (stale page or direct request). | No error page, no second cancellation record, no fee. A clear message or a neutral result (exact response per OQ-8). |
| TC-CA-032 | Double click on the confirm button | P0. S = Now + 5 days. | 1. Press Confirm twice quickly. | Exactly one cancellation is recorded. No duplicate notifications. No error shown to the patient for the legitimate request. |
| TC-CA-033 | Two simultaneous cancel requests (two devices) | P0. S = Now + 5 days. P1 logged in on two devices. | 1. Send the cancel request from both devices at the same time. | Exactly one succeeds. The final state is cancelled once. No inconsistent state. |
| TC-CA-034 | Cancel and a clinic-side change at the same moment | P0. S = Now + 5 days. The clinic reschedules or cancels A1 at the same time. | 1. Patient presses Cancel while the clinic changes A1. | Final state is consistent. The patient is not shown a success for an appointment that no longer exists in that form. Expected rules per OQ-10. |
| TC-CA-035 | Cancel after the appointment was rescheduled | P0. A1 was moved from S1 (inside 24 h) to S2 (more than 24 h away). | 1. Try to cancel A1 online. | The decision uses the current start time S2, not the original S1. (Whether rescheduling is possible and which time counts is in OQ-10.) |
| TC-CA-036 | Network failure during cancellation | P0. S = Now + 5 days. Network can be cut. | 1. Press Confirm. 2. Cut the network before the response arrives. 3. Reconnect and check A1. | The patient sees an error or can check the status. A1 is not left in an unclear state: it is either cancelled or still booked, and the display agrees with the stored state. |
| TC-CA-037 | Injection or malformed identifiers | P0. | 1. Send a cancel request with an appointment identifier such as `' OR 1=1 --`, an empty value, a negative number, or a very long string. | Rejected with a validation error. No data is changed, and no server error is returned. |
| TC-CA-038 | Users without the right to manage appointments | A user type exists that cannot manage appointments online (for example a guest or limited account). | 1. Try to cancel an appointment. | Rejected. Which roles may cancel (for example a parent or caregiver for a dependent) is not defined (OQ-11). |
| TC-CA-039 | Cancel an appointment of a type that may be excluded | P0. Appointment of another type (first visit, procedure, telehealth, group class), if the product has types. | 1. Try to cancel online more than 24 h before start. | Pending OQ-12. Verify against the documented rule. The requirement as written covers "an appointment" without exceptions. |

## Information and communication

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-040 | Patient is told about the rule | P0. Appointments page and booking confirmation available. | 1. Check where the cancellation rule is shown (appointments page, confirmation email or message). | If the product shows the rule, the stated period is 24 hours and agrees with the system behaviour. Whether it must be shown at all is not defined (OQ-4). |
| TC-CA-041 | Confirmation of an online cancellation | P0. TC-CA-001 completed. | 1. Check the on-screen result. 2. Check email, SMS or push, if any. | A confirmation is given on screen. Whether an email, SMS or push notification is sent is per OQ-8. If sent, it has the right appointment, date and time, and says no fee. |
| TC-CA-042 | Information given for late cancellation | P0. S = Now + 10 h. | 1. Open A1 and look for what the system says about cancelling. | The patient is not left without direction. The requirement says phone, but what is shown (number, opening hours, wording) is not defined (OQ-4). |
| TC-CA-043 | Accessibility and device coverage of the Cancel flow | P0. S = Now + 5 days. | 1. Run TC-CA-001 with keyboard only, with a screen reader and at mobile width. 2. Repeat on each supported browser and the mobile app, if one exists. | Cancel and the confirmation are reachable and understandable in all of them. The rule is applied identically in all channels (web, mobile app). |
| TC-CA-044 | Language and time format of the cancel messages | P0. User interface in each supported language. | 1. Open A1 and cancel. | Start time and the "24 hours" rule are shown in the correct local format and wording, and show the same time zone as the booking (OQ-1). |

## Open questions (the requirement is silent; none of these is assumed in the expected results)

1. OQ-1: Which time zone and which kind of hours define "24 hours before its start time": the clinic's, the patient's, or the server's time zone? Is it 24 hours of elapsed time or wall-clock time when the clocks change (DST)?
2. OQ-2: At exactly 24:00:00 before the start, is online cancellation still allowed ("up to" inclusive) or already closed? What time precision applies (seconds or minutes)?
3. OQ-3: Which moment counts: when the patient opens the cancel dialog or presses Confirm, when the request reaches the server, or when it is processed?
4. OQ-4: What does the patient see when the 24 hours have passed: is the Cancel control hidden, disabled, or shown with a message? Is a phone number, opening hours, or an explanation displayed? Is the rule shown at booking and in reminders?
5. OQ-5: Is a later cancellation by phone also free, or is a fee charged? "Free of charge" is stated only for online cancellation up to 24 hours. What happens for a no-show?
6. OQ-6: What is possible when the appointment has already started or is in the past (cancel, mark as missed, no action)?
7. OQ-7: Can a patient book an appointment that starts in less than 24 hours? If yes, can it be cancelled online at all?
8. OQ-8: What are the exact messages, status names (for example "Cancelled"), and notifications (email, SMS, push) after an online cancellation? Is the cancelled appointment kept in the history?
9. OQ-9: Is the freed slot released for other patients immediately? Are there limits on the number of cancellations, or on rebooking after a cancellation?
10. OQ-10: Can the patient reschedule (move) an appointment online? If yes, does the same 24-hour rule apply, and is the original or the new start time used? Can the clinic cancel or change an appointment, and what is then the patient's right?
11. OQ-11: Who may cancel: only the patient themselves, or also a parent, guardian, caregiver or proxy account for a dependent? Can the clinic staff cancel on behalf of the patient?
12. OQ-12: Does the rule apply to all appointment types, providers, locations and services (first visits, procedures, telehealth, group sessions, recurring or series bookings)? Are there exceptions (urgent care, emergencies, medical reasons, system outage)?
13. OQ-13: How is a phone cancellation recorded and verified (identity check, who enters it, when it takes effect), and is it logged in the same appointment status as an online one?
14. OQ-14: What if the phone line is closed (night, weekend, holiday) and the appointment is inside 24 hours? Is there another channel (email, chat) or is the appointment simply kept?
15. OQ-15: Are there audit, privacy or retention requirements for the cancellation record (health data), and is the patient's reason for cancelling collected?
16. OQ-16: Is a series of recurring appointments cancelled as a whole or one by one, and is the 24 hours counted for each occurrence?
17. OQ-17: Is the Cancel function available in all channels (web, mobile app, patient portal, email link, SMS link) and are the same rules applied everywhere?

## Coverage summary

- Positive: TC-CA-001 to TC-CA-007
- Boundary (cut-off at S minus 24 h and time handling): TC-CA-008 to TC-CA-024 (TC-CA-010, 018, 019 and 022 pending open questions)
- Negative and robustness: TC-CA-025 to TC-CA-039
- Information and communication: TC-CA-040 to TC-CA-044
- Cases whose final expected result depends on an open question: TC-CA-005, 007, 010, 015, 016, 018, 019, 022, 023, 024, 031, 034, 035, 038, 039, 041, 042
