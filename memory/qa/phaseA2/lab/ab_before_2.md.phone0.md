
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4762 | 2 | 1.4 | 809.5 | 300 | 300 | 780 /health; 198 /auth/login-options |
| Home (after sign-in) | 9301 | 10 | 60.2 | 501.0 | 10379 | 3126 | 3459 /catalogues; 2478 /home/bundle?period=month; 2298 /auth/login |
| Bookings · first | 2943 | 2 | 9.8 | 108.3 | 2561 | 1329 | 1642 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1384 /projects?page_size=100&with_total=false |
| A booking · first | 8028 | 1 | 0.8 | 1204.1 | 891 | 891 | 1234 /bookings/401/bundle |
| Customers · first | 8295 | 5 | 12.5 | 26.3 | 15389 | 7693 | 7868 /customers?page_size=24&sort=-created_at&card_segment=attent; 3203 /customers?page_size=1&with_total=true; 3178 /customers/segments |
| Masters · first | 1119 | 1 | 0.6 | 5.5 | 364 | 364 | 392 /notifications/unread-count |
| Reports · first | 8283 | 1 | 1.3 | 52.0 | 7477 | 7477 | 7623 /universal/hub-figures |
| A v3 report (collections) · first | 4629 | 1 | 115.8 | 79.7 | 2884 | 2884 | 3926 /reports/v3/collections?page_size=500 |
| Universal · first | 5851 | 1 | 0.7 | 0.0 | 195 | 195 | 4813 /reports/presets?report_key=collections |
| Home (again) · first | 9559 | 8 | 55.5 | 82.2 | 7060 | 4864 | 5143 /home/bundle?period=month; 1083 /bookings/agreement-desk/list?counts_only=true; 688 /catalogues |
| Bookings · repeat | 3302 | 2 | 9.9 | 0.0 | 4501 | 2420 | 2941 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2859 /projects?page_size=100&with_total=false |
| A booking · repeat | 301 | 1 | 0.8 | 0.0 | 34 | 34 | 182 /bookings/401/bundle |
| Customers · repeat | 378 | 4 | 1.4 | 0.0 | 0 | 0 | 193 /customers/rm-options; 190 /customers?page_size=24&sort=-created_at&card_segment=attent; 189 /customers/segments |
| Masters · repeat | 6126 | 4 | 10.1 | 0.0 | 10431 | 5155 | 5629 /customers?page_size=24&sort=-created_at&card_segment=attent; 3509 /customers/segments; 2467 /customers?page_size=1&with_total=true |
| Reports · repeat | 8738 | 2 | 1.3 | 0.0 | 969 | 737 | 861 /auth/me; 265 /notifications/unread-count |
| A v3 report (collections) · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 23521 | 7 | 409.2 | 0.0 | 14447 | 4723 | 6358 /universal/run; 4509 /reports/v3/collections?page_size=500; 4426 /reports/presets?report_key=collections |
| Home (again) · repeat | 3720 | 3 | 30.6 | 0.0 | 3641 | 2835 | 3058 /home/bundle?period=month; 621 /bookings/agreement-desk/list?counts_only=true; 561 /notifications/unread-count |
