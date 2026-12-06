
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4794 | 2 | 1.4 | 683.1 | 297 | 297 | 777 /health; 198 /auth/login-options |
| Home (after sign-in) | 9213 | 11 | 60.5 | 500.9 | 10251 | 3098 | 3333 /catalogues; 2710 /auth/login; 1987 /home/bundle?period=month |
| Bookings · first | 2728 | 2 | 9.8 | 108.3 | 2520 | 1301 | 1426 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1370 /projects?page_size=100&with_total=false |
| A booking · first | 8332 | 1 | 0.8 | 1204.1 | 989 | 989 | 1525 /bookings/401/bundle |
| Customers · first | 8269 | 5 | 12.5 | 26.3 | 14586 | 7602 | 7801 /customers?page_size=24&sort=-created_at&card_segment=attent; 3137 /customers/segments; 3117 /customers?page_size=1&with_total=true |
| Masters · first | 1104 | 1 | 0.6 | 5.5 | 355 | 355 | 377 /notifications/unread-count |
| Reports · first | 8384 | 1 | 1.3 | 52.0 | 7486 | 7486 | 7720 /universal/hub-figures |
| A v3 report (collections) · first | 4722 | 1 | 115.8 | 79.7 | 2860 | 2860 | 4085 /reports/v3/collections?page_size=500 |
| Universal · first | 8591 | 1 | 0.7 | 0.0 | 200 | 200 | 4941 /reports/presets?report_key=collections |
| Home (again) · first | 6795 | 6 | 54.6 | 82.2 | 7071 | 4557 | 4942 /home/bundle?period=month; 1230 /bookings/agreement-desk/list?counts_only=true; 1046 /catalogues |
| Bookings · repeat | 3387 | 2 | 9.9 | 0.0 | 4754 | 2426 | 2970 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2895 /projects?page_size=100&with_total=false |
| A booking · repeat | 298 | 1 | 0.8 | 0.0 | 160 | 160 | 182 /bookings/401/bundle |
| Customers · repeat | 267 | 4 | 1.4 | 0.0 | 0 | 0 | 182 /customers?page_size=24&sort=-created_at&card_segment=attent; 180 /customers/segments; 178 /customers?page_size=1&with_total=true |
| Masters · repeat | 5913 | 4 | 10.1 | 0.0 | 9412 | 5161 | 5406 /customers?page_size=24&sort=-created_at&card_segment=attent; 2852 /customers/segments; 1313 /customers?page_size=1&with_total=true |
| Reports · repeat | 9219 | 2 | 1.3 | 0.0 | 1176 | 881 | 1114 /auth/me; 325 /notifications/unread-count |
| A v3 report (collections) · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 24875 | 7 | 409.2 | 0.0 | 13828 | 5840 | 7394 /universal/run; 5282 /reports/v3/collections?page_size=500; 4552 /reports/presets?report_key=collections |
| Home (again) · repeat | 4584 | 3 | 30.6 | 0.0 | 4891 | 3943 | 4209 /home/bundle?period=month; 797 /bookings/agreement-desk/list?counts_only=true; 540 /notifications/unread-count |
