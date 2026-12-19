# Test cases: online cancellation of a patient appointment (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- The cut-off is 24 hours before the appointment start time. Cancellation is free of charge on the online channel when it is made within that window.
- "Later" cancellations (inside the last 24 hours, or after the start) must be made by phone, so the online channel must not complete them.
- Everything else (exact boundary inclusion, time zone, message wording, fees for late cancellations, what happens to the slot) is not stated. Such points are listed under Open questions and are not used as expected results. Where a case touches one of them, it is marked [OQ-n] and the expected result is limited to what the requirement states.

Common preconditions unless a case says otherwise: patient P1 is registered and logged in to the patient portal, has one active appointment A1 with a known start time (clinic time zone), and the test clock can be set so that the time before start is controllable. Test appointments: A-7D (start in 7 days), A-48H (start in 48 hours), A-24H1M (start in 24 h 01 min), A-24H (start in exactly 24 h), A-23H59 (start in 23 h 59 min), A-1M (start in 1 minute), A-PAST (start already passed).

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Cancel online a week before the appointment | P1 logged in; A-7D active | 1. Open appointments. 2. Select A-7D. 3. Choose Cancel. 4. Confirm. | Cancellation accepted. A-7D no longer shown as an upcoming appointment. No charge is applied. |
| TC-CAN-002 | Cancel online 48 hours before | P1 logged in; A-48H active | 1. Open A-48H. 2. Cancel and confirm. | Cancellation accepted. No charge is applied. |
| TC-CAN-003 | Free of charge: no fee shown or applied in the window | P1 logged in; A-48H active; the appointment has no prepaid amount (see OQ-4) | 1. Open the cancel dialogue. 2. Read it. 3. Confirm. | The dialogue and the result show no cancellation fee. Account shows no charge for the cancelled appointment. |
| TC-CAN-004 | Cancelled appointment stays visible in the patient history as cancelled [OQ-8] | TC-CAN-002 passed | 1. Open the appointment history. | The appointment is not listed as active. How it is shown (status label, list) is not defined; check against OQ-8. |
| TC-CAN-005 | Cancelled appointment is no longer accessible as active | TC-CAN-002 passed | 1. Open the link or record of A-48H from before the cancellation. | The appointment cannot be cancelled a second time and is not presented as active. |
| TC-CAN-006 | Patient can cancel more than one appointment, each in the window | P1 has A-7D and A-48H active | 1. Cancel A-7D. 2. Cancel A-48H. | Both cancellations accepted, each free of charge. (Multiple bookings in one request: see OQ-12.) |

## Boundary

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-007 | 24 hours and 1 minute before start (just inside) | Clock set so that A-24H1M starts in 24 h 01 min | 1. Cancel A-24H1M online. | Accepted, free of charge. |
| TC-CAN-008 | Exactly 24 hours before start | Clock set so that A-24H starts in exactly 24 h 00 min 00 s | 1. Cancel A-24H online. | [OQ-1] The requirement says "up to 24 hours", so an inclusive reading would accept it. The result must be confirmed before the test is run. Record the actual outcome; do not mark pass or fail until OQ-1 is answered. |
| TC-CAN-009 | 23 hours 59 minutes before start (just outside) | Clock set so that A-23H59 starts in 23 h 59 min | 1. Attempt to cancel A-23H59 online. | Online cancellation is not completed. The appointment stays active. The patient is told the cancellation must be made by phone (wording: OQ-3). |
| TC-CAN-010 | 1 minute before start | Clock set so that A-1M starts in 1 min | 1. Attempt online cancellation. | Not completed. Appointment stays active. Phone instruction shown (OQ-3). |
| TC-CAN-011 | After the start time | Clock set so that A-PAST has already started | 1. Attempt online cancellation of A-PAST. | Not completed online. Phone instruction shown (OQ-3). Whether the appointment is treated as a no-show is [OQ-11]. |
| TC-CAN-012 | Window checked at the moment of confirmation, not at the moment the dialogue opened [OQ-5] | Clock set so that A-24H1M starts in 24 h 01 min at dialogue open | 1. Open the cancel dialogue for A-24H1M. 2. Advance the clock by 2 minutes so the appointment is at 23 h 59 min. 3. Confirm. | Result depends on OQ-5 (which time counts). Record actual; the expected result must be fixed once OQ-5 is answered. |
| TC-CAN-013 | Time zone: patient and clinic in different zones [OQ-2] | Patient device set to a zone 6 hours from the clinic; A-24H1M defined in clinic time | 1. Cancel A-24H1M from the patient device. | Cut-off measured against the clinic's start time per OQ-2. A result that uses the device time zone for the cut-off is a defect if OQ-2 says clinic time. |
| TC-CAN-014 | Cut-off across a daylight-saving change [OQ-2] | Appointment starts 24 h after a DST change in the clinic zone | 1. Attempt cancellation just before and just after the 24 h mark around the change. | Cut-off follows the rule defined in OQ-2. The wall-clock time must not move the cut-off by an hour. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-015 | Late cancellation online is blocked | A-23H59 active | 1. Attempt to cancel online. | Cancellation is not performed. No cancellation recorded. The appointment remains active. |
| TC-CAN-016 | Late cancellation: phone instruction is shown | A-1M active | 1. Attempt to cancel online. | The patient is told that the cancellation must be made by phone. Exact text and whether a phone number is shown: OQ-3. |
| TC-CAN-017 | Late cancellation: the slot is not released | A-1M active; a second patient is watching the slot | 1. P1 attempts online cancellation. 2. Check the slot. | The slot is not freed by the failed online attempt. Slot status after a successful phone cancellation: OQ-9. |
| TC-CAN-018 | Direct API call for a late cancellation | A-23H59 active; an authenticated API client for P1 | 1. Send the cancel request for A-23H59 directly, bypassing the UI. | Server rejects the request with a client error (4xx). Appointment unchanged. The rule is enforced on the server, not only in the UI. |
| TC-CAN-019 | Client clock set to make the window look open | A-23H59 active; device clock set forward by 2 days | 1. Cancel A-23H59 online. | Server time is used. Cancellation rejected. |
| TC-CAN-020 | Cancellation direct link for a late appointment | A-1M active; the cancel URL of A-1M is known | 1. Open the cancel URL directly. 2. Confirm. | Not completed. Same result as TC-CAN-015. |
| TC-CAN-021 | Patient cancels another patient's appointment | P1 logged in; A-7D belongs to P2 | 1. Send a cancel request for P2's appointment ID. | Rejected (403 or equivalent, or not found). P2's appointment unchanged. |
| TC-CAN-022 | Unauthenticated cancellation | Session expired or no session; A-7D active | 1. Send a cancel request for A-7D without a session. | Refused (login required or 401/403). Appointment unchanged. |
| TC-CAN-023 | Cancel an appointment that is already cancelled | A-48H cancelled in TC-CAN-002 | 1. Cancel A-48H again. | No second cancellation is recorded and no duplicate effect occurs. The message shown is not defined (OQ-8). |
| TC-CAN-024 | Double click on Confirm | A-7D active | 1. Click Confirm twice quickly. | One cancellation only. No error caused by the second click that could imply a failure. |
| TC-CAN-025 | Server error during cancellation | A-7D active; a failure is simulated after the request is accepted but before the save | 1. Confirm cancellation. | The patient is not told the appointment was cancelled if it was not. The appointment is either fully cancelled or unchanged, never half-updated. Retry behaviour: OQ-7. |
| TC-CAN-026 | Cancellation at 24 h 00 min 01 s, request sent late by a slow network | A-24H1M; the request is delayed by network to after the cut-off [OQ-5] | 1. Confirm at 24 h 00 min 00 s. 2. Delay the request to 23 h 59 min. | Result depends on OQ-5. Record the outcome; do not assume. |
| TC-CAN-027 | Guardian or proxy cancels for a patient [OQ-6] | Guardian account linked to P1; A-7D active | 1. Cancel A-7D as the guardian. | Depends on whether proxies are allowed (OQ-6). Record actual. |

