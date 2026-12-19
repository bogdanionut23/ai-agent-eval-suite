# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Let S = appointment start time and T = the moment the patient submits the online cancellation. The cut-off is S minus 24 hours.
- "Up to 24 hours before" is read as: a cancellation made more than 24 hours before S is allowed online. The exact point (S minus 24:00:00) is not defined and is covered by open questions (OQ-1). Cases at that point are marked **[Blocked by OQ-1]**.
- "Later cancellations must be made by phone" is read as: online cancellation is not available inside the last 24 hours. What the phone cancellation costs, who handles it and what the system does are not stated (see OQ-5, OQ-6). No expected result below depends on them.
- "Free of charge" is read as: no fee is charged for an online cancellation made in time. How a fee, deposit or refund works is not stated (see OQ-6).
- Where the requirement is silent, the expected result says "per OQ-n". No behaviour is invented.
- Time-based tests need a controllable clock (or a test appointment created close to the current time).

Common preconditions (P0): the patient has an account, is logged in, and has at least one booked, future appointment A that belongs to them. Test appointment start time is S.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-001 | Cancel well before the cut-off (several days) | P0. S is 7 days from now. | 1. Open "My appointments". 2. Select A. 3. Choose Cancel and confirm. | The cancellation is accepted online. A is shown as cancelled. No fee is charged. |
| TC-CA-002 | Cancel 48 hours before start | P0. T = S minus 48 h. | Same as TC-CA-001. | Accepted online, free of charge. |
| TC-CA-003 | Cancel 24 hours and 1 minute before start | P0. T = S minus 24:01. | Same as TC-CA-001. | Accepted online, free of charge. |
| TC-CA-004 | Cancel 24 hours and 1 second before start | P0. T = S minus 24:00:01. | Same as TC-CA-001. | Accepted online, free of charge. |
| TC-CA-005 | Cancelled appointment no longer shown as upcoming | P0. TC-CA-001 completed. | 1. Reload "My appointments". 2. Log out and log in again. | A is not listed as an active upcoming appointment. The state is the same after reload and re-login. How it is displayed (hidden, or listed as cancelled): per OQ-8. |
| TC-CA-006 | Confirmation of the cancellation | P0. TC-CA-001 completed. | 1. Observe the screen after confirming. | The patient sees that the cancellation succeeded. The exact wording is per OQ-8. |
| TC-CA-007 | Cancel one of several appointments | P0. The patient has appointments A1 and A2, both more than 24 h away. | 1. Cancel A1. 2. Check A2. | Only A1 is cancelled. A2 is unchanged. |
| TC-CA-008 | No charge recorded for an in-time cancellation | P0. T = S minus 30 h. | 1. Cancel online. 2. Check the account, invoices and payment history. | No fee or charge appears for this cancellation. |

