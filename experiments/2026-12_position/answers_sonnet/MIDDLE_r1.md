# TC16 - Test cases: online appointment cancellation (24-hour rule)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- "Up to 24 hours before" is read as: a cancellation made with 24:00:00 or more remaining before the start time is allowed online. The exact moment (24:00:00.000) is not defined, so that case is marked **[pending OQ-1]**.
- "Free of charge" is read as: no fee is charged for an online cancellation inside the window.
- Time is measured against one reference clock and time zone (see OQ-2). In the cases below, T = appointment start time, and C = the moment the patient submits the cancellation.
- The requirement does not define what happens when a patient tries to cancel online after the cut-off, other than that "later cancellations must be made by phone". The cases check that online cancellation is not completed. The wording of the message, the UI state (hidden or disabled button) and any fee are in the open questions and are not asserted.
- Phone cancellation: the requirement only says later cancellations "must be made by phone". Whether phone cancellation is free or charged, and whether phone cancellation is also possible before the 24-hour cut-off, are not defined (OQ-5, OQ-6). Phone-channel cases are marked pending.
- Test environment needs a controllable clock (or appointments created at a set offset from "now") so that the 24-hour boundary can be tested without waiting.
- Test data: patient P1 (logged in, owns the appointments), patient P2 (another patient), appointment A1 for P1 with a confirmed status. Times are in the reference time zone unless stated.

## Test cases

### Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC16-01 | Cancel online well before the cut-off (7 days before) | P1 logged in. A1 is confirmed, T = now + 7 days. | 1. Open "My appointments". 2. Select A1. 3. Choose Cancel. 4. Confirm. | Cancellation succeeds online. A1 is shown as cancelled. No fee is charged. The time slot is no longer held for P1 (release of the slot to other patients: see OQ-9). |
| TC16-02 | Cancel online 48 hours before | A1 confirmed, T = now + 48 h. | Cancel A1 online and confirm. | Cancellation succeeds. No fee. A1 is shown as cancelled. |
| TC16-03 | Cancel online 25 hours before | A1 confirmed, T = now + 25 h. | Cancel A1 online and confirm. | Cancellation succeeds. No fee. |
| TC16-04 | Cancelled appointment no longer appears as upcoming | TC16-01 completed. | 1. Reload "My appointments". 2. Log out and log in again. | A1 is not listed as an active upcoming appointment. Whether it appears in a history list as "cancelled" is per OQ-10. |
| TC16-05 | Cancellation confirmation reaches the patient | TC16-01 completed. | Check the patient's mailbox or notifications. | Confirmation (if the product sends one) shows the correct appointment and says that it is cancelled. The requirement does not say that a confirmation must be sent (OQ-8); record the actual behaviour. |
| TC16-06 | Cancel one of several appointments | P1 has A1 (T = now + 3 days) and A2 (T = now + 5 days). | Cancel A1 online. | Only A1 is cancelled. A2 is unchanged and still confirmed. |
| TC16-07 | Cancel after the user changed the page view (reschedule is not used) | A1 confirmed, T = now + 3 days. | Cancel A1 from the appointment details page, and in a separate run from the appointment list (if both entry points exist). | Same result from every online entry point: cancelled, no fee. |

