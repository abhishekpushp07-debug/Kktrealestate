
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4703 | 2 | 1.8 | 809.4 | 489 | 436 | 899 /health; 202 /auth/login-options |
| Home (after sign-in) | 8178 | 7 | 59.3 | 500.8 | 16089 | 4318 | 4616 /catalogues; 4495 /home/bundle?period=month; 2898 /bootstrap |
| Bookings · first | 4083 | 2 | 9.9 | 108.3 | 4279 | 2279 | 2647 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2401 /projects?page_size=100&with_total=false |
| A booking · first | 7891 | 1 | 0.8 | 1204.1 | 749 | 749 | 1134 /bookings/401/bundle |
| Customers · first | 850 | 4 | 1.4 | 26.3 | 0 | 0 | 393 /customers?page_size=24&sort=-created_at&card_segment=attent; 331 /customers/segments; 264 /customers?page_size=1&with_total=true |
| Masters · first | 1687 | 4 | 10.0 | 5.5 | 1738 | 1140 | 1197 /customers?page_size=24&sort=-created_at&card_segment=attent; 553 /customers/segments; 178 /customers?page_size=1&with_total=true |
| Reports · first | 5065 | 2 | 3.1 | 52.0 | 1124 | 893 | 1306 /auth/me; 542 /notifications/unread-count |
| A v3 report (collections) · first | 4264 | 1 | 115.6 | 79.7 | 2499 | 2499 | 3559 /reports/v3/collections?page_size=500 |
| Universal · first | 5934 | 1 | 0.7 | 0.0 | 526 | 526 | 5226 /reports/presets?report_key=collections |
| Home (again) · first | 9763 | 4 | 51.9 | 0.0 | 9797 | 4579 | 5085 /home/bundle?period=month; 3998 /catalogues; 1845 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2002 | 3 | 7.5 | 0.0 | 3422 | 1494 | 1573 /projects?page_size=100&with_total=false; 1537 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 682 /notifications/unread-count |
| A booking · repeat | 1151 | 1 | 0.8 | 0.0 | 555 | 555 | 1047 /bookings/401/bundle |
| Customers · repeat | 5117 | 3 | 3.3 | 0.0 | 9316 | 4821 | 5002 /customers/segments; 4019 /customers?page_size=1&with_total=true; 1311 /customers/rm-options |
| Masters · repeat | 79 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7112 | 1 | 1.3 | 0.0 | 6937 | 6937 | 7029 /universal/hub-figures |
| A v3 report (collections) · repeat | 82 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 20989 | 6 | 142.4 | 82.2 | 5828 | 1959 | 5448 /reports/v3/collections?page_size=500; 4539 /reports/presets?report_key=collections; 3040 /catalogues |
| Home (again) · repeat | 916 | 2 | 0.7 | 0.0 | 0 | 0 | 190 /home/bundle?period=month; 185 /bookings/agreement-desk/list?counts_only=true |
