# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- "Up to 24 hours before" is read as: cancelling at a time that is 24:00:00 or more before the start is allowed online. The exact moment 24:00:00 is NOT confirmed (see OQ-1), so the exact-boundary case is marked pending.
- "Later cancellations must be made by phone" is read as: online cancellation is not available inside the last 24 hours. What the system shows in that case is not specified (see OQ-5).
- Time is measured on one reference clock and time zone (see OQ-2). Tests need a controllable clock or appointments created at known offsets from "now".
- The requirement does not say what happens by phone (fee, who can cancel, deadline), so no expected result is given for the phone path other than "online cancellation is not offered".
- Where behaviour is not defined, the expected result says "per OQ-n" and no outcome is invented.

Test data: patient P1 (logged in, owns appointments), patient P2 (a second patient), appointment A with start time S. "T" is the current time at the moment of the action.

Common preconditions unless stated otherwise: P1 is logged in and has an active (booked, future) appointment A.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-01 | Cancel online well before the deadline | A starts at T + 7 days | 1. Open appointment A. 2. Choose Cancel. 3. Confirm. | Cancellation succeeds online. No charge is applied. A is no longer active. |
| TC-02 | Cancel 48 hours before start | A starts at T + 48 h | Cancel online and confirm. | Cancellation succeeds, free of charge. |
| TC-03 | Cancel just over 24 hours before start | A starts at T + 24 h 01 min | Cancel online and confirm. | Cancellation succeeds, free of charge. |
| TC-04 | Cancelled appointment is shown as cancelled | TC-01 done | 1. Open the appointment list and the appointment details. | A is shown as cancelled (or removed) consistently. Exact wording and list placement per OQ-8. |
| TC-05 | No fee in the cancellation result | TC-01 done | Check the confirmation screen and the patient's billing or account balance. | No cancellation fee is shown or charged. |
| TC-06 | Cancel one of several appointments | P1 has A (T + 3 days) and B (T + 5 days) | Cancel A online. | Only A is cancelled. B remains active. |

## Boundary (24-hour limit)

