
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6313 | 2 | 1.8 | 989.0 | 611 | 333 | 1182 /auth/login-options; 875 /health |
| Home (after sign-in) | 10772 | 8 | 59.7 | 307.4 | 9959 | 2675 | 5066 /home/bundle?period=month; 2921 /catalogues; 2385 /home/bundle?period=month |
| Bookings · first | 3026 | 2 | 9.9 | 107.8 | 2262 | 1134 | 1848 /projects?page_size=100&with_total=false; 1325 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7012 | 1 | 0.8 | 1203.9 | 65 | 65 | 214 /bookings/401/bundle |
| Customers · first | 4198 | 4 | 10.1 | 25.8 | 6087 | 3221 | 3653 /customers?page_size=24&sort=-created_at&card_segment=attent; 1887 /customers/segments; 1386 /customers?page_size=1&with_total=true |
| Masters · first | 2613 | 2 | 3.2 | 5.5 | 742 | 532 | 599 /notifications/unread-count; 330 /auth/me |
| Reports · first | 491 | 0 | 0.0 | 51.3 | 0 | 0 |  |
| A v3 report (collections) · first | 3484 | 1 | 115.5 | 79.2 | 2017 | 2017 | 2798 /reports/v3/collections?page_size=500 |
| Universal · first | 10783 | 1 | 0.7 | 0.0 | 665 | 665 | 5921 /reports/presets?report_key=collections |
| Home (again) · first | 5000 | 6 | 31.8 | 82.2 | 7998 | 3908 | 4190 /home/bundle?period=month; 1594 /bookings/agreement-desk/list?counts_only=true; 1169 /auth/me |
| Bookings · repeat | 1085 | 2 | 6.8 | 0.0 | 1112 | 556 | 661 /projects?page_size=100&with_total=false; 594 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 2522 | 1 | 0.8 | 0.0 | 1850 | 1850 | 2429 /bookings/401/bundle |
| Customers · repeat | 3123 | 4 | 4.0 | 0.0 | 5767 | 2857 | 2995 /customers?page_size=24&sort=-created_at&card_segment=attent; 1818 /customers/segments; 991 /customers?page_size=1&with_total=true |
| Masters · repeat | 58 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7735 | 1 | 1.3 | 0.0 | 7419 | 7419 | 7639 /universal/hub-figures |
| A v3 report (collections) · repeat | 8316 | 3 | 116.8 | 0.0 | 3404 | 2278 | 7425 /auth/me; 4911 /reports/v3/collections?page_size=500; 4873 /reports/presets?report_key=collections |
| Universal · repeat | 9549 | 1 | 0.7 | 0.0 | 680 | 680 | 2351 /notifications/unread-count |
| Home (again) · repeat | 10120 | 6 | 55.7 | 0.0 | 10383 | 5440 | 5754 /home/bundle?period=month; 3228 /catalogues; 1089 /bookings/agreement-desk/list?counts_only=true |
