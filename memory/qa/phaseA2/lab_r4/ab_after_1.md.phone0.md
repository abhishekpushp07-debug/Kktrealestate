
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4814 | 2 | 1.8 | 809.5 | 758 | 635 | 851 /health; 200 /auth/login-options |
| Home (after sign-in) | 8446 | 7 | 59.3 | 500.9 | 12742 | 4299 | 4760 /catalogues; 2903 /auth/login; 2615 /home/bundle?period=month |
| Bookings · first | 5358 | 2 | 9.8 | 108.3 | 6062 | 3144 | 3906 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 3801 /projects?page_size=100&with_total=false |
| A booking · first | 7493 | 1 | 0.8 | 1204.1 | 315 | 315 | 605 /bookings/401/bundle |
| Customers · first | 8492 | 6 | 13.2 | 26.3 | 16451 | 6719 | 7676 /customers?page_size=24&sort=-created_at&card_segment=attent; 5233 /customers/segments; 4738 /customers?page_size=1&with_total=true |
| Masters · first | 216 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6634 | 1 | 1.3 | 52.0 | 6031 | 6031 | 6058 /universal/hub-figures |
| A v3 report (collections) · first | 3495 | 1 | 115.9 | 79.7 | 2195 | 2195 | 2877 /reports/v3/collections?page_size=500 |
| Universal · first | 8095 | 1 | 0.7 | 0.0 | 116 | 116 | 4589 /reports/presets?report_key=collections |
| Home (again) · first | 5331 | 4 | 23.7 | 82.2 | 5226 | 3118 | 3644 /catalogues; 1354 /bookings/agreement-desk/list?counts_only=true; 726 /notifications/unread-count |
| Bookings · repeat | 2296 | 2 | 9.8 | 0.0 | 3088 | 1899 | 1960 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1342 /projects?page_size=100&with_total=false |
| A booking · repeat | 1684 | 1 | 0.8 | 0.0 | 1210 | 1210 | 1574 /bookings/401/bundle |
| Customers · repeat | 7104 | 4 | 9.3 | 0.0 | 15217 | 6709 | 6999 /customers?page_size=24&sort=-created_at&card_segment=attent; 4606 /customers/segments; 3595 /customers?page_size=1&with_total=true |
| Masters · repeat | 32 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6299 | 3 | 3.5 | 0.0 | 2220 | 1184 | 1529 /notifications/unread-count; 1272 /auth/me; 205 /auth/me |
| A v3 report (collections) · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5005 | 2 | 116.6 | 0.0 | 1184 | 874 | 4273 /reports/v3/collections?page_size=500; 4216 /reports/presets?report_key=collections |
| Home (again) · repeat | 10178 | 5 | 52.8 | 0.0 | 2358 | 1012 | 1344 /home/bundle?period=month; 678 /bookings/agreement-desk/list?counts_only=true; 627 /catalogues |
