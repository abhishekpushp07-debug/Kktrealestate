
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6621 | 2 | 1.8 | 989.0 | 1032 | 849 | 1713 /auth/login-options; 590 /health |
| Home (after sign-in) | 10294 | 7 | 59.2 | 181.7 | 19096 | 6206 | 7123 /home/bundle?period=month; 4266 /catalogues; 3145 /bootstrap |
| Bookings · first | 2795 | 2 | 9.8 | 107.8 | 2043 | 1054 | 1284 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1273 /projects?page_size=100&with_total=false |
| A booking · first | 7811 | 1 | 0.8 | 1203.9 | 784 | 784 | 940 /bookings/401/bundle |
| Customers · first | 4515 | 4 | 10.1 | 25.8 | 11139 | 3895 | 4036 /customers?page_size=24&sort=-created_at&card_segment=attent; 3324 /customers/segments; 2902 /customers?page_size=1&with_total=true |
| Masters · first | 1779 | 1 | 2.5 | 5.5 | 692 | 692 | 768 /auth/me |
| Reports · first | 7317 | 3 | 2.8 | 51.3 | 10724 | 6603 | 6706 /universal/hub-figures; 3783 /reports/v3; 613 /notifications/unread-count |
| A v3 report (collections) · first | 893 | 1 | 0.3 | 79.2 | 0 | 0 | 218 /reports/v3/collections?page_size=500 |
| Universal · first | 7788 | 5 | 407.7 | 82.2 | 11046 | 4417 | 5886 /universal/run; 4900 /catalogues; 1868 /reports/v3/collections?page_size=500 |
| Home (again) · first | 6293 | 4 | 31.1 | 0.0 | 6385 | 4812 | 5145 /home/bundle?period=month; 1247 /bookings/agreement-desk/list?counts_only=true; 468 /notifications/unread-count |
| Bookings · repeat | 1309 | 2 | 9.8 | 0.0 | 1290 | 696 | 798 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 791 /projects?page_size=100&with_total=false |
| A booking · repeat | 810 | 1 | 0.8 | 0.0 | 517 | 517 | 635 /bookings/401/bundle |
| Customers · repeat | 6389 | 4 | 9.3 | 0.0 | 13395 | 5989 | 6244 /customers?page_size=24&sort=-created_at&card_segment=attent; 3935 /customers/segments; 3508 /customers?page_size=1&with_total=true |
| Masters · repeat | 39 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 10818 | 3 | 3.7 | 0.0 | 7223 | 4564 | 4753 /reports/data-quality; 1669 /auth/me; 1395 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 1281 | 1 | 0.7 | 0.0 | 653 | 653 | 982 /notifications/unread-count |
| Universal · repeat | 119 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 12329 | 5 | 168.0 | 0.0 | 12510 | 5155 | 5981 /reports/v3/collections?page_size=500; 5907 /reports/presets?report_key=collections; 5399 /home/bundle?period=month |
