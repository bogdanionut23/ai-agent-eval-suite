# Test cases: Online appointment cancellation (free up to 24 hours before start)

Requirement: A patient can cancel an appointment online free of charge up to 24 hours before its start time. Later cancellations must be made by phone.

## Assumptions (only what the requirement states)

- Let S be the appointment start time. The cut-off is C = S minus 24:00:00.
- Online cancellation is available before the cut-off, and it is free of charge.
- Later cancellations (after the cut-off) must be made by phone, so online cancellation is not offered for them.
- What happens at exactly C, and which time zone and clock apply, is not stated. Cases at the boundary are marked **pending OQ-n**.
- The requirement does not say what a phone cancellation costs, whether fees exist, or what happens to a no-show. These are not asserted in any expected result.
- Test data: patient P1 (logged in, owner of the appointments), patient P2 (another patient), appointments A1..An with start time S set relative to "now". The test environment needs a controllable clock, or appointments that can be created with exact start times.
- Common preconditions (P0): P1 is logged in, has a booked, future appointment, and is on the appointment details page or list.

## Positive

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-001 | Cancel online well before the cut-off (7 days) | P0. Appointment starts in 7 days. | 1. Open the appointment. 2. Choose Cancel. 3. Confirm. | Cancellation succeeds online. The appointment is no longer active. No charge is applied (free of charge). |
| TC-CA-002 | Cancel online 48 hours before start | P0. Appointment starts in 48 h. | Cancel online and confirm. | Succeeds, no charge. |
| TC-CA-003 | Cancel online 24 h 1 min before start | P0. Start in 24:01:00. | Cancel online and confirm. | Succeeds, no charge. |
| TC-CA-004 | Cancellation is free of charge | P0. Start in 3 days; patient has a payment method or deposit on file (if the product has one). | Cancel online and check the account, invoices and payment history. | No fee, charge or penalty is created. |
| TC-CA-005 | Cancelled appointment disappears or shows as cancelled | P0. | 1. Cancel online. 2. Open the appointment list and the calendar. | The appointment is shown as cancelled or removed. It is not shown as upcoming. Presentation: pending OQ-6. |
| TC-CA-006 | Cancellation is visible to the clinic | P0. Staff account available. | 1. Cancel online as P1. 2. Check the staff schedule. | The slot is shown as cancelled (and, if applicable, free) in the clinic system. Whether the slot is released for rebooking: pending OQ-7. |
| TC-CA-007 | Cancellation confirmation to the patient | P0. | Cancel online. | The patient sees a clear confirmation. Whether an email or SMS is sent: pending OQ-8. |
| TC-CA-008 | Cancel several appointments, each at its own cut-off | P0. P1 has appointments in 2 days and in 10 days. | Cancel both online. | Both succeed. The cut-off is evaluated per appointment. |

## Boundary (24-hour cut-off)

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-009 | 24 h 00 min 01 s before start | P0. Now = S - 24:00:01. | Cancel online. | Allowed, free of charge. |
| TC-CA-010 | Exactly 24 h 00 min 00 s before start | P0. Now = S - 24:00:00. | Cancel online. | **Pending OQ-1.** The requirement says "up to 24 hours before", so the result at exactly 24:00:00 is not confirmed. Record the actual result, which must be deterministic and the same on repeated runs. Do not mark pass or fail until answered. |
| TC-CA-011 | 23 h 59 min 59 s before start | P0. Now = S - 23:59:59. | Try to cancel online. | Online cancellation is not available. The patient is told to cancel by phone. Exact message: pending OQ-4. |
| TC-CA-012 | 23 hours before start | P0. Now = S - 23:00. | Try to cancel online. | Not possible online. Phone cancellation is indicated. |
| TC-CA-013 | 1 minute before start | P0. Now = S - 00:01. | Try to cancel online. | Not possible online. |
| TC-CA-014 | At the start time and after it | P0. Now = S and Now = S + 10 min. | Try to cancel online. | Not possible online. Whether phone cancellation is still possible after S is not stated, see OQ-5. |
| TC-CA-015 | The page was opened before the cut-off, the action is confirmed after it | P0. Cancel page opened at S - 24:05; Confirm clicked at S - 23:55. | 1. Open the cancel dialog. 2. Wait past the cut-off. 3. Confirm. | The decision is made at confirm time or at page-load time, pending OQ-2. The result must be consistent: either the cancellation is accepted and free, or it is rejected with a clear message. No half-cancelled state and no unexpected charge. |
| TC-CA-016 | Cut-off crossing while the cancel button is visible | P0. Appointment list open at S - 24:02. | 1. Keep the page open until S - 23:58 without reloading. 2. Click Cancel. | The server decides on the actual time. Cancellation is rejected with a message, and is not accepted on stale page state. |
| TC-CA-017 | Control state just before and after the cut-off | P0. | View the appointment details at S - 24:01 and S - 23:59. | Before: online cancel is available. After: it is not available (hidden or disabled), and the phone instruction is shown. Exact wording: pending OQ-4. |
| TC-CA-018 | Appointment starting just after midnight, cut-off on the previous day | P0. S = 00:30 on day D. Now = D-2 at 23:00, then D-1 at 00:31. | Try to cancel online at each time. | Allowed at the first time. At the second time (23:59 before start) it is not allowed. The cut-off is based on elapsed time, not on calendar day. |
| TC-CA-019 | Time zone: patient in a different time zone from the clinic | P0. Patient device in a different time zone. Now is 24:30 before S in absolute time. | Cancel online. | The cut-off is measured in absolute elapsed time against S. The result is the same regardless of the device time zone. Which zone defines S and the cut-off: pending OQ-3. |
| TC-CA-020 | Daylight-saving change between now and S | P0. DST change falls inside the 24 h before S. | Test at an absolute 24:01 and an absolute 23:59 before S. | Pending OQ-3. The expected result is a defined rule: either 24 elapsed hours or 24 wall-clock hours. Record which one the system uses, and confirm. |
| TC-CA-021 | Client clock manipulated | P0. Device clock set 2 days back. Real time is S - 5 h. | Try to cancel online. | Rejected. The server time decides. |

