
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4705 | 2 | 1.8 | 683.1 | 414 | 391 | 1004 /health; 201 /auth/login-options |
| Home (after sign-in) | 6897 | 7 | 59.4 | 500.9 | 11490 | 2923 | 3288 /catalogues; 2847 /home/bundle?period=month; 2365 /auth/login |
| Bookings · first | 2102 | 2 | 9.9 | 108.3 | 1101 | 551 | 986 /projects?page_size=100&with_total=false; 650 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7301 | 1 | 0.8 | 1204.1 | 182 | 182 | 366 /bookings/401/bundle |
| Customers · first | 6079 | 4 | 10.1 | 26.3 | 10858 | 5100 | 5669 /customers?page_size=24&sort=-created_at&card_segment=attent; 4000 /customers/segments; 2695 /customers?page_size=1&with_total=true |
| Masters · first | 218 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4192 | 2 | 3.2 | 52.0 | 642 | 366 | 459 /notifications/unread-count; 417 /auth/me |
| A v3 report (collections) · first | 813 | 1 | 0.3 | 79.7 | 0 | 0 | 186 /reports/v3/collections?page_size=500 |
| Universal · first | 10296 | 5 | 387.0 | 82.2 | 10967 | 6203 | 7977 /universal/run; 2231 /reports/v3/collections?page_size=500; 1506 /universal/meta |
| Home (again) · first | 3708 | 2 | 29.6 | 0.0 | 3418 | 2393 | 3188 /home/bundle?period=month; 1516 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2988 | 3 | 7.5 | 0.0 | 2305 | 1097 | 1896 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1799 /projects?page_size=100&with_total=false; 299 /auth/me |
| A booking · repeat | 1206 | 2 | 1.5 | 0.0 | 802 | 592 | 724 /notifications/unread-count; 634 /bookings/401/bundle |
| Customers · repeat | 260 | 4 | 1.4 | 0.0 | 0 | 0 | 179 /customers?page_size=24&sort=-created_at&card_segment=attent; 171 /customers/segments; 166 /customers?page_size=1&with_total=true |
| Masters · repeat | 4730 | 4 | 10.1 | 0.0 | 8034 | 4079 | 4210 /customers?page_size=24&sort=-created_at&card_segment=attent; 2141 /customers/segments; 1501 /customers?page_size=1&with_total=true |
| Reports · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 63 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 18225 | 8 | 141.2 | 0.0 | 13079 | 5228 | 6010 /catalogues; 3965 /reports/v3/collections?page_size=500; 3868 /reports/presets?report_key=collections |
| Home (again) · repeat | 4904 | 2 | 29.9 | 0.0 | 6234 | 3806 | 4209 /home/bundle?period=month; 2507 /bookings/agreement-desk/list?counts_only=true |
