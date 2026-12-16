
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5363 | 2 | 1.8 | 810.8 | 961 | 509 | 902 /auth/login-options; 645 /health |
| Home (after sign-in) | 5493 | 7 | 59.0 | 45.7 | 7747 | 1688 | 2482 /auth/login; 2069 /catalogues; 1997 /home/bundle?period=month |
| Bookings · first | 2421 | 2 | 9.8 | 108.3 | 1628 | 879 | 990 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 985 /projects?page_size=100&with_total=false |
| A booking · first | 8206 | 1 | 0.8 | 1204.1 | 948 | 948 | 1239 /bookings/401/bundle |
| Customers · first | 6386 | 4 | 10.0 | 26.3 | 14888 | 5733 | 5894 /customers?page_size=24&sort=-created_at&card_segment=attent; 4662 /customers/segments; 4326 /customers?page_size=1&with_total=true |
| Masters · first | 291 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 4864 | 2 | 3.2 | 52.0 | 1786 | 1025 | 1180 /notifications/unread-count; 1125 /auth/me |
| A v3 report (collections) · first | 3022 | 1 | 115.7 | 79.7 | 1544 | 1544 | 2393 /reports/v3/collections?page_size=500 |
| Universal · first | 6573 | 1 | 0.7 | 0.0 | 605 | 605 | 5501 /reports/presets?report_key=collections |
| Home (again) · first | 13325 | 6 | 32.0 | 0.0 | 8338 | 5206 | 5500 /home/bundle?period=month; 1992 /bookings/agreement-desk/list?counts_only=true; 1476 /catalogues |
| Bookings · repeat | 3686 | 2 | 9.8 | 0.0 | 5926 | 3107 | 3338 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 3284 /projects?page_size=100&with_total=false |
| A booking · repeat | 1787 | 1 | 0.8 | 0.0 | 1118 | 1118 | 1666 /bookings/401/bundle |
| Customers · repeat | 4575 | 4 | 4.0 | 0.0 | 8232 | 4312 | 4398 /customers?page_size=24&sort=-created_at&card_segment=attent; 1784 /customers?page_size=1&with_total=true; 1680 /customers/segments |
| Masters · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3616 | 3 | 4.4 | 0.0 | 3852 | 2813 | 3234 /universal/hub-figures; 626 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 512 /reports/data-quality |
| A v3 report (collections) · repeat | 83 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 127 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 5803 | 7 | 169.1 | 0.0 | 1166 | 336 | 4236 /reports/v3/collections?page_size=500; 4204 /reports/presets?report_key=collections; 504 /catalogues |
