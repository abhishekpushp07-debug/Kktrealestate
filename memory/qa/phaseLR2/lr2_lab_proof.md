# LR2 lab proof (copies of preview, lab mongod 27141 / candidate :8065 / UI proxy :8078; preview never reset)

Lab ran the candidate as of ab384df6. After that, only the PDF date / Reports floor day moved to the business-day helpers, plus a test exemption. Screens were taken on a lab build served by /root/lr2/serve.py (UI + /api proxy).

| JRN | Proof |
|---|---|
| 1266 | Keep reset on copy lr2_keep: state done, integrity OK, 8/8 other companies identical. Owner → Global history: chip "Since launch reset on 22 Dec 2026 · Show older", 4 entries, the Launch reset row is the oldest of them (sign-ins after it sit on top, newest first) |
| 1267 | "Show older" → 43,155 entries, all history as before; the chip turns into "Showing all history … · Since reset only". Audit Trail report: 6 actions since the reset, Show older → 574 (FY) |
| 1268 | Same copy before the reset (as Super Admin): no chip, 43,038 entries, page as in 12.3.0; pytest: a never-reset company's /auth/me launch_reset_at = null |
| 1269 | Fresh reset on copy lr2_fresh, then step by step: ticks [] → project → plan → (assign) → rates → (customer) → booking → receipt. Staff line "· 22 without PIN" → PINs set → ticked; logo set → all ticked → card gone (show false). Keep copy UI: card 2 of 6, each line links (/settings, /flats, /projects, /users, /bookings/new, /payments); ✕ dismiss → card gone |
| 1270 | Done view and the history row both offer "Summary PDF". The PDF is 1 page on the letterhead with Run by, Started, Finished, Switch, Backup id 388765a2b309, Integrity OK, two-column Deleted counts, and Kept counts (5 projects / 9 towers / 238 flats …). Super Admin 403; another company's Owner 404 |
| 1271 | Copy lr2_fresh: audit rows hashed before booting 12.3.1 and after the boot + reset + a full day: 32,711 rows, 0 changed or deleted (new rows only). FIN / Universal 12.3.0 vs 12.3.1: see the gate |
| Q-1744 | Keep copy: 32,711 rows before the reset → 0 changed; 32,712 after the reset → 0 changed after every LR2 screen, PDF and dismiss |

The EL2 hiding, the filters and the permissions are server-side and untouched. LR2 only adds a `date_from` that the person can lift. Tieout reads the API without that filter.
