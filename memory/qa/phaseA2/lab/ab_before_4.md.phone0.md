
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4879 | 2 | 1.8 | 809.4 | 143 | 74 | 664 /health; 193 /auth/login-options |
| Home (after sign-in) | 8976 | 7 | 59.5 | 500.7 | 15824 | 4407 | 4764 /home/bundle?period=month; 3541 /auth/login; 3447 /catalogues |
| Bookings · first | 4054 | 2 | 9.9 | 108.3 | 3683 | 1883 | 2659 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2613 /projects?page_size=100&with_total=false |
| A booking · first | 7914 | 1 | 0.8 | 1204.1 | 486 | 486 | 1045 /bookings/401/bundle |
| Customers · first | 5782 | 4 | 10.1 | 26.3 | 13066 | 5172 | 5308 /customers?page_size=24&sort=-created_at&card_segment=attent; 4178 /customers/segments; 2745 /customers?page_size=1&with_total=true |
| Masters · first | 3579 | 2 | 3.1 | 5.5 | 1547 | 787 | 961 /notifications/unread-count; 951 /auth/me |
| Reports · first | 490 | 0 | 0.0 | 52.0 | 0 | 0 |  |
| A v3 report (collections) · first | 4397 | 1 | 115.7 | 79.7 | 2820 | 2820 | 3771 /reports/v3/collections?page_size=500 |
| Universal · first | 11155 | 1 | 0.7 | 0.0 | 216 | 216 | 6695 /reports/presets?report_key=collections |
| Home (again) · first | 6830 | 5 | 52.5 | 82.2 | 8131 | 4192 | 4819 /home/bundle?period=month; 1512 /catalogues; 1442 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 932 | 2 | 9.9 | 0.0 | 751 | 409 | 447 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 408 /projects?page_size=100&with_total=false |
| A booking · repeat | 263 | 1 | 0.8 | 0.0 | 79 | 79 | 181 /bookings/401/bundle |
| Customers · repeat | 245 | 4 | 1.4 | 0.0 | 0 | 0 | 177 /customers?page_size=24&sort=-created_at&card_segment=attent; 170 /customers/segments; 163 /customers?page_size=1&with_total=true |
| Masters · repeat | 5074 | 4 | 10.1 | 0.0 | 8359 | 4441 | 4548 /customers?page_size=24&sort=-created_at&card_segment=attent; 2696 /customers/segments; 1262 /customers?page_size=1&with_total=true |
| Reports · repeat | 7503 | 2 | 2.0 | 0.0 | 5867 | 5218 | 5236 /universal/hub-figures; 1024 /auth/me |
| A v3 report (collections) · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 6008 | 3 | 116.9 | 0.0 | 3892 | 2672 | 5033 /reports/v3/collections?page_size=500; 4173 /reports/presets?report_key=collections; 920 /notifications/unread-count |
| Home (again) · repeat | 1698 | 5 | 4.8 | 0.0 | 571 | 390 | 884 /universal/meta; 641 /universal/views; 367 /home/bundle?period=month |
