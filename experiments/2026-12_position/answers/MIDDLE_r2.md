# Test cases: online appointment cancellation (free up to 24 hours before start, later by phone)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Online cancellation is allowed while the time remaining before the appointment start is 24 hours or more. "Up to 24 hours before" is read as inclusive at exactly 24:00:00 (see OQ-2).
- Cancellation after that point is not possible online. The requirement says it must be done by phone, so the online flow must not complete the cancellation. The exact message text is not specified (see OQ-4).
- "Free of charge" means no cancellation fee is charged for an online cancellation within the window. Any fee for a late cancellation, and any fee for a phone cancellation, is not defined (see OQ-5).
- Where the requirement is silent, the expected result says "per OQ-n" and no behaviour is invented.
- Test patient: `patient_a` with an appointment `APT-A1` at a fixed start time T. Second patient `patient_b` with appointment `APT-B1` is used for isolation tests.
- Time-based tests need a controllable clock or a test environment that lets the appointment start time be set.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CANCEL-P01 | Cancel a future appointment well ahead of the window | `patient_a` logged in; APT-A1 starts in 5 days; status booked | 1. Open My appointments. 2. Select APT-A1. 3. Choose Cancel online. 4. Confirm. | Cancellation succeeds. APT-A1 shows as cancelled. The slot is released. No fee is shown or charged. |
| TC-CANCEL-P02 | Cancel 25 hours before start (inside the window) | APT-A1 starts at T; current time T - 25:00 | 1. Open APT-A1. 2. Cancel online. 3. Confirm. | Accepted. Cancelled. No fee. |
| TC-CANCEL-P03 | Cancel 24 hours plus 1 minute before start | Current time T - 24:01 | 1. Cancel online. 2. Confirm. | Accepted. Cancelled. No fee. |
| TC-CANCEL-P04 | Confirmation shows the cancelled appointment and the free-of-charge status | Any successful cancellation from TC-CANCEL-P01 | 1. Read the confirmation screen. 2. Open the confirmation email (if sent). 3. Check the appointment list. | Confirmation shows the cancelled date and time. It states that no charge applies. Appointment list no longer shows APT-A1 as active. The email content is per OQ-6. |
| TC-CANCEL-P05 | Patient can cancel one of several appointments and keep the others | `patient_a` has APT-A1 (in 3 days) and APT-A2 (in 10 days) | 1. Cancel APT-A1 online. | APT-A1 is cancelled. APT-A2 stays booked and unchanged. |
| TC-CANCEL-P06 | Cancelled slot becomes available again | APT-A1 is cancelled online in TC-CANCEL-P01 | 1. As another patient, search for the same slot. | The slot appears as available (per OQ-7 for any hold time). |

