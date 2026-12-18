
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4687 | 2 | 1.8 | 683.1 | 478 | 380 | 476 /health; 210 /auth/login-options |
| Home (after sign-in) | 6372 | 7 | 59.2 | 502.1 | 10721 | 2940 | 3062 /catalogues; 2874 /home/bundle?period=month; 2530 /bootstrap |
| Bookings · first | 2435 | 2 | 9.8 | 108.3 | 1870 | 944 | 1069 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1064 /projects?page_size=100&with_total=false |
| A booking · first | 7025 | 1 | 0.8 | 1204.1 | 117 | 117 | 214 /bookings/401/bundle |
| Customers · first | 976 | 4 | 1.4 | 26.3 | 0 | 0 | 566 /customers?page_size=24&sort=-created_at&card_segment=attent; 551 /customers/segments; 546 /customers?page_size=1&with_total=true |
| Masters · first | 5173 | 4 | 10.1 | 5.5 | 11849 | 4522 | 4600 /customers?page_size=24&sort=-created_at&card_segment=attent; 3905 /customers/segments; 2948 /customers?page_size=1&with_total=true |
| Reports · first | 2746 | 2 | 3.1 | 52.0 | 987 | 545 | 797 /auth/me; 460 /notifications/unread-count |
| A v3 report (collections) · first | 3242 | 1 | 116.2 | 79.7 | 1704 | 1704 | 2619 /reports/v3/collections?page_size=500 |
| Universal · first | 5935 | 1 | 0.7 | 0.0 | 195 | 195 | 5652 /reports/presets?report_key=collections |
| Home (again) · first | 10952 | 5 | 31.7 | 0.0 | 8935 | 6431 | 7065 /home/bundle?period=month; 1988 /bookings/agreement-desk/list?counts_only=true; 1069 /catalogues |
| Bookings · repeat | 1637 | 2 | 9.8 | 0.0 | 2250 | 1129 | 1269 /projects?page_size=100&with_total=false; 1266 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 1002 | 1 | 0.8 | 0.0 | 482 | 482 | 872 /bookings/401/bundle |
| Customers · repeat | 2855 | 4 | 9.3 | 0.0 | 6187 | 2217 | 2781 /customers?page_size=24&sort=-created_at&card_segment=attent; 2208 /customers?page_size=1&with_total=true; 1794 /customers/segments |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5073 | 2 | 116.6 | 0.0 | 2537 | 2028 | 4254 /reports/v3/collections?page_size=500; 4234 /reports/presets?report_key=collections |
| Home (again) · repeat | 11102 | 5 | 52.7 | 0.0 | 6713 | 2714 | 3326 /home/bundle?period=month; 1911 /catalogues; 1446 /bookings/agreement-desk/list?counts_only=true |
