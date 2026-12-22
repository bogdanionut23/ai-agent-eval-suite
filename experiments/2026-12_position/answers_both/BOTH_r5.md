# Test cases: online appointment cancellation (free of charge up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Online cancellation is allowed while the time remaining before the start time is more than 24 hours, or exactly 24 hours (inclusive reading of "up to"; confirm in OQ-1).
- "Free of charge" is read as: an online cancellation inside the allowed window creates no fee. Whether any fee exists elsewhere is OQ-3.
- Cancellations later than the window must be made by phone. The requirement does not say how the online channel should behave for them, so the expected result for the online attempt is "not cancelled, phone route is required", and the exact UI text is OQ-4.
- Nothing about fees for phone cancellations, slot release, notifications, proxies or past appointments is assumed.
- Test data: patient P1 with a confirmed appointment A1 (start time S). Patient P2 with no appointment in the test window. Patient P3 with a second appointment A2. A controllable clock or pre-set appointment times are needed for the boundary cases.

Common preconditions unless stated otherwise: P1 is logged in to the patient portal, A1 is confirmed and in the future, and the test environment uses the clinic's time zone (OQ-2).

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Online cancel well before the 24-hour window | P1, A1 start S; current time S minus 72 h | 1. Open "My appointments". 2. Select A1. 3. Choose Cancel. 4. Confirm. | A1 is shown as cancelled for P1. No fee is charged for the cancellation. |
| TC-CAN-002 | Online cancel one hour outside the window | A1 start S; current time S minus 25 h | 1. Cancel A1 online as in TC-CAN-001. | Cancellation accepted. No fee. |
| TC-CAN-003 | Cancel from the desktop patient portal | As TC-CAN-001, desktop browser | Repeat TC-CAN-001 on desktop. | Same result as TC-CAN-001. |
| TC-CAN-004 | Cancel from the mobile patient portal | As TC-CAN-001, mobile browser or app | Repeat TC-CAN-001 on mobile. | Same result as TC-CAN-001. (Whether a native app exists is OQ-15.) |
| TC-CAN-005 | Appointment cancelled online is not left as an active booking | A1 cancelled via TC-CAN-001 | 1. Reload "My appointments". 2. Open A1 from the list. | A1 is no longer shown as an active upcoming appointment. How it is displayed (list, history, status label) is OQ-7. |

## Boundary

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-010 | Exactly 24:00:00 before start | A1 start S; current time S minus 24:00:00 | 1. Attempt online cancellation of A1. | TBC, see OQ-1. The inclusive reading of "up to 24 hours" suggests accepted. Record the actual result and do not mark pass or fail until confirmed. |
| TC-CAN-011 | One second outside the window | A1 start S; current time S minus 24:00:01 | 1. Attempt online cancellation. | Accepted, no fee. |
| TC-CAN-012 | One second inside the window | A1 start S; current time S minus 23:59:59 | 1. Attempt online cancellation. | Online cancellation refused. A1 stays booked. The patient is directed to the phone route (text per OQ-4). |
| TC-CAN-013 | One minute before start | A1 start S; current time S minus 1 min | 1. Attempt online cancellation. | Online cancellation refused. A1 stays booked. Phone route shown (OQ-4). |
| TC-CAN-014 | Exactly at start time | A1 start S; current time S | 1. Attempt online cancellation. | Online cancellation refused. Result for an appointment that has started is also covered by OQ-6. |
| TC-CAN-015 | Booked less than 24 hours before start | A1 booked at S minus 3 h (booking made inside the window) | 1. Log in. 2. Attempt online cancellation of A1 immediately. | Online cancellation refused. A1 stays booked. Phone route shown. |
| TC-CAN-016 | Booked more than 24 hours before start, then cancelled inside the window | A1 booked at S minus 5 days; clock moved to S minus 2 h | 1. Attempt online cancellation. | Refused, as in TC-CAN-012. The window is measured from the current time, not the booking time. |
| TC-CAN-017 | Time zone: patient and clinic in different zones | Patient time zone differs from the clinic's by several hours; the 24-hour boundary falls near the change | 1. Attempt cancellation near the boundary from the patient's zone. | Expected result depends on OQ-2. Do not mark pass or fail until the reference time zone is defined. |
| TC-CAN-018 | Daylight saving change inside the window | A1 start falls such that the 24-hour window crosses a DST change | 1. Attempt cancellation just inside and just outside the window. | Window measured in absolute elapsed time or the defined reference rule (OQ-2). Blocked until answered. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-020 | Late online cancel: appointment stays booked | A1 at S minus 10 h | 1. Attempt online cancellation. 2. Reload "My appointments". | A1 is still booked and active. No cancellation record is created. |
| TC-CAN-021 | Late cancel attempt via direct API call | A1 at S minus 10 h; a valid session token for P1 | 1. Send the online cancel request for A1 directly to the API, bypassing the UI. | Request rejected with a client error (not 5xx). A1 stays booked. Server-side enforcement is a test target here; confirm in OQ-9. |
| TC-CAN-022 | Cancel another patient's appointment | A2 belongs to P3; P1 logged in | 1. As P1, attempt to cancel A2 (by URL or API). | Refused. A2 unchanged. The requirement covers a patient cancelling their own appointment; proxy rules are OQ-10. |
| TC-CAN-023 | Cancel while not logged in | A1 valid; session expired | 1. Submit the cancel request with an expired session. | Not cancelled. The user is asked to log in (exact response per OQ-5). A1 unchanged. |
| TC-CAN-024 | Double-click on Confirm inside the allowed window | A1 at S minus 3 days | 1. Click Confirm twice quickly. | A1 is cancelled once. No duplicate cancellation record. Exact second-click message is OQ-8. |
| TC-CAN-025 | Cancel an already cancelled appointment | A1 cancelled in TC-CAN-001 | 1. Attempt to cancel A1 again. | No second cancellation is recorded and the system does not crash. Message text is OQ-8. |
| TC-CAN-026 | Cancel with the window already closed, via stale page | P1 opens A1's cancel page at S minus 30 h; clock moves to S minus 2 h; P1 submits | 1. Submit the cancel form. | Refused, as in TC-CAN-012. The stale page does not bypass the window. |
| TC-CAN-027 | Late cancel: control not offered | A1 at S minus 10 h | 1. Open A1 in "My appointments". | Whether the Cancel control is hidden, disabled or shown with the phone number is OQ-4. Do not mark pass or fail until answered. |