## Boundary

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CANCEL-B01 | Exactly 24:00:00 before start | APT-A1 starts at T; system time is T - 24:00:00 | 1. Open APT-A1. 2. Choose Cancel online. 3. Confirm. | Accepted if the boundary is inclusive, as the wording "up to 24 hours" suggests. Expected: cancelled, no fee. Result to be confirmed against OQ-2 before the test is final. |
| TC-CANCEL-B02 | One second after the 24-hour mark (23:59:59 before start) | System time is T - 23:59:59 | 1. Cancel online. 2. Confirm. | Rejected for online cancellation. The message says the cancellation must be made by phone. APT-A1 stays booked. No fee charged. |
| TC-CANCEL-B03 | One minute before start | System time is T - 00:01:00 | 1. Cancel online. | Rejected. Message to call by phone. APT-A1 stays booked. |
| TC-CANCEL-B04 | At the start time | System time is T | 1. Cancel online. | Rejected. Message to call by phone. No change. |
| TC-CANCEL-B05 | Just after the start time | System time is T + 00:01:00 | 1. Cancel online. | Rejected. Message to call by phone (or past appointment handling per OQ-8). No change. |
| TC-CANCEL-B06 | Boundary in the other direction: 24:01 and 23:59 cross the boundary during the flow | APT-A1 starts at T; system time T - 24:00:30 when the patient opens the cancel page; T - 23:59:30 when the patient presses Confirm | 1. Open the cancel page at T - 24:00:30. 2. Wait until T - 23:59:30. 3. Press Confirm. | Behaviour is defined and consistent: either the request is rejected at confirm time (preferred, since the rule is about the moment of cancellation), or it is accepted based on the time the cancel page was opened. Record the outcome and confirm against OQ-3. No partial state (see TC-CANCEL-N09). |
| TC-CANCEL-B07 | Time zone of the appointment and the patient differ | Clinic in zone Z1; patient device in zone Z2; the 24-hour mark is close to the device's local midnight | 1. Cancel online just before and just after the 24-hour mark, measured in clinic time. | Decision is made on the clinic's or server's time, per OQ-1. The same result is shown on the device regardless of its local time zone. |
| TC-CANCEL-B08 | Daylight saving change inside the 24-hour window | Clinic time zone with DST; start time T is 24 hours after a DST change | 1. Cancel online at T - 24:00 by absolute elapsed time. | Decision uses absolute elapsed time (or the rule defined in OQ-1). No early or late cut-off caused by the clock change. |
| TC-CANCEL-B09 | Appointment booked less than 24 hours ahead | APT-A3 was booked at T - 10:00 for start T | 1. Try to cancel APT-A3 online right after booking. | Rejected online. Message to call by phone. The booking itself is not affected. |
| TC-CANCEL-B10 | Appointment booked exactly 24 hours ahead | APT-A4 booked at T - 24:00:00 | 1. Try to cancel APT-A4 online right after booking. | Per TC-CANCEL-B01 logic: accepted if the boundary is inclusive. Result tied to OQ-2. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CANCEL-N01 | Online cancellation attempt inside 24 hours | APT-A1 starts in 12 hours | 1. Open APT-A1. 2. Choose Cancel online. 3. Confirm. | Not cancelled. Patient is told that cancellations within 24 hours must be made by phone. The phone number is shown if the product shows it (per OQ-4). APT-A1 stays booked. |
| TC-CANCEL-N02 | Online cancellation button hidden or disabled inside 24 hours | APT-A1 starts in 2 hours | 1. Open APT-A1. | Either the Cancel online control is hidden or disabled, or it is shown and gives the message in TC-CANCEL-N01. Not both a working button and a rejection. Exact UI per OQ-4. |
| TC-CANCEL-N03 | Direct API call to cancel inside 24 hours | APT-A1 starts in 2 hours; patient authenticated | 1. Send the cancel request for APT-A1 directly to the API, skipping the UI. | Server rejects it with a client error (4xx), not 500. APT-A1 stays booked. The rule is enforced server-side. |
| TC-CANCEL-N04 | Client clock set to make the appointment look more than 24 hours away | Device clock set forward so that the appointment seems 3 days away; real server time 2 hours before start | 1. Cancel APT-A1 online. | Rejected. The server uses its own time, not the device clock. |
| TC-CANCEL-N05 | Cancel an appointment that has already started or passed | APT-A5 started yesterday, status booked | 1. Try to cancel APT-A5 online. | Rejected. Behaviour for past appointments (message, status shown) per OQ-8. No cancellation is recorded. |
| TC-CANCEL-N06 | Cancel an already cancelled appointment | APT-A1 cancelled in TC-CANCEL-P01 | 1. Open APT-A1 again. 2. Try to cancel it. | No second cancellation is recorded. The patient sees that it is already cancelled. No error page, no duplicate fee or refund entry. |
| TC-CANCEL-N07 | Double-click or double submit on Confirm (inside the window) | APT-A1 starts in 5 days | 1. Click Confirm twice quickly. | The appointment is cancelled once. No duplicate record, no duplicate notification, no error for the patient. |
| TC-CANCEL-N08 | Cancel another patient's appointment | `patient_a` logged in; APT-B1 belongs to `patient_b`, starts in 5 days | 1. Send a cancel request for APT-B1 as `patient_a` (via UI if reachable, and via API). | Rejected with a 403 or 404. APT-B1 stays booked. `patient_b` is not notified. |
| TC-CANCEL-N09 | Cancellation interrupted by network loss at Confirm | APT-A1 starts in 5 days | 1. Press Confirm. 2. Cut the network before the response arrives. 3. Reconnect and reload My appointments. | The result is consistent: either cancelled or still booked, and the screen shows the true state. No state where the appointment is cancelled but no confirmation or slot release happened. |
| TC-CANCEL-N10 | Not logged in or session expired | Session expired | 1. Open the cancel link for APT-A1 (for example from an old email) and press Confirm. | Patient is asked to log in or is shown a session-expired message. Nothing is cancelled. |
| TC-CANCEL-N11 | Cancel with a forged or tampered appointment ID | `patient_a` logged in | 1. Change the appointment ID in the request to a random or non-existent ID. | Rejected with a 404 or validation error. No data about other appointments is returned. |
| TC-CANCEL-N12 | Patient is not allowed to cancel online (account type or status) | Account flagged as not allowed online cancellation (if such a status exists) | 1. Try to cancel an appointment more than 24 hours away. | Not defined by the requirement. Behaviour per OQ-9. Must not silently cancel without the rule being applied. |
| TC-CANCEL-N13 | Cancel by phone is the only route after 24 hours | APT-A1 starts in 2 hours | 1. Open the appointment and look for the phone instructions. | Patient can see that the cancellation must be made by phone, with the number shown (if the product shows it, per OQ-4). Nothing is cancelled online. |
| TC-CANCEL-N14 | Injection in any free-text cancellation reason field (if present) | APT-A1 starts in 5 days; reason field exists | 1. Enter `<script>alert(1)</script>` and `' OR 1=1 --` as the reason. 2. Confirm. | Input is handled safely. No script runs, no SQL error. Reason stored as plain text, or field rejected. Whether a reason is asked at all is per OQ-10. |

