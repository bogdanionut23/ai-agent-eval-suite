# Test cases: Online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Online cancellation is available while the time remaining until the appointment start is more than 24 hours. The exact boundary (exactly 24:00:00) is not defined and is handled in OQ-1.
- Within 24 hours of the start, the requirement says only that cancellation "must be made by phone". It does not say what the online channel shows, whether the phone cancellation is free, or whether it is allowed at all after the start. Those expected results are marked "see OQ-n" or TBC and are not invented.
- "Free of charge" is read as: no fee is charged for an online cancellation made in time. Which fees could exist is not stated (OQ-5).
- Phone cancellation is a manual channel (reception/call centre). Test cases for it verify only what the requirement states, namely that it is the route for late cancellations.
- Test data: patient `P1` (logged in, owns appointments), patient `P2` (second patient, for isolation tests). Appointments are created with a controllable start time `S`. "Now" is the server time at the moment of the action. Tests need a controllable clock or appointments created at a precise offset from now.
- No expected result invents UI wording, redirect targets or notification content. Where the text is unspecified the expected result says "a message is shown" and the wording is an open question.

Common preconditions (P0): the patient has an account, is logged in, and has at least one booked appointment, visible in the appointment list.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-001 | Cancel online well before the limit (several days ahead) | P0. Appointment A1 starts at now + 7 days. | 1. Open the appointment list. 2. Select A1. 3. Choose Cancel. 4. Confirm (if a confirmation step exists). | The cancellation succeeds online. A1 is no longer active (cancelled status or removed, see OQ-9). No fee is charged. |
| TC-CA-002 | Cancel online at 48 hours before start | P0. A1 starts at now + 48 h. | Cancel A1 online. | Cancellation succeeds. No fee is charged. |
| TC-CA-003 | Cancel online at 25 hours before start | P0. A1 starts at now + 25 h. | Cancel A1 online. | Cancellation succeeds. No fee is charged. |
| TC-CA-004 | Cancelled appointment is shown as cancelled and the slot is no longer held | P0. TC-CA-001 passed. | 1. Reload the appointment list. 2. Log out and log in again. 3. Check the appointment list again. | A1 is shown as cancelled (or absent) consistently after reload and re-login. Whether the slot is released for other patients is not stated (OQ-8). |
| TC-CA-005 | Only the selected appointment is cancelled | P0. Appointments A1 (now + 5 days) and A2 (now + 6 days). | Cancel A1 online. | A1 is cancelled. A2 is unchanged and still active. |
| TC-CA-006 | Online cancellation is free of charge | P0. Appointment A1 at now + 3 days. If the system holds payments or deposits, a prepayment exists (see OQ-5). | 1. Cancel A1 online. 2. Check the account, invoices and payment records. | No cancellation fee appears anywhere. If a prepayment existed, what happens to it is not stated (OQ-5). |
| TC-CA-007 | Cancellation confirmation is shown to the patient | P0. A1 at now + 3 days. | Cancel A1 online. | The patient sees that the cancellation was successful (message or status change). Wording and any confirmation email are not stated (OQ-7). |
| TC-CA-008 | Patient can book a new appointment after cancelling | P0. TC-CA-001 passed. | Book a new appointment for a free slot. | The booking works normally. The earlier cancellation has no effect on new bookings (unless a rule exists, see OQ-10). |

## Boundary (24-hour limit)

