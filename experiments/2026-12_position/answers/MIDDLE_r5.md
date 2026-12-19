# Test cases: online appointment cancellation (free up to 24 h before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- "Up to 24 hours before" is read as inclusive: cancelling at exactly start minus 24:00:00 is allowed. This is marked OQ-2 and the boundary cases depend on it.
- "Free of charge" is the only fee rule stated. The requirement does not say what is charged for a late cancellation, or whether a late online attempt is charged at all. Those expected results are TBC (OQ-4).
- The requirement does not say how a late cancellation is refused online. The test expects that the online path does not cancel the appointment and points the patient to the phone. The exact wording and UI are TBC (OQ-5).
- Time is measured against the start time of the appointment in the clinic's time zone, using the server clock. Time zone details are OQ-1.
- Test data: patient `pat_a` with an active account and an appointment `APT-A` at a fixed start time S. Patient `pat_b` with appointment `APT-B` used for isolation tests. Test clock must be controllable (or the start time is set relative to "now").
- Where the requirement is silent, the expected result says "see OQ-n" and is not presented as fact.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Cancel online well before the 24 h limit | `pat_a` logged in; `APT-A` booked, start S; now = S minus 5 days | 1. Open My appointments. 2. Select `APT-A`. 3. Choose Cancel. 4. Confirm. | Appointment is cancelled. Confirmation is shown. The status of `APT-A` is cancelled. No charge is shown or recorded. |
| TC-CAN-002 | Cancel online at 25 h before start | `APT-A` booked; now = S minus 25:00 | Cancel `APT-A` online and confirm. | Accepted. Cancelled. No charge. |
| TC-CAN-003 | Cancel online 23 h before start (inside window) | `APT-A` booked; now = S minus 23:00 | Cancel `APT-A` online and confirm. | Accepted. Cancelled. No charge. |
| TC-CAN-004 | Cancelled slot becomes available again | `APT-A` cancelled online at S minus 3 days | Log in as another patient (or open the booking page) and look at the slot at S. | The slot is shown as free for booking. |
| TC-CAN-005 | Cancelled appointment is shown in history as cancelled | TC-CAN-001 done | Open the appointment history of `pat_a`. | `APT-A` is listed as cancelled, with the cancellation time. It is not listed as upcoming. |
| TC-CAN-006 | Confirmation of cancellation is sent | `pat_a` has an email address; TC-CAN-001 done | Check the mailbox of `pat_a`. | A cancellation confirmation is sent. It names the date and time of `APT-A`. Notification channel and content beyond this are OQ-9. |
| TC-CAN-007 | Cancel one of several appointments | `pat_a` has `APT-A` (S minus 3 days) and `APT-C` (S minus 2 days) | Cancel `APT-A` only. | `APT-A` is cancelled. `APT-C` is unchanged and still booked. |

## Boundary

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-010 | Exactly 24:00:00 before start (inclusive reading) | `APT-A` booked, start S; clock set to S minus 24:00:00.000 | 1. Cancel online. 2. Confirm. | Accepted and cancelled, if the boundary is inclusive. Result must be the one fixed by OQ-2. Do not mark pass or fail until OQ-2 is answered. |
| TC-CAN-011 | One second inside the window | Clock set to S minus 23:59:59 | Cancel online and confirm. | Accepted. Cancelled. No charge. |
| TC-CAN-012 | One second after the window closes | Clock set to S minus 24:00:01 | Attempt to cancel online and confirm. | Refused online: appointment stays booked. The patient is told to cancel by phone. No charge is applied by the online path. |
| TC-CAN-013 | One minute after the window closes | Clock set to S minus 24:01:00 | Attempt to cancel online. | Refused online, as in TC-CAN-012. |
| TC-CAN-014 | Cancel at start time (0 h before) | Clock set to S | Attempt to cancel online. | Refused online. Patient is directed to phone. |
| TC-CAN-015 | Cancel 1 minute after start | Clock set to S plus 1 min | Attempt to cancel online. | Refused online. The appointment is not cancelled. Whether it is marked as a no-show is OQ-8. |
| TC-CAN-016 | Midnight boundary | `APT-A` at S = day D 00:30; clock at D-1 00:29 (i.e. 24 h minus 1 min before start) | Cancel online. | Accepted, since the cancellation is inside the 24 h window. The date rollover must not change the result. |
| TC-CAN-017 | Daylight saving change inside the window | Clinic time zone with DST; start S is 24 h after the clock change | Cancel online at S minus 23:00 across the change. | Decision is based on elapsed time to S (absolute). Accepted. OQ-1 applies if the clinic uses local wall-clock time. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-020 | Late cancellation (2 days before start) must be by phone | `APT-A` booked; now = S minus 2 days, so the window is closed | 1. Open `APT-A`. 2. Choose Cancel. | Online cancellation is not offered, or it is refused with a message to call the clinic. `APT-A` stays booked. |
| TC-CAN-021 | Late cancellation via direct API call | As TC-CAN-020 | Send the cancel request for `APT-A` directly to the API (with a valid session). | Rejected with a client error (4xx). The appointment stays booked. The server enforces the rule, not only the UI. |
| TC-CAN-022 | Late cancellation with the online button hidden by client | As TC-CAN-020 | Modify the client to show the cancel control and submit. | Server refuses. Appointment stays booked. |
| TC-CAN-023 | Phone instructions shown for late cancellation | As TC-CAN-020 | Open the late-cancel message. | The message tells the patient to cancel by phone and gives the clinic phone number from configuration. Exact wording is OQ-5. |
| TC-CAN-024 | No charge is applied by the online path for a refused late cancel | As TC-CAN-020 | Attempt the late online cancel. Check the invoice/account. | No charge is created by the online attempt itself. Any fee rule for phone cancellations is OQ-4. |
| TC-CAN-025 | Cancel an appointment that is already cancelled | TC-CAN-001 done | Attempt to cancel `APT-A` again. | Rejected or shown as already cancelled. No second cancellation record is created and no second confirmation email is sent. |
| TC-CAN-026 | Cancel an appointment in the past | `APT-A` start S is before now | Attempt to cancel online. | Refused, as the window is closed. Appointment history is unchanged. |
| TC-CAN-027 | Cancel another patient's appointment | `pat_a` logged in; `APT-B` belongs to `pat_b`; now is inside the window for `APT-B` | 1. Send cancel request for `APT-B` as `pat_a` (via UI if possible, and via API). | Rejected with 403 or 404. `APT-B` stays booked. `pat_b` sees no change. |
| TC-CAN-028 | Cancel while not logged in | Session expired or logged out; `APT-A` inside window | Send the cancel request without a valid session. | Rejected: login required (401/403 or redirect to login). `APT-A` stays booked. |
| TC-CAN-029 | Cancel with a tampered or invalid appointment ID | `pat_a` logged in | Send cancel requests for an unknown ID, an empty ID, and a string such as `' OR 1=1 --`. | Rejected with a client error. No server error (no 500). No other appointment is cancelled. |
| TC-CAN-030 | Cancel request sent twice quickly (double click) | `APT-A` inside window | Click Cancel and Confirm twice within a second. | Exactly one cancellation is recorded. No duplicate confirmation. No error shown to the patient for the first click. |
| TC-CAN-031 | Two devices cancel the same appointment at the same moment | `pat_a` logged in on two devices; `APT-A` inside window | Send two cancel requests at nearly the same time. | Exactly one cancellation is recorded. The other gets an "already cancelled" result. No partial state. |
| TC-CAN-032 | Cancel during a clinic-side change of start time | `APT-A` start changed by clinic to a later time; patient's view is stale | Patient cancels from the old view. | The rule is evaluated against the current start time on the server. Result follows the current start. Behaviour for stale views is OQ-7. |

