# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (stated, not invented behaviour)

- "Up to 24 hours before" is read as: cancellation is allowed online when the time remaining until the start is 24:00:00 or more. The exact moment 24:00:00 is NOT confirmed (see OQ-1). Cases at that moment are marked TBC.
- "Later cancellations must be made by phone" is read as: inside the 24-hour window the online cancel option is not available. What the user sees instead is not defined (see OQ-5).
- T = appointment start time. "Now" = the moment the patient submits the cancellation, measured on the authoritative clock (see OQ-2).
- Test patient: `patient_a`, logged in, owns appointments A1..An. A second patient `patient_b` is used for access tests.
- Time-based tests need a controllable clock or appointments created at known offsets from now.
- Where the requirement is silent, the expected result says "per OQ-n" or "TBC". No UI wording, refund, fee or notification behaviour is assumed.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-001 | Cancel online well before the cutoff (several days) | `patient_a` logged in; appointment A1 starts in 5 days; status "booked" (status naming per OQ-8) | 1. Open My appointments. 2. Select A1. 3. Choose cancel online. 4. Confirm. | Cancellation succeeds. A1 no longer counts as an active appointment. No charge is made (free of charge). |
| TC-CAN-002 | Cancel online 48 hours before start | A2 starts in 48 h | Cancel A2 online and confirm. | Cancellation succeeds, free of charge. |
| TC-CAN-003 | Cancel online 25 hours before start | A3 starts in 25 h | Cancel A3 online and confirm. | Cancellation succeeds, free of charge. |
| TC-CAN-004 | Cancel online 24 h 01 min before start | A4 starts in 24 h 01 min (accounting for the time the test takes) | Cancel A4 online and confirm. | Cancellation succeeds, free of charge (just outside the 24-hour window). |
| TC-CAN-005 | No fee is recorded for an in-time online cancellation | TC-CAN-001 done | Check the patient's invoices, balance and payment history. | No cancellation fee or charge appears. (What "free of charge" covers beyond a fee, for example a deposit or prepayment, is per OQ-6.) |
| TC-CAN-006 | Cancelled slot state after cancellation | TC-CAN-001 done | 1. Open My appointments. 2. Check the appointment list or history. | A1 is shown as cancelled or removed from active appointments (presentation per OQ-8). |
| TC-CAN-007 | Cancel one of several appointments | `patient_a` has A1 (in 5 days) and A2 (in 48 h) | Cancel A1 only. | Only A1 is cancelled. A2 is unchanged and still booked. |
| TC-CAN-008 | Cancellation works on every online channel | Appointment in 5 days | Repeat TC-CAN-001 on the website (desktop), mobile web and the app (if they exist). | Same result on every channel (channels in scope per OQ-9). |

