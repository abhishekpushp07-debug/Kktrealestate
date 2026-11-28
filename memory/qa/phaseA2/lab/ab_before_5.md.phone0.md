
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4875 | 2 | 1.8 | 809.4 | 550 | 435 | 552 /health; 297 /auth/login-options |
| Home (after sign-in) | 7190 | 7 | 59.3 | 360.8 | 12267 | 3683 | 4179 /home/bundle?period=month; 3682 /catalogues; 2550 /bootstrap |
| Bookings · first | 1010 | 2 | 0.7 | 102.0 | 0 | 0 | 185 /projects?page_size=100&with_total=false; 180 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7221 | 3 | 10.6 | 1204.1 | 4054 | 1987 | 2606 /projects?page_size=100&with_total=false; 2602 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 394 /bookings/401/bundle |
| Customers · first | 4571 | 4 | 10.1 | 26.3 | 7417 | 3931 | 4169 /customers?page_size=24&sort=-created_at&card_segment=attent; 2189 /customers/segments; 1107 /customers?page_size=1&with_total=true |
| Masters · first | 265 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 8935 | 3 | 3.5 | 52.0 | 967 | 744 | 1122 /notifications/unread-count; 658 /auth/me; 197 /notifications/unread-count |
| A v3 report (collections) · first | 3066 | 1 | 115.9 | 79.7 | 1704 | 1704 | 2449 /reports/v3/collections?page_size=500 |
| Universal · first | 6392 | 1 | 0.7 | 0.0 | 1143 | 1143 | 5663 /reports/presets?report_key=collections |
| Home (again) · first | 12403 | 6 | 31.7 | 0.0 | 8587 | 5688 | 6191 /home/bundle?period=month; 1769 /bookings/agreement-desk/list?counts_only=true; 1134 /catalogues |
| Bookings · repeat | 3512 | 3 | 10.6 | 6.3 | 3619 | 1433 | 1808 /projects?page_size=100&with_total=false; 1703 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1177 /notifications/unread-count |
| A booking · repeat | 985 | 1 | 0.8 | 0.0 | 457 | 457 | 913 /bookings/401/bundle |
| Customers · repeat | 4880 | 4 | 9.4 | 0.0 | 12206 | 4715 | 4804 /customers?page_size=24&sort=-created_at&card_segment=attent; 3956 /customers/segments; 2900 /customers?page_size=1&with_total=true |
| Masters · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7117 | 1 | 1.3 | 0.0 | 7023 | 7023 | 7063 /universal/hub-figures |
| A v3 report (collections) · repeat | 71 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5845 | 2 | 116.6 | 0.0 | 1981 | 1600 | 5106 /reports/v3/collections?page_size=500; 5062 /reports/presets?report_key=collections |
| Home (again) · repeat | 12007 | 6 | 53.1 | 0.0 | 3571 | 1870 | 7819 /auth/me; 2343 /home/bundle?period=month; 1408 /notifications/unread-count |
