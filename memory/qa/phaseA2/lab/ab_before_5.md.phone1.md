
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4796 | 2 | 1.8 | 683.1 | 461 | 350 | 544 /health; 258 /auth/login-options |
| Home (after sign-in) | 7213 | 7 | 59.1 | 500.9 | 12354 | 3687 | 4173 /home/bundle?period=month; 3695 /catalogues; 2351 /bootstrap |
| Bookings · first | 997 | 2 | 0.7 | 102.0 | 0 | 0 | 193 /projects?page_size=100&with_total=false; 162 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7212 | 3 | 10.6 | 1204.1 | 3988 | 1966 | 2569 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2451 /projects?page_size=100&with_total=false; 378 /bookings/401/bundle |
| Customers · first | 4459 | 4 | 10.1 | 26.3 | 6756 | 3529 | 4011 /customers?page_size=24&sort=-created_at&card_segment=attent; 2219 /customers/segments; 1069 /customers?page_size=1&with_total=true |
| Masters · first | 262 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 9036 | 3 | 3.5 | 52.0 | 964 | 742 | 1123 /notifications/unread-count; 659 /auth/me; 197 /notifications/unread-count |
| A v3 report (collections) · first | 3036 | 1 | 115.9 | 79.7 | 1721 | 1721 | 2428 /reports/v3/collections?page_size=500 |
| Universal · first | 9023 | 1 | 0.7 | 0.0 | 1070 | 1070 | 5296 /reports/presets?report_key=collections |
| Home (again) · first | 9553 | 3 | 1.9 | 82.2 | 3275 | 1557 | 2230 /bookings/agreement-desk/list?counts_only=true; 1228 /catalogues; 1003 /auth/me |
| Bookings · repeat | 633 | 2 | 0.7 | 6.3 | 0 | 0 | 169 /projects?page_size=100&with_total=false; 163 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 2591 | 4 | 11.4 | 0.0 | 5286 | 1873 | 2098 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2069 /projects?page_size=100&with_total=false; 1159 /bookings/401/bundle |
| Customers · repeat | 5582 | 4 | 9.3 | 0.0 | 10966 | 5359 | 5493 /customers?page_size=24&sort=-created_at&card_segment=attent; 2845 /customers/segments; 2454 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7817 | 1 | 1.3 | 0.0 | 7442 | 7442 | 7742 /universal/hub-figures |
| A v3 report (collections) · repeat | 85 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5956 | 2 | 116.6 | 0.0 | 1762 | 1226 | 4960 /reports/v3/collections?page_size=500; 4936 /reports/presets?report_key=collections |
| Home (again) · repeat | 12512 | 5 | 52.8 | 0.0 | 6406 | 3062 | 7547 /auth/me; 3273 /home/bundle?period=month; 1379 /bookings/agreement-desk/list?counts_only=true |