## Open questions (behaviour not defined by the requirement; not assumed above)

1. **Boundary at exactly 24 hours.** Is "up to 24 hours before" inclusive (cancellation at exactly 24 h 00 min 00 s is online and free) or exclusive? Affects TC-CAN-008.
2. **Time reference.** Is the start time and the cut-off measured in the clinic time zone, the patient time zone, or UTC? Is the server clock authoritative? How are DST changes handled? Affects TC-CAN-013 and TC-CAN-014.
3. **Late-cancellation feedback.** What exact message is shown when an online cancellation is refused, and does it include the phone number or opening hours of the phone line? Is the appointment kept active?
4. **Fees.** Is there any fee for a late cancellation (online attempt, phone cancellation, or no-show)? Is any appointment prepaid, and if so, what is refunded on an in-window cancellation? The requirement says "free of charge" only for the window.
5. **Which time counts.** Is the cut-off checked when the patient opens the cancel dialogue, when the patient confirms, or when the server saves? Affects TC-CAN-012 and TC-CAN-026.
6. **Who may cancel.** Can a guardian, proxy, or a patient who booked by phone cancel online? Affects TC-CAN-027.
7. **Failure and retry.** What does the patient see after a server error, and can the cancellation be retried?
8. **Result display.** How is a cancelled appointment shown (status label, removed from the list, kept in history)? What is the message for repeated cancellation (TC-CAN-023)?
9. **Slot release.** Is the slot freed immediately on online cancellation? How is the slot recorded after a phone cancellation? Is the slot offered to other patients?
10. **Notifications.** Is a confirmation sent to the patient (email, SMS, push) and a notice sent to the clinic? Does a phone cancellation notify the patient?
11. **Past and started appointments.** Is a started or past appointment recorded as a no-show, and does the no-show rule apply in addition to the cut-off?
12. **Several appointments.** Can several appointments be cancelled in one request? Does the 24 h rule apply to each separately?
13. **Undo.** Can a patient undo an online cancellation?
14. **Scope of the rule.** Does the 24 h rule apply to all appointment types, clinics, doctors, and to appointments created by staff? Are there exceptions (urgent, telehealth, package bookings)?
15. **Phone channel.** What is the phone line, its opening hours, and how does the clinic record a phone cancellation in the system? Must the phone cancellation be done within working hours only?
16. **Tolerance and precision.** Is the cut-off applied to the second, the minute, or with a grace period?
17. **Concurrency.** What happens if the clinic reschedules or cancels the appointment at the same time as the patient cancels?
18. **Localisation and accessibility.** In which languages is the phone instruction shown, and must the cancel flow work with a screen reader and keyboard?
19. **Audit.** Must the cancellation (online and phone-recorded) be logged with a timestamp and channel?

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-006 (6 cases)
- Boundary: TC-CAN-007 to TC-CAN-014 (8 cases); TC-CAN-008, TC-CAN-012, TC-CAN-013, TC-CAN-014 depend on open questions and must not be marked pass or fail until answered
- Negative: TC-CAN-015 to TC-CAN-027 (13 cases); TC-CAN-016, TC-CAN-023, TC-CAN-025, TC-CAN-026, TC-CAN-027 depend on open questions
- Open questions: 19
