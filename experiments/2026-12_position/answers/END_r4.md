# Test cases: online appointment cancellation (free of charge up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Online cancellation is allowed only while the request is made up to 24 hours before the appointment start time (T). Requests made later must be made by phone. This is the only rule used for expected results.
- "Free of charge" applies to online cancellations inside the window. What happens to money after the window is not stated, so no expected result relies on it (see OQ-5).
- Where the requirement is silent (time zone, exact boundary, UI text, authorisation, confirmations), the expected result is marked "TBC, see OQ-n" and is not assumed.
- Notation: T = appointment start time. "T-24:00" = exactly 24 hours before T. Patient `P1` has appointment `A1` starting at T. Time-based cases need a controllable clock.

Common preconditions (P0) unless stated otherwise: `P1` is an active patient, logged in to the patient portal, with a future appointment `A1` booked and confirmed.

## Positive cases

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-AC-001 | Cancel online well before the 24-hour window | P0. Now = T-72:00. | 1. Open `A1` in the appointment list. 2. Choose Cancel. 3. Confirm. | Cancellation accepted. `A1` is no longer an active booking. No charge is applied (free of charge). |
| TC-AC-002 | Cancel online at T-25:00 | P0. Now = T-25:00. | Same steps as TC-AC-001. | Accepted. No charge. |
| TC-AC-003 | Cancelled slot is released | TC-AC-001 passed. | 1. Log in as a second patient `P2`. 2. Look for the released slot. | Slot is shown as free (release timing TBC, see OQ-11). |
| TC-AC-004 | Patient with several appointments cancels one | P0. `P1` also has `A2` at a later date, both more than 24 h away. | 1. Cancel `A1` online. | `A1` cancelled. `A2` unchanged and still active. |
| TC-AC-005 | Cancellation is visible to the patient afterwards | TC-AC-001 passed. | 1. Reload the appointment list. 2. Open the appointment history. | `A1` shown as cancelled, not as active. Exact label TBC (OQ-10). |

## Boundary cases (24-hour cut-off)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-AC-010 | Cancel at T-24:00:01 (one second outside the window) | P0. Clock = T-24:00:01 | 1. Choose Cancel. 2. Confirm. | Accepted (more than 24 h before start, so inside the window). |
| TC-AC-011 | Cancel at exactly T-24:00:00 | P0. Clock = T-24:00:00.000 | 1. Choose Cancel. 2. Confirm. | TBC, see OQ-1. The wording "up to 24 hours before" suggests inclusive, but this is not confirmed. Record the result and do not mark pass/fail until OQ-1 is answered. |
| TC-AC-012 | Cancel at T-23:59:59 (one second inside the cut-off) | P0. Clock = T-23:59:59 | 1. Choose Cancel. | Online cancellation refused. `A1` stays booked. The patient is told to cancel by phone (exact text TBC, OQ-4). |
| TC-AC-013 | Cancel at T-23:59:59.999 with the same steps | Same as TC-AC-012 but 1 ms closer, if the clock allows | Same steps. | Same as TC-AC-012. |
| TC-AC-014 | Cancel at exactly the start time (T) | P0. Clock = T | 1. Choose Cancel. | Online cancellation refused, because the request is later than 24 hours before start. |
| TC-AC-015 | Cancel one minute after the start time | P0. Clock = T+00:01 | 1. Choose Cancel. | Online cancellation refused. Consequence for the booking record (for example no-show) is not stated, see OQ-7. |

