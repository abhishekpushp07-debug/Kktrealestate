
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6932 | 2 | 1.8 | 989.0 | 1216 | 945 | 2184 /auth/login-options; 495 /health |
| Home (after sign-in) | 9620 | 10 | 60.2 | 181.2 | 23836 | 7093 | 7283 /home/bundle?period=month; 5807 /bootstrap; 3253 /catalogues |
| Bookings · first | 3042 | 2 | 9.8 | 107.8 | 2392 | 1308 | 1403 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1258 /projects?page_size=100&with_total=false |
| A booking · first | 7155 | 1 | 0.8 | 1203.9 | 124 | 124 | 310 /bookings/401/bundle |
| Customers · first | 5515 | 4 | 10.1 | 25.8 | 11147 | 4593 | 4989 /customers?page_size=24&sort=-created_at&card_segment=attent; 3812 /customers/segments; 2873 /customers?page_size=1&with_total=true |
| Masters · first | 283 | 1 | 0.3 | 5.5 | 0 | 0 | 165 /auth/me |
| Reports · first | 7241 | 3 | 3.5 | 51.3 | 807 | 431 | 573 /auth/me; 519 /notifications/unread-count; 500 /notifications/unread-count |
| A v3 report (collections) · first | 3146 | 1 | 116.0 | 79.2 | 1800 | 1800 | 2450 /reports/v3/collections?page_size=500 |
| Universal · first | 7192 | 1 | 0.7 | 0.0 | 914 | 914 | 5976 /reports/presets?report_key=collections |
| Home (again) · first | 8395 | 4 | 30.8 | 0.0 | 6725 | 3922 | 4374 /home/bundle?period=month; 1760 /bookings/agreement-desk/list?counts_only=true; 1071 /catalogues |
| Bookings · repeat | 4777 | 3 | 7.5 | 0.0 | 3574 | 1810 | 2080 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1599 /projects?page_size=100&with_total=false; 761 /notifications/unread-count |
| A booking · repeat | 1919 | 1 | 0.8 | 0.0 | 1222 | 1222 | 1841 /bookings/401/bundle |
| Customers · repeat | 302 | 4 | 1.4 | 0.0 | 0 | 0 | 179 /customers?page_size=24&sort=-created_at&card_segment=attent; 172 /customers/segments; 165 /customers?page_size=1&with_total=true |
| Masters · repeat | 4105 | 4 | 10.1 | 0.0 | 7553 | 3431 | 3500 /customers?page_size=24&sort=-created_at&card_segment=attent; 2509 /customers/segments; 1465 /customers?page_size=1&with_total=true |
| Reports · repeat | 9608 | 3 | 3.7 | 0.0 | 5233 | 2464 | 3099 /reports/data-quality; 1969 /reports/activity?from_date=2026-04-01&to_date=2026-11-26; 1318 /auth/me |
| A v3 report (collections) · repeat | 51 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 6331 | 4 | 5.1 | 82.2 | 3850 | 1467 | 2314 /catalogues; 1598 /universal/meta; 1123 /notifications/unread-count |
| Home (again) · repeat | 4075 | 2 | 29.5 | 0.0 | 3336 | 1714 | 2777 /home/bundle?period=month; 2028 /bookings/agreement-desk/list?counts_only=true |
