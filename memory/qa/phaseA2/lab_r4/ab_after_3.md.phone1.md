
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 9527 | 2 | 1.8 | 1266.0 | 1399 | 711 | 1098 /auth/login-options; 929 /health |
| Home (after sign-in) | 4036 | 7 | 59.6 | 45.7 | 5820 | 2008 | 2195 /home/bundle?period=month; 1219 /bootstrap; 1178 /auth/login |
| Bookings · first | 3518 | 2 | 9.9 | 108.3 | 3525 | 1957 | 2030 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1931 /projects?page_size=100&with_total=false |
| A booking · first | 7581 | 1 | 0.8 | 1204.1 | 574 | 574 | 668 /bookings/401/bundle |
| Customers · first | 7537 | 4 | 10.1 | 26.3 | 14697 | 6748 | 7105 /customers?page_size=24&sort=-created_at&card_segment=attent; 4136 /customers/segments; 3642 /customers?page_size=1&with_total=true |
| Masters · first | 246 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 2258 | 2 | 3.1 | 52.0 | 1179 | 806 | 1324 /auth/me; 488 /notifications/unread-count |
| A v3 report (collections) · first | 3669 | 1 | 115.8 | 79.7 | 2187 | 2187 | 2988 /reports/v3/collections?page_size=500 |
| Universal · first | 18869 | 6 | 6.4 | 82.2 | 5839 | 1552 | 4568 /reports/presets?report_key=collections; 2042 /auth/me; 1814 /notifications/unread-count |
| Home (again) · first | 3783 | 2 | 29.8 | 0.0 | 4678 | 3053 | 3495 /home/bundle?period=month; 2068 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2877 | 2 | 6.9 | 0.0 | 4360 | 2298 | 2584 /projects?page_size=100&with_total=false; 2574 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 741 | 1 | 0.8 | 0.0 | 572 | 572 | 655 /bookings/401/bundle |
| Customers · repeat | 6937 | 4 | 9.3 | 0.0 | 14167 | 6259 | 6834 /customers?page_size=24&sort=-created_at&card_segment=attent; 4375 /customers/segments; 3733 /customers?page_size=1&with_total=true |
| Masters · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6899 | 2 | 1.3 | 0.0 | 959 | 527 | 900 /notifications/unread-count; 489 /auth/me |
| A v3 report (collections) · repeat | 77 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5439 | 2 | 0.7 | 0.0 | 0 | 0 | 4617 /reports/v3/collections?page_size=500; 4578 /reports/presets?report_key=collections |
| Home (again) · repeat | 11698 | 7 | 140.7 | 0.0 | 13749 | 4707 | 4915 /catalogues; 3657 /reports/v3/collections?page_size=500; 2775 /bookings/agreement-desk/list?counts_only=true |