## Phone route (later cancellations)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-030 | Late cancellation handled by phone | A1 at S minus 10 h; a staff member has access to the booking system | 1. Patient calls the clinic. 2. Staff cancels A1 in the system. | A1 is cancelled after the staff action. The requirement says the cancellation must be made by phone, so this is the expected route. How staff record it is OQ-5. |
| TC-CAN-031 | Phone cancellation outside the window does not depend on online rules | A1 at S minus 10 h | 1. Staff cancels A1 by phone. | Cancellation is accepted. Whether a fee applies is OQ-3, so no fee result is stated. |
| TC-CAN-032 | Phone cancellation inside the window also possible | A1 at S minus 3 days | 1. Staff cancels A1 by phone. | Cancellation is accepted. (The requirement does not say the phone route is forbidden inside the window, so this is only a check that staff can cancel.) |

## Blocked by open questions

| ID | Title | Blocked by | Expected result |
|---|---|---|---|
| TC-CAN-040 | Slot is available to other patients after an online cancellation | OQ-7 | TBC |
| TC-CAN-041 | Fee shown or charged for a late cancellation (phone or online) | OQ-3 | TBC |
| TC-CAN-042 | Confirmation message or email after cancellation | OQ-11 | TBC |
| TC-CAN-043 | Cancelling an appointment that is in the past or in progress | OQ-6 | TBC |
| TC-CAN-044 | Rescheduling a booking is not treated as a cancellation | OQ-13 | TBC |
| TC-CAN-045 | Cancel on behalf of a dependant (guardian or proxy) | OQ-10 | TBC |
| TC-CAN-046 | Window recalculated after the clinic moves the appointment | OQ-12 | TBC |

## Open questions

1. **Boundary.** Is exactly 24 hours before start allowed (inclusive), and is the window measured in absolute elapsed time? This affects TC-CAN-010 and TC-CAN-011.
2. **Time zone.** Which zone defines the start time and the 24-hour window: clinic, patient, server or UTC? How are DST changes handled? This affects TC-CAN-017 and TC-CAN-018.
3. **Fees.** What does "free of charge" cover? Is there any fee for a late cancellation, by phone or otherwise, and is a no-show fee in scope?
4. **Late-window UX.** When the window is closed, is the Cancel control hidden, disabled, or shown with a phone number and message? What is the exact wording and is it localised? This affects TC-CAN-012, TC-CAN-013 and TC-CAN-027.
5. **Phone process.** How does staff cancel by phone? Is the cancellation recorded in the system with a reason and timestamp? How is the caller's identity checked?
6. **Past and in-progress appointments.** Can an appointment that has started or passed be cancelled by any route?
7. **Slot release.** Is the slot released immediately after cancellation, and is it offered to waiting patients?
8. **Repeat cancellation.** What message is shown when the appointment is already cancelled, and is a second cancel request logged?
9. **Enforcement.** Must the 24-hour rule be enforced on the API as well as in the UI? What HTTP status and message are expected?
10. **Who may cancel.** Only the patient, or also a guardian, proxy, relative or staff member on the patient's behalf?
11. **Notifications.** Is a cancellation confirmation sent (email, SMS, push)? Are reminders for the cancelled appointment stopped?
12. **Window after clinic changes.** If the clinic moves the start time, is the 24-hour window recalculated from the new start?
13. **Rescheduling.** Is changing the time or doctor online treated as a cancellation, and does the 24-hour rule apply to it?
14. **Appointment types.** Do all appointment types (video, lab, procedure, follow-up) follow the same rule?
15. **Channels.** Is there a native app as well as the web portal, and does guest booking (no account) allow online cancellation?
16. **Cancellation reason.** Is a reason mandatory or optional for online and phone cancellations?

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-005
- Boundary: TC-CAN-010 to TC-CAN-018 (TC-CAN-010, TC-CAN-017 and TC-CAN-018 are not final until OQ-1 and OQ-2 are answered)
- Negative: TC-CAN-020 to TC-CAN-027 (TC-CAN-027 depends on OQ-4)
- Phone route: TC-CAN-030 to TC-CAN-032
- Blocked by open questions: TC-CAN-040 to TC-CAN-046
