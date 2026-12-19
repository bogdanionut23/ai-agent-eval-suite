# Test cases: Online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- "Up to 24 hours before start time" is read as: online cancellation is possible while the remaining time to the start is 24:00:00 or more. Exactly 24:00:00 is treated as TBC (see OQ-1). Cases marked [OQ-n] cannot be finalised until the question is answered.
- "Free of charge" is read as: no fee is charged for an online cancellation inside the window.
- Where the requirement is silent (what the UI shows after the deadline, whether a fee applies by phone, who may cancel), the expected result says "per OQ-n" and no behaviour is invented.
- Let S = appointment start time and N = the current server time. Time-based cases need a controllable clock or test appointments created at known offsets from S.
- Test data: patient P1 (logged in, owner of the appointments), patient P2 (another patient), appointments A1 to A6 in status "booked", at different offsets from N.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-01 | Cancel online well before the deadline (several days ahead) | P1 logged in. A1 starts in 7 days. | 1. Open "My appointments". 2. Select A1. 3. Choose Cancel. 4. Confirm. | A1 is cancelled. No fee is charged or shown. A confirmation is shown. A1 no longer appears as an active appointment. |
| TC-02 | Cancel online 48 hours before start | A2 starts in 48 h. | Cancel A2 online. | Cancelled, no fee. |
| TC-03 | Cancel online 25 hours before start | A3 starts in 25 h. | Cancel A3 online. | Cancelled, no fee. |
| TC-04 | Cancelled slot is released | A1 cancelled (TC-01). Another patient can search slots. | 1. As P2, search for the slot of A1. | The slot is available again [OQ-9]. |
| TC-05 | Cancellation is reflected everywhere for the patient | A1 cancelled. | Check the appointment list, the calendar view, and any email or SMS reminders. | Status is "cancelled" consistently. No reminder is sent for a cancelled appointment [OQ-8]. |
| TC-06 | Cancellation from every online channel | A1 starts in 7 days. Channels: web, mobile app (if they exist). | Cancel one appointment per channel. | Same result and the same rule on each channel [OQ-10]. |