### Boundary (24-hour cut-off)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC16-08 | One minute before the cut-off (24 h 01 min before start) | A1 confirmed. The clock is set so that C = T - 24:01:00. | Cancel A1 online and confirm. | Cancellation succeeds. No fee. |
| TC16-09 | One second before the cut-off (24 h 00 min 01 s before start) | C = T - 24:00:01. | Cancel A1 online and confirm. | Cancellation succeeds. No fee. |
| TC16-10 | Exactly 24 hours before start | C = T - 24:00:00.000. | Cancel A1 online and confirm. | **[pending OQ-1]** "Up to 24 hours before" suggests this is still allowed, but the requirement does not state whether the boundary is inclusive. Record the actual result. It must be deterministic and the same on repeated runs. Do not mark pass or fail until OQ-1 is answered. |
| TC16-11 | One second after the cut-off (23 h 59 min 59 s before start) | C = T - 23:59:59. | Try to cancel A1 online. | Online cancellation is not completed. A1 stays confirmed. The patient is not charged for a cancellation that did not happen. Message wording and UI state: see OQ-3. |
| TC16-12 | One minute after the cut-off (23 h 59 min before start) | C = T - 23:59:00. | Try to cancel A1 online. | Same as TC16-11. Online cancellation not completed. |
| TC16-13 | Cancel at 23 hours before | C = T - 23:00:00. | Try to cancel A1 online. | Online cancellation not completed. A1 stays confirmed. |
| TC16-14 | Cancel 1 hour before start | C = T - 1:00:00. | Try to cancel A1 online. | Online cancellation not completed. |
| TC16-15 | Cancel one minute before start | C = T - 0:01:00. | Try to cancel A1 online. | Online cancellation not completed. |
| TC16-16 | Cancel after the appointment start time | C = T + 0:05:00 (appointment has begun). | Try to cancel A1 online. | Online cancellation not completed. Whether the appointment can still be cancelled by phone after it started is not defined (OQ-7). |
| TC16-17 | Cancel a past appointment | A1 with T in the past (yesterday). | Try to cancel A1 online. | Online cancellation not available or rejected. A1 status is unchanged. Exact behaviour per OQ-7. |
| TC16-18 | Window closes while the patient is on the cancel page | A1 with T = now + 24 h 03 min. | 1. Open the cancel confirmation dialog for A1. 2. Wait until C = T - 23:59 (about 4 minutes). 3. Click Confirm. | The server decides on the time of the confirm request, not on the time the page was opened. Online cancellation is not completed after the cut-off. No partial state (not "cancelled" in one place and "confirmed" in another). See OQ-4. |
| TC16-19 | Request just before the cut-off, processed just after | Automation can send a request at C = T - 24:00:00 minus a few milliseconds. | Send the cancel request at the boundary. | Outcome is deterministic and consistent: either cancelled with no fee, or rejected. No partial state. Which time counts (submit time or processing time) is OQ-4. |
| TC16-20 | Appointment created close to start (less than 24 h from booking) | Appointment A3 booked now for T = now + 3 h. | Try to cancel A3 online immediately after booking. | Per the stated rule the cancellation is less than 24 hours before the start, so online cancellation is not completed. The requirement does not say whether there is a grace period right after booking (OQ-11). Record the actual result. |
| TC16-21 | Appointment starting just after midnight | A1 at 00:15 on day D. Patient cancels at 00:10 on day D-1 (24 h 05 min before) and at 00:20 on day D-1 (23 h 55 min before). | Cancel online in two separate runs. | 00:10 on D-1 succeeds. 00:20 on D-1 is not completed online. The rule is based on elapsed hours, not on calendar days. |

### Time zone and clock

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC16-22 | Patient in a different time zone from the clinic | Clinic zone Z1, patient browser/device in zone Z2 (2 or more hours apart). A1 at 10:00 clinic time. | Cancel at a moment that is 24 h 30 min before start in clinic time, and again at 23 h 30 min before. | Result follows the reference time zone defined in OQ-2. The result must be the same regardless of the patient's device time zone. |
| TC16-23 | Daylight-saving change between cancel time and appointment | Time zone with DST. T is 1 day after the clock change; C is 24 h of real elapsed time before T, which equals 23 h or 25 h on the wall clock. | Cancel at C - 1 min and at C + 1 min (separate runs). | **[pending OQ-2]** Define whether 24 hours means elapsed time or wall-clock time. Result must be consistent and documented. |
| TC16-24 | Patient changes the device clock | A1 at T = now + 20 h. | 1. Set the device clock back by 10 hours. 2. Try to cancel online. | Online cancellation is not completed. The check uses server time, not the client clock. |
| TC16-25 | Server time vs displayed time | A1 at T = now + 24 h 10 min. | Compare the time shown for the appointment and the cancel option with server time as the clock moves past the cut-off. | The cancel option and the server decision agree. The patient is not shown "you can cancel" and then refused for a different reason, and the reverse. |

### Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC16-26 | Late cancellation bypassing the UI (direct API/HTTP request) | A1 with T = now + 10 h. Authenticated session of P1. | Send the cancel request directly to the cancellation endpoint. | The server rejects the request (4xx, not 5xx). A1 stays confirmed. The 24-hour rule is enforced server-side and not only in the UI. |
| TC16-27 | Early cancellation request with a tampered time | A1 with T = now + 10 h. | Send the cancel request with a modified client-side timestamp or a modified "hours before" field. | Server ignores client values, uses its own time, and rejects the request. |
| TC16-28 | Cancel button state after the cut-off | A1 with T = now + 10 h. | Open A1 in "My appointments". | Online cancellation is not offered or cannot be completed. The patient is told or can see how to cancel (phone). Exact wording, whether the phone number is shown: OQ-3. |
| TC16-29 | Cancel another patient's appointment | A1 belongs to P1 (T = now + 3 days). P2 is logged in. | P2 sends a cancel request for A1 (direct call with A1's ID). | Rejected (403 or 404). A1 stays confirmed. |
| TC16-30 | Cancel while not logged in or with an expired session | Session expired. A1 at T = now + 3 days. | Try to cancel A1 (stale page, or direct call without a session). | Refused (login required or 401/403). A1 unchanged. |
| TC16-31 | Cancel an appointment that is already cancelled | A1 already cancelled online (T = now + 3 days). | Send the cancel request again (stale page or repeated call). | Handled without error and without a second cancellation record. Result per OQ-12 (idempotent success or "already cancelled" message). No fee. |
| TC16-32 | Double-click on Confirm | A1 at T = now + 3 days. | Double-click Confirm quickly. | One cancellation only. No duplicate notifications or duplicate records. |
| TC16-33 | Cancel a non-existent or invalid appointment ID | Authenticated patient. | Send a cancel request with an unknown ID, an empty ID, a negative ID and a non-numeric ID. | Rejected with a client error (404 or 400). No server error. |
| TC16-34 | Injection in request parameters | Authenticated patient. | Send `' OR 1=1 --` and `<script>alert(1)</script>` as the appointment ID or in any free-text field of the cancel form (for example a reason field, if it exists). | Input is rejected or safely handled. No SQL error, no script execution, no other appointment cancelled. |
| TC16-35 | Network failure during cancellation | A1 at T = now + 3 days. | 1. Confirm the cancellation. 2. Cut the connection during the request. 3. Reconnect and check A1. | The patient sees an error or a retry option, or the final status. A1 is either fully cancelled or fully confirmed, never half-updated. The patient can find out the real status. |
| TC16-36 | Cancel an appointment of another type or status | Appointments with other statuses (already completed, no-show, pending confirmation, rescheduled). | Try to cancel each online (within the time window where relevant). | **[pending OQ-12]** Behaviour for non-confirmed statuses is not defined. Record the actual result. It must not break the data. |

### Phone cancellation (late cancellations)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC16-37 | Late cancellation by phone is possible | A1 with T = now + 10 h (inside the 24-hour window). | Call the clinic and ask to cancel A1. | **[pending OQ-5]** The requirement says later cancellations "must be made by phone", so the cancellation must be possible by phone. Whether it is free or charged is not stated. After the call, A1 is shown as cancelled in the patient's online view. |
| TC16-38 | Phone number or instruction is available to the patient | A1 with T = now + 10 h. | Look for contact information on the appointment page and in the confirmation email. | **[pending OQ-3]** The requirement does not say that the phone number must be shown. Record the actual behaviour. |
| TC16-39 | Early cancellation by phone | A1 with T = now + 3 days. | Call the clinic and cancel A1. | **[pending OQ-6]** Not defined whether phone cancellation is also accepted before the cut-off. If accepted, it should be free and consistent with the online result. |
| TC16-40 | Cancel by phone, then check online state | TC16-37 done. | Open "My appointments" online. | A1 is shown as cancelled. The slot status is consistent with an online cancellation. |
| TC16-41 | Phone cancellation outside opening hours | A1 with T = now + 10 h, current time outside the phone line hours. | Try to cancel by phone. | **[pending OQ-7]** Not defined what the patient can do if the phone line is closed. The patient must at least not be charged by a rule the requirement does not state. |

### Fee and consequences

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC16-42 | No fee on online cancellation within the window | A1 at T = now + 3 days. Patient has a payment method or prepaid amount on file (if the product holds one). | Cancel online. | No charge is created. Any pre-paid amount handling is per OQ-13. |
| TC16-43 | Fee records are not created by a rejected late attempt | A1 at T = now + 10 h. | Try to cancel online (rejected). Check billing records. | No charge or penalty is created by the rejected attempt. |
| TC16-44 | Cancellation fee for phone cancellation | A1 at T = now + 10 h. | Cancel by phone. Check billing. | **[pending OQ-5]** The requirement does not say whether a fee applies. Record the actual behaviour. |
| TC16-45 | Cancellation count or no-show tracking | Patient cancels several appointments online. | Cancel 3 appointments online. | **[pending OQ-14]** Not defined whether there is a limit on the number of free cancellations. Verify that the system does not block or charge without a rule. |