## Negative

| ID | Title | Preconditions | Steps | Expected result |
|---|---|---|---|---|
| TC-CA-022 | Late cancellation by direct API request | P0. Now = S - 5 h. | Send the online cancel request directly to the API, skipping the UI. | The server rejects it with a 4xx error. The appointment stays active. The rule is not enforced only in the UI. |
| TC-CA-023 | Cancel an appointment that belongs to another patient | P2 owns appointment A2 (S in 5 days). P1 is logged in. | P1 sends a cancel request for A2 (change the ID in the URL or API call). | Rejected (403 or 404). A2 is unchanged. |
| TC-CA-024 | Not logged in or session expired | Session expired. | Try to cancel (stale page or direct request). | Refused (login required or 401/403). The appointment is unchanged. |
| TC-CA-025 | Cancel an already cancelled appointment | P0. A1 was already cancelled. | Cancel A1 again (repeat request or second tab). | No second cancellation is created and no error page or charge occurs. A clear "already cancelled" result or equivalent. |
| TC-CA-026 | Cancel a past appointment | P0. Appointment in the past (completed). | Try to cancel online. | Not possible. No change to the record. |
| TC-CA-027 | Abort the cancellation dialog | P0. | 1. Choose Cancel. 2. Dismiss the confirmation (No/Back). | The appointment remains active. Nothing changes. Whether a confirmation step exists: pending OQ-9. |
| TC-CA-028 | Double click on Confirm | P0. | Double-click Confirm quickly. | Exactly one cancellation. No duplicate notification, no error. |
| TC-CA-029 | Concurrent cancel from two devices or tabs | P0. Same appointment open in two sessions. | Confirm in both at the same moment. | One succeeds. The other gets a consistent "already cancelled" result. The final state is cancelled once. |
| TC-CA-030 | Cancel while the clinic changes or reschedules the appointment | P0. Staff changes S for A1 at the same time as the patient cancels. | Run both actions together. | The final state is consistent. The cut-off is evaluated against one consistent S. Rules for rescheduled appointments: pending OQ-10. |
| TC-CA-031 | Server or network error during cancel | P0. Network can be cut. | 1. Start the cancellation. 2. Drop the connection before the response. | The patient sees an error or a retry option. After reconnecting, the appointment status is clear, and is not left half-cancelled. |
| TC-CA-032 | Invalid or non-existent appointment ID | P0. | Call cancel with a non-existent ID, an empty ID and a malformed ID. | Rejected with a 4xx error. No 5xx. No data leak. |
| TC-CA-033 | Injection in request parameters | P0. | Send script and SQL strings in the appointment ID or the optional reason field (if one exists). | Rejected or safely handled. No script executes and no database error is shown. |
| TC-CA-034 | Late-cancellation information is shown on the appointment | P0. Now = S - 10 h. | Open the appointment details. | The patient is informed that cancellation must be made by phone (the requirement states this). The phone number or opening hours shown: pending OQ-4. |
| TC-CA-035 | Rescheduling is not used to bypass the rule | P0. Now = S - 10 h. Reschedule function exists (if it exists). | Try to reschedule or move the appointment online. | Not covered by the requirement. Pending OQ-11. Record the actual behaviour and do not treat it as a defect until confirmed. |

## Behaviour that the requirement does not define (not asserted)

