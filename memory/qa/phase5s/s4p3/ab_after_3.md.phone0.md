
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6306 | 2 | 1.8 | 989.0 | 21 | 17 | 995 /auth/login-options; 199 /health |
| Home (after sign-in) | 6803 | 7 | 59.2 | 307.5 | 11871 | 3588 | 3856 /home/bundle?period=month; 2541 /catalogues; 2327 /auth/login |
| Bookings · first | 2506 | 2 | 9.8 | 107.8 | 1547 | 806 | 987 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 981 /projects?page_size=100&with_total=false |
| A booking · first | 7687 | 1 | 0.8 | 1203.9 | 397 | 397 | 818 /bookings/401/bundle |
| Customers · first | 3880 | 4 | 10.1 | 25.8 | 5707 | 3256 | 3395 /customers?page_size=24&sort=-created_at&card_segment=attent; 1616 /customers/segments; 687 /customers?page_size=1&with_total=true |
| Masters · first | 261 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6052 | 2 | 3.2 | 51.3 | 673 | 484 | 526 /notifications/unread-count; 381 /auth/me |
| A v3 report (collections) · first | 3378 | 1 | 116.0 | 79.2 | 1821 | 1821 | 2692 /reports/v3/collections?page_size=500 |
| Universal · first | 21819 | 7 | 273.9 | 82.2 | 8649 | 3606 | 5982 /reports/presets?report_key=collections; 5690 /universal/run; 1461 /universal/meta |
| Home (again) · first | 5512 | 2 | 29.7 | 0.0 | 6101 | 4601 | 5087 /home/bundle?period=month; 1579 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 2488 | 2 | 6.8 | 0.0 | 3521 | 1857 | 2061 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1936 /projects?page_size=100&with_total=false |
| A booking · repeat | 279 | 1 | 0.8 | 0.0 | 100 | 100 | 179 /bookings/401/bundle |
| Customers · repeat | 4663 | 4 | 4.0 | 0.0 | 7721 | 4251 | 4495 /customers?page_size=24&sort=-created_at&card_segment=attent; 2029 /customers/segments; 1494 /customers?page_size=1&with_total=true |
| Masters · repeat | 29 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8708 | 5 | 5.7 | 0.0 | 13149 | 7192 | 7697 /universal/hub-figures; 3118 /reports/data-quality; 2388 /reports/activity?from_date=2026-04-01&to_date=2026-11-26 |
| A v3 report (collections) · repeat | 92 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 85 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 12788 | 5 | 147.2 | 0.0 | 11093 | 6502 | 6938 /home/bundle?period=month; 5229 /reports/v3/collections?page_size=500; 5208 /reports/presets?report_key=collections |
