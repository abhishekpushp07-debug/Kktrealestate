# AP-BL (P25) — bookings list + detail
- Screens: app/bookings/index.tsx (list), app/bookings/[id].tsx (detail); both in the inside-only Stack.Protected group.
- src/bookings/data.ts (parts joiner getAll, dues/bill words, action names, Account-view helpers), Sections.tsx (hero,
  money strip, cash band, timeline, demands, ledger), Docs.tsx (BKA5b request → file → deliverFile), Actions.tsx (sheet).
- src/p5.ts: useSeesP5() = catalog.person.p5 — owner's call: P5 only with the P5 right (also gates FlatSheet + wizard).
- Home: Sales folder always shown; "Bookings" button. report/[id]: rows with booking_id open the booking.
- Cache: session memo keys bk:list:* / bk:detail:* (wiped with the session cache).
- Blocked: fixture "ZZ App Sales NoP5" lacks ownerapp.phone.link → cannot link; Q-1612/Q-1622 real run pending.
- Lab helpers: /root/apbl_lab (copies of /tmp scripts; /tmp was partly wiped once mid-pocket).