Let S be the appointment start time. "Now" is the server time at the moment of the click or request.

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-009 | 24 h 01 min before start (just outside the window) | P0. A1 with S = now + 24:01:00 at the time of the action (use a controlled clock). | Cancel A1 online. | Cancellation succeeds, free of charge. |
| TC-CA-010 | 24 h 00 min 01 s before start | P0. S = now + 24:00:01. | Cancel A1 online. | Cancellation succeeds, free of charge. (More than 24 hours remain.) |
| TC-CA-011 | Exactly 24 h 00 min 00 s before start | P0. S = now + 24:00:00.000. | Cancel A1 online. | Not defined by the requirement ("up to 24 hours before" may be inclusive or exclusive). **[Blocked by OQ-1]** Record the actual result and confirm with the product owner. The result must be deterministic and the same on repeated runs. |
| TC-CA-012 | 23 h 59 min 59 s before start | P0. S = now + 23:59:59. | 1. Open the appointment. 2. Try to cancel online. | Online cancellation is not possible. The patient is directed to cancel by phone (how: see OQ-6). The appointment stays active. |
| TC-CA-013 | 23 h 59 min before start | P0. S = now + 23:59. | Try to cancel online. | Same as TC-CA-012. |
| TC-CA-014 | 12 hours before start | P0. S = now + 12 h. | Try to cancel online. | Online cancellation is not possible. The appointment stays active. |
| TC-CA-015 | 1 minute before start | P0. S = now + 1 min. | Try to cancel online. | Online cancellation is not possible. The appointment stays active. |
| TC-CA-016 | Appointment already started (S = now - 1 min) | P0. S is 1 minute in the past. | Try to cancel online. | Online cancellation is not possible. What can be done afterwards (phone cancellation, no-show treatment) is not stated. **[Blocked by OQ-3]** |
| TC-CA-017 | Appointment in the past (yesterday) | P0. Past appointment in the history. | Open the appointment. Look for a Cancel option. | No online cancellation is offered for past appointments. Behaviour of phone cancellation for past appointments: see OQ-3. |
| TC-CA-018 | The Cancel button stays visible while the page is open and the window closes | P0. Appointment at S = now + 24:05:00. The appointment page is opened and left open. | 1. Wait until now + 24:00 passes (about 5 minutes). 2. Click Cancel on the stale page. | The server re-checks the time. The cancellation is rejected because less than 24 hours remain (the exact boundary per OQ-1). The patient is informed. The appointment stays active. No fee is charged. |
| TC-CA-019 | Cancel dialog opened inside the window, confirmed after it closes | P0. S = now + 24:02:00. | 1. Click Cancel and keep the confirmation dialog open. 2. Wait 3 minutes (now is within 24 h of S). 3. Confirm. | The decision uses the time of the confirmation, or the time the dialog was opened. **[Blocked by OQ-2]** The outcome must be consistent: the patient is never told "cancelled" while the system keeps the appointment, or the reverse. |
| TC-CA-020 | Appointment starts just after midnight (day boundary) | P0. S = tomorrow 00:30, now = today 00:20 (24 h 10 min before). Then, in a separate run, now = today 00:40. | Try to cancel online in each run. | First run: succeeds. Second run: rejected (23 h 50 min remain). The rule is on elapsed time, not on calendar dates ("24 hours" is not "the day before"). |
| TC-CA-021 | Time zone difference between patient and clinic | P0. Patient's device time zone differs from the clinic's time zone. S shown in clinic time. Test at 24 h 05 min and at 23 h 55 min before S. | Try to cancel online in both runs. | Result is based on the time zone defined in OQ-4. The start time shown to the patient and the time used for the rule are the same instant. At 24 h 05 min: allowed. At 23 h 55 min: not allowed (if the zone is defined consistently). **[Blocked by OQ-4]** |
| TC-CA-022 | Daylight saving change between now and S | P0. S is on a day where the clocks change (23 or 25 hour day). Test 24 elapsed hours before S and 24 wall-clock hours before S. | Try to cancel online. | Whether "24 hours" means 24 elapsed hours or the same wall-clock time on the previous day is not stated. **[Blocked by OQ-4]** Record the actual behaviour. |
| TC-CA-023 | Client clock changed | P0. S = now + 20 h. Set the device clock 5 hours back so that it looks like 25 h before S. | Try to cancel online. | The server uses server time. The cancellation is rejected. A modified client clock cannot extend the window. |
| TC-CA-024 | Appointment rescheduled to a later time, then cancelled | P0. A1 at now + 10 h. The patient (or the clinic) moves it to now + 40 h. | Cancel A1 online. | Whether rescheduling exists and how the rule applies is not stated (OQ-11). If it exists, the rule must use the current start time, not the original one. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-025 | Online cancellation attempted less than 24 h before start (UI) | P0. S = now + 6 h. | 1. Open the appointment. 2. Look for the Cancel option. | The patient cannot cancel online. The Cancel option is hidden, disabled, or shows a message. Which one is shown is not stated (OQ-6). The appointment stays active and no fee is charged online. |
| TC-CA-026 | Late cancellation sent directly to the API / URL | P0. S = now + 6 h. Access to the request layer. | Send the cancel request for this appointment directly, with a valid session. | The server rejects the request (4xx, not 500). The appointment stays active. The rule is enforced on the server, not only in the UI. |
| TC-CA-027 | Message shown for a late cancellation points to the phone route | P0. S = now + 6 h. | Try to cancel online. | The patient is told that a cancellation at this time must be made by phone. Whether the phone number is shown and the wording are not stated (OQ-6). |
| TC-CA-028 | Phone cancellation within 24 h of start | P0. S = now + 6 h. Access to the clinic phone channel (reception tests it). | Call and ask to cancel the appointment. | The requirement says late cancellations "must be made by phone". Whether reception can cancel it, whether it is free, and whether the system records the channel is not stated. **[Blocked by OQ-5, OQ-12]** |
| TC-CA-029 | Cancel an already cancelled appointment | P0. A1 was cancelled online in TC-CA-001. | Send the cancel request again (stale page, back button, API). | Rejected or ignored without error. No duplicate cancellation, no duplicate fee, no duplicate notification. |
| TC-CA-030 | Double click / repeated submit of Cancel | P0. A1 at now + 3 days. | Click the confirm button twice quickly. | The appointment is cancelled once. One cancellation record, one confirmation. No server error. |
| TC-CA-031 | Cancel another patient's appointment | P0. P1 and P2 each have an appointment. | As P1, send the cancel request for P2's appointment ID (change the ID in the URL or API request). | Rejected (403 or 404). P2's appointment is unchanged. |
| TC-CA-032 | Cancel while not authenticated | Session expired or logged out. A1 at now + 3 days. | Send the cancel request without a valid session (stale page, API). | The request is refused (login required, 401/403). A1 is unchanged. |
| TC-CA-033 | Non-existent appointment ID | P0. | Send the cancel request for an ID that does not exist. | Rejected with a not-found error (4xx). No server error, no information leak. |
| TC-CA-034 | Invalid or manipulated appointment ID | P0. | Send the cancel request with an empty ID, a negative number, a string, and `' OR 1=1 --`. | Rejected with a validation error. No server error. No other appointment is affected. |
| TC-CA-035 | Tampered time value in the request | P0. S = now + 6 h. | Send the cancel request and add or change a client-supplied time value (for example "now" or the appointment start time) in the payload. | The server ignores client-supplied times and uses its own data. The cancellation is rejected. |
| TC-CA-036 | Cancel confirmation declined | P0. A1 at now + 3 days. A confirmation step exists. | 1. Choose Cancel. 2. Decline (No / Back / close dialog). | The appointment stays active. Nothing is changed and no message about cancellation is sent. |
| TC-CA-037 | Failure during cancellation (server or network error) | P0. A1 at now + 3 days. Simulate a failure after the click. | 1. Click confirm. 2. Cut the network or force a server error. | An error message is shown. The appointment is either fully cancelled or fully active, never half-cancelled. The patient can retry. After the retry there is no duplicate. |
| TC-CA-038 | Concurrent actions on the same appointment | P0. A1 at now + 3 days. Two sessions of the same patient (or the patient and the clinic staff). | Cancel in both sessions at the same moment. | One cancellation is recorded. The second session gets a defined result (already cancelled). No inconsistent state. |
| TC-CA-039 | Clinic cancels or changes the appointment while the patient is cancelling | P0. A1 at now + 3 days. Staff action possible. | Staff cancels or moves A1 while the patient has the cancel dialog open. Patient confirms. | The result is consistent and the patient is told the actual state. Rules for staff changes are not stated (OQ-11). |
| TC-CA-040 | Cancel does not remove or change other data | P0. A1 at now + 3 days; the patient has other appointments, documents and personal data. | Cancel A1. | Only A1 changes. Patient profile, other appointments and documents are unchanged. |

