# Test cases: online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- The cut-off is 24 hours before the appointment start time. A cancellation made earlier than that is allowed online and is free of charge.
- Within 24 hours of the start, the online cancellation channel is not available, and the patient must use the phone.
- Everything else is NOT assumed. This includes whether exactly 24:00:00 is inclusive, the time zone, what the online UI shows after the cut-off, what happens after a phone cancellation (fees, status), and rescheduling. Expected results that depend on these are marked "per OQ-n" and must not be treated as fact.
- Notation: S = appointment start time; C = time of the cancellation attempt. "Lead time" = S minus C.
- Test environment needs a controllable clock (or appointments created at known offsets from now) so that lead times such as 24:00:01 and 23:59:59 can be hit exactly.

Common preconditions unless stated otherwise: patient P1 is registered and logged in to the online portal; P1 has a booked, confirmed appointment A1 that belongs to P1.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CX-001 | Cancel online well before the cut-off (3 days) | A1 starts in 72 hours | 1. Open "My appointments". 2. Select A1. 3. Choose Cancel online. 4. Confirm. | Cancellation is accepted online. No charge is applied. A1 is no longer active (status per OQ-5). |
| TC-CX-002 | Cancel online with lead time just above 24 hours | A1 starts in 25 hours | Same as TC-CX-001. | Cancellation accepted online, free of charge. |
| TC-CX-003 | Cancel online at 24h 00m 01s lead time | A1 starts in 24:00:01 at the moment the cancellation is submitted | Submit cancellation. | Accepted online, free of charge (lead time is more than 24 hours). |
| TC-CX-004 | Cancellation is free of charge | A1 starts in 48 hours; patient has a payment method or deposit on file (if the product has them) | 1. Cancel online. 2. Check the payment/billing history and any invoice. | No fee, penalty or charge is created. Any pre-paid amount is handled per OQ-6. |
| TC-CX-005 | Cancelled slot is no longer shown as booked for the patient | A1 cancelled via TC-CX-001 | 1. Reload "My appointments". 2. Log out and back in. | A1 does not appear as an active appointment. The state persists after reload and re-login. |
| TC-CX-006 | Cancel one of several appointments | P1 has A1 (in 72h) and A2 (in 96h) | Cancel A1 online. | Only A1 is cancelled. A2 is unchanged. |
| TC-CX-007 | Cancel by phone before the cut-off | A1 starts in 72 hours | Patient calls the clinic and asks to cancel A1. | Whether phone is also allowed before the cut-off is not stated, so record the actual behaviour (per OQ-4). |
| TC-CX-008 | Cancel by phone after the cut-off | A1 starts in 10 hours | Patient calls the clinic and asks to cancel A1. | The cancellation can be made by phone (this is the stated alternative). Result of the phone cancellation (status, fee) per OQ-3 and OQ-6. |