## Negative cases

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-AC-020 | Online cancel within 24 hours is refused | P0. Clock = T-10:00. | 1. Open `A1`. 2. Try to cancel online. | Cancellation not performed. `A1` stays active. Patient is directed to phone (exact text and whether a phone number is shown: TBC, OQ-4). |
| TC-AC-021 | Refused cancel does not free the slot | TC-AC-020 done. | 1. Log in as `P2`. 2. Try to book the same slot. | Slot still not available to `P2`. |
| TC-AC-022 | Refused cancel leaves no record | TC-AC-020 done. | 1. Check the appointment history and audit records of `P1`. | No cancellation is recorded for `A1`. |
| TC-AC-023 | Refused cancel is not charged | TC-AC-020 done. | 1. Check the billing record for `A1`. | No free-of-charge cancellation is recorded. Any charge for late cancellation is TBC (OQ-5). |
| TC-AC-024 | Online cancel rule enforced on the API | P0. Clock = T-10:00. An authenticated API client. | 1. Send a cancel request for `A1` directly to the API, skipping the UI. | Request rejected with a client error (4xx). `A1` stays active. The requirement says "must be made by phone" but does not say where it is enforced, so server-side enforcement is tested and must be confirmed (OQ-8). |
| TC-AC-025 | Cancel a second time after successful cancel | TC-AC-001 passed. | 1. Try to cancel `A1` again. | Not a second cancellation. The response is TBC (OQ-13). No second free-of-charge cancellation recorded. |
| TC-AC-026 | Double-click on Cancel inside the window | P0. Clock = T-72:00. | 1. Click Confirm twice quickly. | Only one cancellation is recorded for `A1`. No duplicate effect. Exact feedback TBC (OQ-10). |
| TC-AC-027 | Patient tries to cancel another patient's appointment | `P1` logged in. `A3` belongs to `P2`, clock = T-72:00. | 1. Send a cancel request for `A3` from `P1`'s session (by URL or API). | `A3` is not cancelled. Exact error and status code TBC (OQ-9). |
| TC-AC-028 | Unauthenticated cancel | Session expired. Clock = T-72:00. | 1. Send a cancel request for `A1` without a session. | `A1` is not cancelled. Login required or other response TBC (OQ-9). |
| TC-AC-029 | Session expires while the cancel form is open, then submitted inside the window | `P1` logged in, cancel form open at T-72:00, session then expires. | 1. Submit the form. | Cancellation not performed while not authenticated. Exact behaviour TBC (OQ-9). |
| TC-AC-030 | Cancel is not offered as online when the window has closed | Clock = T-2:00 (appointment list open). | 1. Open the list. 2. Look for a Cancel option on `A1`. | Online Cancel option is not available (hidden or disabled). Exact UI TBC (OQ-4). |

## Time and clock cases

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-AC-040 | Patient and clinic in different time zones | Clinic in zone Z1, patient device in zone Z2. `A1` at T (Z1 local). Clock set to T-24:30 in absolute time. | 1. Cancel online from the patient device. | Cancellation accepted, because the absolute time is more than 24 h before start. The reference clock (server, clinic or patient device) is TBC (OQ-2). |
| TC-AC-041 | Window measured in absolute time across a DST change | `A1` at T, with a DST change between now and T. Now = T-24:30 in absolute time. | 1. Cancel online. | Result per OQ-2. Expected: 24 hours of elapsed time, not wall-clock hours, but this is not stated. |
| TC-AC-042 | Client device clock wrong | Device clock set 2 h ahead of server. Server time T-23:00 (inside window). | 1. Cancel online. | Refused. Server time decides, not device time. Not stated in requirement, see OQ-2. |
| TC-AC-043 | Request submitted before cut-off, processed after it | Clock = T-24:00:30 when the request is sent. Server queue delays processing to T-23:59:00. | 1. Send the cancel request. 2. Check outcome when processed. | Behaviour TBC, see OQ-3. The result must be consistent and documented. |

## Scope and other rules (behaviour not stated)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-AC-050 | Charge after the window | P0. Clock = T-10:00. | 1. Attempt online cancel (see TC-AC-020). 2. Check billing. | No expected result is set. The requirement says "free of charge" only up to 24 h. Any fee is TBC (OQ-5). |
| TC-AC-051 | Clinic moves the start time after booking | `A1` booked for T. Clinic moves it to T+3 h. Clock = T-23:00 (now inside the window under the old time). | 1. Check which start time is used. 2. Cancel online. | TBC, see OQ-6. |
| TC-AC-052 | Cancel an appointment that is already in the past | Clock = T+2 days. | 1. Try to cancel `A1`. | Online cancellation refused (later than 24 h before start). TC expectation from the rule is refusal. Booking status after the past date TBC (OQ-7). |
| TC-AC-053 | Rescheduling instead of cancelling | P0. Clock = T-10:00. | 1. Look for a reschedule option. | Requirement is silent on rescheduling. Expected: TBC (OQ-12). |
| TC-AC-054 | Appointment type coverage | Test one standard consultation, one telehealth, one lab/procedure appointment, all at T-72:00. | 1. Cancel each online. | Behaviour per OQ-15. Expected to be the same 24-hour rule for each type if the requirement applies to all. |
| TC-AC-055 | Recurring or series appointments | Patient has a series of 4 weekly appointments. Clock = T-72:00 for the first. | 1. Cancel one occurrence online. | TBC, see OQ-14. |
| TC-AC-056 | Confirmation after online cancel | TC-AC-001 passed. | 1. Check the screen, email and any SMS for a confirmation. | Not stated in the requirement. Expected: TBC (OQ-10). |
| TC-AC-057 | Phone channel is outside this test | - | - | Not tested here. The phone route is named by the requirement but its handling (staff, recording, hours) is not defined (OQ-16). |

