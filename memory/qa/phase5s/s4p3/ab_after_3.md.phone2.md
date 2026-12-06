
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6295 | 2 | 1.8 | 989.0 | 10 | 6 | 1041 /auth/login-options; 280 /health |
| Home (after sign-in) | 7802 | 7 | 59.5 | 307.5 | 13170 | 4307 | 4573 /home/bundle?period=month; 2681 /auth/login; 2138 /bootstrap |
| Bookings · first | 2494 | 2 | 9.8 | 107.8 | 1644 | 840 | 1033 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1003 /projects?page_size=100&with_total=false |
| A booking · first | 7714 | 1 | 0.8 | 1203.9 | 614 | 614 | 839 /bookings/401/bundle |
| Customers · first | 4130 | 4 | 10.1 | 25.8 | 7746 | 3373 | 3618 /customers?page_size=24&sort=-created_at&card_segment=attent; 2476 /customers/segments; 1937 /customers?page_size=1&with_total=true |
| Masters · first | 264 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5417 | 2 | 3.1 | 51.3 | 1490 | 791 | 873 /auth/me; 872 /notifications/unread-count |
| A v3 report (collections) · first | 3295 | 1 | 116.0 | 79.2 | 1831 | 1831 | 2581 /reports/v3/collections?page_size=500 |
| Universal · first | 7313 | 1 | 0.7 | 0.0 | 255 | 255 | 6336 /reports/presets?report_key=collections |
| Home (again) · first | 6378 | 3 | 30.1 | 82.2 | 3495 | 1663 | 1971 /home/bundle?period=month; 1205 /bookings/agreement-desk/list?counts_only=true; 916 /catalogues |
| Bookings · repeat | 4681 | 4 | 8.2 | 0.0 | 4595 | 1883 | 2301 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2143 /projects?page_size=100&with_total=false; 713 /auth/me |
| A booking · repeat | 1183 | 1 | 0.8 | 0.0 | 824 | 824 | 1082 /bookings/401/bundle |
| Customers · repeat | 5962 | 4 | 4.0 | 0.0 | 13912 | 5616 | 5762 /customers?page_size=24&sort=-created_at&card_segment=attent; 3704 /customers/segments; 3307 /customers?page_size=1&with_total=true |
| Masters · repeat | 77 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7276 | 3 | 4.3 | 0.0 | 8708 | 7083 | 7177 /universal/hub-figures; 909 /reports/data-quality; 846 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 172 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 112 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 8114 | 6 | 119.3 | 0.0 | 6669 | 1598 | 5131 /reports/v3/collections?page_size=500; 5097 /reports/presets?report_key=collections; 1720 /bookings/agreement-desk/list?counts_only=true |
