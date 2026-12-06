
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4732 | 2 | 1.8 | 809.5 | 406 | 294 | 680 /health; 202 /auth/login-options |
| Home (after sign-in) | 7285 | 8 | 59.6 | 500.9 | 8986 | 3405 | 3842 /catalogues; 2680 /home/bundle?period=month; 1879 /auth/login |
| Bookings · first | 3365 | 2 | 9.9 | 108.3 | 3321 | 1719 | 1908 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1766 /projects?page_size=100&with_total=false |
| A booking · first | 7859 | 1 | 0.8 | 1204.1 | 471 | 471 | 877 /bookings/503/bundle |
| Customers · first | 5955 | 4 | 10.1 | 26.3 | 9798 | 4774 | 5559 /customers?page_size=24&sort=-created_at&card_segment=attent; 3228 /customers/segments; 2395 /customers?page_size=1&with_total=true |
| Masters · first | 3358 | 2 | 3.1 | 5.5 | 448 | 239 | 775 /notifications/unread-count; 261 /auth/me |
| Reports · first | 502 | 0 | 0.0 | 52.0 | 0 | 0 |  |
| A v3 report (collections) · first | 2466 | 1 | 116.0 | 79.7 | 1159 | 1159 | 1800 /reports/v3/collections?page_size=500 |
| Universal · first | 5414 | 1 | 0.7 | 0.0 | 20 | 20 | 4839 /reports/presets?report_key=collections |
| Home (again) · first | 4060 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 3885 | 7 | 41.6 | 0.0 | 7074 | 3066 | 3393 /home/bundle?period=month; 1369 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1267 /projects?page_size=100&with_total=false |
| A booking · repeat | 332 | 1 | 0.8 | 0.0 | 19 | 19 | 158 /bookings/503/bundle |
| Customers · repeat | 2393 | 4 | 4.0 | 0.0 | 3786 | 2271 | 2324 /customers?page_size=24&sort=-created_at&card_segment=attent; 1217 /customers/segments; 417 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7998 | 2 | 2.1 | 0.0 | 15653 | 7834 | 7950 /reports/v3; 7898 /universal/hub-figures |
| A v3 report (collections) · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 21813 | 8 | 410.3 | 82.2 | 11545 | 5675 | 7213 /universal/run; 6772 /auth/me; 5836 /notifications/unread-count |
| Home (again) · repeat | 2148 | 2 | 29.8 | 0.0 | 2827 | 1641 | 1845 /home/bundle?period=month; 1239 /bookings/agreement-desk/list?counts_only=true |
