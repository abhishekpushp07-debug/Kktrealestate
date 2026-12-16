
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4920 | 2 | 1.8 | 809.5 | 934 | 732 | 1083 /health; 524 /auth/login-options |
| Home (after sign-in) | 14892 | 8 | 59.6 | 500.8 | 13573 | 5110 | 5302 /home/bundle?period=month; 5031 /home/bundle?period=month; 3659 /catalogues |
| Bookings · first | 1998 | 2 | 9.8 | 108.3 | 1038 | 520 | 599 /projects?page_size=100&with_total=false; 594 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7683 | 1 | 0.8 | 1204.1 | 605 | 605 | 923 /bookings/401/bundle |
| Customers · first | 6206 | 6 | 13.2 | 26.3 | 8063 | 3921 | 4571 /customers?page_size=24&sort=-created_at&card_segment=attent; 1671 /customers/segments; 1242 /notifications/unread-count |
| Masters · first | 226 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 550 | 0 | 0.0 | 52.0 | 0 | 0 |  |
| A v3 report (collections) · first | 3255 | 1 | 115.7 | 79.7 | 1844 | 1844 | 2548 /reports/v3/collections?page_size=500 |
| Universal · first | 20041 | 8 | 294.4 | 82.2 | 7501 | 4202 | 6001 /reports/presets?report_key=collections; 5846 /universal/run; 1407 /universal/meta |
| Home (again) · first | 5188 | 2 | 29.6 | 0.0 | 4865 | 4025 | 4244 /home/bundle?period=month; 944 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2627 | 2 | 9.8 | 0.0 | 3745 | 1974 | 2136 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2104 /projects?page_size=100&with_total=false |
| A booking · repeat | 322 | 1 | 0.8 | 0.0 | 186 | 186 | 211 /bookings/401/bundle |
| Customers · repeat | 1101 | 4 | 9.3 | 0.0 | 1695 | 937 | 984 /customers?page_size=24&sort=-created_at&card_segment=attent; 712 /customers/segments; 186 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 1554 | 5 | 8.9 | 0.0 | 1169 | 482 | 632 /universal/hub-figures; 401 /reports/v3; 326 /reports/activity?from_date=2026-04-01&to_date=2026-11-27 |
| A v3 report (collections) · repeat | 35 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 15688 | 7 | 406.6 | 0.0 | 639 | 505 | 7835 /notifications/unread-count; 3878 /reports/v3/collections?page_size=500; 3858 /reports/presets?report_key=collections |
| Home (again) · repeat | 640 | 2 | 29.6 | 0.0 | 258 | 155 | 324 /home/bundle?period=month; 171 /bookings/agreement-desk/list?counts_only=true |
