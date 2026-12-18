
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5077 | 2 | 1.8 | 809.4 | 570 | 491 | 825 /health; 202 /auth/login-options |
| Home (after sign-in) | 7624 | 7 | 59.2 | 501.0 | 11405 | 3390 | 3707 /home/bundle?period=month; 3095 /auth/login; 2730 /catalogues |
| Bookings · first | 1923 | 2 | 9.8 | 108.3 | 676 | 380 | 426 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 392 /projects?page_size=100&with_total=false |
| A booking · first | 7809 | 1 | 0.8 | 1204.1 | 732 | 732 | 967 /bookings/401/bundle |
| Customers · first | 5773 | 4 | 10.1 | 26.3 | 11896 | 4655 | 5298 /customers?page_size=24&sort=-created_at&card_segment=attent; 3418 /customers/segments; 2932 /customers?page_size=1&with_total=true |
| Masters · first | 219 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7471 | 3 | 4.5 | 52.0 | 8137 | 6797 | 6848 /universal/hub-figures; 1152 /notifications/unread-count; 583 /auth/me |
| A v3 report (collections) · first | 1076 | 1 | 0.3 | 79.7 | 0 | 0 | 399 /reports/v3/collections?page_size=500 |
| Universal · first | 4320 | 4 | 120.1 | 82.2 | 5760 | 1814 | 2796 /reports/v3/collections?page_size=500; 1957 /universal/meta; 1592 /catalogues |
| Home (again) · first | 9594 | 3 | 2.0 | 0.0 | 3540 | 2178 | 2494 /bookings/agreement-desk/list?counts_only=true; 1828 /auth/me; 317 /notifications/unread-count |
| Bookings · repeat | 1812 | 2 | 9.8 | 0.0 | 1827 | 914 | 1253 /projects?page_size=100&with_total=false; 1208 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 313 | 1 | 0.8 | 0.0 | 186 | 186 | 221 /bookings/401/bundle |
| Customers · repeat | 5201 | 4 | 9.3 | 0.0 | 11616 | 4948 | 5104 /customers?page_size=24&sort=-created_at&card_segment=attent; 3723 /customers/segments; 2726 /customers?page_size=1&with_total=true |
| Masters · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 5388 | 3 | 4.3 | 0.0 | 5264 | 4470 | 4489 /universal/hub-figures; 668 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 251 /reports/data-quality |
| A v3 report (collections) · repeat | 95 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 182 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 6118 | 7 | 169.2 | 0.0 | 705 | 208 | 4222 /reports/v3/collections?page_size=500; 4139 /reports/presets?report_key=collections; 500 /home/bundle?period=month |
