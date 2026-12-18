
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4696 | 2 | 1.8 | 683.1 | 508 | 449 | 846 /health; 195 /auth/login-options |
| Home (after sign-in) | 9267 | 7 | 59.1 | 500.7 | 14487 | 4391 | 4964 /catalogues; 3569 /auth/login; 3247 /home/bundle?period=month |
| Bookings · first | 2329 | 2 | 9.8 | 108.3 | 1604 | 805 | 1260 /projects?page_size=100&with_total=false; 902 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 9410 | 1 | 0.8 | 1204.1 | 1309 | 1309 | 2393 /bookings/401/bundle |
| Customers · first | 5700 | 4 | 10.1 | 26.3 | 9753 | 4777 | 5259 /customers?page_size=24&sort=-created_at&card_segment=attent; 3191 /customers/segments; 2211 /customers?page_size=1&with_total=true |
| Masters · first | 2702 | 2 | 3.1 | 5.5 | 522 | 424 | 473 /notifications/unread-count; 196 /auth/me |
| Reports · first | 6994 | 1 | 1.3 | 52.0 | 6272 | 6272 | 6451 /universal/hub-figures |
| A v3 report (collections) · first | 3010 | 1 | 116.1 | 79.7 | 1622 | 1622 | 2384 /reports/v3/collections?page_size=500 |
| Universal · first | 5593 | 1 | 0.7 | 0.0 | 87 | 87 | 4714 /reports/presets?report_key=collections |
| Home (again) · first | 2497 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 1460 | 4 | 1.4 | 0.0 | 0 | 0 | 655 /projects?page_size=100&with_total=false; 641 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 629 /catalogues |
| A booking · repeat | 1990 | 6 | 35.4 | 0.0 | 3399 | 1176 | 1452 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1185 /projects?page_size=100&with_total=false; 604 /catalogues |
| Customers · repeat | 6952 | 4 | 4.0 | 0.0 | 17207 | 6820 | 6860 /customers?page_size=24&sort=-created_at&card_segment=attent; 5489 /customers/segments; 4670 /customers?page_size=1&with_total=true |
| Masters · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6029 | 1 | 1.3 | 0.0 | 5883 | 5883 | 5913 /universal/hub-figures |
| A v3 report (collections) · repeat | 57 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 21222 | 8 | 390.1 | 82.2 | 9629 | 4938 | 6525 /universal/run; 4361 /reports/v3/collections?page_size=500; 4267 /reports/presets?report_key=collections |
| Home (again) · repeat | 3934 | 2 | 29.4 | 0.0 | 3674 | 2546 | 2899 /home/bundle?period=month; 1266 /bookings/agreement-desk/list?counts_only=true |
