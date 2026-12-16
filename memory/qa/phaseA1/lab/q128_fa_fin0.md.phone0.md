
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4823 | 2 | 1.8 | 809.5 | 199 | 100 | 286 /health; 254 /auth/login-options |
| Home (after sign-in) | 9674 | 7 | 59.2 | 501.0 | 14626 | 5887 | 6187 /home/bundle?period=month; 2885 /catalogues; 2827 /auth/login |
| Bookings · first | 1233 | 2 | 0.7 | 102.0 | 0 | 0 | 305 /projects?page_size=100&with_total=false; 296 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 8679 | 3 | 10.5 | 1204.1 | 3272 | 1304 | 1881 /projects?page_size=100&with_total=false; 1814 /bookings/401/bundle; 1808 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| Customers · first | 5291 | 4 | 10.0 | 26.3 | 9248 | 4594 | 4808 /customers?page_size=24&sort=-created_at&card_segment=attent; 2533 /customers/segments; 2205 /customers?page_size=1&with_total=true |
| Masters · first | 2994 | 2 | 3.1 | 5.5 | 351 | 254 | 274 /notifications/unread-count; 186 /auth/me |
| Reports · first | 6009 | 1 | 0.8 | 52.0 | 5213 | 5213 | 5321 /reports/v3 |
| A v3 report (collections) · first | 2975 | 1 | 115.6 | 79.7 | 1656 | 1656 | 2289 /reports/v3/collections?page_size=500 |
| Universal · first | 15947 | 6 | 27.5 | 88.5 | 3969 | 1011 | 5473 /reports/presets?report_key=collections; 2149 /catalogues; 1349 /universal/meta |
| Home (again) · first | 5082 | 2 | 29.6 | 0.0 | 5252 | 3539 | 3893 /home/bundle?period=month; 1884 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 592 | 2 | 9.8 | 0.0 | 99 | 60 | 238 /projects?page_size=100&with_total=false; 190 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 237 | 1 | 0.8 | 0.0 | 6 | 6 | 160 /bookings/401/bundle |
| Customers · repeat | 2171 | 5 | 9.9 | 0.0 | 1175 | 627 | 701 /customers?page_size=24&sort=-created_at&card_segment=attent; 509 /customers/segments; 201 /customers?page_size=1&with_total=true |
| Masters · repeat | 58 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 1406 | 3 | 4.3 | 0.0 | 1569 | 1144 | 1154 /universal/hub-figures; 380 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 201 /reports/data-quality |
| A v3 report (collections) · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 13572 | 7 | 386.5 | 0.0 | 490 | 386 | 6983 /notifications/unread-count; 3213 /reports/v3/collections?page_size=500; 3159 /reports/presets?report_key=collections |
| Home (again) · repeat | 585 | 2 | 29.5 | 0.0 | 177 | 101 | 315 /home/bundle?period=month; 156 /bookings/agreement-desk/list?counts_only=true |
