# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- The cut-off is 24 hours before the appointment start time. Cancelling online before the cut-off is allowed and free of charge.
- Within the last 24 hours, the online channel is not the way to cancel; the phone is.
- Notation: S = appointment start time, C = cut-off = S minus 24:00:00. "Now" is the time of the action, taken from a controllable clock in the test environment.
- The requirement is silent on many behaviours (exactly 24:00:00, time zone, UI wording, fees, phone rules, notifications, and others). Where a case depends on them, the expected result says "per OQ-n" and is not stated as fact. Those cases cannot be finalised until the question is answered.
- Common preconditions (P0): patient `pat_a` is registered and logged in, has a booked appointment A1 with a known start time S, and the clock can be set. A second patient `pat_b` exists with their own appointment.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-001 | Cancel online well before the cut-off | P0. Now = S minus 7 days. | 1. Open "My appointments". 2. Select A1. 3. Choose cancel. 4. Confirm. | Cancellation succeeds online. No charge is applied. A1 is no longer shown as an active appointment (exact status label per OQ-8). |
| TC-CA-002 | Cancel online 48 hours before start | P0. Now = S minus 48:00. | Cancel A1 online. | Cancellation succeeds. No charge. |
| TC-CA-003 | Cancel online 25 hours before start | P0. Now = S minus 25:00. | Cancel A1 online. | Cancellation succeeds. No charge. |
| TC-CA-004 | Cancel online at 24 hours and 1 minute before start | P0. Now = S minus 24:01. | Cancel A1 online. | Cancellation succeeds. No charge. |
| TC-CA-005 | Cancel online one second before the cut-off | P0. Now = S minus 24:00:01. | Cancel A1 online. | Cancellation succeeds. No charge. |
| TC-CA-006 | Cancellation is persisted | After TC-CA-001. | 1. Log out and log in. 2. Open "My appointments" on web and, if available, on mobile. | A1 is shown as cancelled (or not shown as active) on every channel. |
| TC-CA-007 | Patient cancels only one of several appointments | `pat_a` has A1 and A2, both more than 24 h away. | Cancel A1 online. | Only A1 is cancelled. A2 is unchanged. |
| TC-CA-008 | Cancel from the entry points that exist | P0. Now = S minus 3 days. Other entry points exist (e.g. link in a reminder email, mobile app). | Cancel A1 through each entry point, in separate runs with new appointments. | The same rule applies on every entry point. Same result as TC-CA-001. (Which entry points exist: OQ-12.) |

