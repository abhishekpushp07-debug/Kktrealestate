
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4872 | 2 | 1.8 | 809.5 | 767 | 626 | 1340 /health; 271 /auth/login-options |
| Home (after sign-in) | 5987 | 10 | 60.3 | 500.9 | 6193 | 2610 | 3765 /home/bundle?period=month; 1854 /catalogues; 1556 /auth/login |
| Bookings · first | 4055 | 2 | 9.8 | 108.3 | 3864 | 2101 | 2667 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2419 /projects?page_size=100&with_total=false |
| A booking · first | 7603 | 1 | 0.8 | 1204.1 | 448 | 448 | 703 /bookings/401/bundle |
| Customers · first | 5460 | 4 | 10.0 | 26.3 | 6975 | 4632 | 4975 /customers?page_size=24&sort=-created_at&card_segment=attent; 1732 /customers/segments; 774 /customers?page_size=1&with_total=true |
| Masters · first | 217 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6494 | 3 | 4.5 | 52.0 | 6480 | 5888 | 5914 /universal/hub-figures; 646 /notifications/unread-count; 197 /auth/me |
| A v3 report (collections) · first | 2789 | 1 | 115.5 | 79.7 | 1274 | 1274 | 2151 /reports/v3/collections?page_size=500 |
| Universal · first | 6721 | 1 | 0.7 | 0.0 | 1324 | 1324 | 5985 /reports/presets?report_key=collections |
| Home (again) · first | 8525 | 4 | 30.8 | 0.0 | 6817 | 2551 | 3783 /home/bundle?period=month; 2740 /bookings/agreement-desk/list?counts_only=true; 2390 /catalogues |
| Bookings · repeat | 629 | 2 | 0.7 | 0.0 | 0 | 0 | 212 /projects?page_size=100&with_total=false; 210 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 3395 | 4 | 11.2 | 0.0 | 5726 | 2526 | 2933 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2041 /projects?page_size=100&with_total=false; 1040 /notifications/unread-count |
| Customers · repeat | 5716 | 4 | 4.0 | 0.0 | 11006 | 5299 | 5602 /customers?page_size=24&sort=-created_at&card_segment=attent; 3424 /customers?page_size=1&with_total=true; 2201 /customers/segments |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7266 | 3 | 4.4 | 0.0 | 6904 | 5865 | 5934 /universal/hub-figures; 699 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 509 /reports/data-quality |
| A v3 report (collections) · repeat | 40 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 16670 | 8 | 409.8 | 82.2 | 986 | 470 | 7570 /auth/me; 3475 /reports/v3/collections?page_size=500; 3453 /reports/presets?report_key=collections |
| Home (again) · repeat | 837 | 2 | 29.3 | 0.0 | 100 | 91 | 321 /home/bundle?period=month; 164 /bookings/agreement-desk/list?counts_only=true |
