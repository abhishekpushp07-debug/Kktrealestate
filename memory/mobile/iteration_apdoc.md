# AP-DOC iteration
- Send to customer on register documents (src/bookings/Docs.tsx), share link 900 s, Idempotency-Key, no PIN.
- Size/TOO_LARGE/expired-copy states; 403 → no share right text.
- app/bookings/[id].tsx: resets data when handed a new id; ignores late answers (Q-1650 bug).
- app/_layout.tsx: store variant page title "KKT Owner".
- Proof: qa/apdoc/README.md. 5 share links used (cap). Q-1651 only 8 tries due to the cap.