## Boundary (24-hour cut-off)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-010 | 24:01 before start (just outside the late window) | P0. Now = S minus 24:01. | Attempt online cancel. | Allowed, free of charge (same as TC-CA-004). |
| TC-CA-011 | 24:00:01 before start | P0. Now = S minus 24:00:01. | Attempt online cancel. | Allowed, free of charge. |
| TC-CA-012 | Exactly 24:00:00 before start | P0. Now = S minus 24:00:00.000. | Attempt online cancel. | TBC, per OQ-1. "Up to 24 hours before" suggests it is allowed, but this is not confirmed. Record the actual result and make sure it is deterministic across repeated runs. Do not mark pass or fail until OQ-1 is answered. |
| TC-CA-013 | 23:59:59 before start | P0. Now = S minus 23:59:59. | Attempt online cancel. | Online cancellation is not available. The patient is not able to cancel online. (Whether the button is hidden, disabled, or an error is shown: OQ-3.) The appointment stays active. |
| TC-CA-014 | 23:59 before start | P0. Now = S minus 23:59. | Attempt online cancel. | Same as TC-CA-013. |
| TC-CA-015 | 1 hour before start | P0. Now = S minus 1:00. | Attempt online cancel. | Not possible online. Appointment stays active. |
| TC-CA-016 | 1 minute before start | P0. Now = S minus 0:01. | Attempt online cancel. | Not possible online. Appointment stays active. |
| TC-CA-017 | Exactly at the start time and after the start | P0. Now = S, and Now = S plus 10 min. | Attempt online cancel. | Not possible online (the 24-hour cut-off has passed). What the system shows for appointments already started or past: OQ-9. |
| TC-CA-018 | Page opened before the cut-off, confirmed after it | P0. 1. At S minus 24:05 open the cancel dialog for A1. 2. Wait until S minus 23:55. 3. Confirm. | Confirm cancellation. | The rule is applied at the time of confirmation, not at the time the page was opened (see OQ-4). The system must not silently cancel after the cut-off, and the outcome must be clearly shown to the patient. Record the actual result. |
| TC-CA-019 | Appointment that starts shortly after midnight | A1 starts at 00:15 on day D. Now = D minus 1 day, 00:14 (S minus 24:01), then D minus 1 day, 00:16 (S minus 23:59). | Attempt online cancel at each time. | Allowed at the first time, not allowed at the second. The cut-off is measured in elapsed time, not by calendar day. |
| TC-CA-020 | Appointment start on a different calendar day than the cut-off | A1 starts Monday 09:00. Now = Saturday 09:01 and Sunday 09:01. | Attempt online cancel at each time. | Saturday 09:01: allowed. Sunday 09:01: not allowed. The cut-off is exactly 24 hours, not "the previous day". |
| TC-CA-021 | Time zone: patient in a different time zone from the clinic | A1 at 10:00 clinic time. Patient's device is set to a time zone several hours ahead or behind. Test just before and just after S minus 24:00. | Attempt online cancel. | Result follows the time zone defined in OQ-5. Same result for the same instant regardless of the device zone, unless OQ-5 says otherwise. |
| TC-CA-022 | Daylight saving change inside the 24-hour window | The appointment day is a DST change day, or a DST change falls between the cut-off and S. Test just before and after S minus 24:00. | Attempt online cancel. | Per OQ-6: whether "24 hours" means 24 elapsed hours or the same wall-clock time the day before. Result must be consistent and documented. |
| TC-CA-023 | Appointment rescheduled so that S moves | A1 start moved from S1 to S2 (reschedule by the clinic or patient, if possible). | Check the online cancel availability against the new start time. | The cut-off is computed from the current start time S2, not the original one. (Reschedule rules: OQ-10.) |
| TC-CA-024 | Booking made less than 24 hours before the start | A1 booked at S minus 5:00 (if booking that late is allowed). | Attempt online cancel right after booking. | Online cancellation is not available, because less than 24 hours remain. (Whether the booking is allowed at all: OQ-11.) |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-030 | Late cancellation (less than 24 h) is not possible online | P0. Now = S minus 10:00. | 1. Open A1. 2. Look for the cancel option. | The patient cannot cancel online. The appointment stays active. The patient is directed to the phone (the exact message and phone number shown: OQ-3). |
| TC-CA-031 | Server-side enforcement of the cut-off (bypass UI) | P0. Now = S minus 10:00. A way to call the cancel endpoint directly. | Send the cancel request for A1 directly to the server (or use an old open page / saved link). | Server rejects the request with a client error. A1 stays active. The rule is not enforced only in the UI. |
| TC-CA-032 | Tampered client clock | P0. Browser or device clock set back so it appears to be S minus 30:00, real time S minus 10:00. | Attempt online cancel. | Rejected. The server time is used, not the client time. |
| TC-CA-033 | Cancel an appointment of another patient (via URL or API) | `pat_a` and `pat_b` each have an appointment more than 24 h away. | As `pat_a`, send a cancel request using `pat_b`'s appointment id. | Rejected (403 or 404). `pat_b`'s appointment stays active. |
| TC-CA-034 | Cancel without being logged in / expired session | A1 more than 24 h away. Session expired or logged out. | Send the cancel request. | Rejected, login required. A1 stays active. |
| TC-CA-035 | Cancel an already cancelled appointment | A1 already cancelled (TC-CA-001). | Open the old cancel link or repeat the request. | Not processed twice. No error page or server error. The patient gets a clear result. (Exact wording: OQ-3.) |
| TC-CA-036 | Cancel a non-existent appointment id | Logged in. | Send a cancel request with an id that does not exist. | Rejected with a not-found error, no server error (no 5xx). |
| TC-CA-037 | Double submit of the cancel confirmation | P0. Now = S minus 3 days. | Click Confirm twice quickly. | A1 is cancelled once. No duplicate cancellation record, no duplicate notification, no error visible to the patient. |
| TC-CA-038 | Concurrent cancellation from two sessions | P0. Now = S minus 3 days. Two sessions of `pat_a` (web and mobile). | Confirm the cancellation in both at the same moment. | Exactly one cancellation is recorded. The other session gets a consistent result. No inconsistent state. |
| TC-CA-039 | Network failure during cancellation | P0. Now = S minus 3 days. Network can be cut. | 1. Start cancel and confirm. 2. Cut the network before the response arrives. 3. Reconnect and open "My appointments". | The patient sees the true state (cancelled or not cancelled), not an in-between state. The patient can retry if it was not cancelled. |
| TC-CA-040 | Abort the cancel dialog | P0. Now = S minus 3 days. | 1. Choose cancel. 2. Close or decline the confirmation. | A1 remains active. No change recorded. (Whether a confirmation step exists: OQ-3.) |
| TC-CA-041 | Injection in any free-text field of the cancel form (if there is one, e.g. reason) | P0. Cancel form has a free-text field. | Enter `<script>alert(1)</script>` and `' OR 1=1 --`, confirm. | Input is handled safely. No script executed, no database error. (Whether a reason field exists: OQ-13.) |
| TC-CA-042 | Cancel an appointment that was cancelled by the clinic | A1 cancelled by the clinic. | Attempt patient cancellation. | No second cancellation is created. No server error. (Behaviour: OQ-9.) |