## Boundary (24-hour cut-off)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-009 | 24 hours and 1 minute before start | P0. T = S minus 24:01. | Attempt online cancellation. | Accepted online (same outcome as TC-CA-003). |
| TC-CA-010 | Exactly 24 hours before start **[Blocked by OQ-1]** | P0. T = S minus 24:00:00. | Attempt online cancellation. | Not defined by the requirement ("up to 24 hours before" does not say whether the exact moment is included). Record the actual result. Do not mark pass or fail until OQ-1 is answered. The result must be the same on every run. |
| TC-CA-011 | 23 hours 59 minutes before start | P0. T = S minus 23:59. | Attempt online cancellation. | Online cancellation is not possible. The patient is directed to phone, or the function is unavailable. The appointment stays booked. (Message wording: per OQ-4.) |
| TC-CA-012 | 23 hours 59 minutes 59 seconds before start | P0. T = S minus 23:59:59. | Attempt online cancellation. | Not possible online. The appointment stays booked. |
| TC-CA-013 | 1 hour before start | P0. T = S minus 1 h. | Attempt online cancellation. | Not possible online. The appointment stays booked. |
| TC-CA-014 | Moment of start (T = S) | P0. T = S. | Attempt online cancellation. | Not possible online (inside the last 24 hours). Whether the appointment is still shown as cancellable or active at that moment: per OQ-7. |
| TC-CA-015 | After the start time | P0. T = S plus 10 min. | Attempt online cancellation. | Not possible online. What is shown for a past appointment: per OQ-7. |
| TC-CA-016 | Cut-off is calculated from the start time, not from a calendar day | P0. Appointment at 09:00 on day D. | 1. Try to cancel at 08:59 on day D-1 (inside 24 h). 2. In a separate run, try at 09:01 on day D-2 and at 08:00 on day D-1 (still more than 24 h). | 08:59 on D-1 is not possible online. The runs at more than 24 h before are accepted. A "day before" rule must not replace the 24-hour rule. |
| TC-CA-017 | Cut-off crosses midnight | P0. Appointment at 00:30 on day D. | Cancel at 00:31 on D-1 and at 00:29 on D-1. | 00:31 on D-1 is accepted (more than 24 h). 00:29 on D-1 is not possible online. |
| TC-CA-018 | Appointment early in the morning, cancelled the previous evening | P0. Appointment at 07:00 on day D. | Attempt to cancel at 20:00 on D-1. | Not possible online (11 h before start). |
| TC-CA-019 | Cut-off during a daylight-saving change **[Blocked by OQ-2]** | P0. Appointment in a time zone with DST; the clock change happens between T and S. | Attempt cancellation 24 h of real elapsed time before S, and 23 h 59 min before. | Expected: the 24 hours is measured as elapsed time or as wall-clock time, per OQ-2. Result must be defined and consistent. |
| TC-CA-020 | Patient and clinic in different time zones **[Blocked by OQ-2]** | P0. Patient's device time zone differs from the clinic's. | Attempt cancellation near the cut-off. | The cut-off follows the time zone defined in OQ-2, not the patient's device setting. |
| TC-CA-021 | Time tampering on the client | P0. Device clock set 2 days back; real T = S minus 5 h. | Attempt online cancellation. | Rejected. The cut-off is evaluated with the server time. |
| TC-CA-022 | Page opened before the cut-off, submitted after it | P0. Cancel dialog opened at S minus 24:05, confirm pressed at S minus 23:55. | 1. Open the cancel dialog. 2. Wait. 3. Confirm. | The time is checked at submission. The cancellation is rejected, and the patient is told. The appointment stays booked. (Whether the time at opening counts: per OQ-3.) |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-023 | API request bypassing the UI inside the last 24 hours | P0. T = S minus 5 h. | Send the online cancel request directly to the API with a valid session. | Rejected with a client error (4xx) and a clear message. The appointment stays booked. The rule is enforced on the server. |
| TC-CA-024 | Cancel button hidden or disabled inside 24 hours, direct URL still blocked | P0. T = S minus 5 h. | 1. Open "My appointments". 2. Open the cancel URL directly (if it exists). | The patient cannot cancel online by either route. The UI display (hidden, disabled or message): per OQ-4. |
| TC-CA-025 | Patient inside 24 hours is directed to the phone | P0. T = S minus 5 h. | Open the appointment details. | The patient is not offered an online cancellation. Whether the phone number or an instruction is shown: per OQ-4. |
| TC-CA-026 | Cancel an appointment that belongs to another patient | Patients P1 and P2, each with an appointment. | As P1, send a cancel request for P2's appointment (change the ID in the URL or API call). | Rejected (403 or 404). P2's appointment is unchanged. |
| TC-CA-027 | Not logged in | Session expired or logged out. | Attempt to cancel (stale page, or direct API call without a session). | Refused: login required or 401/403. Nothing is cancelled. |
| TC-CA-028 | Cancel an appointment that is already cancelled | P0. A was cancelled in TC-CA-001. | 1. Send the cancel request for A again (back button, second tab or API). | No second cancellation is processed and no error page appears. Exact message: per OQ-8. The state of A stays "cancelled". |
| TC-CA-029 | Non-existent appointment ID | P0. | Send a cancel request with an ID that does not exist. | Rejected with a not-found or validation error. No server error (no 500). |
| TC-CA-030 | Malformed or missing appointment ID | P0. | Send the cancel request with an empty, null, text, negative or very long ID, and with script or SQL characters. | Rejected with a validation error. No server error. Input is handled safely. |
| TC-CA-031 | Cancel dialog dismissed without confirming | P0. S more than 24 h away. | 1. Open the cancel dialog. 2. Choose "No" or close the dialog. | The appointment is unchanged and still booked. No fee. (Whether a confirmation step exists at all: per OQ-8.) |
| TC-CA-032 | Network failure during cancellation | P0. S more than 24 h away. Network can be cut. | 1. Confirm the cancellation. 2. Cut the connection before the response arrives. 3. Reconnect and open "My appointments". | The patient sees either a clear error and can retry, or the confirmed cancelled state. The appointment is never left in a half-cancelled state. |
| TC-CA-033 | Double submit (double click on Confirm) | P0. S more than 24 h away. | Click Confirm twice quickly. | One cancellation is processed. No duplicate record or duplicate message, and no error shown for a legitimate action. |
| TC-CA-034 | Concurrent cancellation from two sessions | P0. Same patient in two sessions (web and mobile). S more than 24 h away. | Confirm the cancellation in both at the same moment. | The appointment is cancelled once. The second request does not fail in an unhandled way. |
| TC-CA-035 | Cancellation request sent at the cut-off from two sessions | P0. The two sessions send requests, one just before and one just after the cut-off. | Send both near-simultaneously. | Each request is evaluated against its own server time. The final state is consistent (cancelled once, no partial state). |
| TC-CA-036 | Appointment changed by the clinic after booking | P0. The clinic moves A from S to S2 (S2 is later). | Check whether the cut-off follows S or S2. Try to cancel at S minus 20 h but S2 minus 30 h. | Expected: the cut-off uses the current start time of the appointment. Per OQ-9, since the requirement mentions "its start time" without saying what happens after rescheduling. |

