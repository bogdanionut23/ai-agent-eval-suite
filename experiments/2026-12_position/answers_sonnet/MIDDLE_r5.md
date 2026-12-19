# Test cases: Online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- "Up to 24 hours before" is read as: if (start time minus cancellation time) is greater than 24:00:00, online cancellation is allowed. The exact moment 24:00:00 is NOT assumed (see OQ-1).
- "Later cancellations must be made by phone" is read as: inside the 24-hour window, the online channel does not allow cancellation. What the user sees instead is not defined (see OQ-4).
- Test data: patient P1 (logged in, owner of the appointments), patient P2 (another patient). Appointment A starts at time S. Time-based cases need a controllable clock (or appointments created at set offsets from "now"), and the server time zone is the same as the patient's unless stated.
- Cases whose expected result depends on an open question are marked [OQ-n] and must be confirmed before they are run. No UI wording, fee, or confirmation behaviour is invented.

Common preconditions (P0): P1 has an account, is logged in, and has at least one booked, future appointment.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-C01 | Cancel online well before the window (3 days before) | P0. Appointment A starts at S = now + 72 h. | 1. Open "My appointments". 2. Select A. 3. Cancel online and confirm (if a confirmation step exists). | Cancellation succeeds online. A is no longer listed as active/booked. No charge is made. |
| TC-C02 | Cancel online 25 hours before start | P0. S = now + 25 h. | Same as TC-C01. | Cancellation succeeds online. No charge. |
| TC-C03 | Cancel online just outside the window (24 h 01 min before) | P0. S = now + 24:01:00. | Same as TC-C01. | Cancellation succeeds online. No charge. |
| TC-C04 | Cancellation is free of charge | P0. S = now + 48 h. The patient has a payment method or prepayment on file (if the product has any). | 1. Cancel online. 2. Check the account, invoices and payment records. | No fee or penalty is created or charged. Handling of a prepayment or deposit is [OQ-6]. |
| TC-C05 | Cancelled state is consistent everywhere | P0. S = now + 48 h. | 1. Cancel online. 2. Check the appointment list, the appointment details, the calendar view and, if they exist, the email or app notification. | A shows as cancelled (or is removed) in every place. No place still shows A as booked. |
| TC-C06 | Cancelled slot becomes available again | P0. S = now + 48 h. A second patient P2 wants the same slot. | 1. P1 cancels A online. 2. P2 searches for the slot. | The slot is offered to others, if the product frees slots on cancellation [OQ-7]. Record the actual behaviour. |
| TC-C07 | Cancel one of several appointments | P0. P1 has appointments A1 (now + 48 h) and A2 (now + 72 h). | 1. Cancel A1 only. | A1 is cancelled. A2 is unchanged and still booked. |
| TC-C08 | Rebook after cancelling | P0. P1 cancelled A online. | 1. Book a new appointment. | Booking works as normal. The earlier cancellation does not block new bookings [OQ-9]. |

## Boundary (24-hour limit)

