# Phase 3A: Journeys (acceptance criteria)

Logins: `/app/memory/test_credentials.md`. Money is in whole ₹. Every earlier journey stays valid.

The example flat throughout is **₹1 Cr: Account ₹40 L + P5 ₹60 L, GST 1 %, Cap ₹4 L**. Raise stages on a test booking, and name test customers tscheck-3a-*.

## 3A-A Billing
- **JRN-303 P5-first at booking and at 50 %**
  - steps: Create a booking on a P5-first project with the example price. Raise the 10 % stage, then progress to the 4th slab (cumulative 50 %) and raise.
  - expected:
    - At 10 %: Account ₹4,00,000 + GST ₹4,000, P5 ₹6,00,000.
    - At 50 %: cumulative P5 ₹46,00,000, Account still ₹4,00,000, held 0.
    - Bills and letters show the split. The three totals are unchanged.
- **JRN-304 Held until agreement**
  - steps: Progress the same booking to 70 %, then 90 %.
  - expected:
    - At 70 %: P5 ₹60,00,000 (fully billed), Account ₹4,00,000, "₹6,00,000 held until agreement".
    - At 90 %: held ₹26,00,000.
    - Nothing held is billed. The banner and the dues list show held.
- **JRN-305 Paying more on Account before the agreement**
  - steps: Post a ₹6,00,000 bank payment (Account) before the agreement.
  - expected:
    - Accepted. ₹4,04,000 settles the Account and GST bills; the rest is Account advance.
    - The info line "Account above 10 % before agreement — allowed, noted" appears.
    - A GST invoice is issued as today.
- **JRN-306 Existing bookings untouched**
  - steps: Compare an existing (Proportional) booking's bills, receipts, documents and report figures before and after 3A. Then switch it to P5-first as Owner, with the preview.
  - expected:
    - Before the switch, nothing changed at all.
    - The preview lists the future bills only.
    - After confirming, past bills are identical and only the next raise follows REQ-527. The switch is audited.

## 3A-B Agreement form
- **JRN-307 Staff blocked until the full P5**
  - steps: On the JRN-303 booking at 50 % with P5 received ₹46 L, open Agreement done as a Sales user and try Save.
  - expected:
    - Readiness shows P5 ₹60 L / received ₹46 L / left ₹14 L ✗.
    - Save is blocked: "P5 ₹14,00,000 is still to be received — the agreement can be done only after the full P5 is cleared".
- **JRN-308 Ask for full P5**
  - steps: Tap "Ask for full P5", preview, choose a due date, confirm. Post P5 receipts for ₹14 L.
  - expected:
    - One P5 bill "P5 balance before agreement" for ₹14,00,000 with a letter, and no Account bill.
    - After payment, the status turns **Ready for agreement** (green alert).
- **JRN-309 Agreement done**
  - steps: Open Agreement done. Fill signed on (today), mode, place and witnesses. Upload the signed agreement PDF. Leave registration empty. Preview and Save.
  - expected:
    - The status is **Signed**.
    - The preview showed the Account catch-up bill for the held amount plus GST (for example at 70 %: ₹6,00,000 + ₹6,000), due on agreement date + 7. It is raised once, with a letter.
    - The paper is stored privately and opens through a signed link.
    - The activity log has the entry. Saving again creates no duplicate bills.
- **JRN-310 After the agreement**
  - steps: Progress the signed booking to the next stages.
  - expected: P5 is already full, so each increase is billed on Account (+GST). At 100 % Account ₹40 L and P5 ₹60 L are fully billed.
- **JRN-311 Owner override**
  - steps: On another booking with P5 left ₹10 L, try Save as Sales (blocked), then as the Owner choose "Override and save" with a reason.
  - expected:
    - Saved as **Signed (override)**, flagged in the desk and the reports, audited with the reason.
    - Later raises still go to P5 first until P5 is full.
- **JRN-312 Registration later and date checks**
  - steps:
    - Add registration to the signed booking: registered on, doc no., SRO, stamp duty, fee, paid by, and the Index-II upload.
    - Try a signed date before the booking date.
    - Try a registered date before the signed date.
    - Try a future date.
  - expected: The status is **Registered**. Each invalid date is refused with a clear message.

## 3A-C Alerts and desk
- **JRN-313 Alerts and Agreement desk**
  - steps: Open Home, then Agreement desk. Filter by project and status, export Excel and PDF, and open a booking from the list.
  - expected:
    - The Home card shows counts for P5-left, Ready, Pending > 15 days, Signed-not-registered and Paper missing.
    - Desk rows show P5 amount / received / left, Account vs Cap, held and days in status.
    - Excel and PDF match the screen. Loads in ≤ 300 ms.
    - A Home loan payment before the agreement shows the amber warning.
- **JRN-314 Money and documents stay right**
  - steps: Run the tie-out, the doc-series audit and the reports on preview after the journeys above.
  - expected:
    - All existing laws plus the new 3A laws pass.
    - Invoice and P5 receipt series show broken: [].
    - Universal and Payment dues list show the agreement status and held amounts.
    - Money from all sources is unchanged except for the new receipts.
