
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4815 | 2 | 1.4 | 809.5 | 311 | 311 | 670 /health; 205 /auth/login-options |
| Home (after sign-in) | 3872 | 7 | 5.0 | 482.1 | 2203 | 2203 | 2892 /auth/login; 722 /settings/company; 649 /bootstrap |
| Bookings · first | 3958 | 8 | 66.1 | 114.6 | 10979 | 3095 | 3504 /catalogues; 2242 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2018 /projects?page_size=100&with_total=false |
| A booking · first | 6914 | 1 | 0.8 | 1204.1 | 22 | 22 | 162 /bookings/401/bundle |
| Customers · first | 7678 | 4 | 10.0 | 32.6 | 9666 | 6267 | 6491 /customers?page_size=24&sort=-created_at&card_segment=attent; 1998 /customers/segments; 1330 /customers?page_size=1&with_total=true |
| Masters · first | 233 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6784 | 2 | 3.1 | 52.0 | 1048 | 611 | 875 /auth/me; 613 /notifications/unread-count |
| A v3 report (collections) · first | 887 | 1 | 0.3 | 79.7 | 0 | 0 | 254 /reports/v3/collections?page_size=500 |
| Universal · first | 8605 | 5 | 292.3 | 88.5 | 9846 | 5541 | 7074 /universal/run; 3736 /catalogues; 795 /universal/meta |
| Home (again) · first | 5341 | 2 | 29.8 | 0.0 | 5757 | 4530 | 4860 /home/bundle?period=month; 1397 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 3809 | 3 | 10.5 | 0.0 | 3584 | 1732 | 2156 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2079 /projects?page_size=100&with_total=false; 278 /auth/me |
| A booking · repeat | 2410 | 2 | 1.4 | 0.0 | 1226 | 1067 | 1646 /bookings/401/bundle; 190 /notifications/unread-count |
| Customers · repeat | 5491 | 4 | 9.3 | 0.0 | 10226 | 5238 | 5397 /customers?page_size=24&sort=-created_at&card_segment=attent; 2503 /customers/segments; 2021 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 5402 | 1 | 1.3 | 0.0 | 5137 | 5137 | 5292 /universal/hub-figures |
| A v3 report (collections) · repeat | 2295 | 1 | 115.8 | 0.0 | 1506 | 1506 | 2186 /reports/v3/collections?page_size=500 |
| Universal · repeat | 5484 | 1 | 0.7 | 0.0 | 1250 | 1250 | 5109 /reports/presets?report_key=collections |
| Home (again) · repeat | 10989 | 6 | 25.0 | 0.0 | 14268 | 6917 | 7164 /catalogues; 3213 /bookings/agreement-desk/list?counts_only=true; 2998 /universal/meta |
