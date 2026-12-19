# Test cases: online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- "Up to 24 hours before start" is read as: online cancellation is allowed while at least 24 hours remain before the appointment start time. Whether exactly 24:00:00 is included is OQ-1, so boundary cases at exactly 24 hours are marked TBC.
- "Free of charge" is read as: an online cancellation inside the window creates no fee. What applies after the window is not stated (OQ-6).
- "Later cancellations must be made by phone" is read as: online cancellation is not offered after the window. The requirement does not say what the system shows or does on an online attempt after the window (OQ-4), so the exact message is TBC.
- Time reference (clinic, patient or server time zone) is not stated (OQ-2). Test times below are written relative to the start time T (for example T-24:00 means 24 hours before start), so they do not depend on the time zone.
- Test data: patient `pat_a` (active, logged in) with appointment `APT-A` starting at T. Patient `pat_b` with appointment `APT-B` used for ownership checks (OQ-10).

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Cancel online well before the 24-hour limit | `pat_a` logged in; `APT-A` starts at T; current time T-5 days | 1. Open `APT-A`. 2. Choose Cancel. 3. Confirm. | Appointment is cancelled. Patient sees a cancellation confirmation. `APT-A` no longer shows as upcoming. |
| TC-CAN-002 | Cancel online just over 24 hours before start | Current time T-25:00 | 1. Open `APT-A`. 2. Cancel and confirm. | Appointment is cancelled online. |
| TC-CAN-003 | Online cancellation within the window is free of charge | `APT-A` has no fee; current time T-48:00 | 1. Cancel `APT-A` online. 2. Check the confirmation and the account/billing view. | No cancellation fee is shown or charged. |
| TC-CAN-004 | Cancelled appointment is not reported as a late cancellation | Cancel as in TC-CAN-001 | 1. Open the appointment list. 2. Open `APT-A`. | Status shows cancelled. No fee or phone-only notice is shown for `APT-A`. |

## Boundary

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-010 | One minute more than 24 hours before start | Current time T-24:01 | 1. Cancel `APT-A` online. 2. Confirm. | Cancellation accepted online. |
| TC-CAN-011 | Exactly 24 hours before start | Current time T-24:00:00 | 1. Cancel `APT-A` online. | TBC, see OQ-1 (is the limit inclusive?). Record the actual result. Do not mark pass or fail until OQ-1 is answered. |
| TC-CAN-012 | One minute less than 24 hours before start | Current time T-23:59 | 1. Open `APT-A`. 2. Try to cancel online. | Online cancellation is not possible. The patient is told cancellation must be done by phone. The appointment stays active and no fee is charged. |
| TC-CAN-013 | One minute before start | Current time T-00:01 | 1. Try to cancel online. | Online cancellation is not possible. The patient is told to cancel by phone. The appointment stays active. |
| TC-CAN-014 | Appointment booked less than 24 hours before start | `APT-A` booked at T-10:00 (so the window has already closed when booked) | 1. Try to cancel `APT-A` online immediately after booking. | Online cancellation is not possible. The patient is told to cancel by phone. |
| TC-CAN-015 | Appointment booked exactly 24 hours before start | `APT-A` booked at T-24:00:00 | 1. Try to cancel online right after booking. | TBC, see OQ-1 and OQ-2. Same inclusivity rule as TC-CAN-011. |
| TC-CAN-016 | Patient in a different time zone from the clinic | Clinic time zone Z1, patient device time zone Z2; the 24-hour point falls at a different local time for each | 1. Cancel online at the same absolute time as the cut-off. | TBC, see OQ-2. The result must follow the defined reference time zone and be the same in both zones. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-020 | Online cancellation attempt after the window | Current time T-12:00 | 1. Open `APT-A`. 2. Try to cancel online. | Cancellation is refused. The message tells the patient to cancel by phone (exact text and phone number TBC, see OQ-4). The appointment is unchanged. |
| TC-CAN-021 | Online cancellation attempt after start time | Current time T+00:30 (appointment already started) | 1. Try to cancel `APT-A` online. | Cancellation is refused. Appointment unchanged. Phone instruction shown (per OQ-4). |
| TC-CAN-022 | Late cancellation attempt via direct API call | Current time T-2:00 | 1. Send the cancel request for `APT-A` directly to the API, skipping the UI. | Server refuses the cancellation (4xx). `APT-A` stays active. Server-side enforcement is implied by "must be made by phone"; error code TBC (OQ-4). |
| TC-CAN-023 | Cancel another patient's appointment | `pat_a` logged in; `APT-B` belongs to `pat_b`; current time T-48:00 | 1. Send a cancel request for `APT-B` as `pat_a` (UI or API). | TBC, see OQ-10. The requirement does not state ownership rules. Expected: `APT-B` is not cancelled by `pat_a`. |
| TC-CAN-024 | Cancel while not logged in | No session; current time T-48:00 | 1. Try to cancel `APT-A` through the cancel URL or API without logging in. | Request refused and the user is asked to log in (or 401/403). `APT-A` unchanged. Whether a guest cancel link exists is OQ-10. |
| TC-CAN-025 | Network or server error during online cancellation | Current time T-48:00; the connection is cut during the request | 1. Click Confirm cancel. 2. Cut the connection before a response. | An error or retry message is shown. The patient can check the status. The appointment is either fully cancelled or fully active, never half-updated. |
| TC-CAN-026 | Double submit of cancel within the window | Current time T-48:00 | 1. Click Confirm twice quickly. | Appointment is cancelled once. No duplicate fee or duplicate record. Exact message for the second click TBC (OQ-5). |
| TC-CAN-027 | Cancel an appointment that was already cancelled | `APT-A` already cancelled online at T-48:00 | 1. Open `APT-A` again and try to cancel. | TBC, see OQ-5. Expected: no second cancellation and no error that changes the status. |

