
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7522 | 2 | 1.8 | 1116.4 | 892 | 782 | 2608 /auth/login-options; 488 /health |
| Home (after sign-in) | 9136 | 7 | 59.4 | 180.2 | 15916 | 5715 | 5977 /home/bundle?period=month; 2909 /catalogues; 2440 /auth/login |
| Bookings · first | 2789 | 2 | 9.8 | 107.8 | 2039 | 1054 | 1280 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1218 /projects?page_size=100&with_total=false |
| A booking · first | 7790 | 1 | 0.8 | 1203.9 | 391 | 391 | 914 /bookings/401/bundle |
| Customers · first | 4581 | 4 | 10.1 | 25.8 | 10699 | 3704 | 4068 /customers?page_size=24&sort=-created_at&card_segment=attent; 3300 /customers/segments; 2882 /customers?page_size=1&with_total=true |
| Masters · first | 294 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7015 | 4 | 5.3 | 51.3 | 12210 | 6297 | 6396 /universal/hub-figures; 5281 /reports/v3; 444 /notifications/unread-count |
| A v3 report (collections) · first | 881 | 1 | 0.3 | 79.2 | 0 | 0 | 206 /reports/v3/collections?page_size=500 |
| Universal · first | 7733 | 5 | 407.7 | 82.2 | 11173 | 4416 | 5827 /universal/run; 4892 /catalogues; 1885 /reports/v3/collections?page_size=500 |
| Home (again) · first | 6292 | 4 | 30.8 | 0.0 | 6354 | 4661 | 4875 /home/bundle?period=month; 910 /notifications/unread-count; 875 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 1259 | 2 | 9.8 | 0.0 | 1159 | 601 | 753 /projects?page_size=100&with_total=false; 652 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 828 | 1 | 0.8 | 0.0 | 568 | 568 | 718 /bookings/401/bundle |
| Customers · repeat | 6446 | 4 | 9.3 | 0.0 | 12912 | 6054 | 6295 /customers?page_size=24&sort=-created_at&card_segment=attent; 3902 /customers/segments; 2905 /customers?page_size=1&with_total=true |
| Masters · repeat | 34 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 4995 | 2 | 3.0 | 0.0 | 5948 | 4373 | 4501 /reports/data-quality; 1644 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 1211 | 1 | 0.6 | 0.0 | 773 | 773 | 999 /auth/me |
| Universal · repeat | 22457 | 7 | 406.7 | 0.0 | 11158 | 4379 | 6074 /universal/run; 5402 /reports/v3/collections?page_size=500; 5296 /reports/presets?report_key=collections |
| Home (again) · repeat | 1008 | 2 | 29.7 | 0.0 | 949 | 485 | 682 /home/bundle?period=month; 510 /bookings/agreement-desk/list?counts_only=true |
