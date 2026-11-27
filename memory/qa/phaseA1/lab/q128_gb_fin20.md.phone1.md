
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4826 | 2 | 1.4 | 809.4 | 206 | 206 | 804 /health; 175 /auth/login-options |
| Home (after sign-in) | 7964 | 8 | 60.0 | 500.7 | 10954 | 4584 | 5088 /home/bundle?period=month; 2201 /auth/login; 2148 /catalogues |
| Bookings · first | 2356 | 2 | 9.8 | 108.3 | 1467 | 748 | 873 /projects?page_size=100&with_total=false; 866 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 8437 | 1 | 0.8 | 1204.1 | 1011 | 1011 | 1691 /bookings/401/bundle |
| Customers · first | 7213 | 5 | 10.4 | 26.3 | 10746 | 4295 | 4404 /customers?page_size=24&sort=-created_at&card_segment=attent; 3578 /customers/segments; 3367 /customers?page_size=1&with_total=true |
| Masters · first | 2594 | 2 | 3.1 | 5.5 | 903 | 697 | 895 /notifications/unread-count; 246 /auth/me |
| Reports · first | 504 | 0 | 0.0 | 52.0 | 0 | 0 |  |
| A v3 report (collections) · first | 3464 | 1 | 115.7 | 79.7 | 1994 | 1994 | 2784 /reports/v3/collections?page_size=500 |
| Universal · first | 10259 | 1 | 0.7 | 0.0 | 623 | 623 | 5644 /reports/presets?report_key=collections |
| Home (again) · first | 3416 | 5 | 31.5 | 82.2 | 3721 | 1503 | 2122 /home/bundle?period=month; 1222 /bookings/agreement-desk/list?counts_only=true; 879 /notifications/unread-count |
| Bookings · repeat | 1286 | 2 | 9.8 | 0.0 | 1086 | 543 | 847 /projects?page_size=100&with_total=false; 842 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 941 | 1 | 0.8 | 0.0 | 489 | 489 | 828 /bookings/401/bundle |
| Customers · repeat | 4131 | 4 | 4.0 | 0.0 | 8603 | 3697 | 4051 /customers?page_size=24&sort=-created_at&card_segment=attent; 2737 /customers/segments; 2204 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7465 | 1 | 1.3 | 0.0 | 7136 | 7136 | 7377 /universal/hub-figures |
| A v3 report (collections) · repeat | 32 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4834 | 2 | 116.5 | 0.0 | 70 | 58 | 4026 /reports/v3/collections?page_size=500; 3997 /reports/presets?report_key=collections |
| Home (again) · repeat | 7155 | 5 | 31.5 | 0.0 | 404 | 189 | 5347 /auth/me; 548 /notifications/unread-count; 335 /home/bundle?period=month |