## Phone channel (online rule only)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-030 | Phone instruction is visible after the window | Current time T-6:00 | 1. Open `APT-A` in the patient area. | The page tells the patient that late cancellation must be done by phone. The wording and phone number are TBC (OQ-4). No online cancel button is active. |
| TC-CAN-031 | Phone cancellation is not made through the online channel | Current time T-6:00 | 1. Cancel by phone through the clinic process (manual step, outside the system). 2. Check `APT-A` in the system. | The requirement does not say how the clinic records a phone cancellation. Expected status after the phone process is TBC (OQ-8). |

## Open questions (the requirement is silent; no behaviour is assumed as fact)

1. **Boundary inclusion (OQ-1).** Is the cut-off inclusive? Can a patient cancel at exactly 24:00:00 before start, or is cancellation online allowed only strictly more than 24 hours before? Affects TC-CAN-011 and TC-CAN-015.
2. **Reference time zone (OQ-2).** Which clock defines "24 hours": the clinic time zone, the patient time zone, or the server time? What happens for an appointment that is shown in a different zone from the one used to compare? Affects TC-CAN-015 and TC-CAN-016.
3. **Clock tolerance (OQ-3).** Is there a grace period or tolerance (for example a few minutes) around the 24-hour cut-off? Is the cut-off based on the time the patient presses Cancel or on the time the request reaches the server?
4. **What the patient sees after the window (OQ-4).** Exact message text, language(s), the phone number shown and where it appears (appointment page, error, email). Is the online cancel button hidden, disabled, or shown and then refused? Which HTTP status or error code does the API return? Affects TC-CAN-020, 021, 022, 030.
5. **Repeat and conflicting requests (OQ-5).** What happens on a second cancel of the same appointment (already cancelled, or double click)? Which message is shown? Affects TC-CAN-026, TC-CAN-027.
6. **Fee after the window (OQ-6).** The requirement says cancellation is free up to 24 hours before start, but does not say whether a fee applies later, which fee, or whether it is charged by the system or the clinic. Does a prepaid appointment get a refund on an online cancellation? Affects TC-CAN-003 and any later-cancellation fee check.
7. **Phone cancellation recording (OQ-8).** How does a phone cancellation reach the system: staff update the status manually, or is it recorded at all? What status does the appointment get, and is the slot freed? Affects TC-CAN-031.
8. **Freed slot (OQ-9).** Is the slot released immediately for other patients after cancellation? Can the patient rebook the same slot? Are notifications (email, SMS) sent to the patient or the clinic after cancellation?
9. **Ownership, guest access and proxies (OQ-10).** Can a patient cancel only their own appointments? Can a guest cancel through a link, or must they log in? Can a relative or proxy (for example a parent) cancel for another patient? Affects TC-CAN-023, TC-CAN-024.
10. **Scope of "patient" and channels (OQ-11).** Does the rule apply in the same way on web, mobile app and any API partner channel? Are there other appointment types (for example video, follow-up, group) with a different rule?
11. **Appointment changes (OQ-12).** Is rescheduling treated as a cancellation plus a new booking? Is rescheduling allowed online after the window? Does a reschedule restart the 24-hour clock?
12. **Configuration (OQ-13).** Is the 24-hour value fixed, or configurable per clinic, doctor, location or appointment type? Affects all boundary cases if it varies.
13. **Appointments already started or in progress (OQ-14).** Is the cut-off the same for appointments that are in progress, and is a cancellation after start always refused?
14. **Audit and reason (OQ-15).** Must each cancellation (online or phone) be logged with a timestamp and actor? Is a cancellation reason required?
15. **Error handling during submit (OQ-16).** If the connection fails after the server accepted the cancel, should the patient see the cancelled status on the next visit? Is there a retry rule?

## Coverage summary

- Positive: TC-CAN-001 to 004
- Boundary: TC-CAN-010 to 016 (TC-CAN-011, 015, 016 blocked until OQ-1 and OQ-2 are answered)
- Negative: TC-CAN-020 to 027 (TC-CAN-023 and 024 depend on OQ-10; TC-CAN-027 and 026 depend on OQ-5)
- Phone channel: TC-CAN-030 to 031 (depend on OQ-4 and OQ-8)
- Blocked or partly blocked: 011, 015, 016, 023, 024, 026, 027, 030, 031