## Boundary (24-hour cut-off)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CX-009 | Lead time 24h 01m | A1 starts in 24:01:00 | Cancel online. | Accepted, free of charge. |
| TC-CX-010 | Lead time 24h 00m 01s | A1 starts in 24:00:01 | Cancel online. | Accepted, free of charge. |
| TC-CX-011 | Lead time exactly 24h 00m 00s | A1 starts in exactly 24:00:00.000 at the moment of submission (controlled clock) | Cancel online. | Not defined: "up to 24 hours before" may or may not include the exact moment. Record the actual behaviour. Expected result per OQ-1. Do not mark pass or fail until confirmed. |
| TC-CX-012 | Lead time 23h 59m 59s | A1 starts in 23:59:59 | Attempt to cancel online. | Online cancellation is not available or is refused. The patient is directed to the phone. Exact message and UI behaviour per OQ-2. No cancellation is recorded and no fee is created online. |
| TC-CX-013 | Lead time 23h 59m | A1 starts in 23:59:00 | Attempt to cancel online. | Same as TC-CX-012. |
| TC-CX-014 | Lead time 1 minute | A1 starts in 00:01:00 | Attempt to cancel online. | Not available online. Phone only. |
| TC-CX-015 | Appointment already started | A1 started 10 minutes ago | Attempt to cancel online. | Not available online. The requirement does not describe what happens after the start (no-show handling, phone cancellation) (OQ-3). |
| TC-CX-016 | Appointment already in the past | A1 ended yesterday | Open A1. | The online Cancel action is not offered, or is refused. No state change. |
| TC-CX-017 | Page opened before the cut-off, cancel clicked after the cut-off | A1 starts in 24:05:00 when the page is opened | 1. Open A1 and the Cancel dialog. 2. Wait until the lead time is below 24:00:00 (about 6 minutes). 3. Confirm the cancellation. | The server evaluates the lead time at the moment of confirmation, not when the page loaded. The request is refused and the patient is told to phone (message per OQ-2). No cancellation recorded. |
| TC-CX-018 | Cancel button availability flips at the cut-off | A1 starts in 24:00:30 | 1. Keep the appointment page open. 2. Reload it at 23:59:30 lead time. | Before the cut-off the online cancel action is available. After it, the action is hidden or disabled, or shows the phone instructions (per OQ-2). |
| TC-CX-019 | Appointment time in a different time zone from the patient | Clinic in one time zone, patient device in another; A1 starts in 24:30 clinic time | Cancel online. | The cut-off is evaluated against the defined reference time zone (per OQ-7). Result must be the same regardless of the patient's device time zone. |
| TC-CX-020 | Daylight saving change inside the 24 hours | A1 starts the day after a clock change; lead times of 24:30 and 23:30 in elapsed real time | Attempt to cancel online at each. | 24 hours is measured per OQ-8 (elapsed time or wall-clock time). Result is deterministic and documented. |
| TC-CX-021 | Appointment at midnight / early morning start | A1 starts at 00:15 tomorrow; attempt at 00:20 today (lead time 23:55) | Attempt to cancel online. | Not available online (lead time is below 24 hours), even though it is "the day before". The rule is based on 24 hours, not on the calendar date. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CX-022 | Cancel via API after the cut-off (bypass the UI) | A1 starts in 10 hours; valid session | Send the cancel request directly to the online endpoint. | The server rejects the request with a client error (not 500). A1 stays active. The rule is enforced on the server, not only in the UI. |
| TC-CX-023 | Tampered client time | A1 starts in 10 hours; the browser/device clock set to 3 days earlier | Attempt to cancel online. | Rejected. The lead time is based on server time, not on the client clock. |
| TC-CX-024 | Cancel another patient's appointment | P2 has appointment A2 in 72 hours; P1 logged in | P1 sends a cancel request for A2 (changed ID in the URL or request). | Rejected (403/404). A2 is unchanged. |
| TC-CX-025 | Cancel without being logged in | Session expired or logged out | Open the cancel link or call the endpoint. | Login required or 401/403. No cancellation recorded. |
| TC-CX-026 | Cancel an appointment that is already cancelled | A1 already cancelled | 1. Open the old cancel link or repeat the request. | No second cancellation, no error page, no duplicate notification or fee. The message is clear (wording per OQ-2). |
| TC-CX-027 | Double submission | A1 starts in 72 hours | Click Confirm twice quickly. | Only one cancellation is recorded. No duplicate emails or errors visible to the patient. |
| TC-CX-028 | Back out of the confirmation | A1 starts in 72 hours | 1. Choose Cancel. 2. Dismiss the confirmation dialog (if one exists). | A1 remains active and unchanged. (Whether a confirmation dialog exists is not stated; OQ-9.) |
| TC-CX-029 | Cancel an appointment of a type that may not be cancellable online | Appointment of another type (for example a surgery or a video visit), if such types exist | Attempt to cancel online at 72 hours lead time. | Not defined by the requirement (per OQ-10). Record the actual behaviour. |
| TC-CX-030 | Concurrent changes: clinic reschedules while the patient cancels | A1 starts in 30 hours; clinic staff moves A1 to 20 hours from now at the same time the patient cancels | Submit both actions together. | The final state is consistent (cancelled or moved, never both, no half-state). The cut-off evaluates against the start time that is current at the moment of processing (per OQ-11). |
| TC-CX-031 | Network failure during cancel | A1 starts in 72 hours; network can be cut | 1. Confirm cancel. 2. Drop the connection before the response. | The patient is not left unsure: after reconnecting, the appointment shows its true state (cancelled or active). No half-state. |
| TC-CX-032 | Injection in cancellation reason (if the form has a text field) | A reason field exists (per OQ-9) | Enter `<script>alert(1)</script>` and `' OR 1=1 --`. | Input is handled safely. No script executes, no SQL error. |