## Edge and data cases

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-040 | Cancel is not allowed for appointments with no start time | Appointment record missing start time (data error) | Attempt to cancel online. | Refused with a clear message to call the clinic. No crash. Data issue is logged. |
| TC-CAN-041 | Cancel after a reschedule | `APT-A` rescheduled by clinic to S2 (S2 more than 24 h away) | Cancel online. | Evaluated against S2. Accepted if S2 minus now is more than 24 h. OQ-7 applies to how a reschedule counts. |
| TC-CAN-042 | Cancel with a 24 h window and a time zone offset from the patient | Patient in a different time zone from the clinic; S shown in patient local time | Cancel online at a moment that is inside the window in the patient's zone but outside in the clinic's zone (or the reverse). | Result follows the zone defined in OQ-1, and is the same on every channel. |
| TC-CAN-043 | Cancel on a mobile browser and on desktop | Same as TC-CAN-001 and TC-CAN-020 | Repeat on a desktop browser and a mobile viewport. | Same accept/refuse result on both. The mobile layout shows the phone instruction clearly. |

## Open questions (requirement ambiguous or incomplete)

1. **Time zone and reference clock.** Is "24 hours before its start time" measured in the clinic's time zone, the patient's, or UTC? Which clock is authoritative (server)? Does a DST change inside the window change the result?
2. **Boundary.** Is a cancellation at exactly 24:00:00 before the start accepted ("up to 24 hours" as inclusive), or is the limit strictly less than 24 hours? This changes TC-CAN-010 and related cases.
3. **Late online attempt.** Is a late cancellation shown as unavailable (no button), or does the button exist and the server refuses it with a message? The requirement does not say.
4. **Fees.** What does a late cancellation by phone cost, and is any fee shown, charged or recorded when the online path refuses? Does a free online cancel ever create a charge or a deposit refund?
5. **Message and phone number.** What is the exact text of the refusal message, which phone number is shown (configured per clinic or global), and in which languages?
6. **Scope of "patient".** Can someone else (a relative, a carer, a guardian) cancel on the patient's behalf online? Which roles may cancel?
7. **Reschedules and stale views.** Does a clinic-side reschedule reset the 24 h window? How is a stale page handled when the start time changes?
8. **No-show.** Is a late or missed appointment marked as a no-show, and does that have consequences? Is an appointment cancelled after its start time marked as no-show or cancelled?
9. **Notifications.** Is a cancellation confirmation sent, by which channel (email, SMS, push), and is a notice sent to the clinic?
10. **Slot release.** Is the freed slot released immediately for other patients, or held for a period? Is a waiting list notified?
11. **Multiple appointments and series.** Can a recurring or linked series of appointments be cancelled in one action? Does the 24 h rule apply to each one separately?
12. **Concurrency and idempotency.** Expected behaviour for simultaneous cancel requests and for a double submit (see TC-CAN-030 and TC-CAN-031).
13. **Audit.** Must the cancellation (online or phone) be logged with the time and the channel? Is a reason for cancellation required?
14. **Non-functional.** Response time for the cancel action, and accessibility (keyboard, screen reader) for the cancel and refusal messages.

## Coverage summary

- Positive: TC-CAN-001 to TC-CAN-007
- Boundary: TC-CAN-010 to TC-CAN-017 (TC-CAN-010 and TC-CAN-013 depend on OQ-2 and OQ-1)
- Negative: TC-CAN-020 to TC-CAN-032
- Edge and data: TC-CAN-040 to TC-CAN-043
- Cases whose expected result is blocked by open questions: TC-CAN-010, TC-CAN-017, TC-CAN-023, TC-CAN-024, TC-CAN-032, TC-CAN-041, TC-CAN-042. These must not be marked pass or fail until the answers are known.