| ID | Title | Steps | Expected result |
|---|---|---|---|
| TC-CA-036 | Phone cancellation inside the 24-hour window | 1. Cancel by phone at S - 10 h (with staff assistance). | Pending OQ-5 and OQ-12. The requirement says later cancellations "must be made by phone", but not whether a fee applies, so no charge is asserted. Verify against the answer. |
| TC-CA-037 | Phone cancellation before the cut-off | 1. Cancel by phone at S - 3 days. | Pending OQ-12. Verify that the result matches the online cancellation (free) only once confirmed. |
| TC-CA-038 | Cancellation of a recurring or series appointment | 1. Cancel one occurrence. 2. Cancel the series. | Pending OQ-13. |
| TC-CA-039 | Appointment with a prepaid fee or deposit | 1. Cancel online before the cut-off. | "Free of charge" is stated. Whether a prepaid amount is refunded and how quickly: pending OQ-14. |
| TC-CA-040 | Appointment booked by someone else (guardian, carer, clinic staff) | 1. Log in as the account holder who is not the patient. 2. Cancel. | Pending OQ-15. |

## Open questions (the requirement is silent; no behaviour is stated as fact)

1. **OQ-1, Boundary:** Is cancellation at exactly 24:00:00 before the start allowed (is "up to 24 hours" inclusive or exclusive)? What time precision is used (minutes or seconds)?
2. **OQ-2, When the rule is evaluated:** Is the 24-hour check made when the page is opened, or when the cancellation is submitted? Which one wins if the cut-off passes in between?
3. **OQ-3, Time zone and DST:** In which time zone is the start time held and the cut-off calculated (clinic, patient, server)? Is "24 hours" 24 elapsed hours or the same wall-clock time on the previous day, when the clocks change?
4. **OQ-4, Messages and information:** What does the patient see for a late cancellation (wording, phone number, opening hours)? What if the clinic is closed when the patient needs to call?
5. **OQ-5, After the cut-off:** Are late cancellations by phone always accepted? Is there a limit (for example until the start time)? What about a cancellation after the start time (no-show)?
6. **OQ-6, Display:** Does a cancelled appointment stay in history with the status "cancelled", or is it removed? Can the patient see who cancelled and when?
7. **OQ-7, Slot release:** Is the freed slot made available to other patients immediately? Is a waiting list notified?
8. **OQ-8, Notifications:** Are the patient, the doctor or the clinic notified (email, SMS, push) after a cancellation? In which languages?
9. **OQ-9, Confirmation step and reason:** Is there a confirmation dialog? Is a reason required or optional?
10. **OQ-10, Rescheduled appointments:** If the clinic changes the start time, is the 24-hour limit counted from the new time? Does a clinic-initiated change give the patient other rights?
11. **OQ-11, Rescheduling:** Can the patient reschedule online, and does the same 24-hour rule apply? The requirement mentions only cancellation.
12. **OQ-12, Costs of late cancellation:** The text says "free of charge" for early cancellation. It does not say whether a late cancellation (by phone) or a no-show costs anything. It also does not say whether phone cancellation before the cut-off is allowed or free.
13. **OQ-13, Series and bundles:** How are recurring appointments, multi-step treatments and group appointments handled?
14. **OQ-14, Payments:** If a payment, deposit or insurance claim exists for the appointment, what happens to it after cancellation (refund, timing)?
15. **OQ-15, Who may cancel:** Can guardians, carers, family members or clinic staff cancel on behalf of the patient? Are minors or patients without an online account covered?
16. **OQ-16, Appointment types:** Does the rule apply to all appointment types (first visit, telemedicine, surgery, vaccination, lab test), all doctors and all clinics, or are there exceptions?
17. **OQ-17, Audit and records:** Must the cancellation be logged (who, when, channel)? Is the cancellation channel (online vs phone) recorded?
18. **OQ-18, Limits:** Is there a limit on how many cancellations a patient may make, or any consequence of repeated cancellations?
19. **OQ-19, Non-functional:** Are there expectations for accessibility (keyboard, screen reader), platforms (web, mobile app) and response time for the cancel action?
20. **OQ-20, Can an online cancellation be undone?** Can the patient restore the appointment after cancelling, if the slot is still free?

## Coverage summary

- Positive: TC-CA-001 to TC-CA-008
- Boundary (24-hour cut-off): TC-CA-009 to TC-CA-021 (TC-CA-010, TC-CA-015, TC-CA-019 and TC-CA-020 depend on OQ-1, OQ-2 and OQ-3)
- Negative: TC-CA-022 to TC-CA-035
- Behaviour not defined by the requirement: TC-CA-036 to TC-CA-040 (blocked until the open questions are answered)