Notation: S = appointment start time, t = time of the cancellation action.

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-B01 | 24 h 00 min 01 s before start (S - t = 24:00:01) | P0. Clock set so that t = S - 24:00:01. | 1. Try to cancel online. | Cancellation succeeds online (more than 24 hours before the start). |
| TC-B02 | Exactly 24 h 00 min 00 s before start | P0. t = S - 24:00:00.000. | 1. Try to cancel online. | [OQ-1] "Up to 24 hours before" suggests it is allowed, but the requirement does not say whether the limit is inclusive. Confirm before execution. The result must be the same on every run. |
| TC-B03 | 23 h 59 min 59 s before start | P0. t = S - 23:59:59. | 1. Try to cancel online. | Online cancellation is not possible (inside the 24-hour window). No cancellation is recorded. The appointment stays booked. |
| TC-B04 | 23 h 59 min before start | P0. t = S - 23:59:00. | 1. Try to cancel online. | Same as TC-B03. |
| TC-B05 | 1 minute before start | P0. t = S - 0:01:00. | 1. Try to cancel online. | Online cancellation is not possible. The appointment stays booked. Phone is the only way [OQ-3]. |
| TC-B06 | At the start time, and after the start time | P0. t = S, then t = S + 5 min. | 1. Try to cancel online. | Online cancellation is not possible. Behaviour for appointments already started or past is [OQ-5]. |
| TC-B07 | Appointment starting shortly after midnight | P0. S = 00:30 on day D; t = 00:31 on day D-1 (23:59 before the start). | 1. Try to cancel online. | The rule uses elapsed time, not the calendar date: not allowed at 23:59 before the start. Compare with t = 00:29 on day D-1 (24:01 before the start), which is allowed. |
| TC-B08 | Window moves as the time passes (same appointment, two tries) | P0. S = now + 24:30:00. | 1. Try to cancel at 24:30 before start but do not confirm, or leave the page open. 2. After 31 minutes, confirm the cancellation. | Result follows the time of the confirm action [OQ-2]: rejected as inside the window, with no partial cancellation. At the very least the state shown to the patient and the stored state agree. |
| TC-B09 | Cancel page opened outside the window, submitted inside it | P0. S = now + 24:05:00. Cancel dialog open. | 1. Wait 6 minutes. 2. Submit the cancellation. | [OQ-2] The expected result is that the server evaluates the time at submit, so the request is rejected. The appointment is still booked. Record the actual outcome. |
| TC-B10 | Time zone: patient in a different zone from the clinic | P0. Patient device in zone Z1, clinic in zone Z2. S is stated in the clinic time zone. t = S - 24:01 in absolute time. | 1. Try to cancel online. | [OQ-1b] The limit is measured in absolute elapsed time and the same result is produced regardless of the device zone. Confirm which zone is authoritative. |
| TC-B11 | Daylight-saving change within the 24 hours | P0. A DST change happens between t and S. t = S - 24:01 (absolute elapsed time). | 1. Try to cancel online. | [OQ-8] The expected result depends on whether "24 hours" is elapsed time or wall-clock time. On a 23-hour or 25-hour day the two readings differ by an hour. |
| TC-B12 | Client clock manipulated | P0. S = now + 12 h. Device clock set back by 2 days. | 1. Try to cancel online. | Rejected. The server time decides, not the client clock. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-N01 | Online cancellation inside the window is blocked (UI) | P0. S = now + 6 h. | 1. Open the appointment. 2. Look for the online cancel option. | Online cancellation cannot be completed. The cancel action is hidden, disabled or refused. The appointment is still booked. What the patient is told (for example the phone number) is [OQ-4]. |
| TC-N02 | Online cancellation inside the window is blocked (direct API call) | P0. S = now + 6 h. Access to the request layer. | 1. Send the cancel request for A directly (API or edited request), skipping the UI. | The server rejects the request with a client error (4xx, not 500). A is not cancelled. The rule is enforced server-side, not only in the UI. |
| TC-N03 | Late cancellation by phone is possible | P0. S = now + 6 h. A clinic staff or call-centre role is available. | 1. Patient phones and asks to cancel A. 2. Staff cancels A. | The cancellation is accepted by phone. A is cancelled and shown as cancelled to the patient. Charges for a late cancellation are [OQ-6]. |
| TC-N04 | Cancelling an appointment that is already cancelled | P0. A was cancelled earlier. | 1. Open an old link, or repeat the cancel request (API or second tab). | The request is rejected or handled safely. No second cancellation, no duplicate email, no error page. |
| TC-N05 | Cancelling another patient's appointment | P0. P2 has an appointment B. | 1. As P1, send a cancel request for B (changed ID in the URL or API). | Rejected (403 or 404). B is unchanged. No data about B is shown. |
| TC-N06 | Cancel without being logged in | P0. Session expired or logged out. | 1. Try to cancel A (stale page, or API without a session). | Refused: login is required. No cancellation occurs. |
| TC-N07 | Cancel a non-existent or malformed appointment ID | P0. | 1. Send a cancel request with ID 0, -1, "abc", a very long string and an SQL or script string. | Rejected with a validation or not-found error. No server error, no script execution, no data leak. |
| TC-N08 | Double click or repeated submit on Cancel | P0. S = now + 48 h. | 1. Click Confirm twice quickly. | A is cancelled once. No duplicate notification, no error shown to the patient for the second click. |
| TC-N09 | Concurrent cancel: online and by phone at the same moment | P0. S = now + 48 h. | 1. The patient cancels online while staff cancels the same appointment by phone. | Exactly one cancellation is recorded and the state is consistent. No error state or double handling. |
| TC-N10 | Cancel in the last moments before the limit when the system is slow | P0. S = now + 24:00:05. The server is under load (or latency is simulated). | 1. Submit the cancel request. 2. The request reaches the server after the limit. | Result follows the time at which the server processes the request [OQ-2]. The result is deterministic, and the patient sees what actually happened. |
| TC-N11 | Network failure during cancel | P0. S = now + 48 h. | 1. Start the cancellation. 2. Cut the network after submit. 3. Reopen the appointment. | The patient sees the real state (cancelled or still booked). No half-cancelled state. A retry works. |
| TC-N12 | Injection in any free-text field (for example cancellation reason, if present) | P0. S = now + 48 h. A reason field exists [OQ-10]. | 1. Enter `<script>alert(1)</script>` and `' OR 1=1 --`. 2. Cancel. | Input is stored or rejected safely. No script runs, no SQL error. |
| TC-N13 | Appointment type or state that is not cancellable | P0. A is already completed, no-show, or in another state. | 1. Try to cancel online. | Not cancellable online. Which states are cancellable is [OQ-5]. |

