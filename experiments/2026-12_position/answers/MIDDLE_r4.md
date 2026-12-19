# Test cases: online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- "Up to 24 hours before start" means an online cancellation is allowed while the time remaining until the appointment start is 24 hours or more. The exact boundary at 24:00:00 is an open question (OQ-2), so boundary cases are marked TBC until it is answered.
- "Free of charge" means no cancellation fee is charged for an online cancellation inside the window. What the fee is, and when it applies, is not stated (OQ-5).
- "Later cancellations must be made by phone" means that after the window, the online cancel option is not available. The requirement does not say what the phone channel does, whether it charges a fee, or whether it is also limited in time (OQ-4, OQ-6).
- Common preconditions unless stated otherwise: patient P1 is logged in to the patient portal and has one future, confirmed appointment A1 with a known start time. Time-based tests need a controllable clock or a test appointment created at a chosen start time. All times are in the clinic's time zone unless OQ-1 says otherwise.
- Expected results that depend on an open question are marked [OQ-n] and must be confirmed before the test is run.

## Positive cases

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-P01 | Cancel online well before the 24-hour window | P1 logged in; A1 starts in 5 days | 1. Open A1 in the portal. 2. Choose Cancel appointment. 3. Confirm. | Appointment is cancelled. Confirmation is shown. No fee is charged. A1 shows as cancelled in the appointment list. |
| TC-CA-P02 | Cancel online at 48 hours before start | A1 starts in 48 hours | 1. Cancel A1 online. | Cancelled, no fee. |
| TC-CA-P03 | Cancel online at 25 hours before start | A1 starts in 25 hours | 1. Cancel A1 online. | Cancelled, no fee. |
| TC-CA-P04 | Cancellation is free and recorded | A1 starts in 3 days | 1. Cancel online. 2. Open the billing record and the cancellation record. | No charge line on the invoice or account. Cancellation time and channel (online) are recorded. [OQ-5] |
| TC-CA-P05 | Slot becomes available after online cancellation | A1 starts in 3 days; the slot is bookable | 1. Cancel A1 online. 2. Search for an open slot at the same time. | The freed slot is shown as available to book. [OQ-8] |
| TC-CA-P06 | Cancelled appointment is no longer shown as active | A1 cancelled online | 1. Reload the portal. 2. Open the appointment list. | A1 is not in the active list. It is shown only in history or as cancelled. |
| TC-CA-P07 | Patient receives a cancellation confirmation | A1 cancelled online | 1. Check the patient's email or in-app notifications. | A cancellation confirmation is received, with the appointment date and time. [OQ-9] |