## Display and communication

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-037 | Cancellation rule visible before cancelling | P0. | Open the appointment details and the cancel dialog. | The patient is informed how the 24-hour rule applies, if the product states it. Whether it must be shown: per OQ-4. |
| TC-CA-038 | Time left to cancel online | P0. | Check the appointment details. | Whether a deadline or countdown is displayed: per OQ-4 (not required by the requirement). |
| TC-CA-039 | Message to the patient after a successful cancellation | P0. TC-CA-001 completed. | Check screen and mailbox/notification channel. | Whether any email, SMS or push confirmation is sent: per OQ-8. If the product sends one, it states the correct appointment (date, time, provider) and the cancellation. |
| TC-CA-040 | Same rule on all online channels | P0. | Repeat TC-CA-002 and TC-CA-011 on web, mobile web and the app (those that exist). | The same outcome on every online channel. |
| TC-CA-041 | Accessibility and usability of the cancel flow | P0. | Walk through the flow with keyboard only and a screen reader; check mobile width. | Controls are labelled, the errors are announced, the flow is usable. |

## Open questions (the requirement is silent; none of these is stated as fact above)

1. **OQ-1 Exact boundary.** Is a cancellation at exactly 24:00:00 before the start still free and online, or already phone-only? What time precision applies (seconds, minutes)?
2. **OQ-2 Time zone and clock.** Which time zone defines "24 hours before the start time" (clinic location, patient, server)? Is the 24 hours elapsed time or wall-clock time when a daylight-saving change falls in between?
3. **OQ-3 Moment of evaluation.** Is the cut-off checked when the patient opens the cancel function, when they confirm, or both?
4. **OQ-4 User-facing behaviour.** Inside the 24 hours, is the online cancel option hidden, disabled, or shown with a message? What does the message say and is a phone number or opening hours shown? Is the deadline shown before the cut-off?
5. **OQ-5 Phone cancellation.** Is the phone cancellation free or charged, and how much? Are there opening hours? What happens when the clinic is closed and the appointment is in less than 24 hours? Who records the cancellation in the system and is the appointment status updated?
6. **OQ-6 Fees and payments.** What does "free of charge" cover: no cancellation fee only, or also a refund of any deposit or prepayment? Is anything charged for a late cancellation by phone, a no-show, or an online request that was refused?
7. **OQ-7 After the start.** What happens to the appointment after S (no-show handling, status, billing)? Can a patient still do anything online after S?
8. **OQ-8 Confirmation, status and notifications.** Is a confirmation step required before cancelling? What status does the appointment get (cancelled, removed)? Are the patient and the clinic notified (email, SMS, push)? Is a reason requested? Is the slot released for other patients immediately?
9. **OQ-9 Rescheduled appointments.** If the clinic changes the start time, is the cut-off measured against the original or the new time? Does the patient's right to cancel change when the clinic moves or cancels the appointment?
10. **OQ-10 Who can cancel.** Can only the patient cancel, or also a representative (parent, guardian, carer) or a staff member on the patient's behalf? Are there appointment types that are excluded (for example surgery, telehealth, recurring series, group appointments)?
11. **OQ-11 Recurring and multiple appointments.** Does one cancellation cover a whole series? Can several appointments be cancelled at once, and is each checked against its own cut-off?
12. **OQ-12 Rebooking and limits.** May the patient rebook the same slot after cancelling? Is there a limit on the number of online cancellations (per patient, per period)?
13. **OQ-13 Audit and data.** Must the cancellation (who, when, channel) be logged, and must the time of the request be stored? Must it be retained for the clinic's records?
14. **OQ-14 Other online changes.** Does the same 24-hour rule apply to rescheduling online? The requirement only covers cancellation.
15. **OQ-15 Non-functional.** Are there expected response times for the cancel action, availability requirements, and supported languages for the messages?

## Coverage summary

- Positive: TC-CA-001 to TC-CA-008
- Boundary: TC-CA-009 to TC-CA-022 (TC-CA-010, 019 and 020 are blocked until OQ-1 and OQ-2 are answered)
- Negative: TC-CA-023 to TC-CA-036 (TC-CA-036 depends on OQ-9)
- Display and communication: TC-CA-037 to TC-CA-041 (expected results depend on OQ-4 and OQ-8)
- Total: 41 test cases and 15 open questions.
