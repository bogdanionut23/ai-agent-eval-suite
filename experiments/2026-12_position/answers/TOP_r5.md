# Test cases: online appointment cancellation (free up to 24 hours before start, later cancellations by phone)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- "Online" means the patient can cancel through the product (web or app) without any help from staff.
- The 24-hour window is measured against the appointment's start time, and the cut-off is the start time minus 24 hours.
- "Free of charge" means the online cancellation itself does not trigger a fee. No fee amount, fee type or fee rule for late cancellations is given, so no test asserts one.
- "Later" means any cancellation attempt made less than 24 hours before the start time.
- Where the requirement is silent (what the patient sees when the online option is closed, time zones, the exact boundary, status after cancellation, etc.), the expected result is marked "see OQ-n" and no behaviour is assumed.

Common preconditions (unless a test says otherwise): a registered, active patient P1 with a valid login; P1 has a booked appointment A1 with a known start time; a controllable clock or test appointments with start times set relative to "now".

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Patient cancels an appointment well before the 24-hour cut-off | P1 logged in. A1 starts in 5 days. | 1. Open "My appointments". 2. Select A1. 3. Choose "Cancel appointment". 4. Confirm. | Cancellation is accepted. The appointment no longer appears as active. No fee is charged for the cancellation. |
| TC-CAN-002 | Cancellation confirmation is shown | As TC-CAN-001. | Complete the cancellation. | A confirmation of the cancellation is shown. Exact wording and channel (screen, email, SMS) see OQ-6. |
| TC-CAN-003 | Cancelled appointment is removed from the patient's list | As TC-CAN-001. | 1. Complete the cancellation. 2. Reload "My appointments". | A1 is no longer listed as upcoming. Where cancelled items are shown (history or not) see OQ-7. |
| TC-CAN-004 | Cancelled slot becomes available for booking | As TC-CAN-001. A second patient P2 is watching the same slot. | 1. P1 cancels A1. 2. P2 searches for the same slot. | The slot is shown as free for booking. Timing of release see OQ-8. |
| TC-CAN-005 | Cancellation of a patient's appointment that is 25 hours away | A1 starts in 25 hours (1 hour above the cut-off). | 1. Cancel A1 online. | Cancellation is accepted online. |
| TC-CAN-006 | Cancellation of an appointment in one of several bookings | P1 has A1 (far away) and A2 (far away). | 1. Cancel only A1. | A1 is cancelled. A2 remains booked and unchanged. |

