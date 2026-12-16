# Iteration 13 — AP-BK
- Wizard: /book/[fid]?number=; BookRoute remounts <Wizard key={epoch}> on phase change or >5 min background.
- Price: POST /sales/flats/{id}/price is the live breakdown (PriceIn: discount_mode total, discount_total rupees, p5, locked{flat_value,parking,maintenance,others_total} from the first answer). Booking body: flat_id, customer_id, booking_date, payment_plan_id, sales_user_id, discount_reason, broker_name, remarks, parking_slot_ids, co_applicants[{name,relation,phone}], price.
- Only cost-ready flats can be booked from the app (legacy flats: price route refuses → message).
- Harness: /tmp/h_book.py (walk), /tmp/h_real.py (real booking, DROP), /tmp/h_refuse.py (refusal + injected LOCKED), /tmp/h_q1610.py.