## Boundary (24-hour cutoff)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-009 | 24 h 01 min before start | A starts at T; now = T - 24:01 | Cancel online. | Allowed, free of charge. |
| TC-CAN-010 | 24 h 00 min 01 s before start | now = T - 24:00:01 | Cancel online. | Allowed, free of charge (still more than 24 hours before). |
| TC-CAN-011 | Exactly 24 h 00 min 00 s before start | now = T - 24:00:00.000 | Cancel online. | TBC, see OQ-1. The wording "up to 24 hours before" suggests allowed, but the requirement does not say whether the boundary is inclusive. Do not mark pass or fail until answered. The result must be deterministic and the same on repeated runs. |
| TC-CAN-012 | 23 h 59 min 59 s before start | now = T - 23:59:59 | Attempt to cancel online. | Not allowed online. The patient is not offered (or is refused) an online free cancellation. Cancellation must be done by phone. A free cancellation is not recorded. |
| TC-CAN-013 | 23 h 59 min before start | now = T - 23:59 | Attempt to cancel online. | Not allowed online (same as TC-CAN-012). |
| TC-CAN-014 | 12 hours before start | now = T - 12:00 | Attempt to cancel online. | Not allowed online. Phone is the only route. |
| TC-CAN-015 | 1 minute before start | now = T - 0:01 | Attempt to cancel online. | Not allowed online. |
| TC-CAN-016 | At the start time (T) | now = T | Attempt to cancel online. | Not allowed online. (Treatment of no-shows, if any, is per OQ-4.) |
| TC-CAN-017 | After the start time (appointment in the past) | now = T + 10 min; appointment started | Attempt to cancel online (UI, and via the cancel request directly). | Not allowed. No cancellation is recorded for a past appointment. Message and status per OQ-5 and OQ-4. |
| TC-CAN-018 | Page opened before the cutoff, cancel submitted after it | Cancel page opened at T - 24:05 and left open; submit at T - 23:55 | 1. Open the cancel dialog at T - 24:05. 2. Wait. 3. Click Confirm at T - 23:55. | The server decides on the time of submission. Cancellation is refused as inside the window. The patient is not shown "cancelled free of charge". (Which timestamp counts, page open or submit, is per OQ-2.) |
| TC-CAN-019 | Cancel dialog opened and confirmed just before the cutoff | Dialog opened at T - 24:02; Confirm at T - 24:00:30 | Cancel and confirm. | Allowed, free of charge. |
| TC-CAN-020 | Same boundary at the start of a day, midnight crossing | Appointment at 00:30 on day D | Cancel at D-1 00:29 (allowed) and at D-1 00:31 (not allowed). | Result follows the 24-hour rule across midnight, based on elapsed time and not on calendar dates. |
| TC-CAN-021 | Appointment starting at 09:00, cancel at 09:00 the previous day | Appointment D 09:00 | Cancel at D-1 09:00:00 (see TC-CAN-011), D-1 08:59:00 and D-1 09:01:00. | 08:59 allowed. 09:01 not allowed. 09:00:00 TBC per OQ-1. |
| TC-CAN-022 | Time zone differences | Patient's device and the clinic are in different time zones; appointment 25 h away in clinic time and 23 h away in patient-device time (or the reverse) | Cancel online. | The result follows the time zone defined in OQ-2. It must not depend on the browser or device clock. |
| TC-CAN-023 | Daylight-saving change inside the 24-hour period | Time zone with DST; appointment on the day after a clock change; now is before the change | Cancel at a moment that is 24 h 30 min before T in elapsed time but 23 h 30 min (or 25 h 30 min) on wall-clock time. | Result follows OQ-3 (elapsed time or wall-clock time). Record the outcome. Must be consistent and documented. |
| TC-CAN-024 | Client clock manipulated | Device clock set 2 days back; appointment 10 h away in real time | Attempt to cancel online. | Rejected. The server time is used, not the client time. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-025 | Cancel inside 24 hours through the UI | Appointment starts in 10 h | Open My appointments and look for the cancel option. | Online cancel is not available (hidden, disabled or refused, per OQ-5). The appointment stays booked. |
| TC-CAN-026 | Cancel inside 24 hours by calling the endpoint directly | Appointment starts in 10 h; a way to send the cancel request outside the UI | Send the online cancel request for that appointment. | The server rejects the request (client error, not a server error). The appointment stays booked. The rule is enforced on the server, not only in the UI. |
| TC-CAN-027 | Cancel inside 24 hours using a stale page | Cancel button was displayed when the page loaded (appointment 25 h away); page left open for 2 hours | Click Cancel on the stale page and confirm. | Rejected, because the appointment is now inside the window. The appointment stays booked. |
| TC-CAN-028 | Phone-only message content (information to patient) | Appointment starts in 10 h | Try to cancel online. | The patient is told, or can see, that late cancellations are made by phone. The exact wording and whether a phone number is shown are per OQ-5. At minimum the patient is not left with a silent failure. |
| TC-CAN-029 | Cancel another patient's appointment | `patient_a` and `patient_b` exist; B1 belongs to `patient_b` and starts in 5 days | As `patient_a`, send the cancel request for B1 (change the appointment id). | Rejected (403 or 404). B1 stays booked. |
| TC-CAN-030 | Unauthenticated cancel request | Session expired or not logged in | Send the cancel request for an appointment in 5 days. | Rejected (login required or 401/403). The appointment is unchanged. |
| TC-CAN-031 | Cancel an appointment that does not exist | None | Cancel an id that does not exist (and a malformed id). | Clear error, no server error (no 5xx). Nothing is changed. |
| TC-CAN-032 | Cancel an already cancelled appointment | A1 already cancelled (TC-CAN-001) | Open the old cancel link or repeat the request. | Rejected or shown as already cancelled. No double cancellation, no second notification or fee. (Exact behaviour per OQ-8.) |
| TC-CAN-033 | Double-click on Confirm | Appointment in 5 days | Click Confirm twice quickly. | One cancellation only. No error state that leaves the appointment in an unclear status. |
| TC-CAN-034 | Cancel the same appointment from two sessions at once | Appointment in 5 days; two sessions of `patient_a` | Confirm the cancellation in both sessions at the same moment. | Exactly one cancellation is recorded. The other session shows a defined outcome (already cancelled). No duplicate side effects. |
| TC-CAN-035 | Abort the cancellation (do not confirm) | Appointment in 5 days | 1. Start cancelling. 2. Close the dialog or choose "No" (if a confirmation step exists). | The appointment stays booked. |
| TC-CAN-036 | Network failure during cancellation | Appointment in 5 days; network can be cut | 1. Click Confirm. 2. Cut the connection before the response. 3. Check My appointments after reconnecting. | The patient gets an error or an unambiguous state. The appointment is either cancelled or still booked, never half-changed. Retry is possible. |
| TC-CAN-037 | Injection in the identifier or reason field | Appointment in 5 days; a reason field exists (if any, OQ-7) | Send `' OR 1=1 --` and `<script>alert(1)</script>` as appointment id or reason. | Rejected or safely handled. No script runs, no SQL error, no other appointment is cancelled. |
| TC-CAN-038 | Appointment already past the 24-hour rule but cancel link from an old email | Link was issued earlier, when the appointment was 3 days away; now it is 10 h away | Open the link and cancel. | Rejected as late (the link must not bypass the 24-hour rule). The appointment stays booked. |