## Phone route (requirement says later cancellations must be made by phone)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CANCEL-T01 | Phone cancellation inside 24 hours is handled by staff | APT-A1 starts in 2 hours; staff member logged into the admin/booking system | 1. Staff cancels APT-A1 from the booking system, on the patient's phone request. | Cancellation is recorded. Status is cancelled. Slot released. The rule for charges on phone cancellations is per OQ-5. |
| TC-CANCEL-T02 | Phone cancellation outside 24 hours is also possible | APT-A1 starts in 5 days | 1. Staff cancels APT-A1 by phone route. | Cancellation recorded. Same status as TC-CANCEL-T01. No online-only restriction applied to staff. |
| TC-CANCEL-T03 | Online cancellation does not block phone cancellation | APT-A1 online cancel rejected inside 24 hours (TC-CANCEL-N01) | 1. Staff cancels APT-A1 by phone. | Staff can still cancel. The rejection of the online route does not affect the staff route. |

## Missing and conflicting data

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CANCEL-M01 | Appointment has no start time | APT-A6 record with no start time (data error) | 1. Try to cancel APT-A6 online. | Rejected with a safe error. Not treated as far away and not cancelled. Per OQ-8 for the message. |
| TC-CANCEL-M02 | Appointment time changed after booking (rescheduled by the clinic) | APT-A1 was 5 days away; clinic moves it to 2 hours away | 1. Open APT-A1 after the change. 2. Try to cancel online. | Uses the new start time. Rejected online. Patient sees the updated time. |
| TC-CANCEL-M03 | Appointment moved to a later time so it becomes more than 24 hours away | APT-A1 was 2 hours away; clinic moves it to 3 days away | 1. Open APT-A1. 2. Cancel online. | Accepted, since the rule uses the current start time. Per OQ-11 if the rule should use the time of original booking. |

## Open questions

1. **Time reference and time zone.** Is the 24-hour rule measured against the clinic's local time, the patient's time zone, UTC or the server time? Which party defines "now" when the patient is in another time zone?
2. **Exact boundary.** Is a cancellation at exactly 24:00:00 before start allowed (inclusive) or not (exclusive)? What precision is used (minutes or seconds)?
3. **Check time.** Is the 24-hour rule checked when the patient opens the cancel page, when the patient presses Confirm, or both? If the window closes between the two, which result applies?
4. **User-facing message and phone number.** What exact text is shown when online cancellation is refused? Is the clinic phone number shown, and where? Is the Cancel online control hidden, disabled or shown and then rejected?
5. **Fees.** Is any fee charged for late cancellations by phone, for no-shows, or for online cancellations at other times? "Free of charge" is stated only for online cancellations inside the window. Is a payment or deposit already taken at booking and refunded on cancel?
6. **Confirmation.** Is a confirmation email or SMS sent after an online cancellation? What does it contain?
7. **Slot release.** When is a cancelled slot made available again? Is there any hold period, waiting list, or notification to others?
8. **Past and started appointments.** What happens for an appointment that has started or passed? What message is shown? Can the status be changed by the patient at all?
9. **Eligibility.** Does the rule apply to all patients and all appointment types (for example procedures, tests, follow-ups, telehealth)? Can some patients or some account types be excluded?
10. **Cancellation reason.** Is a reason asked for? Is it mandatory? Is it stored, and who can see it?
11. **Rescheduled appointments.** When the clinic moves an appointment, does the 24-hour rule use the new time, the original booking time, or the first time the patient saw it?
12. **Booking inside 24 hours.** Can an appointment booked less than 24 hours before start be cancelled online at all? (Requirement says "up to 24 hours before", which implies no, but this is not stated.)
13. **Multiple channels.** Does the rule apply to the mobile app and the API as well as the web? Are there other channels (kiosk, third-party booking sites) with the same rule?
14. **Audit and notification to staff.** Must online cancellations be logged and visible to the clinic? Is staff notified of a late phone cancellation?
15. **Rate limits and abuse.** Is there a limit on repeated cancel and re-book cycles?
16. **Error and empty states.** What happens if the appointment service is unavailable at the moment of cancellation? Must the patient be told the cancellation may not have completed?
17. **Accessibility and language.** Must the message and phone instructions be available in all supported languages and accessible to screen readers?

## Coverage summary

- Positive: TC-CANCEL-P01 to P06
- Boundary: TC-CANCEL-B01 to B10 (B01, B06, B07, B08 and B10 depend on OQ-1, OQ-2 or OQ-3 for the final expected result)
- Negative: TC-CANCEL-N01 to N14
- Phone route: TC-CANCEL-T01 to T03 (depend on OQ-5 for any fee)
- Missing and conflicting data: TC-CANCEL-M01 to M03 (M01 and M03 depend on OQ-8 and OQ-11)
- Results that depend on open questions must be confirmed before the cases are run as pass or fail.