## Open questions

1. **Boundary.** Is "up to 24 hours before" inclusive, so that a cancel at exactly T-24:00:00 is allowed? (TC-AC-011)
2. **Reference clock and time zone.** Is the 24 hours measured on the server clock, the clinic time zone or the patient device time zone? How are DST changes handled? (TC-AC-040 to TC-AC-042)
3. **Time of check.** Is the cut-off checked when the request is sent or when it is processed? What happens to a request that is sent inside the window and processed after it? (TC-AC-043)
4. **Patient message and UI after the window.** Is the Cancel option hidden, disabled or shown with an error? Does the message include the phone number, and what is its exact wording? (TC-AC-012, TC-AC-020, TC-AC-030)
5. **Fees.** Is any charge applied to late cancellations or no-shows? The requirement says "free of charge" only for the online window. (TC-AC-023, TC-AC-050)
6. **Start time changes.** If the clinic moves the appointment, which start time is used for the 24-hour rule, and is the patient notified? (TC-AC-051)
7. **Booking status after the start time.** Is a missed appointment recorded as no-show, cancelled or left as is? What happens to a past appointment that is not cancelled? (TC-AC-015, TC-AC-052)
8. **Enforcement point.** Must the rule be enforced on the server and API as well as in the UI? (TC-AC-024)
9. **Authorisation.** Who may cancel: only the booking patient, a relative or carer, or staff on the patient's behalf? Is login always required? What status code is returned for another patient's booking? (TC-AC-027 to TC-AC-029)
10. **Confirmation and feedback.** Is a confirmation given on screen, by email or by SMS? What is the exact message after a successful or refused cancel? (TC-AC-005, TC-AC-026, TC-AC-056)
11. **Slot release.** Is the slot released immediately, or after a delay? Can a cancel be undone? (TC-AC-003)
12. **Rescheduling.** Is rescheduling a separate action, and does it follow the same 24-hour rule? (TC-AC-053)
13. **Repeat cancel.** What is the response when an already cancelled appointment is cancelled again? (TC-AC-025)
14. **Series and multi-appointment bookings.** Is the rule applied per appointment or per series? (TC-AC-055)
15. **Appointment types.** Do all appointment types (telehealth, lab, procedures, group) fall under the same rule? (TC-AC-054)
16. **Phone channel.** What are the phone hours, who records a phone cancellation, and is it written to the same booking record? Is the phone route in scope for these tests?
17. **Clinic-side cancellations.** Does the 24-hour rule apply to cancellations made by the clinic? Is the patient notified?

## Coverage summary

- Positive: TC-AC-001 to TC-AC-005
- Boundary (24-hour cut-off): TC-AC-010 to TC-AC-015 (TC-AC-011 blocked by OQ-1)
- Negative: TC-AC-020 to TC-AC-030 (TC-AC-025, TC-AC-026, TC-AC-027, TC-AC-028, TC-AC-029 and TC-AC-030 depend on OQ-4, OQ-9 or OQ-13 for the exact expected message)
- Time: TC-AC-040 to TC-AC-043 (blocked by OQ-2 and OQ-3)
- Scope: TC-AC-050 to TC-AC-057 (mostly blocked by open questions; TC-AC-057 out of scope)
- Total: 40 test cases. Expected results for the rule itself (inside the window accepted, outside refused, free of charge inside the window) are stated. Everything else is marked TBC until the open questions are answered.