## Boundary cases

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-B01 | 24 hours and 1 minute before start (just inside) | A1 starts at T; system time T - 24:01 | 1. Cancel A1 online. | Accepted. Cancelled, no fee. |
| TC-CA-B02 | 24 hours and 1 second before start | A1 starts at T; system time T - 24:00:01 | 1. Cancel A1 online. | Accepted. Cancelled, no fee. |
| TC-CA-B03 | Exactly 24 hours before start | A1 starts at T; system time T - 24:00:00 | 1. Cancel A1 online. | [OQ-2] Expected: accepted if the window is inclusive, rejected with a message to call by phone if it is exclusive. Record the actual result and the decision. |
| TC-CA-B04 | 1 second less than 24 hours before start | A1 starts at T; system time T - 23:59:59 | 1. Cancel A1 online. | Rejected. Online cancel is not available. The patient is told to cancel by phone. The appointment stays active. No fee is charged by the online attempt. |
| TC-CA-B05 | 1 minute less than 24 hours before start | A1 starts at T; system time T - 23:59:00 | 1. Cancel A1 online. | Rejected, same as TC-CA-B04. |
| TC-CA-B06 | Exactly at the start time | System time T | 1. Try to cancel A1 online. | Rejected, as in TC-CA-B04. |
| TC-CA-B07 | After the start time | Appointment already started, or missed | 1. Try to cancel A1 online. | Rejected. Online cancel is not offered. |
| TC-CA-B08 | Window measured in absolute time across a DST change | Clinic time zone with DST change inside the 24-hour window; A1 starts 24 hours after the change | 1. Cancel online at exactly 24 hours of elapsed time. | [OQ-3] Expected: the window is based on elapsed time, so the result follows the 24-hour rule and not the wall-clock difference. Must be the same before and after the change. |
| TC-CA-B09 | Window across midnight | A1 starts at 09:00 on day D; system time is 09:00 on D-1 minus 1 minute | 1. Cancel A1 online. | Rejected (23:59 before start). Result must not depend on the date rollover. |
| TC-CA-B10 | Appointment booked less than 24 hours ahead | A1 booked now for a start in 10 hours | 1. Log in and try to cancel A1 online. | Rejected, because the window has already passed. The patient is told to cancel by phone. [OQ-7] |
| TC-CA-B11 | Time zone difference between patient and clinic | Patient's device or profile in a time zone 6 hours ahead of the clinic; system time is 23 hours before start in the clinic zone | 1. Cancel A1 online from the patient's device. | [OQ-1] Result follows the reference time zone. Both the displayed deadline and the accept/reject decision must match it. |
| TC-CA-B12 | Deadline shown to the patient matches the rule | A1 starts at T | 1. Open A1 at T - 25:00. 2. Note the displayed cancellation deadline. 3. Open A1 at T - 23:00. | The displayed deadline is T - 24:00 (or the value defined by OQ-2). The cancel option disappears at that point without a page reload. |
| TC-CA-B13 | Many appointments with different start times | P1 has A1 at T + 2 days and A2 at T + 20 hours | 1. Cancel A1 online. 2. Try to cancel A2 online. | A1 cancelled. A2 rejected, phone required. Each appointment uses its own start time. |

## Negative cases

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-N01 | Online cancellation attempt inside the window (phone required) | A1 starts in 10 hours | 1. Choose Cancel appointment. 2. Confirm. | Rejected. Message tells the patient that the appointment must be cancelled by phone and gives the phone number. A1 stays active. No fee is charged. [OQ-4] for the exact wording. |
| TC-CA-N02 | Late cancellation does not change the appointment | A1 starts in 2 hours; cancel attempt rejected | 1. Attempt the cancel online. 2. Check the appointment list and the record. | A1 is unchanged: date, time, doctor and status. |
| TC-CA-N03 | Late cancellation by a patient who is not logged in | A1 starts in 2 hours; no session | 1. Open the cancel link for A1 (from email or an old page). | Login is required. After login the rule applies as in TC-CA-N01. No cancellation without login. |
| TC-CA-N04 | Cancel another patient's appointment | P1 and P2 each have an appointment; P1 logged in | 1. As P1, send the cancel request for P2's appointment A2 (by changing the ID in the URL or request). | Rejected with an authorization error (403 or equivalent). A2 unchanged. |
| TC-CA-N05 | Cancel an appointment that is already cancelled | A1 cancelled online earlier | 1. Send the cancel request again. | Rejected or shown as already cancelled. No second fee or second record. |
| TC-CA-N06 | Double submission within the window | A1 starts in 3 days | 1. Click Cancel twice quickly. | One cancellation is recorded. No duplicate confirmation and no duplicate fee record. |
| TC-CA-N07 | Server-side enforcement (bypass the UI) | A1 starts in 2 hours; UI option hidden | 1. Send the cancel request directly to the API. | Server rejects it with a 4xx error and a message to call by phone. A1 unchanged. The rule must not be enforced only in the UI. |
| TC-CA-N08 | Client clock set to before the deadline | A1 starts in 2 hours; device clock set to 3 days before start | 1. Cancel A1 online. | Rejected. Validation uses server time, not the device clock. |
| TC-CA-N09 | Cancellation fails with a server error inside the window | A1 starts in 3 days; the backend is forced to fail | 1. Cancel A1 online. | Clear error shown. A1 is not half-cancelled (no cancelled status with the slot still held, or the reverse). The patient can retry. |
| TC-CA-N10 | Network drop during the cancel request | A1 starts in 3 days | 1. Send cancel. 2. Disconnect the network before the response. 3. Reload the portal. | The result is consistent: either A1 is cancelled and shows as such, or it is active. No partial state. |
| TC-CA-N11 | Appointment type not eligible for online cancellation | A1 is a type that does not allow online cancellation (if such a type exists) | 1. Open A1. | Cancel option not shown, phone instructions shown instead. [OQ-10] |
| TC-CA-N12 | Unauthenticated API call to cancel | No session token | 1. Send the cancel request for A1 with no session. | Rejected with 401 or 403. A1 unchanged. |