## Information shown to the patient

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CX-033 | Patient can see the rule before cancelling | A1 starts in 72 hours | Open the appointment and the cancel dialog. | The stated rule (free up to 24 hours before, phone afterwards) is shown or reachable. Exact wording per OQ-2. If the product does not show it, record this as a gap. |
| TC-CX-034 | After the cut-off, the patient is guided to the phone | A1 starts in 10 hours | Open the appointment. | The patient can find the phone cancellation route (a number or instructions). Which number and what hours are per OQ-12. |
| TC-CX-035 | Confirmation after online cancellation | A1 cancelled online | Check the screen, email or SMS. | The patient receives a clear confirmation. Whether a notification is required is not stated (per OQ-9). |
| TC-CX-036 | Accessibility of the cancel flow | A1 starts in 72 hours | Complete the flow with keyboard only and a screen reader; also on mobile width. | All controls are labelled and reachable. The refusal message after the cut-off is announced. |

## Open questions (the requirement is silent; nothing here was assumed)

1. **OQ-1, exact boundary:** Is a cancellation at exactly 24:00:00 before the start allowed online ("up to 24 hours before" inclusive) or not? What time precision is used (seconds, minutes)? Affects TC-CX-011.
2. **OQ-2, after the cut-off in the online channel:** Is the cancel action hidden, disabled, or does it show a message? What does the message say, and in which languages? Is the phone number shown?
3. **OQ-3, what happens after the cut-off:** The requirement says later cancellations "must be made by phone". Is a phone cancellation after the cut-off free of charge, or is a fee charged? Is a late cancellation different from a no-show? Affects TC-CX-008 and TC-CX-015.
4. **OQ-4, phone before the cut-off:** Can a patient also cancel by phone before the cut-off? (The text says only that later cancellations must be by phone.) Is it free in that case?
5. **OQ-5, resulting status:** What is the status of a cancelled appointment (cancelled, deleted, hidden)? Is it kept in the patient history? Does the freed slot go back to the available slots immediately?
6. **OQ-6, payments:** "Free of charge" is the only money statement. If the patient paid a deposit or the visit is pre-paid, is it refunded, how, and when? What fee (if any) applies to later cancellations?
7. **OQ-7, time zone:** Which time zone defines the start time and the 24 hours: the clinic's, the patient's, or the server's? What if the patient is abroad?
8. **OQ-8, DST and day boundaries:** Is "24 hours" 24 hours of elapsed time or the same wall-clock time on the previous day? What happens on a clock-change day?
9. **OQ-9, flow details:** Is there a confirmation step, a reason field, and a confirmation email or SMS? Is a notification sent to the clinic or the doctor?
10. **OQ-10, scope of appointments:** Does the rule apply to all appointment types, doctors, clinics and booking channels (web, mobile app, third-party)? Are there appointment types that cannot be cancelled online or have a different notice period (surgery, telemedicine, group sessions)?
11. **OQ-11, changes to the start time:** If the clinic reschedules the appointment, is the 24 hours measured from the new start time? Does a patient-requested reschedule follow the same rule? Rescheduling is not mentioned.
12. **OQ-12, phone channel:** What are the phone hours? What if the clinic is closed during the last 24 hours (for example an early Monday appointment and a closed weekend)? Is there an emergency or out-of-hours route?
13. **OQ-13, who may cancel:** May only the patient cancel, or also a guardian, carer or authorised representative (for minors or dependants)? What about appointments booked by a clinic employee for the patient?
14. **OQ-14, limits and abuse:** Is there a limit on the number of free cancellations in a period, or any consequence for repeated cancellations?
15. **OQ-15, series and linked appointments:** Does cancelling one appointment of a recurring series, or an appointment linked to another (for example a lab test before a visit), cancel the others or leave them?
16. **OQ-16, undo:** Can a patient undo an online cancellation, and if so until when?
17. **OQ-17, non-functional:** Any expectation for response time, availability of the cancel function, audit logging of cancellations (who, when, channel), and data protection for medical data in notifications (for example what an email or SMS may reveal)?

## Coverage summary

- Positive: TC-CX-001 to 008 (TC-CX-007 depends on OQ-4)
- Boundary: TC-CX-009 to 021 (TC-CX-011, 015, 019, 020 depend on open questions)
- Negative: TC-CX-022 to 032 (TC-CX-029 and 030 depend on open questions)
- Information and accessibility: TC-CX-033 to 036
- Total: 36 test cases. Cases marked "per OQ-n" must be finalised once the question is answered.