All boundary cases use a controllable clock, or an appointment with start time set relative to T. Measure the remaining time at the moment the cancel is submitted (see OQ-3).

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-07 | 24 h 01 min before start (just inside) | A starts at T + 24:01:00 | Cancel online and confirm. | Succeeds, free of charge. |
| TC-08 | 24 h 00 min 01 s before start (one second inside) | Remaining time at submit is 24:00:01 | Cancel online and confirm. | Succeeds, free of charge. |
| TC-09 | Exactly 24 h 00 min 00 s before start | Remaining time at submit is exactly 24:00:00 | Cancel online and confirm. | Pending OQ-1. "Up to 24 hours before" suggests allowed, but this is not confirmed. Record the actual result. Do not mark pass or fail until clarified. |
| TC-10 | 23 h 59 min 59 s before start (one second outside) | Remaining time at submit is 23:59:59 | Try to cancel online. | Online cancellation is not completed. The patient is not charged by the system as an online cancellation. What is shown to the patient: per OQ-5. |
| TC-11 | 23 h 59 min before start | A starts at T + 23:59 | Try to cancel online. | Online cancellation is not available. Per OQ-5 for the message. |
| TC-12 | 12 hours before start | A starts at T + 12 h | Try to cancel online. | Online cancellation is not available. |
| TC-13 | 1 minute before start | A starts at T + 1 min | Try to cancel online. | Online cancellation is not available. |
| TC-14 | After the start time has passed | A started at T - 5 min | Try to cancel online. | Online cancellation is not available. Whether any cancellation (by phone) is possible after the start: per OQ-6. |
| TC-15 | Cancel button state moves across the deadline | A starts at T + 24:05; the cancel page is open | 1. Check the Cancel option (available). 2. Advance the clock by 10 minutes (remaining 23:55). 3. Reload the page. | Step 1: available. Step 3: online cancel no longer available. Displayed state matches the actual rule. |
| TC-16 | Page opened before the deadline, submitted after it | A starts at T + 24:02. Cancel confirmation page is open | 1. Open Cancel and wait on the confirm step. 2. Advance the clock by 5 minutes (remaining 23:57). 3. Click Confirm. | The server decides on submit time. Per OQ-3 (open time vs submit time). The result must be consistent: either rejected as too late, or accepted by a documented rule. No half-cancelled state. |
| TC-17 | Time zone boundary | Patient's time zone differs from the clinic's time zone; start is near the 24 h mark | Cancel at a moment where the answer would differ between the two time zones. | Result follows the reference time zone defined in OQ-2. The 24 hours are measured as absolute elapsed time. |
| TC-18 | DST change within the 24 hours | A starts the morning after a clock change; T is the previous day | Cancel at 24:30 and at 23:30 before start (separate runs). | 24 hours of real elapsed time are used, not 24 wall-clock hours (OQ-2). Outcome 24:30 allowed, 23:30 not allowed. Confirm with the owner. |
| TC-19 | Appointment start near midnight | A starts at 00:30 on day D+1 | Cancel at 00:29 on day D (23:01 before start) and at 00:29 on D-1... use offsets above and below 24 h. | Calculation is based on the exact start time, not on calendar dates. A cancel attempt on the calendar day before is blocked only when it is inside 24 h. |
| TC-20 | Cancel immediately after booking, inside 24 h | A was just booked and starts at T + 5 h | Try to cancel online. | Per OQ-7 (is there an exception for a just-made booking). Without such a rule, online cancellation is not available. |
| TC-21 | Cancel immediately after booking, outside 24 h | A was just booked, starts at T + 5 days | Cancel online. | Succeeds, free of charge. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-22 | Online cancel attempt inside 24 h via the UI | A starts at T + 10 h | 1. Open A. 2. Look for Cancel. 3. Try to cancel. | Online cancellation is not completed. The appointment stays active. Message and content (for example a phone number) per OQ-5. |
| TC-23 | Direct request to the cancel API inside 24 h | A starts at T + 10 h; access to the request layer | Send the cancel request directly, skipping the UI. | The server rejects it with a client error (not 500). A stays active. The rule is enforced on the server, not only in the UI. |
| TC-24 | Tampered client clock | Client device clock is set back by 3 days; A starts at T + 10 h | Try to cancel online. | Rejected. The server time is used. |
| TC-25 | Altered appointment ID (another patient's appointment) | P1 logged in; appointment of P2 starts at T + 5 days | Send a cancel request for P2's appointment ID. | Rejected (403 or 404). P2's appointment stays active. |
| TC-26 | Not authenticated | Session expired; A starts at T + 5 days | Try to cancel, including by direct request. | Login required. No cancellation happens. |
| TC-27 | Cancel an already cancelled appointment | A already cancelled (TC-01) | Send the cancel request again (repeat click, API). | No error page, no second cancellation or duplicate fee or notification. State remains cancelled. Message per OQ-9. |
| TC-28 | Cancel a past appointment (completed) | A in the past, completed | Try to cancel. | Not possible. State unchanged. |
| TC-29 | Double click on Confirm | A starts at T + 5 days | Click Confirm twice quickly. | One cancellation only. No duplicate side effects. |
| TC-30 | Network failure during the cancel request | A starts at T + 5 days; network can be cut | Start the cancellation and cut the connection before the response. | Clear error or retry. The state of A is unambiguous after reconnecting (cancelled or not), not half-done. |
| TC-31 | Two actors cancel at the same time | A starts at T + 5 days; P1 online and a clinic employee by phone/back office | Both cancel at the same time. | One cancellation is recorded. No error and no duplicate. Per OQ-6 for who can cancel by phone. |
| TC-32 | Concurrent reschedule and cancel | A starts at T + 5 days; two sessions | Reschedule in one session and cancel in the other at the same time. | Consistent final state. Per OQ-10 (is rescheduling in scope). |
| TC-33 | Cancel button not offered for non-cancellable states | Appointments in states such as "no-show", "already started", "cancelled" | Open each appointment. | Online cancel is not offered. |

## Display and information checks

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-34 | Cancellation confirmation | TC-01 done | Check the screen. | The patient sees that the appointment was cancelled. Whether the cancellation is "free" is shown: per OQ-8. |
| TC-35 | Notification after cancel | TC-01 done | Check email, SMS or app notifications. | Per OQ-8. The requirement does not require a notification. Record the actual behaviour. |
| TC-36 | Patient is told about the 24-hour rule | Appointment inside and outside 24 h | Open the appointment details and the cancel flow. | Per OQ-5. The requirement states that later cancellations are by phone, but not that the UI says so. |
| TC-37 | Appointment slot is released after cancel | TC-01 done; another patient looks for free slots | Check the availability for the slot of A. | Per OQ-4. The requirement does not say that the slot becomes free. |
| TC-38 | Accessibility and mobile | Mobile viewport and keyboard only | Perform TC-01 and TC-22. | Works with keyboard and on mobile. Per OQ-11. |

## Open questions (the requirement is silent or ambiguous; no behaviour was invented)

1. **OQ-1: Boundary at exactly 24 hours.** "Up to 24 hours before" is it inclusive (allowed at exactly 24:00:00) or exclusive? What precision (seconds, minutes) is used?
2. **OQ-2: Time reference.** Which time zone defines the start time and "now": clinic, patient, server, UTC? Is the 24 hours measured as elapsed time or as wall-clock hours across a DST change?
3. **OQ-3: Which moment counts.** Is the deadline checked when the patient opens the cancel page, or when the cancellation is submitted and confirmed?
4. **OQ-4: Consequences of cancelling.** Is the slot released for others? Are waiting lists or other patients notified? Is the doctor or clinic notified?
5. **OQ-5: What the patient sees after the deadline.** Is the Cancel option hidden, disabled or shown with an error? Is a message or phone number displayed? Which languages?
6. **OQ-6: Phone cancellation.** Is the phone cancellation free or charged? Is there any deadline (up to the start time, after the start)? Who can cancel on the patient's behalf (relative, guardian, legal representative)? Does a cancellation inside 24 h by phone count the same way in the system?
7. **OQ-7: Exceptions.** Are there exceptions to the 24-hour rule: appointment booked less than 24 hours ahead, clinic-initiated changes, illness, emergencies, specific appointment types, specific doctors or clinics?
8. **OQ-8: Confirmation and notifications.** What does the patient see and receive (screen, email, SMS) after cancelling? Is the "free of charge" fact stated? Is the cancellation recorded in the patient's history?
9. **OQ-9: Repeated cancel requests and states.** What is shown for an already cancelled, completed, no-show or in-progress appointment?
10. **OQ-10: Related actions.** Is rescheduling in scope, and which rule applies to it? Is a cancelled appointment restorable by the patient?
11. **OQ-11: Channels and platforms.** Does "online" mean web only or also the mobile app, patient portal, link in an email or SMS? Do the same rules apply on all channels?
12. **OQ-12: Who may cancel online.** Only the patient who booked? What about a guardian or a proxy account, and a guest booking without an account (authentication method)?
13. **OQ-13: Free of charge.** What charge applies for a later cancellation (the requirement says only that it is by phone, not that there is a fee)? Is there a no-show fee? Does the "free of charge" statement imply payments, deposits or refunds for prepaid appointments?
14. **OQ-14: Series and multiple appointments.** Is the rule applied per appointment in a recurring series? Can several appointments be cancelled at once? Is the 24-hour limit measured for each?
15. **OQ-15: Audit and data.** Must the cancellation (time, channel, user) be logged? How long is the data kept?
16. **OQ-16: Non-functional.** Expected response time and availability of the cancellation function near the deadline. Is the clock source for the rule synchronised across servers?

## Coverage summary

- Positive: TC-01 to TC-06
- Boundary: TC-07 to TC-21 (TC-09 pending OQ-1; TC-16, TC-17, TC-18, TC-20 depend on OQ-2, OQ-3 and OQ-7)
- Negative: TC-22 to TC-33
- Display and information: TC-34 to TC-38 (depend on open questions OQ-4, OQ-5, OQ-8, OQ-11)
