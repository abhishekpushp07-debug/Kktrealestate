
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4905 | 2 | 1.4 | 809.4 | 295 | 295 | 793 /health; 185 /auth/login-options |
| Home (after sign-in) | 8606 | 8 | 59.9 | 500.8 | 13146 | 4896 | 5101 /home/bundle?period=month; 3464 /catalogues; 2796 /auth/login |
| Bookings · first | 3621 | 2 | 9.8 | 108.3 | 3847 | 1967 | 2193 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2153 /projects?page_size=100&with_total=false |
| A booking · first | 7049 | 1 | 0.8 | 1204.1 | 77 | 77 | 176 /bookings/401/bundle |
| Customers · first | 3891 | 4 | 10.1 | 26.3 | 8854 | 3207 | 3379 /customers?page_size=24&sort=-created_at&card_segment=attent; 2994 /customers/segments; 2515 /customers?page_size=1&with_total=true |
| Masters · first | 223 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 3948 | 2 | 3.2 | 52.0 | 1843 | 1067 | 1592 /auth/me; 1214 /notifications/unread-count |
| A v3 report (collections) · first | 3801 | 1 | 115.6 | 79.7 | 2312 | 2312 | 3102 /reports/v3/collections?page_size=500 |
| Universal · first | 19672 | 7 | 27.8 | 82.2 | 7576 | 3023 | 5813 /reports/presets?report_key=collections; 3217 /catalogues; 2249 /universal/meta |
| Home (again) · first | 2383 | 2 | 29.4 | 0.0 | 1880 | 1153 | 1427 /home/bundle?period=month; 775 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2632 | 2 | 9.8 | 0.0 | 3593 | 1903 | 2090 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1865 /projects?page_size=100&with_total=false |
| A booking · repeat | 715 | 1 | 0.8 | 0.0 | 66 | 66 | 617 /bookings/401/bundle |
| Customers · repeat | 4197 | 4 | 9.3 | 0.0 | 10524 | 3877 | 4089 /customers?page_size=24&sort=-created_at&card_segment=attent; 3205 /customers/segments; 3179 /customers?page_size=1&with_total=true |
| Masters · repeat | 62 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 2835 | 4 | 8.2 | 0.0 | 4450 | 2160 | 2334 /reports/v3; 2058 /universal/hub-figures; 367 /reports/activity?from_date=2026-04-01&to_date=2026-11-27 |
| A v3 report (collections) · repeat | 6158 | 3 | 117.0 | 0.0 | 98 | 80 | 5304 /auth/me; 3871 /reports/v3/collections?page_size=500; 3828 /reports/presets?report_key=collections |
| Universal · repeat | 8082 | 1 | 0.7 | 0.0 | 41 | 41 | 786 /notifications/unread-count |
| Home (again) · repeat | 4974 | 6 | 319.2 | 0.0 | 813 | 495 | 2106 /universal/run; 468 /home/bundle?period=month; 316 /catalogues |
