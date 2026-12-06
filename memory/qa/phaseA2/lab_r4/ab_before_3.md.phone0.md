
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4718 | 2 | 1.8 | 683.1 | 687 | 468 | 899 /health; 301 /auth/login-options |
| Home (after sign-in) | 7590 | 11 | 60.5 | 500.9 | 9671 | 2905 | 3492 /home/bundle?period=month; 2917 /auth/login; 1766 /catalogues |
| Bookings · first | 2749 | 2 | 9.8 | 108.3 | 2302 | 1282 | 1319 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1084 /projects?page_size=100&with_total=false |
| A booking · first | 6989 | 1 | 0.8 | 1204.1 | 76 | 76 | 207 /bookings/401/bundle |
| Customers · first | 7047 | 4 | 10.1 | 26.3 | 12675 | 6303 | 6655 /customers?page_size=24&sort=-created_at&card_segment=attent; 3793 /customers/segments; 2627 /customers?page_size=1&with_total=true |
| Masters · first | 258 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5756 | 3 | 4.4 | 52.0 | 5604 | 5098 | 5124 /universal/hub-figures; 1083 /notifications/unread-count; 168 /auth/me |
| A v3 report (collections) · first | 2679 | 1 | 115.9 | 79.7 | 1248 | 1248 | 2053 /reports/v3/collections?page_size=500 |
| Universal · first | 8174 | 1 | 0.7 | 0.0 | 203 | 203 | 4765 /reports/presets?report_key=collections |
| Home (again) · first | 7493 | 8 | 53.9 | 82.2 | 7150 | 3634 | 4072 /home/bundle?period=month; 2268 /bookings/agreement-desk/list?counts_only=true; 825 /catalogues |
| Bookings · repeat | 2490 | 2 | 9.9 | 0.0 | 3401 | 1764 | 2130 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1909 /projects?page_size=100&with_total=false |
| A booking · repeat | 1228 | 1 | 0.8 | 0.0 | 457 | 457 | 1131 /bookings/401/bundle |
| Customers · repeat | 4472 | 3 | 3.3 | 0.0 | 8263 | 4225 | 4376 /customers/segments; 3348 /customers?page_size=1&with_total=true; 1026 /customers/rm-options |
| Masters · repeat | 75 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6278 | 2 | 1.3 | 0.0 | 1690 | 1124 | 1738 /auth/me; 792 /notifications/unread-count |
| A v3 report (collections) · repeat | 67 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 20157 | 7 | 409.0 | 0.0 | 8310 | 4178 | 5764 /universal/run; 4070 /reports/v3/collections?page_size=500; 4024 /reports/presets?report_key=collections |
| Home (again) · repeat | 3767 | 3 | 30.5 | 0.0 | 4814 | 3099 | 3508 /home/bundle?period=month; 1965 /bookings/agreement-desk/list?counts_only=true; 175 /notifications/unread-count |