## Display and communication

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-041 | Cancellation deadline shown before cancelling | P0. Appointment at now + 3 days. | Open the appointment details. | Whether the 24-hour rule is displayed is not stated (OQ-7). If it is shown, the displayed deadline equals the rule actually enforced (to the minute), in the time zone of OQ-4. |
| TC-CA-042 | Cancel option available on every online entry point | P0. Appointment at now + 3 days. | Check the web site, mobile web and the app (those that exist). | The same rule applies in every channel: allowed at more than 24 h, not allowed at less than 24 h. |
| TC-CA-043 | Confirmation email or SMS after cancellation | P0. A1 at now + 3 days. Test mailbox available. | Cancel A1. Check the mailbox and phone. | Not required by the requirement (OQ-7). If sent, it contains the correct appointment data and says the cancellation was free. |
| TC-CA-044 | Accessibility of the cancel flow | P0. | Walk through the cancel flow with keyboard only and with a screen reader. | Controls are labelled and reachable, the success or error message is announced. |

## Open questions (requirement silent or ambiguous; no behaviour was invented)

1. OQ-1: Is the boundary inclusive or exclusive? Can the patient cancel online at exactly 24:00:00 before the start ("up to 24 hours before" could mean at least 24 hours remaining, or more than 24 hours)? What precision is used (minutes or seconds)?
2. OQ-2: At which moment is the 24-hour rule checked: when the patient opens the appointment, when the Cancel button is clicked, or when the confirmation is submitted? What if the window closes between these steps?
3. OQ-3: What happens after the start time has passed (late arrival, no-show, past appointment)? Can the appointment still be cancelled by phone? Is it treated as a no-show?
4. OQ-4: Which time zone defines the start time and "now" (clinic, patient, server)? How is the 24 hours counted across a daylight saving change (24 elapsed hours or the same wall-clock time)?
5. OQ-5: "Free of charge" is stated only for the online cancellation before the deadline. Is a late cancellation by phone also free, or is there a fee? Which fees exist at all (cancellation fee, no-show fee, prepayment or deposit)? Is a prepayment refunded, and when?
6. OQ-6: What does the online channel show within 24 hours: hidden button, disabled button, or a message? Does the message show the clinic phone number and opening hours? What if the clinic is closed (night, weekend) and the appointment starts in a few hours? Is there any alternative to phone (email, chat, callback request)?
7. OQ-7: Must the 24-hour rule be displayed to the patient before or at booking? Must the patient receive a confirmation (screen, email, SMS) after cancelling? What are the exact message texts and languages?
8. OQ-8: Is the cancelled slot released immediately for other patients (including the waiting list)? Is the cancelled appointment kept in the history, and for how long?
9. OQ-9: How is a cancelled appointment represented in the appointment list (status "cancelled", removed, hidden)?
10. OQ-10: Are there limits on the number of cancellations per patient (for example repeated cancellations) or consequences for a patient who cancels often?
11. OQ-11: Does the rule also apply to rescheduling (moving an appointment)? What if the clinic or the doctor cancels or moves the appointment, or the patient has a recurring series? Does the 24 hours apply to the whole series or to each appointment?
12. OQ-12: Who may cancel by phone and who verifies the caller's identity? Is the phone cancellation recorded in the system (channel, time, staff member)? Is there an audit trail for online cancellations?
13. OQ-13: Does the rule apply to all appointment types (first visit, follow-up, telemedicine, procedures, tests), all doctors and all locations, or are there exceptions (urgent, emergency, specialist, group appointments)?
14. OQ-14: Can someone other than the patient (a parent or guardian, a carer, a representative) cancel on the patient's behalf? Does the rule differ for minors or for patients without online accounts?
15. OQ-15: Are there non-functional expectations (response time of the cancel action, availability, data protection and logging of health-related data)?

## Coverage summary

- Positive: TC-CA-001 to TC-CA-008
- Boundary (24-hour limit): TC-CA-009 to TC-CA-024. TC-CA-011, 016, 019, 021 and 022 are blocked until OQ-1, OQ-2, OQ-3 and OQ-4 are answered.
- Negative: TC-CA-025 to TC-CA-040. TC-CA-028 is blocked by OQ-5 and OQ-12.
- Display and communication: TC-CA-041 to TC-CA-044. Their expected results depend on OQ-7.
- Total: 44 test cases.