## Boundary

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-010 | One minute before the cut-off (T - 24 h - 1 min) | A1 starts at time S. Clock set to S - 24 h - 1 min. | 1. Cancel A1 online. | Cancellation is accepted online and free of charge. |
| TC-CAN-011 | Exactly at the cut-off (T = S - 24 h, to the second) | A1 starts at S. Clock set to S - 24 h 00 min 00 s. | 1. Cancel A1 online. | Outcome depends on whether the limit is inclusive. Do not mark pass or fail until OQ-1 is answered. Record the actual result. |
| TC-CAN-012 | One minute after the cut-off (T = S - 24 h + 1 min) | A1 starts at S. Clock set to S - 24 h + 1 min. | 1. Open A1. 2. Try to cancel online. | Online cancellation is not accepted. The patient is told that late cancellations must be made by phone. The text and contact details shown are see OQ-2. No cancellation is recorded. |
| TC-CAN-013 | One second before the cut-off | A1 starts at S. Clock set to S - 24 h - 1 s. | 1. Cancel A1 online. | Accepted online. If the system only has minute precision, record the actual behaviour (see OQ-1). |
| TC-CAN-014 | Cancellation 1 hour before start | A1 starts in 1 hour. | 1. Try to cancel online. | Not accepted online. Patient is directed to phone cancellation (see OQ-2). |
| TC-CAN-015 | Cancellation at the start time | Clock set to S. | 1. Try to cancel A1 online. | Not accepted online. No cancellation recorded. |
| TC-CAN-016 | Cancellation after the start time (missed appointment) | Clock set to S + 30 min. | 1. Try to cancel A1 online. | Not accepted online. Status of the appointment and whether the patient is told to phone see OQ-9. |
| TC-CAN-017 | Cut-off across a day boundary | A1 starts at 09:00 on day D. Clock at 09:00 on day D-1 (exactly 24 h before). | 1. Cancel online at the cut-off. | Same result as TC-CAN-011. Checks that the rule is not based on calendar date. |
| TC-CAN-018 | Cut-off across a daylight-saving change | A1 starts on the day after a DST change, so that 24 real hours and 24 wall-clock hours differ. | 1. Cancel online one minute before and one minute after the 24-hour point, measured in elapsed time. | Behaviour follows the defined reference (see OQ-3). Results must be consistent and documented. |
| TC-CAN-019 | Cut-off measured against a different time zone | Patient in a different time zone from the clinic. A1 starts at S (clinic time). | 1. Cancel online at S - 24 h - 1 min (clinic time) and at S - 24 h + 1 min (clinic time). | The decision follows the time zone defined in OQ-3. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-020 | Late cancellation attempted in the UI | A1 starts in 2 hours. | 1. Open A1. 2. Look for the cancel control. | Either the cancel control is absent or disabled, or it is shown and leads to a message that cancellations must be made by phone. Which of the two is required see OQ-2. The appointment stays booked. |
| TC-CAN-021 | Late cancellation sent directly to the API | A1 starts in 2 hours. Valid auth token for P1. | 1. Send a cancel request for A1 directly to the API. | Server rejects the request with a client error (4xx). A1 stays booked. The rule is enforced on the server, not only in the UI. Exact error code see OQ-10. |
| TC-CAN-022 | Cancellation of another patient's appointment | P1 logged in. A3 belongs to P2 and starts in 5 days. | 1. Send a cancel request for A3 as P1 (UI and API). | Rejected (403 or 404). A3 unchanged. |
| TC-CAN-023 | Cancellation without login | Patient not logged in. A1 starts in 5 days. | 1. Send a cancel request for A1 without a session. | Rejected; login required. A1 unchanged. |
| TC-CAN-024 | Cancellation with an expired session | P1 logged in, then session expires. A1 starts in 5 days. | 1. Submit cancel after expiry. | Patient is asked to log in again. A1 unchanged. |
| TC-CAN-025 | Cancelling an already cancelled appointment | A1 cancelled in TC-CAN-001. | 1. Send cancel again for A1 (UI and API). | Not processed as a second cancellation. Clear message or no-op; no error page or 5xx. Exact response see OQ-10. |
| TC-CAN-026 | Cancelling an appointment that does not exist | Any valid session. | 1. Send cancel for a non-existent appointment ID. | Rejected with not-found response. No change to any record. |
| TC-CAN-027 | Malformed appointment ID | Any valid session. | 1. Send cancel for IDs such as "abc", "", "-1", "1 OR 1=1", "<script>". | Rejected with a validation error. No server error, no data returned. |
| TC-CAN-028 | Double submission of cancel | A1 starts in 5 days. | 1. Click "Cancel appointment" twice quickly. | Only one cancellation is recorded. No duplicate notifications or duplicate fee events. |
| TC-CAN-029 | Cancellation fails on the server (timeout or 500) | A1 starts in 5 days. Simulate a server error on the cancel request. | 1. Click cancel. | Patient sees an error. The appointment must not appear cancelled while it is still booked, and must not be half-cancelled. Retry behaviour see OQ-11. |
| TC-CAN-030 | Cancellation UI and server disagree on time | Client clock is set 2 hours earlier than the server clock. A1 starts in 23 hours by server time (inside the cut-off). | 1. Try to cancel online. | Decision is made with server time. The request is rejected. The client clock does not allow a late cancellation. |
| TC-CAN-031 | Cancellation with a manipulated client clock that puts the request before the cut-off | Client clock set to S - 25 h. Server time is S - 1 h. | 1. Send cancel request. | Rejected. Server time is used for the decision. |

## Phone channel (rule that later cancellations must be made by phone)

The requirement says late cancellations "must be made by phone". It does not say how the phone cancellation is recorded, so the cases below test only what the online product shows and does not test the phone process itself.

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-032 | Patient is directed to phone after a rejected late cancellation | As TC-CAN-012. | 1. Read the rejection message. | Message says the cancellation must be made by phone. Whether a phone number is shown in the message, and which number, see OQ-2. |
| TC-CAN-033 | Late cancellation rejected online is not recorded as a cancellation | As TC-CAN-012. | 1. Reject occurs. 2. Check the appointment and any cancellation log. | A1 is still booked. No cancellation or fee event is recorded from the online attempt. Logging of rejected attempts see OQ-12. |

