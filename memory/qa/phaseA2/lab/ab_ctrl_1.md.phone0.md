
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4805 | 2 | 1.8 | 809.5 | 486 | 429 | 594 /health; 489 /auth/login-options |
| Home (after sign-in) | 7104 | 7 | 59.6 | 500.8 | 11634 | 3313 | 3976 /catalogues; 3333 /bootstrap; 3168 /home/bundle?period=month |
| Bookings · first | 3635 | 2 | 9.9 | 108.3 | 3645 | 2045 | 2329 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1705 /projects?page_size=100&with_total=false |
| A booking · first | 7459 | 1 | 0.8 | 1204.1 | 224 | 224 | 623 /bookings/401/bundle |
| Customers · first | 4536 | 4 | 10.1 | 26.3 | 10586 | 3983 | 4044 /customers?page_size=24&sort=-created_at&card_segment=attent; 2994 /customers/segments; 2595 /customers?page_size=1&with_total=true |
| Masters · first | 222 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5493 | 3 | 4.5 | 52.0 | 5700 | 4856 | 4976 /universal/hub-figures; 695 /notifications/unread-count; 293 /auth/me |
| A v3 report (collections) · first | 3754 | 1 | 116.0 | 79.7 | 2381 | 2381 | 3090 /reports/v3/collections?page_size=500 |
| Universal · first | 5733 | 1 | 0.7 | 0.0 | 455 | 455 | 5066 /reports/presets?report_key=collections |
| Home (again) · first | 9119 | 4 | 30.9 | 82.2 | 5024 | 2406 | 3025 /home/bundle?period=month; 2031 /bookings/agreement-desk/list?counts_only=true; 1139 /catalogues |
| Bookings · repeat | 3012 | 3 | 10.5 | 0.0 | 5393 | 2377 | 2714 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2587 /projects?page_size=100&with_total=false; 1198 /notifications/unread-count |
| A booking · repeat | 681 | 1 | 0.8 | 0.0 | 76 | 76 | 609 /bookings/401/bundle |
| Customers · repeat | 4635 | 4 | 9.3 | 0.0 | 9292 | 4276 | 4508 /customers?page_size=24&sort=-created_at&card_segment=attent; 2943 /customers/segments; 2147 /customers?page_size=1&with_total=true |
| Masters · repeat | 34 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8612 | 4 | 3.5 | 0.0 | 8638 | 6952 | 7085 /universal/hub-figures; 5183 /reports/data-quality; 1921 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 85 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 20800 | 8 | 411.0 | 0.0 | 10263 | 3680 | 6600 /auth/me; 5279 /universal/run; 4560 /reports/v3/collections?page_size=500 |
| Home (again) · repeat | 3705 | 2 | 29.9 | 0.0 | 3741 | 3000 | 3285 /home/bundle?period=month; 835 /bookings/agreement-desk/list?counts_only=true |
