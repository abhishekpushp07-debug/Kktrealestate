
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4712 | 2 | 1.8 | 809.5 | 830 | 639 | 852 /health; 266 /auth/login-options |
| Home (after sign-in) | 8488 | 7 | 59.1 | 500.7 | 12353 | 4156 | 4697 /catalogues; 3011 /auth/login; 2602 /home/bundle?period=month |
| Bookings · first | 5368 | 2 | 9.8 | 108.3 | 5936 | 3145 | 3870 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 3600 /projects?page_size=100&with_total=false |
| A booking · first | 7486 | 1 | 0.8 | 1204.1 | 485 | 485 | 601 /bookings/401/bundle |
| Customers · first | 8488 | 6 | 13.2 | 26.3 | 16851 | 6894 | 7744 /customers?page_size=24&sort=-created_at&card_segment=attent; 5409 /customers/segments; 4838 /customers?page_size=1&with_total=true |
| Masters · first | 248 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6640 | 1 | 1.3 | 52.0 | 6017 | 6017 | 6050 /universal/hub-figures |
| A v3 report (collections) · first | 789 | 1 | 0.3 | 79.7 | 0 | 0 | 163 /reports/v3/collections?page_size=500 |
| Universal · first | 9549 | 5 | 387.1 | 82.2 | 9618 | 5934 | 7524 /universal/run; 2205 /reports/v3/collections?page_size=500; 1288 /universal/meta |
| Home (again) · first | 6044 | 4 | 30.7 | 0.0 | 6390 | 4979 | 5430 /home/bundle?period=month; 1061 /bookings/agreement-desk/list?counts_only=true; 728 /notifications/unread-count |
| Bookings · repeat | 3856 | 2 | 9.8 | 0.0 | 6504 | 3392 | 3479 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 3182 /projects?page_size=100&with_total=false |
| A booking · repeat | 721 | 1 | 0.8 | 0.0 | 535 | 535 | 630 /bookings/401/bundle |
| Customers · repeat | 7791 | 4 | 9.3 | 0.0 | 18061 | 6982 | 7703 /customers?page_size=24&sort=-created_at&card_segment=attent; 5320 /customers/segments; 5301 /customers?page_size=1&with_total=true |
| Masters · repeat | 31 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 9889 | 3 | 3.5 | 0.0 | 2076 | 1141 | 1555 /notifications/unread-count; 1191 /auth/me; 176 /auth/me |
| A v3 report (collections) · repeat | 103 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 13522 | 2 | 116.6 | 0.0 | 1488 | 1177 | 4595 /reports/v3/collections?page_size=500; 4463 /reports/presets?report_key=collections |
| Home (again) · repeat | 8413 | 7 | 320.2 | 0.0 | 15189 | 5438 | 6170 /home/bundle?period=month; 6066 /universal/run; 3556 /catalogues |
