
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5090 | 2 | 1.8 | 809.4 | 886 | 510 | 775 /auth/login-options; 674 /health |
| Home (after sign-in) | 6804 | 7 | 59.3 | 360.8 | 11251 | 3137 | 3802 /home/bundle?period=month; 3619 /catalogues; 2986 /bootstrap |
| Bookings · first | 3822 | 2 | 9.9 | 108.3 | 4353 | 2256 | 2391 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2373 /projects?page_size=100&with_total=false |
| A booking · first | 7531 | 1 | 0.8 | 1204.1 | 507 | 507 | 644 /bookings/401/bundle |
| Customers · first | 5482 | 4 | 10.1 | 26.3 | 8227 | 4125 | 5053 /customers?page_size=24&sort=-created_at&card_segment=attent; 3132 /customers?page_size=1&with_total=true; 2766 /customers/segments |
| Masters · first | 270 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5766 | 3 | 3.3 | 52.0 | 948 | 496 | 5222 /universal/hub-figures; 542 /notifications/unread-count; 522 /auth/me |
| A v3 report (collections) · first | 2237 | 1 | 116.0 | 79.7 | 925 | 925 | 1611 /reports/v3/collections?page_size=500 |
| Universal · first | 6321 | 1 | 0.7 | 0.0 | 495 | 495 | 5407 /reports/presets?report_key=collections |
| Home (again) · first | 2523 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Bookings · repeat | 4570 | 4 | 23.6 | 0.0 | 7795 | 3963 | 4270 /catalogues; 2236 /bookings/agreement-desk/list?counts_only=true; 1531 /notifications/unread-count |
| A booking · repeat | 340 | 1 | 0.8 | 0.0 | 200 | 200 | 275 /bookings/401/bundle |
| Customers · repeat | 3867 | 4 | 9.3 | 0.0 | 8624 | 3619 | 3770 /customers?page_size=24&sort=-created_at&card_segment=attent; 2958 /customers/segments; 1667 /customers?page_size=1&with_total=true |
| Masters · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 1748 | 1 | 1.6 | 0.0 | 1318 | 1318 | 1413 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 1001 | 1 | 0.6 | 0.0 | 611 | 611 | 806 /auth/me |
| Universal · repeat | 12000 | 3 | 117.2 | 0.0 | 3323 | 1636 | 6579 /notifications/unread-count; 4328 /reports/v3/collections?page_size=500; 4303 /reports/presets?report_key=collections |
| Home (again) · repeat | 6268 | 3 | 51.6 | 82.2 | 5102 | 4350 | 4777 /home/bundle?period=month; 985 /bookings/agreement-desk/list?counts_only=true; 396 /catalogues |