## Boundary (the 24-hour limit)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-07 | 24 h 01 min before start | S - N = 24:01:00. | Cancel online. | Cancelled, no fee. |
| TC-08 | 24 h 00 min 01 s before start | S - N = 24:00:01. | Cancel online. | Cancelled, no fee (still more than 24 h). |
| TC-09 | Exactly 24 h 00 min 00 s before start | S - N = 24:00:00. | Attempt the online cancellation. | Not defined: "up to 24 hours before" may include or exclude the exact limit [OQ-1]. Record the actual outcome. Result must be deterministic and the same on repeated runs. Do not mark pass or fail until clarified. |
| TC-10 | 23 h 59 min 59 s before start | S - N = 23:59:59. | Attempt the online cancellation. | Online cancellation is not possible (less than 24 h). The patient is not charged by this action. What the UI shows (disabled button, message, phone number) is per OQ-3. |
| TC-11 | 23 h 59 min before start | S - N = 23:59:00. | Attempt the online cancellation. | Same as TC-10. |
| TC-12 | 1 minute before start | S - N = 00:01:00. | Attempt the online cancellation. | Not possible online. Phone cancellation is the stated route. |
| TC-13 | Appointment has already started | N = S + 5 min. | Attempt the online cancellation. | Not possible online. Whether a phone cancellation is still allowed after the start is per OQ-4. |
| TC-14 | Appointment already in the past | S was yesterday. | Attempt the online cancellation. | Not possible. No state change. |
| TC-15 | Deadline passes while the cancel page is open | A4 starts at S. Cancel page opened at S - 24:10, confirm clicked at S - 23:50. | 1. Open the cancel dialog. 2. Wait until the deadline passes. 3. Click Confirm. | The server decides on the time of the confirm request, not the time the page was opened. Cancellation is rejected with a clear message. Which time counts (page open or submit) is per OQ-2. No partial state. |
| TC-16 | Appointment on the day the clocks change (DST) | Appointment on the night or morning of a DST change, in the clinic's time zone. | Attempt the online cancellation at 23:59 and 24:01 of real elapsed time before the start. | The 24 hours are measured as real elapsed time or wall-clock time as defined in OQ-5. Result is the same in the UI and on the server. |
| TC-17 | Patient in a different time zone from the clinic | Patient device time zone differs from the clinic by several hours. | Attempt the online cancellation around the 24-hour mark. | The deadline is evaluated in the time zone defined by OQ-5, regardless of the device time zone. |
| TC-18 | Appointment created shortly before its start (less than 24 h from booking) | A5 booked at S - 3 h. | Open A5 and look for online cancellation. | Online cancellation not available, because it is already inside 24 h. Whether a longer rule applies to late bookings is per OQ-6. |
| TC-19 | Appointment at midnight / start time 00:00 | S = 00:00 on date D. Cancel at D-1 00:00 minus a few seconds, then at D-1 00:00 plus a few seconds, in separate runs. | Attempt the cancellation. | Boundary behaves as in TC-08 and TC-10 (24 h is counted from 00:00 of day D, not from the end of the previous day). |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-20 | Late cancellation is refused online and the phone route is shown | A6 starts in 5 h. | 1. Open A6. 2. Try to cancel. | The cancel action is unavailable or refused. The patient is informed that cancellation must be made by phone. Exact wording and whether a phone number is shown is per OQ-3. A6 stays booked. |
| TC-21 | Late cancellation via direct API call | A6 starts in 5 h. A valid session of P1. | Send the cancel request directly to the endpoint, skipping the UI. | The server rejects it with a client error (4xx) and a clear message. A6 stays booked. The rule is enforced on the server, not only in the UI. |
| TC-22 | Cancel button hidden or disabled, but URL / request replayed | A button was shown earlier (page stale), deadline has passed. | Click Cancel on a stale page, or replay an earlier request. | Rejected by the server. No cancellation, no fee. |
| TC-23 | Tampered client clock | Device clock set back by 2 days. A6 starts in 5 h. | Attempt the online cancellation. | Rejected. The server time is used, not the client time. |
| TC-24 | Cancel an appointment of another patient | P1 logged in. Appointment B1 belongs to P2 and starts in 7 days. | Send the cancel request for B1 as P1 (change the id in the request or URL). | Rejected (403 or 404). B1 is unchanged. Whether a delegate such as a parent or caregiver may cancel is per OQ-7. |
| TC-25 | Not logged in / expired session | Session expired. | Try to cancel through a saved link or API call. | Redirected to login or rejected (401). No cancellation. Whether a guest link from an email is allowed is per OQ-10. |
| TC-26 | Cancel an already cancelled appointment | A1 already cancelled. | Repeat the cancel request. | Rejected or handled idempotently with a clear message. No second refund, no second notification, no error page. |
| TC-27 | Cancel an appointment that is already completed or marked as missed | Appointment with status "completed" or "no-show". | Try to cancel online. | Not possible. Status unchanged. |
| TC-28 | Cancel a non-existent appointment id | Valid session. | Send the cancel request with an id that does not exist, an empty id, and a malformed id. | 404 or validation error. No server error (5xx). |
| TC-29 | Injection in request parameters | Valid session. | Send `' OR 1=1 --` or `<script>alert(1)</script>` as the appointment id or reason text. | Rejected or safely handled. No script execution, no SQL error, no other appointment is cancelled. |
| TC-30 | Dismiss the confirmation dialog | A1 starts in 7 days. | 1. Choose Cancel. 2. Close or decline the confirmation. | A1 stays booked. Nothing changes. |
| TC-31 | Double click on Confirm | A1 starts in 7 days. | Click Confirm twice quickly. | Exactly one cancellation. No duplicate error or duplicate notification. |
| TC-32 | Cancel the same appointment from two sessions at the same time | A1 open in two browsers. | Confirm in both at (nearly) the same moment. | Exactly one succeeds. The other gets a clear message. Final status is "cancelled" once. |
| TC-33 | Appointment rescheduled or changed by the clinic, then cancel | Clinic moves A2 from 30 h away to 20 h away. | Try to cancel online. | The 24-hour rule uses the current (new) start time [OQ-11]. |
| TC-34 | Online cancellation fails (server or network error) | Simulate an error during the request. | Confirm the cancellation. | A clear error message. The appointment is not left half-cancelled (for example slot released but status "booked"). The patient can retry while still within the window. |

## Fee-related checks (the requirement says only "free of charge")

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-35 | No fee is charged for an online cancellation inside the window | Appointment with a deposit or prepayment, starts in 3 days (if prepayment exists). | Cancel online. | No cancellation fee. Whether a prepaid amount is refunded in full, and in what time, is per OQ-12. |
| TC-36 | Receipt or confirmation shows 0 EUR cancellation fee | A1 cancelled online. | Check the confirmation, email and invoice or account statement. | No fee line, or an explicit 0.00. Consistent everywhere. |
| TC-37 | Fee for a late cancellation by phone | A6 starts in 5 h, patient calls. | Cancel by phone. | Not defined by the requirement [OQ-12]. The case only checks that the result is consistent with the documented rule. |

