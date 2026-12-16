
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7516 | 2 | 1.8 | 989.0 | 1608 | 1423 | 2366 /auth/login-options; 488 /health |
| Home (after sign-in) | 4550 | 7 | 59.6 | 181.4 | 5501 | 1660 | 2000 /auth/login; 1874 /home/bundle?period=month; 1209 /catalogues |
| Bookings · first | 4125 | 2 | 9.9 | 107.8 | 4238 | 2119 | 2514 /projects?page_size=100&with_total=false; 2508 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7394 | 1 | 0.8 | 1203.9 | 102 | 102 | 185 /bookings/401/bundle |
| Customers · first | 3583 | 4 | 10.1 | 25.8 | 4802 | 2767 | 2904 /customers?page_size=24&sort=-created_at&card_segment=attent; 1717 /customers/segments; 1199 /customers?page_size=1&with_total=true |
| Masters · first | 221 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6970 | 3 | 4.5 | 51.3 | 6572 | 6135 | 6271 /universal/hub-figures; 414 /notifications/unread-count; 321 /auth/me |
| A v3 report (collections) · first | 3408 | 1 | 115.5 | 79.2 | 1557 | 1557 | 2401 /reports/v3/collections?page_size=500 |
| Universal · first | 0 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · first | 5092 | 3 | 1.0 | 82.2 | 0 | 0 | 204 /home/bundle?period=month; 201 /bookings/agreement-desk/list?counts_only=true; 198 /catalogues |
| Bookings · repeat | 5577 | 7 | 60.0 | 0.0 | 9896 | 4522 | 4784 /home/bundle?period=month; 1601 /projects?page_size=100&with_total=false; 1596 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 772 | 1 | 0.8 | 0.0 | 409 | 409 | 595 /bookings/401/bundle |
| Customers · repeat | 2998 | 4 | 4.0 | 0.0 | 3884 | 2727 | 2793 /customers?page_size=24&sort=-created_at&card_segment=attent; 922 /customers/segments; 300 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7689 | 3 | 4.3 | 0.0 | 8752 | 7195 | 7279 /universal/hub-figures; 865 /reports/data-quality; 802 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 107 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 99 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 10610 | 7 | 169.0 | 0.0 | 5992 | 1984 | 6859 /reports/v3/collections?page_size=500; 6798 /reports/presets?report_key=collections; 1593 /home/bundle?period=month |