## Phone channel (after the window)

These cases check only what the requirement states: that later cancellations must be made by phone. The steps after the phone call are not defined and are marked [OQ-6].

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-PH01 | Phone number shown for late cancellation | A1 starts in 2 hours | 1. Attempt the online cancel. 2. Read the message. | The message shows the correct phone number for the clinic, and the number is the one defined for the appointment's location. [OQ-4] |
| TC-CA-PH02 | Phone number is the same on web and app | A1 starts in 2 hours | 1. Repeat TC-CA-PH01 on web and in the mobile app. | The same number is shown on both. |
| TC-CA-PH03 | Clinic staff cancels by phone after the window | A1 starts in 2 hours; staff has permission | 1. Staff cancels A1 in the staff system at the patient's request. | Cancellation is accepted for staff. Record shows the channel as phone. [OQ-6] |
| TC-CA-PH04 | Patient cancellation by phone after the window is recorded | As TC-CA-PH03 | 1. Check the appointment record. | The record shows the channel and time of the phone cancellation. [OQ-6] |

## Open questions (requirement is ambiguous or incomplete; behaviour not invented)

1. OQ-1: Which time zone defines "24 hours before start": the clinic's, the patient's, or UTC? Does the answer change for patients in another time zone?
2. OQ-2: Is the boundary inclusive? Is an appointment cancellable at exactly 24:00:00 before start, or only strictly more than 24 hours before?
3. OQ-3: Is the 24-hour window measured in elapsed time or in wall-clock time? How is a DST change inside the window handled?
4. OQ-4: What exact message is shown when online cancellation is refused, and does it include the phone number? Is the phone number location-specific?
5. OQ-5: What is the fee for a cancellation outside the window, by phone or online? Is there any fee for online cancellation at all, and is it recorded on an invoice? "Free of charge" is stated only for the online window.
6. OQ-6: What can the patient do by phone and is there a time limit for phone cancellations? Can staff cancel after the start time? Is a late phone cancellation charged?
7. OQ-7: What happens when an appointment is booked less than 24 hours before its start? Can it be cancelled online at all?
8. OQ-8: Does the freed slot return to the available pool immediately after an online cancellation?
9. OQ-9: Does the patient receive a cancellation confirmation (email, SMS, in-app)? Is it sent for phone cancellations too?
10. OQ-10: Are there appointment types, doctors, or locations that have different cancellation rules?
11. OQ-11: Can a cancelled appointment be rebooked, and does the rule apply to rebooking?
12. OQ-12: Does the rule apply to the mobile app, the web portal, and any third-party booking channel? Is the same window used everywhere?
13. OQ-13: Does a rescheduling action count as a cancellation for this rule?
14. OQ-14: Is the 24-hour window a fixed value, or can it be configured per clinic or per appointment type?
15. OQ-15: What is the expected performance and accessibility of the cancel flow (response time, keyboard use, screen reader announcement of the refusal)?

## Coverage summary

- Positive: TC-CA-P01 to TC-CA-P07
- Boundary: TC-CA-B01 to TC-CA-B13 (TC-CA-B03, B08, B11 and B12 depend on OQ-1, OQ-2 or OQ-3)
- Negative: TC-CA-N01 to TC-CA-N12
- Phone channel: TC-CA-PH01 to TC-CA-PH04 (depend on OQ-4 and OQ-6)
- Cases that depend on open questions must not be marked pass or fail until the question is answered.
