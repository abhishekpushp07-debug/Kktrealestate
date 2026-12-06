
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4725 | 2 | 1.8 | 809.5 | 428 | 301 | 787 /health; 257 /auth/login-options |
| Home (after sign-in) | 7249 | 7 | 59.2 | 500.8 | 7427 | 3104 | 3684 /catalogues; 1902 /auth/login; 1446 /bootstrap |
| Bookings · first | 3392 | 2 | 9.9 | 108.3 | 3707 | 1871 | 2392 /projects?page_size=100&with_total=false; 1943 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7978 | 1 | 0.8 | 1204.1 | 622 | 622 | 1082 /bookings/503/bundle |
| Customers · first | 5724 | 4 | 10.1 | 26.3 | 9271 | 4666 | 5333 /customers?page_size=24&sort=-created_at&card_segment=attent; 3226 /customers/segments; 2371 /customers?page_size=1&with_total=true |
| Masters · first | 3569 | 2 | 3.1 | 5.5 | 491 | 282 | 882 /notifications/unread-count; 324 /auth/me |
| Reports · first | 523 | 0 | 0.0 | 52.0 | 0 | 0 |  |
| A v3 report (collections) · first | 2364 | 1 | 116.0 | 79.7 | 1055 | 1055 | 1698 /reports/v3/collections?page_size=500 |
| Universal · first | 5545 | 1 | 0.7 | 0.0 | 26 | 26 | 4964 /reports/presets?report_key=collections |
| Home (again) · first | 7803 | 5 | 31.7 | 82.2 | 5688 | 3524 | 3787 /home/bundle?period=month; 1000 /bookings/agreement-desk/list?counts_only=true; 801 /catalogues |
| Bookings · repeat | 1388 | 2 | 9.9 | 0.0 | 1607 | 805 | 973 /projects?page_size=100&with_total=false; 969 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 253 | 1 | 0.8 | 0.0 | 96 | 96 | 170 /bookings/503/bundle |
| Customers · repeat | 4410 | 4 | 4.0 | 0.0 | 9775 | 4094 | 4296 /customers?page_size=24&sort=-created_at&card_segment=attent; 3012 /customers/segments; 2522 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6229 | 1 | 1.3 | 0.0 | 6093 | 6093 | 6122 /universal/hub-figures |
| A v3 report (collections) · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4967 | 2 | 116.8 | 0.0 | 1384 | 907 | 4373 /reports/v3/collections?page_size=500; 4314 /reports/presets?report_key=collections |
| Home (again) · repeat | 12110 | 5 | 52.9 | 0.0 | 8656 | 3668 | 3996 /catalogues; 3348 /home/bundle?period=month; 2218 /bookings/agreement-desk/list?counts_only=true |
