
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4718 | 2 | 1.8 | 809.4 | 492 | 296 | 779 /health; 351 /auth/login-options |
| Home (after sign-in) | 7391 | 8 | 59.8 | 501.0 | 9008 | 3456 | 3956 /catalogues; 2679 /home/bundle?period=month; 1921 /auth/login |
| Bookings · first | 3305 | 2 | 9.9 | 108.3 | 3323 | 1704 | 1832 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1744 /projects?page_size=100&with_total=false |
| A booking · first | 7923 | 1 | 0.8 | 1204.1 | 533 | 533 | 971 /bookings/503/bundle |
| Customers · first | 6005 | 4 | 10.1 | 26.3 | 9808 | 4954 | 5610 /customers?page_size=24&sort=-created_at&card_segment=attent; 3224 /customers/segments; 2385 /customers?page_size=1&with_total=true |
| Masters · first | 3258 | 2 | 3.2 | 5.5 | 461 | 252 | 892 /notifications/unread-count; 296 /auth/me |
| Reports · first | 503 | 0 | 0.0 | 52.0 | 0 | 0 |  |
| A v3 report (collections) · first | 2466 | 1 | 116.0 | 79.7 | 1148 | 1148 | 1789 /reports/v3/collections?page_size=500 |
| Universal · first | 8723 | 1 | 0.3 | 0.0 | 0 | 0 | 5166 /reports/presets?report_key=collections |
| Home (again) · first | 4693 | 6 | 32.4 | 82.2 | 5066 | 3106 | 3408 /home/bundle?period=month; 1028 /bookings/agreement-desk/list?counts_only=true; 422 /catalogues |
| Bookings · repeat | 1414 | 2 | 9.9 | 0.0 | 1522 | 897 | 929 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 684 /projects?page_size=100&with_total=false |
| A booking · repeat | 278 | 1 | 0.8 | 0.0 | 109 | 109 | 195 /bookings/503/bundle |
| Customers · repeat | 4288 | 4 | 4.0 | 0.0 | 9813 | 3991 | 4183 /customers?page_size=24&sort=-created_at&card_segment=attent; 3093 /customers/segments; 2958 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 6358 | 1 | 1.3 | 0.0 | 6190 | 6190 | 6250 /universal/hub-figures |
| A v3 report (collections) · repeat | 33 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 21542 | 8 | 143.8 | 0.0 | 5193 | 2176 | 5137 /universal/run; 4432 /reports/v3/collections?page_size=500; 3675 /reports/presets?report_key=collections |
| Home (again) · repeat | 5529 | 2 | 29.6 | 0.0 | 5865 | 4588 | 5323 /home/bundle?period=month; 1718 /bookings/agreement-desk/list?counts_only=true |