## Cases that depend on open questions (blocked until answered)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CAN-039 | Rebooking or rescheduling online inside 24 h | Appointment in 10 h | Try to reschedule online. | TBC, see OQ-4. The requirement covers cancellation only. |
| TC-CAN-040 | Cancellation after a reschedule | Appointment rescheduled; the new start is 20 h away, the original was 5 days away | Try to cancel online. | TBC, see OQ-10 (which start time counts). Follows the current start time if so confirmed. |
| TC-CAN-041 | Cancelled appointment with a prepayment or deposit | Appointment was prepaid (if the product supports it); cancel 48 h before | Cancel online. | TBC, see OQ-6. At minimum, "free of charge" means no cancellation fee. |
| TC-CAN-042 | Phone cancellation inside 24 hours | Appointment in 10 h | Cancel by phone through staff or the call centre. | TBC, see OQ-4. The requirement does not state whether a phone cancellation is free or charged. Do not assume either. |
| TC-CAN-043 | Group, recurring or multi-part appointment | Series of recurring appointments; one starts in 10 h and others in 10 days | Cancel the whole series online. | TBC, see OQ-11. |
| TC-CAN-044 | Appointment booked less than 24 hours ahead | Appointment booked now for a start in 5 h | Try to cancel online right after booking. | TBC, see OQ-12. By the literal rule, online cancellation is not allowed. |
| TC-CAN-045 | Confirmation or notification after cancellation | TC-CAN-001 done | Check email, SMS and in-app notifications for the patient and the clinic. | TBC, see OQ-7. Not required by the requirement. |
| TC-CAN-046 | Slot becomes available again | TC-CAN-001 done | Check whether another patient can book the freed slot. | TBC, see OQ-13. |