### Display and audit

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC16-46 | Cancellation time is recorded | TC16-01 completed. | Check the audit log or appointment history. | The cancellation is recorded with who cancelled, the channel (online) and the time. The requirement does not say that this is mandatory (OQ-8); record the actual behaviour. |
| TC16-47 | Appointment details show the deadline | A1 with T = now + 3 days. | Open A1 details. | **[pending OQ-3]** If the product shows a cancellation deadline, it equals T - 24 h in the reference time zone. If it is not shown, not applicable. |
| TC16-48 | Accessibility and mobile | A1 with T = now + 3 days. | Cancel A1 using keyboard only, with a screen reader, and on a mobile viewport. | The cancel flow is usable. Labels, errors and the confirmation are available to assistive technology. |

## Open questions (requirement is silent or ambiguous; behaviour not invented)

1. **OQ-1 - Boundary at exactly 24:00:00.** "Up to 24 hours before its start time": is a cancellation made exactly 24 hours before still allowed (inclusive) or not? What time precision applies (minutes, seconds)?
2. **OQ-2 - Reference clock and time zone.** Which time zone and which clock decide the 24 hours: clinic, patient, server? Is the period measured as elapsed time or as wall-clock time across a daylight-saving change?
3. **OQ-3 - What the patient sees after the cut-off.** Is the Cancel button hidden, disabled or shown with an error? Is the phone number or the instruction shown? What is the exact message and language? Is the deadline displayed on the appointment?
4. **OQ-4 - Which time counts.** The moment the patient opens the dialog, submits the request, or the server processes it? What if the cut-off passes while the patient is on the cancel page?
5. **OQ-5 - Cost of late cancellation.** "Free of charge" is stated only for the online cancellation up to 24 hours before. Is a late cancellation by phone chargeable, free or subject to a penalty? Is there a fee schedule, and is it shown to the patient?
6. **OQ-6 - Phone before the cut-off.** Can a patient also cancel by phone earlier than 24 hours before? Does the same free rule apply?
7. **OQ-7 - After the start and phone availability.** Can an appointment be cancelled (by phone or otherwise) after it started or after it took place? What happens if the phone line is closed (opening hours)? Can the clinic cancel on the patient's behalf in other channels (email, front desk)?
8. **OQ-8 - Notifications and audit.** Must a confirmation (email, SMS) be sent after cancellation? Must the cancellation be logged with channel and time, and who can see the log?
9. **OQ-9 - Slot release.** Is the freed slot released for other patients immediately? Can the same patient immediately rebook it?
10. **OQ-10 - Display after cancellation.** Does a cancelled appointment stay visible in the history? For how long?
11. **OQ-11 - Appointments booked less than 24 hours ahead.** Is there a grace period after booking during which online cancellation is allowed even if the start is less than 24 hours away? What if the appointment is booked for a time less than 24 hours from now?
12. **OQ-12 - Scope of statuses and repeated cancellation.** Which statuses can be cancelled (pending, confirmed, already cancelled, rescheduled, completed, no-show)? What is the expected response if the appointment is already cancelled (error or idempotent success)?
13. **OQ-13 - Pre-payment and refunds.** If a patient has paid a deposit or a booking fee, is it refunded on a free cancellation? When, and by which method?
14. **OQ-14 - Limits and abuse.** Is there a maximum number of free cancellations per patient or per period? Is there a rate limit on cancel requests?
15. **OQ-15 - Appointment types.** Does the rule apply to all appointment types (in-person, telehealth, first visit, specialist, procedures, group appointments) or can some have different cancellation terms?
16. **OQ-16 - Who can cancel.** Can a representative (parent, guardian, caregiver, proxy account) cancel for the patient? Can the clinic staff cancel on behalf of the patient online?
17. **OQ-17 - Reschedule.** Is changing the time of an appointment (reschedule) subject to the same 24-hour rule? Is a reschedule treated as a cancellation plus a new booking?
18. **OQ-18 - Channels.** Does the rule apply equally to web, mobile app and any API/partner integration?
19. **OQ-19 - Data and privacy.** Is a cancellation reason collected? If so, is it required, and how is this health-related information protected?
20. **OQ-20 - Non-functional.** Are there response-time or availability expectations for the cancellation function, especially near the cut-off?

## Coverage summary

- Positive: TC16-01 to TC16-07
- Boundary (24-hour cut-off): TC16-08 to TC16-21
- Time zone and clock: TC16-22 to TC16-25
- Negative: TC16-26 to TC16-36
- Phone cancellation: TC16-37 to TC16-41 (all pending OQ answers)
- Fee and consequences: TC16-42 to TC16-45
- Display and audit: TC16-46 to TC16-48
- Blocked or pending open questions: TC16-10, 16, 17, 18, 19, 20, 23, 36, 37, 38, 39, 41, 44, 45, 47 (do not mark pass or fail until the questions are answered)
