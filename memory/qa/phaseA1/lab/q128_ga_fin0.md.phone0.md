
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4798 | 2 | 1.8 | 683.1 | 389 | 384 | 596 /health; 201 /auth/login-options |
| Home (after sign-in) | 7701 | 7 | 59.2 | 501.0 | 12855 | 3504 | 3647 /catalogues; 3131 /home/bundle?period=month; 2903 /auth/login |
| Bookings · first | 2313 | 2 | 9.8 | 108.3 | 1175 | 616 | 808 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 671 /projects?page_size=100&with_total=false |
| A booking · first | 8097 | 1 | 0.8 | 1204.1 | 659 | 659 | 1171 /bookings/401/bundle |
| Customers · first | 6297 | 4 | 10.1 | 26.3 | 12529 | 5614 | 5862 /customers?page_size=24&sort=-created_at&card_segment=attent; 3581 /customers/segments; 2679 /customers?page_size=1&with_total=true |
| Masters · first | 272 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 1655 | 2 | 3.1 | 52.0 | 495 | 293 | 313 /auth/me; 240 /notifications/unread-count |
| A v3 report (collections) · first | 5319 | 1 | 115.4 | 79.7 | 3384 | 3384 | 4685 /reports/v3/collections?page_size=500 |
| Universal · first | 7226 | 1 | 0.7 | 0.0 | 476 | 476 | 5825 /reports/presets?report_key=collections |
| Home (again) · first | 11136 | 5 | 52.8 | 82.2 | 13940 | 5904 | 6821 /home/bundle?period=month; 5105 /catalogues; 2485 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 1529 | 2 | 9.9 | 0.0 | 1846 | 1009 | 1103 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 990 /projects?page_size=100&with_total=false |
| A booking · repeat | 525 | 1 | 0.8 | 0.0 | 156 | 156 | 422 /bookings/401/bundle |
| Customers · repeat | 4100 | 4 | 9.3 | 0.0 | 7680 | 3386 | 3915 /customers?page_size=24&sort=-created_at&card_segment=attent; 2211 /customers/segments; 2040 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3301 | 3 | 4.3 | 0.0 | 4022 | 3163 | 3187 /universal/hub-figures; 769 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 269 /reports/data-quality |
| A v3 report (collections) · repeat | 96 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 195 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 5711 | 6 | 147.1 | 0.0 | 739 | 302 | 4216 /reports/v3/collections?page_size=500; 4187 /reports/presets?report_key=collections; 379 /auth/me |
