
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4798 | 2 | 1.8 | 683.1 | 255 | 194 | 655 /health; 201 /auth/login-options |
| Home (after sign-in) | 6389 | 7 | 59.0 | 500.9 | 7060 | 1896 | 2435 /auth/login; 2296 /catalogues; 2042 /bookings/agreement-desk/list?counts_only=true |
| Bookings · first | 2837 | 2 | 9.8 | 108.3 | 2102 | 1097 | 1648 /projects?page_size=100&with_total=false; 1186 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7158 | 1 | 0.8 | 1204.1 | 202 | 202 | 359 /bookings/401/bundle |
| Customers · first | 5479 | 4 | 10.0 | 26.3 | 9720 | 4795 | 4950 /customers?page_size=24&sort=-created_at&card_segment=attent; 4011 /customers?page_size=1&with_total=true; 764 /customers/segments |
| Masters · first | 267 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5819 | 2 | 3.1 | 52.0 | 1160 | 630 | 1074 /notifications/unread-count; 633 /auth/me |
| A v3 report (collections) · first | 3986 | 1 | 115.5 | 79.7 | 2379 | 2379 | 3285 /reports/v3/collections?page_size=500 |
| Universal · first | 9517 | 1 | 0.7 | 0.0 | 985 | 985 | 5298 /reports/presets?report_key=collections |
| Home (again) · first | 4077 | 3 | 30.2 | 82.2 | 4252 | 2866 | 3116 /home/bundle?period=month; 1000 /bookings/agreement-desk/list?counts_only=true; 757 /catalogues |
| Bookings · repeat | 2025 | 3 | 7.4 | 0.0 | 3354 | 1486 | 1622 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1445 /projects?page_size=100&with_total=false; 747 /auth/me |
| A booking · repeat | 566 | 2 | 1.5 | 0.0 | 241 | 189 | 387 /notifications/unread-count; 276 /bookings/401/bundle |
| Customers · repeat | 5563 | 4 | 4.0 | 0.0 | 12995 | 5022 | 5452 /customers?page_size=24&sort=-created_at&card_segment=attent; 3905 /customers/segments; 3312 /customers?page_size=1&with_total=true |
| Masters · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 87 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| A v3 report (collections) · repeat | 1071 | 2 | 3.0 | 0.0 | 519 | 499 | 586 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 295 /reports/data-quality |
| Universal · repeat | 14527 | 8 | 389.6 | 0.0 | 1460 | 1085 | 3732 /reports/v3/collections?page_size=500; 3707 /reports/presets?report_key=collections; 2537 /universal/run |
| Home (again) · repeat | 633 | 2 | 29.3 | 0.0 | 102 | 91 | 317 /home/bundle?period=month; 162 /bookings/agreement-desk/list?counts_only=true |
