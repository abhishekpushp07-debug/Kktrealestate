
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4782 | 2 | 1.8 | 683.1 | 643 | 530 | 651 /health; 403 /auth/login-options |
| Home (after sign-in) | 7388 | 7 | 59.1 | 500.8 | 12430 | 3530 | 3807 /home/bundle?period=month; 3687 /catalogues; 2872 /auth/login |
| Bookings · first | 1012 | 2 | 0.7 | 102.0 | 0 | 0 | 189 /projects?page_size=100&with_total=false; 186 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7218 | 3 | 10.6 | 1204.1 | 4084 | 1982 | 2604 /projects?page_size=100&with_total=false; 2591 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 393 /bookings/401/bundle |
| Customers · first | 4659 | 4 | 10.1 | 26.3 | 7492 | 3997 | 4259 /customers?page_size=24&sort=-created_at&card_segment=attent; 2263 /customers/segments; 1108 /customers?page_size=1&with_total=true |
| Masters · first | 262 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 8837 | 3 | 3.5 | 52.0 | 1433 | 857 | 1303 /auth/me; 967 /notifications/unread-count; 158 /notifications/unread-count |
| A v3 report (collections) · first | 3037 | 1 | 115.9 | 79.7 | 1716 | 1716 | 2431 /reports/v3/collections?page_size=500 |
| Universal · first | 6303 | 1 | 0.7 | 0.0 | 1070 | 1070 | 5554 /reports/presets?report_key=collections |
| Home (again) · first | 2279 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 615 | 3 | 1.0 | 0.0 | 0 | 0 | 178 /home/bundle?period=month; 163 /bookings/agreement-desk/list?counts_only=true; 158 /catalogues |
| A booking · repeat | 6481 | 5 | 52.6 | 0.0 | 8183 | 5493 | 5889 /home/bundle?period=month; 1798 /bookings/agreement-desk/list?counts_only=true; 1044 /catalogues |
| Customers · repeat | 304 | 4 | 1.4 | 0.0 | 0 | 0 | 208 /customers?page_size=24&sort=-created_at&card_segment=attent; 203 /customers/segments; 196 /customers?page_size=1&with_total=true |
| Masters · repeat | 6293 | 5 | 10.8 | 0.0 | 12861 | 5317 | 5706 /customers?page_size=24&sort=-created_at&card_segment=attent; 3318 /customers/segments; 2551 /customers?page_size=1&with_total=true |
| Reports · repeat | 7974 | 1 | 1.3 | 0.0 | 7646 | 7646 | 7897 /universal/hub-figures |
| A v3 report (collections) · repeat | 24 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 19205 | 7 | 143.3 | 88.5 | 11614 | 3761 | 4190 /catalogues; 3909 /reports/v3/collections?page_size=500; 3816 /reports/presets?report_key=collections |
| Home (again) · repeat | 1503 | 2 | 29.8 | 0.0 | 1389 | 729 | 957 /home/bundle?period=month; 701 /bookings/agreement-desk/list?counts_only=true |
