
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4860 | 2 | 1.8 | 809.5 | 909 | 497 | 685 /health; 556 /auth/login-options |
| Home (after sign-in) | 6275 | 7 | 59.5 | 500.9 | 12017 | 2676 | 3239 /home/bundle?period=month; 2993 /bootstrap; 2917 /catalogues |
| Bookings · first | 2485 | 2 | 9.9 | 108.3 | 1843 | 931 | 1073 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1068 /projects?page_size=100&with_total=false |
| A booking · first | 7220 | 1 | 0.8 | 1204.1 | 45 | 45 | 428 /bookings/401/bundle |
| Customers · first | 6133 | 4 | 10.1 | 26.3 | 11784 | 5576 | 5655 /customers?page_size=24&sort=-created_at&card_segment=attent; 3411 /customers/segments; 2781 /customers?page_size=1&with_total=true |
| Masters · first | 228 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4786 | 2 | 3.1 | 52.0 | 1260 | 1006 | 1113 /auth/me; 798 /notifications/unread-count |
| A v3 report (collections) · first | 2258 | 1 | 115.9 | 79.7 | 694 | 694 | 1505 /reports/v3/collections?page_size=500 |
| Universal · first | 5691 | 1 | 0.7 | 0.0 | 69 | 69 | 4970 /reports/presets?report_key=collections |
| Home (again) · first | 11124 | 7 | 31.7 | 82.2 | 7520 | 6011 | 6518 /home/bundle?period=month; 1409 /bookings/agreement-desk/list?counts_only=true; 297 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 1458 | 3 | 10.2 | 0.0 | 1385 | 698 | 995 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 787 /projects?page_size=100&with_total=false; 157 /notifications/unread-count |
| A booking · repeat | 2694 | 3 | 1.8 | 0.0 | 473 | 260 | 449 /notifications/unread-count; 420 /bookings/401/bundle; 167 /bookings/401/bundle |
| Customers · repeat | 4893 | 4 | 4.0 | 0.0 | 10425 | 4625 | 4773 /customers?page_size=24&sort=-created_at&card_segment=attent; 2716 /customers/segments; 2457 /customers?page_size=1&with_total=true |
| Masters · repeat | 32 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 5708 | 1 | 1.3 | 0.0 | 5569 | 5569 | 5624 /universal/hub-figures |
| A v3 report (collections) · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 22571 | 8 | 410.2 | 0.0 | 11995 | 4684 | 6201 /universal/run; 4684 /reports/v3/collections?page_size=500; 4584 /reports/presets?report_key=collections |
| Home (again) · repeat | 3559 | 2 | 29.7 | 0.0 | 3890 | 2650 | 2922 /home/bundle?period=month; 1343 /bookings/agreement-desk/list?counts_only=true |
