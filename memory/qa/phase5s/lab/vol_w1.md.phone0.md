
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 8131 | 2 | 1.8 | 1306.8 | 626 | 423 | 1857 /auth/login-options; 384 /health |
| Home (after sign-in) | 10550 | 10 | 972.8 | 30.2 | 16222 | 5355 | 6384 /bookings/agreement-desk/list; 6291 /catalogues; 5017 /home/bundle?period=month |
| Bookings · first | 4001 | 2 | 199.0 | 105.0 | 2609 | 1372 | 2529 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1707 /projects?page_size=100&with_total=false |
| A booking · first | 7568 | 3 | 2.5 | 1198.0 | 464 | 165 | 716 /bookings/401/actions; 643 /bookings/401; 639 /bookings/401/ledger |
| Customers · first | 4820 | 5 | 57.5 | 25.8 | 7588 | 2961 | 3384 /customers?page_size=24&sort=-created_at&card_segment=attent; 2495 /customers/segments; 2284 /customers?page_size=1&with_total=true |
| Masters · first | 686 | 1 | 0.7 | 5.5 | 201 | 201 | 277 /notifications/unread-count |
| Reports · first | 8764 | 1 | 1.3 | 51.3 | 7923 | 7923 | 8074 /universal/hub-figures |
| A v3 report (collections) · first | 5709 | 1 | 567.6 | 79.2 | 1801 | 1801 | 5038 /reports/v3/collections?page_size=500 |
| Universal · first | 6498 | 1 | 0.7 | 0.0 | 984 | 984 | 5467 /reports/presets?report_key=collections |
| Home (again) · first | 10923 | 7 | 890.5 | 81.4 | 9894 | 2937 | 6297 /bookings/agreement-desk/list; 5305 /home/bundle?period=month; 1700 /catalogues |
| Bookings · repeat | 1707 | 2 | 20.8 | 0.0 | 1985 | 1013 | 1256 /projects?page_size=100&with_total=false; 1252 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 595 | 3 | 2.5 | 0.0 | 735 | 251 | 480 /bookings/401; 459 /bookings/401/actions; 412 /bookings/401/ledger |
| Customers · repeat | 6351 | 4 | 4.9 | 0.0 | 11937 | 5893 | 6240 /customers?page_size=24&sort=-created_at&card_segment=attent; 3111 /customers/segments; 2986 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 9533 | 3 | 4.9 | 0.0 | 4586 | 2559 | 2898 /reports/activity?from_date=2026-04-01&to_date=2026-11-24; 1687 /auth/me; 920 /notifications/unread-count |
| A v3 report (collections) · repeat | 109 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 6121 | 2 | 0.7 | 0.0 | 0 | 0 | 4375 /reports/v3/collections?page_size=500; 4302 /reports/presets?report_key=collections |
| Home (again) · repeat | 10390 | 9 | 1465.8 | 0.0 | 763 | 316 | 6003 /bookings/agreement-desk/list; 5189 /reports/v3/collections?page_size=500; 2108 /home/bundle?period=month |