## Charges and "free of charge"

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-050 | No charge is created for an online cancellation before the cut-off | P0. Now = S minus 2 days. Patient account and any billing record are visible. | Cancel A1 online, then check billing, invoices and payment history. | No fee, invoice or charge line is created. |
| TC-CA-051 | Prepaid appointment cancelled online before the cut-off | A1 was paid in advance (if prepayment exists). Now = S minus 2 days. | Cancel online and check the payment. | Behaviour per OQ-7. At minimum, no fee is kept by the system on the basis of this requirement ("free of charge"); refund timing and method are not defined. |
| TC-CA-052 | Cancellation by phone within the last 24 hours | P0. Now = S minus 10:00. Phone cancellation to the clinic. | Cancel A1 by phone. | The appointment is cancelled by the clinic staff. Whether a fee applies is not defined (OQ-2). Check that the outcome (status, billing) is consistent with the answer to OQ-2. |
| TC-CA-053 | Phone cancellation before the cut-off | P0. Now = S minus 3 days. | Cancel A1 by phone. | Whether this is allowed and free is not stated (OQ-14). Record the result. |

## Side effects (all depend on open questions)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-060 | Slot is released after cancellation | A1 cancelled online (TC-CA-001). | Another patient searches for the time slot. | Per OQ-15. Verify that the result is consistent and the slot is not both booked and free. |
| TC-CA-061 | Confirmation to the patient | A1 cancelled online. | Check the screen, email, SMS or in-app notification. | Per OQ-16: the requirement does not say whether a confirmation is sent. Record what is shown. The patient must be able to see the appointment is cancelled. |
| TC-CA-062 | Notification to the clinic or doctor | A1 cancelled online. | Check the clinic's calendar or inbox. | Per OQ-16. At minimum the clinic's calendar must be consistent with the cancellation. |
| TC-CA-063 | Repeated or recurring appointment | A1 belongs to a series. | Cancel A1 online. | Per OQ-17: only this appointment, or the whole series. |
| TC-CA-064 | Cancelling on behalf of someone else | Account holder manages appointments for a child or dependant (if supported). | Cancel the dependant's appointment online. | Per OQ-18. |
| TC-CA-065 | Appointment of a type that cannot be cancelled online (e.g. surgery, first visit, video call) | An appointment of another type, more than 24 h away. | Attempt online cancel. | Per OQ-19: the requirement mentions no exceptions, so the general rule is expected. Confirm. |
| TC-CA-066 | Accessibility and usability of the cancel flow | P0. | Walk through the flow with keyboard only, a screen reader and a mobile viewport. | The cancel action is reachable and its result is announced. Layout works on mobile. |
| TC-CA-067 | Display of the remaining time to the cut-off | A1 more than 24 h away. | Look at the appointment details. | Per OQ-3: the requirement does not say the cut-off must be shown. If shown, it must match the server rule exactly (no off-by-one-hour error). |