## Display and notification checks

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-D01 | Cancel option shown when allowed | P0. S = now + 48 h. | 1. Open the appointment. | The online cancel option is available. |
| TC-D02 | Cancel option state changes when the window is reached | P0. S = now + 24:02. The appointment page is open. | 1. Wait until t = S - 23:59. 2. Reload the page. | After reload, the online cancel option is no longer available. Whether it changes without reload is [OQ-3]. |
| TC-D03 | Confirmation of cancellation | P0. S = now + 48 h. | 1. Cancel online. | The patient gets a confirmation of the cancellation. Its form (screen, email, SMS) and content are [OQ-10]. |
| TC-D04 | Limit stated to the patient | P0. | 1. Open the booking and cancellation information screens. | The 24-hour rule is stated where the patient needs it, as far as the product says so [OQ-4]. Wording is not defined by the requirement. |
| TC-D05 | Accessibility and mobile | P0. S = now + 48 h. | 1. Cancel using only the keyboard and a screen reader. 2. Repeat on a mobile viewport. | The flow is usable and errors are announced. |
| TC-D06 | Rule is the same on every online channel | P0. | 1. Repeat TC-C02 and TC-B03 on web, mobile web and the app (those that exist). | Same accept and reject outcomes on every channel [OQ-10]. |

## Coverage summary

- Positive: TC-C01 to TC-C08
- Boundary: TC-B01 to TC-B12 (TC-B02, B08 to B11 depend on open questions)
- Negative: TC-N01 to TC-N13
- Display: TC-D01 to TC-D06

## Open questions (the requirement is silent; nothing here is assumed as fact)

1. **OQ-1 Exact limit.** Is a cancellation at exactly 24:00:00 before the start allowed (inclusive) or not? Is the limit measured to the second, or to the minute? **OQ-1b:** Which time zone is authoritative (clinic, patient, server)?
2. **OQ-2 Which moment counts.** Is the 24 hours checked when the patient opens the cancel dialog, when the patient submits, or when the server processes the request? What if the window is passed between opening and submitting?
3. **OQ-3 Behaviour of the UI near the limit.** Does the cancel option disappear automatically when the window is reached, or only after reload? Is any countdown or warning shown?
4. **OQ-4 What the patient sees inside the window.** Message text, phone number shown, opening hours of the phone line? Is the 24-hour rule explained at booking time?
5. **OQ-5 Which appointments are cancellable.** Are there appointment types or states that can never be cancelled online (for example first visits, surgery, telemedicine, group sessions, already started or past appointments)? What happens after the start time?
6. **OQ-6 "Free of charge" and money.** What does a late (phone) cancellation cost: also free, a fee, or a penalty? What happens to a prepayment or deposit when the patient cancels in time? Is a refund automatic, and how long does it take? Is an insurer notified?
7. **OQ-7 Slot release.** Is the freed slot offered to other patients automatically, or put on a waiting list?
8. **OQ-8 Definition of "24 hours".** Is it elapsed time (24 x 60 minutes) or the previous calendar day at the same clock time? How is a daylight-saving change handled?
9. **OQ-9 Limits on cancelling.** Is there a limit on the number of cancellations per patient, or a consequence for repeated cancellations? May the patient rebook the same slot?
10. **OQ-10 Notifications and channels.** Is a confirmation sent (email, SMS, push) to the patient and to the clinic or doctor? Is a cancellation reason requested? Does the rule apply to every online channel (web, mobile app, patient portal, email link, chatbot)?
11. **OQ-11 Who can cancel.** Can a relative, guardian or proxy cancel for the patient? Can a doctor or clinic staff cancel online, and is the 24-hour rule applied to them?
12. **OQ-12 Phone cancellation.** What are the phone line's opening hours? What if a late cancellation is needed outside them? Is the phone cancellation recorded with the same state as the online one? Must the patient identify themselves in a specific way?
13. **OQ-13 Recurring and linked appointments.** Does cancelling one appointment of a series (or a linked referral or follow-up) cancel the others? Is the rule applied to each occurrence separately?
14. **OQ-14 Rescheduling.** Does rescheduling follow the same 24-hour rule? Is it treated as cancel plus rebook?
15. **OQ-15 Data and audit.** Must the cancellation (who, when, through which channel) be logged and kept? Which retention rules apply to patient data?
16. **OQ-16 Non-functional.** Are there response-time, availability or concurrency expectations for the cancel action, especially close to the limit?