## Open questions

1. **Exact boundary and precision.** Is a cancellation at exactly 24:00:00 before the start allowed (inclusive) or not (exclusive)? What is the precision of the comparison (seconds, minutes)? (TC-CAN-011, TC-CAN-013)
2. **What the patient sees after the cut-off.** Is the cancel control hidden, disabled, or shown and then rejected? What message is shown, is a phone number included, and which number (clinic, central line, different per clinic)? (TC-CAN-012, TC-CAN-014, TC-CAN-020, TC-CAN-032)
3. **Time zone and reference clock.** Which clock defines "24 hours before": the clinic's time zone, the patient's time zone, or UTC? Is the 24 hours measured in elapsed time or in wall-clock time across a DST change? (TC-CAN-017, TC-CAN-018, TC-CAN-019)
4. **Definition of "free of charge".** Does any fee apply to online cancellations after the cut-off, to phone cancellations, or to no-shows? The requirement only says online cancellation before the cut-off is free. (TC-CAN-001, TC-CAN-033)
5. **Who may cancel.** Can a patient cancel an appointment booked for them by someone else (for example a carer or a clinic booking)? Can a proxy account act for a child or another adult? (TC-CAN-022)
6. **Confirmation of cancellation.** Is a confirmation shown on screen, sent by email or SMS, or both? Exact wording and language? (TC-CAN-002)
7. **Cancelled appointments in the history.** Are cancelled appointments removed from the list, moved to a history view, or shown with a status? (TC-CAN-003)
8. **Slot release.** When is the slot released for other patients: immediately, after a delay, or only after a clinic review? (TC-CAN-004)
9. **Missed appointments.** After the start time, what is the status of the appointment (no-show, expired, still booked), and can the patient do anything online? (TC-CAN-016)
10. **Error responses.** What are the exact API status codes and response bodies for: late cancellation, not found, already cancelled, not authorised? (TC-CAN-021, TC-CAN-025)
11. **Retry after failure.** If the cancel request fails because of a server error, may the patient retry online, and is the cut-off re-checked on retry? (TC-CAN-029)
12. **Logging of rejected attempts.** Are rejected late cancellation attempts logged or reported to the clinic? Is the patient told that the attempt was recorded? (TC-CAN-033)
13. **Rescheduling.** Is rescheduling (changing the time instead of cancelling) also subject to the 24-hour rule, and is it allowed online after the cut-off? The requirement mentions only cancellation.
14. **Clinic-side cancellations.** Does the rule affect cancellations made by staff or by the clinic? Does a clinic cancellation trigger any patient notice?
15. **Appointment type and provider rules.** Do all appointment types (for example video, in-person, tests) follow the same 24-hour rule? Can a clinic set a different window per provider?
16. **Start time changes.** If the clinic moves the start time of a booked appointment, is the cut-off recalculated from the new time, and does the patient get a new right to cancel online?
17. **Concurrency.** Expected result when two cancel requests for the same appointment arrive at the same time, or a cancel request races with a clinic edit of the start time?
18. **Phone process.** How is a phone cancellation recorded in the system, and does the patient get a reference number? (The requirement says "by phone" but does not describe the recording.)
19. **Authentication.** Is login required to cancel online, or is cancellation possible with a link sent by email or SMS (and is that link also subject to the 24-hour rule)?
20. **Accessibility and platforms.** Must the cancellation flow work with a keyboard, screen reader and on mobile web and native apps? Are there any other channels (kiosk, chatbot) that must follow the same rule?

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-006 (6 cases)
- Boundary: TC-CAN-010 to TC-CAN-019 (10 cases). TC-CAN-011, TC-CAN-013, TC-CAN-017 to TC-CAN-019 depend on OQ-1 and OQ-3 and must not be marked pass or fail until answered.
- Negative: TC-CAN-020 to TC-CAN-031 (12 cases). TC-CAN-020, TC-CAN-025, TC-CAN-029 depend on OQ-2, OQ-10 and OQ-11.
- Phone channel: TC-CAN-032 to TC-CAN-033 (2 cases). The phone process itself is not tested because it is not described in the requirement.