## Phone cancellation (stated in the requirement, details unknown)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-38 | Late appointment cancelled by phone | A6 starts in 5 h. | Patient phones the clinic. Staff cancels A6. | A6 is cancelled in the system. Slot and notifications are handled as for an online cancellation. Authentication of the caller, accepted hours, and any fee are per OQ-12 and OQ-13. |
| TC-39 | Phone cancellation outside opening hours | A6 starts in 5 h; current time is outside phone opening hours (for example night). | Look for the phone route. | Not defined [OQ-13]. The test verifies that the patient is told how and when the phone cancellation is possible. |
| TC-40 | Early appointment cancelled by phone | A1 starts in 7 days. | Cancel by phone. | Not defined whether it is allowed [OQ-14]. Record the actual behaviour. |

## Open questions (the requirement is silent or ambiguous; not assumed above)

1. **OQ-1 Exact limit.** Is a cancellation at exactly 24:00:00 before the start allowed ("up to 24 hours" inclusive) or not? What precision is used (seconds, minutes)?
2. **OQ-2 Which time counts.** Is the 24 hours checked when the patient opens the cancel dialog, or when the confirm request reaches the server? Which clock is authoritative (server)?
3. **OQ-3 After the deadline: what does the patient see.** Is the cancel button hidden, disabled or shown with an error? Is the phone number displayed? What is the exact wording and the language?
4. **OQ-4 After the start.** Can an appointment still be cancelled by phone after it has started or been missed? How does the system treat it (no-show)?
5. **OQ-5 Time zone and DST.** Which time zone defines "start time" (clinic, patient)? Are the 24 hours real elapsed hours or wall-clock hours across a DST change?
6. **OQ-6 Late bookings.** If an appointment is booked less than 24 hours before its start, is online cancellation never available?
7. **OQ-7 Who can cancel.** Only the patient themselves, or also a parent, guardian, representative, or the clinic? Is there an account requirement (guest booking, cancel link)?
8. **OQ-8 Notifications.** Is a confirmation email or SMS sent after cancellation? Are the clinic or doctor notified? Are existing reminders cancelled?
9. **OQ-9 Slot release.** Is the slot released immediately for new bookings or a waiting list?
10. **OQ-10 Channels.** Does "online" include web, mobile app, patient portal, email link, chat? Is the rule the same on all channels?
11. **OQ-11 Rescheduling.** Does the 24-hour rule apply to rescheduling (moving) an appointment? If the clinic changes the start time, which time is used?
12. **OQ-12 Money.** What does "free of charge" imply for prepayments or deposits (refund amount, refund time)? Is there a fee for late cancellations by phone, and how much?
13. **OQ-13 Phone process.** Which phone number, opening hours, identity check, and confirmation does the phone cancellation need? Is the call logged?
14. **OQ-14 Early phone cancellation.** May a patient also cancel by phone earlier than 24 hours before the start (equivalent to online)?
15. **OQ-15 Appointment types.** Does the rule apply to all appointment types (first visit, follow-up, telemedicine, procedures, group sessions), doctors and locations, or are some exempt?
16. **OQ-16 Multiple appointments and series.** Can a series or several appointments be cancelled at once? Is the 24-hour rule applied to each separately?
17. **OQ-17 Reason and history.** Is a cancellation reason required? Is there a limit on the number of cancellations per patient, or a penalty for repeated late cancellations?
18. **OQ-18 Audit and data.** Must the cancellation (who, when, channel) be logged? How long is the cancelled appointment kept?
19. **OQ-19 Accessibility and performance.** Keyboard and screen reader operation, mobile usability, and response time are not specified.

## Coverage summary

- Positive: TC-01 to TC-06
- Boundary: TC-07 to TC-19 (TC-09 blocked by OQ-1; TC-15, TC-16, TC-17 depend on OQ-2 and OQ-5)
- Negative: TC-20 to TC-34
- Fee-related: TC-35 to TC-37 (TC-35 and TC-37 depend on OQ-12)
- Phone: TC-38 to TC-40 (all depend on OQ-12 to OQ-14)
