# FIN-1 Money Position — ledger tie-out (27 Nov 2026, 08:11 IST)

Source: read-only snapshot of https://hindu-oa2-preview--14w2803g.preview.emergentagent.com/api · 86 live bookings.

| Check | FIN-1 mock-up | Ledger / API | Result |
|---|---|---|---|
| Bills raised = Σ ledger Udhar | ₹518,172,874.00 | ₹518,172,874.00 | TIES ✓ |
| Received + Waived = Σ ledger Jama | ₹382,698,552.00 | ₹382,698,552.00 | TIES ✓ |
| Bills raised = project-statement API grand Bill raised (all projects) | ₹518,172,874.00 | ₹518,172,874.00 | TIES ✓ |
| Received = project-statement API grand Received | ₹382,653,292.00 | ₹382,653,292.00 | TIES ✓ |
| Advance − Due = project-statement API grand Balance | ₹-135,474,322.00 | ₹-135,474,322.00 | TIES ✓ |
| Billed = Received + Waived + Due − Advance (waterfall closes) | ₹518,172,874.00 | ₹518,172,874.00 | TIES ✓ |
| Received = P5 + Account + Other charges (donut closes) | ₹382,653,292.00 | ₹382,653,292.00 | TIES ✓ |
| Σ tower rows = totals (Billed) | ₹518,172,874.00 | ₹518,172,874.00 | TIES ✓ |

Per project (project-statement API): {"2022-01": {"bill_raised_paise": 0, "received_paise": 0, "balance_signed_paise": 0}, "GGV": {"bill_raised_paise": 13285037500, "received_paise": 13192502500, "balance_signed_paise": -92535000}, "SGH": {"bill_raised_paise": 38532249900, "received_paise": 25072826700, "balance_signed_paise": -13454897200}, "YE": {"bill_raised_paise": 0, "received_paise": 0, "balance_signed_paise": 0}}
