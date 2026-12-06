
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6205 | 2 | 1.8 | 989.0 | 22 | 17 | 1072 /auth/login-options; 278 /health |
| Home (after sign-in) | 6860 | 7 | 59.2 | 307.4 | 12042 | 3668 | 3877 /home/bundle?period=month; 2552 /catalogues; 2320 /auth/login |
| Bookings · first | 2494 | 2 | 9.8 | 107.8 | 1304 | 792 | 886 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 793 /projects?page_size=100&with_total=false |
| A booking · first | 7692 | 1 | 0.8 | 1203.9 | 402 | 402 | 822 /bookings/401/bundle |
| Customers · first | 3791 | 4 | 10.1 | 25.8 | 5578 | 3128 | 3338 /customers?page_size=24&sort=-created_at&card_segment=attent; 1657 /customers/segments; 668 /customers?page_size=1&with_total=true |
| Masters · first | 239 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6172 | 2 | 3.1 | 51.3 | 676 | 404 | 490 /notifications/unread-count; 356 /auth/me |
| A v3 report (collections) · first | 3396 | 1 | 116.0 | 79.2 | 1814 | 1814 | 2772 /reports/v3/collections?page_size=500 |
| Universal · first | 10801 | 1 | 0.7 | 0.0 | 910 | 910 | 6127 /reports/presets?report_key=collections |
| Home (again) · first | 4405 | 3 | 30.1 | 82.2 | 5223 | 3356 | 3748 /home/bundle?period=month; 1378 /bookings/agreement-desk/list?counts_only=true; 1006 /catalogues |
| Bookings · repeat | 3540 | 4 | 8.2 | 0.0 | 4983 | 1882 | 2251 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2138 /projects?page_size=100&with_total=false; 1007 /auth/me |
| A booking · repeat | 642 | 1 | 0.8 | 0.0 | 255 | 255 | 541 /bookings/401/bundle |
| Customers · repeat | 5432 | 4 | 4.0 | 0.0 | 12265 | 5201 | 5245 /customers?page_size=24&sort=-created_at&card_segment=attent; 3323 /customers/segments; 2979 /customers?page_size=1&with_total=true |
| Masters · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7917 | 3 | 4.3 | 0.0 | 8002 | 6401 | 6501 /universal/hub-figures; 967 /reports/data-quality; 876 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 99 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 7291 | 6 | 119.3 | 0.0 | 4364 | 1521 | 5202 /reports/v3/collections?page_size=500; 5178 /reports/presets?report_key=collections; 1094 /bookings/agreement-desk/list?counts_only=true |