## Open questions (requirement is silent; no behaviour is stated as fact above)

1. **OQ-1: Boundary at exactly 24:00:00.** "Up to 24 hours before" - is cancellation at exactly 24:00:00 before start still allowed (inclusive) or already late? What time precision applies (seconds, minutes)?
2. **OQ-2: Late cancellation by phone.** Is a phone cancellation inside 24 hours free or charged? The requirement only says it "must be made by phone". Are there other consequences (no-show record, fee, restriction on future bookings)? Is the phone cancellation always accepted, even minutes before start?
3. **OQ-3: User-facing behaviour after the cut-off.** Is the online cancel button hidden, disabled, or shown with an error? What message is displayed and does it show the phone number and opening hours? What does the confirmation step look like, and what are the messages for success and for a repeated cancel?
4. **OQ-4: When the rule is checked.** At the moment the patient opens the dialog, or at the moment of confirmation? Which time source is authoritative (server)?
5. **OQ-5: Time zone.** Which time zone defines S and the current time: the clinic's, the patient's, or UTC? What happens with patients in other time zones?
6. **OQ-6: Daylight saving time.** Is "24 hours" measured in elapsed time or as the same local clock time on the previous day, on days with a DST change?
7. **OQ-7: Payments and deposits.** Do appointments require prepayment or a deposit? If so, is it refunded in full on a free cancellation, how fast, and in what way? Is insurance billing affected?
8. **OQ-8: Resulting status.** What status does the appointment get (e.g. "cancelled by patient") and is it kept in the history or deleted? Can the patient see cancelled appointments?
9. **OQ-9: Other states.** Which appointments are cancellable at all: already started, completed, no-show, already cancelled by the clinic, pending confirmation? What is shown for them?
10. **OQ-10: Rescheduling.** Is rescheduling possible online, under the same 24-hour rule? Does a rescheduled appointment get a new cut-off, and is it free of charge?
11. **OQ-11: Short-notice bookings.** Can an appointment be booked less than 24 hours before the start? If so, can it be cancelled online at all?
12. **OQ-12: Channels and scope.** Which online channels exist (website, mobile app, link in reminder email or SMS) and does the same rule apply to all? Does it apply to all appointment types and all clinics or doctors?
13. **OQ-13: Reason for cancellation.** Is a reason requested or required? Is it stored?
14. **OQ-14: Phone cancellation outside the late window.** Is phone cancellation allowed also before the cut-off? Who handles the call, and during what hours?
15. **OQ-15: Slot release and waiting list.** Is the freed slot immediately available for other patients? Are waiting-list patients notified?
16. **OQ-16: Notifications.** Is a confirmation sent to the patient (email, SMS, push) and a notice to the clinic? Is the cancellation logged for audit?
17. **OQ-17: Recurring and linked appointments.** Does cancelling one affect others in the series or related appointments (e.g. a lab test before a visit)?
18. **OQ-18: Who may cancel.** Only the patient who booked? Legal guardians, family members, carers, or staff acting on behalf of the patient? Does a patient need a verified account (login) to cancel?
19. **OQ-19: Exceptions.** Are there appointment types with different rules (surgery, specialist, video consultation, vaccination campaign)? Is the 24 hours fixed or configurable per clinic?
20. **OQ-20: Outages.** If the online system is unavailable near the cut-off, is a late cancellation by phone treated as free, and who decides?
21. **OQ-21: Limits and abuse.** Is there a limit on how many appointments a patient may cancel, or a rate limit on cancel requests?
22. **OQ-22: Privacy and security.** Which data does the cancellation confirmation (email, page) show? Are cancel links single-use, expiring or tied to the logged-in session?

## Coverage summary

- Positive: TC-CA-001 to 008
- Boundary: TC-CA-010 to 024 (TC-CA-012, 018, 021, 022 depend on OQ-1, OQ-4, OQ-5, OQ-6)
- Negative: TC-CA-030 to 042
- Charges: TC-CA-050 to 053 (051, 052, 053 depend on OQ-2, OQ-7, OQ-14)
- Side effects: TC-CA-060 to 067 (all depend on open questions)
