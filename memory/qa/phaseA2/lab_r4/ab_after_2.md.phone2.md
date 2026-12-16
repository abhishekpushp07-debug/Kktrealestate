
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4718 | 2 | 1.8 | 809.4 | 431 | 322 | 493 /health; 172 /auth/login-options |
| Home (after sign-in) | 6059 | 7 | 59.4 | 500.8 | 10480 | 2293 | 2955 /auth/login; 2507 /catalogues; 2411 /home/bundle?period=month |
| Bookings · first | 2438 | 2 | 9.8 | 108.3 | 2012 | 1009 | 1080 /projects?page_size=100&with_total=false; 1073 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 6973 | 1 | 0.8 | 1204.1 | 84 | 84 | 165 /bookings/401/bundle |
| Customers · first | 1290 | 4 | 1.4 | 26.3 | 0 | 0 | 875 /customers?page_size=24&sort=-created_at&card_segment=attent; 867 /customers/segments; 853 /customers?page_size=1&with_total=true |
| Masters · first | 4796 | 4 | 10.1 | 5.5 | 10337 | 4180 | 4308 /customers?page_size=24&sort=-created_at&card_segment=attent; 3605 /customers/segments; 2643 /customers?page_size=1&with_total=true |
| Reports · first | 4902 | 3 | 3.9 | 52.0 | 4826 | 4089 | 4207 /reports/v3; 1574 /notifications/unread-count; 493 /auth/me |
| A v3 report (collections) · first | 3232 | 1 | 116.1 | 79.7 | 1712 | 1712 | 2544 /reports/v3/collections?page_size=500 |
| Universal · first | 5895 | 1 | 0.7 | 0.0 | 906 | 906 | 4852 /reports/presets?report_key=collections |
| Home (again) · first | 5119 | 4 | 1.4 | 82.2 | 0 | 0 | 195 /home/bundle?period=month; 193 /bookings/agreement-desk/list?counts_only=true; 163 /catalogues |
| Bookings · repeat | 3198 | 7 | 64.3 | 0.0 | 9329 | 2659 | 3116 /home/bundle?period=month; 2465 /catalogues; 1637 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 2718 | 1 | 0.8 | 0.0 | 1998 | 1998 | 2621 /bookings/401/bundle |
| Customers · repeat | 3684 | 4 | 9.3 | 0.0 | 5180 | 3424 | 3575 /customers?page_size=24&sort=-created_at&card_segment=attent; 1084 /customers/segments; 649 /customers?page_size=1&with_total=true |
| Masters · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4336 | 2 | 0.7 | 0.0 | 0 | 0 | 3729 /reports/v3/collections?page_size=500; 3724 /reports/presets?report_key=collections |
| Home (again) · repeat | 8160 | 9 | 173.2 | 0.0 | 13499 | 3830 | 4200 /home/bundle?period=month; 2747 /catalogues; 2086 /universal/meta |
