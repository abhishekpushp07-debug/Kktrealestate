
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4797 | 2 | 1.8 | 683.1 | 402 | 280 | 338 /auth/login-options; 304 /health |
| Home (after sign-in) | 11074 | 7 | 59.3 | 500.9 | 18048 | 5965 | 6882 /catalogues; 3645 /home/bundle?period=month; 3598 /auth/login |
| Bookings · first | 2495 | 2 | 9.8 | 108.3 | 1326 | 755 | 1098 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 758 /projects?page_size=100&with_total=false |
| A booking · first | 8405 | 1 | 0.8 | 1204.1 | 1008 | 1008 | 1583 /bookings/401/bundle |
| Customers · first | 7113 | 5 | 12.5 | 26.3 | 15105 | 5633 | 5918 /customers?page_size=24&sort=-created_at&card_segment=attent; 4804 /customers/segments; 4571 /customers?page_size=1&with_total=true |
| Masters · first | 1019 | 1 | 0.7 | 5.5 | 525 | 525 | 926 /notifications/unread-count |
| Reports · first | 6823 | 1 | 1.3 | 52.0 | 5990 | 5990 | 6206 /universal/hub-figures |
| A v3 report (collections) · first | 3192 | 1 | 115.6 | 79.7 | 1788 | 1788 | 2502 /reports/v3/collections?page_size=500 |
| Universal · first | 5610 | 1 | 0.7 | 0.0 | 37 | 37 | 4830 /reports/presets?report_key=collections |
| Home (again) · first | 10487 | 5 | 31.6 | 82.2 | 8957 | 5517 | 5882 /home/bundle?period=month; 1751 /bookings/agreement-desk/list?counts_only=true; 1132 /notifications/unread-count |
| Bookings · repeat | 1649 | 2 | 6.8 | 0.0 | 2024 | 1031 | 1245 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1065 /projects?page_size=100&with_total=false |
| A booking · repeat | 404 | 1 | 0.8 | 0.0 | 80 | 80 | 287 /bookings/401/bundle |
| Customers · repeat | 4680 | 4 | 4.0 | 0.0 | 11686 | 4291 | 4566 /customers?page_size=24&sort=-created_at&card_segment=attent; 3714 /customers?page_size=1&with_total=true; 3317 /customers/segments |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 10618 | 3 | 3.7 | 0.0 | 10036 | 7306 | 7728 /reports/data-quality; 1937 /reports/activity?from_date=2026-04-01&to_date=2026-11-28; 1209 /auth/me |
| A v3 report (collections) · repeat | 104 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 17563 | 7 | 388.9 | 0.0 | 6037 | 3748 | 6138 /notifications/unread-count; 5269 /universal/run; 3850 /reports/v3/collections?page_size=500 |
| Home (again) · repeat | 3505 | 2 | 29.4 | 0.0 | 4463 | 2552 | 3174 /home/bundle?period=month; 1997 /bookings/agreement-desk/list?counts_only=true |
