
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4791 | 2 | 1.4 | 683.1 | 318 | 318 | 485 /health; 200 /auth/login-options |
| Home (after sign-in) | 6102 | 7 | 59.0 | 500.7 | 8826 | 2205 | 2591 /catalogues; 2218 /auth/login; 2180 /bootstrap |
| Bookings · first | 3529 | 2 | 9.8 | 108.3 | 3752 | 1884 | 2152 /projects?page_size=100&with_total=false; 2144 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 6958 | 1 | 0.8 | 1204.1 | 15 | 15 | 165 /bookings/401/bundle |
| Customers · first | 6085 | 4 | 10.0 | 26.3 | 10394 | 5443 | 5553 /customers?page_size=24&sort=-created_at&card_segment=attent; 2974 /customers/segments; 2079 /customers?page_size=1&with_total=true |
| Masters · first | 271 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4743 | 2 | 3.2 | 52.0 | 2040 | 1251 | 1701 /auth/me; 843 /notifications/unread-count |
| A v3 report (collections) · first | 2536 | 1 | 115.8 | 79.7 | 986 | 986 | 1896 /reports/v3/collections?page_size=500 |
| Universal · first | 7389 | 1 | 0.7 | 0.0 | 416 | 416 | 6208 /reports/presets?report_key=collections |
| Home (again) · first | 12431 | 4 | 23.7 | 0.0 | 7575 | 4106 | 4508 /catalogues; 2218 /auth/me; 1551 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 3298 | 2 | 9.8 | 0.0 | 5331 | 2739 | 2879 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2810 /projects?page_size=100&with_total=false |
| A booking · repeat | 899 | 1 | 0.8 | 0.0 | 160 | 160 | 830 /bookings/401/bundle |
| Customers · repeat | 2859 | 4 | 9.3 | 0.0 | 6638 | 2609 | 2700 /customers?page_size=24&sort=-created_at&card_segment=attent; 2051 /customers/segments; 1735 /customers?page_size=1&with_total=true |
| Masters · repeat | 35 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 223 | 2 | 0.7 | 0.0 | 0 | 0 | 165 /universal/hub-figures; 158 /reports/v3 |
| A v3 report (collections) · repeat | 6869 | 3 | 117.9 | 0.0 | 7059 | 5313 | 6345 /universal/hub-figures; 4847 /reports/v3/collections?page_size=500; 4772 /reports/presets?report_key=collections |
| Universal · repeat | 15804 | 6 | 294.2 | 82.2 | 584 | 407 | 2587 /notifications/unread-count; 1996 /auth/me; 1853 /universal/run |
| Home (again) · repeat | 620 | 2 | 29.5 | 0.0 | 95 | 86 | 320 /home/bundle?period=month; 162 /bookings/agreement-desk/list?counts_only=true |