## Open questions (requirement is silent or ambiguous; no behaviour is assumed above)

1. **Exact boundary (OQ-1):** Is a cancellation at exactly 24:00:00 before the start allowed (inclusive) or not? The text says "up to 24 hours before". Which time precision applies (seconds, minutes)?
2. **Clock and time zone (OQ-2):** Which time zone and clock decide the 24 hours: the clinic's local time, the patient's, the server's, UTC? Is the time measured when the page is opened, when Confirm is pressed, or when the server processes the request?
3. **DST and calendar (OQ-3):** Is "24 hours" 24 hours of elapsed time, or "same time on the previous calendar day" (these differ on DST change days)?
4. **Late and phone cancellations (OQ-4):** What does "later cancellations must be made by phone" mean for cost: are phone cancellations inside 24 hours free, charged, or treated as late with a penalty? Is rescheduling online allowed inside 24 hours? How are no-shows and cancellations after the start handled? Can the patient still cancel by phone after the start time?
5. **User-facing behaviour (OQ-5):** For appointments inside 24 hours, is the online cancel option hidden, disabled, or shown with an explanation? Which message and which phone number are shown? Are opening hours of the phone line shown? Does an out-of-hours phone line exist?
6. **"Free of charge" scope (OQ-6):** Is there a cancellation fee at all? Is a deposit or prepayment refunded, and how fast? Which payment methods are affected? Does insurance billing change?
7. **Reason and notifications (OQ-7):** Is a cancellation reason required or optional? Are confirmation messages sent to the patient (email, SMS, push) and to the clinic or doctor? In which languages?
8. **Status model and reversibility (OQ-8):** What are the appointment statuses (booked, cancelled, and so on)? Is a cancelled appointment shown in history? Can an online cancellation be undone? What happens if the same appointment is cancelled twice?
9. **Channels and scope (OQ-9):** Does the rule apply to every online channel (website, mobile app, patient portal, email link, chat bot)? Does it apply to every appointment type (first visit, follow-up, telemedicine, tests, surgery, vaccination)? Are there appointment types that cannot be cancelled online at all?
10. **Rescheduled appointments (OQ-10):** If an appointment is moved, does the 24 hours count from the new start time? Does a reschedule count as a cancellation?
11. **Series and group bookings (OQ-11):** For recurring appointments, bookings for several people (for example family) or multi-part appointments: is each part judged on its own start time? Can a parent or guardian cancel for a dependant, and who is the "patient" who may cancel?
12. **Short-notice bookings (OQ-12):** For an appointment booked less than 24 hours before its start, is online cancellation never possible, or is there a grace period after booking?
13. **Slot release (OQ-13):** Is the freed slot offered to other patients or to a waiting list immediately?
14. **Who may cancel (OQ-14):** Only the patient who owns the appointment? What about a representative, a doctor or staff acting for the patient, and the roles allowed in the portal?
15. **Audit and privacy (OQ-15):** Must the cancellation be logged with who, when and by which channel? How long is this data kept? Does the cancellation message avoid revealing health information (for example in an email subject)?
16. **Clinic-initiated changes (OQ-16):** If the clinic cancels or moves the appointment, does the 24-hour rule play any role, and is the patient notified?
17. **Accessibility and non-functional (OQ-17):** Must the cancel flow work with keyboard and screen readers, on mobile, and within a given response time? Is there any rate limit on cancellations per patient?

## Coverage summary

- Positive: TC-CAN-001 to 008
- Boundary (24-hour cutoff, time zones, DST, stale page): TC-CAN-009 to 024 (TC-CAN-011, 021 at exactly 24:00:00 and TC-CAN-023 depend on OQ-1 to OQ-3)
- Negative (inside the window, server-side enforcement, access control, concurrency, failures): TC-CAN-025 to 038
- Blocked or dependent on open questions: TC-CAN-039 to 046, plus TC-CAN-011, 021, 022 and 023
