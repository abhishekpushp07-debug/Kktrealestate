
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4757 | 2 | 1.8 | 809.4 | 498 | 492 | 792 /health; 204 /auth/login-options |
| Home (after sign-in) | 8144 | 7 | 59.3 | 500.5 | 16008 | 4391 | 4645 /catalogues; 4594 /home/bundle?period=month; 2897 /bookings/agreement-desk/list?counts_only=true |
| Bookings · first | 4032 | 2 | 9.9 | 108.3 | 4310 | 2193 | 2624 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2602 /projects?page_size=100&with_total=false |
| A booking · first | 7891 | 1 | 0.8 | 1204.1 | 746 | 746 | 1144 /bookings/401/bundle |
| Customers · first | 4045 | 5 | 10.4 | 26.3 | 4760 | 1682 | 1924 /customers/segments; 1320 /customers?page_size=24&sort=-created_at&card_segment=attent; 1293 /customers?page_size=1&with_total=true |
| Masters · first | 215 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 3136 | 2 | 3.2 | 52.0 | 1921 | 1035 | 1399 /auth/me; 1204 /notifications/unread-count |
| A v3 report (collections) · first | 3740 | 1 | 115.6 | 79.7 | 2074 | 2074 | 3058 /reports/v3/collections?page_size=500 |
| Universal · first | 5689 | 1 | 0.7 | 0.0 | 1283 | 1283 | 4977 /reports/presets?report_key=collections |
| Home (again) · first | 8693 | 4 | 51.9 | 82.2 | 6804 | 2874 | 3330 /home/bundle?period=month; 2257 /catalogues; 1664 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2024 | 3 | 7.5 | 0.0 | 3583 | 1511 | 1685 /projects?page_size=100&with_total=false; 1654 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 609 /notifications/unread-count |
| A booking · repeat | 1065 | 1 | 0.8 | 0.0 | 598 | 598 | 972 /bookings/401/bundle |
| Customers · repeat | 5116 | 3 | 3.3 | 0.0 | 9631 | 4728 | 4994 /customers/segments; 4407 /customers?page_size=1&with_total=true; 1325 /customers/rm-options |
| Masters · repeat | 79 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7110 | 1 | 1.3 | 0.0 | 6937 | 6937 | 7030 /universal/hub-figures |
| A v3 report (collections) · repeat | 113 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 22616 | 8 | 411.2 | 0.0 | 11829 | 6440 | 8056 /universal/run; 7043 /auth/me; 4301 /reports/v3/collections?page_size=500 |
| Home (again) · repeat | 3289 | 2 | 29.8 | 0.0 | 2867 | 2210 | 2795 /home/bundle?period=month; 790 /bookings/agreement-desk/list?counts_only=true |
