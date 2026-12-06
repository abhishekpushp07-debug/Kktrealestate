
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 9782 | 2 | 1.8 | 1266.1 | 840 | 452 | 1049 /auth/login-options; 777 /health |
| Home (after sign-in) | 3403 | 7 | 59.2 | 45.7 | 4772 | 1373 | 1492 /bootstrap; 1349 /bookings/agreement-desk/list?counts_only=true; 1347 /auth/login |
| Bookings · first | 2199 | 2 | 9.8 | 108.3 | 1430 | 769 | 845 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 807 /projects?page_size=100&with_total=false |
| A booking · first | 7218 | 1 | 0.8 | 1204.1 | 210 | 210 | 339 /bookings/401/bundle |
| Customers · first | 6015 | 4 | 10.1 | 26.3 | 13995 | 5431 | 5571 /customers?page_size=24&sort=-created_at&card_segment=attent; 4347 /customers/segments; 4055 /customers?page_size=1&with_total=true |
| Masters · first | 288 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7744 | 2 | 3.2 | 52.0 | 2027 | 1324 | 2084 /notifications/unread-count; 1390 /auth/me |
| A v3 report (collections) · first | 2911 | 1 | 115.7 | 79.7 | 1409 | 1409 | 2274 /reports/v3/collections?page_size=500 |
| Universal · first | 10593 | 1 | 0.7 | 0.0 | 570 | 570 | 5737 /reports/presets?report_key=collections |
| Home (again) · first | 1187 | 3 | 1.0 | 82.2 | 0 | 0 | 483 /home/bundle?period=month; 480 /bookings/agreement-desk/list?counts_only=true; 469 /catalogues |
| Bookings · repeat | 6974 | 6 | 61.9 | 0.0 | 10889 | 5981 | 6467 /home/bundle?period=month; 1487 /projects?page_size=100&with_total=false; 1402 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 1951 | 2 | 1.5 | 0.0 | 1028 | 544 | 1846 /bookings/401/bundle; 815 /notifications/unread-count |
| Customers · repeat | 5576 | 4 | 4.0 | 0.0 | 11620 | 5226 | 5381 /customers?page_size=24&sort=-created_at&card_segment=attent; 3353 /customers/segments; 3067 /customers?page_size=1&with_total=true |
| Masters · repeat | 27 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7306 | 3 | 4.4 | 0.0 | 7013 | 5926 | 6051 /universal/hub-figures; 635 /reports/activity?from_date=2026-04-01&to_date=2026-11-27; 505 /reports/data-quality |
| A v3 report (collections) · repeat | 80 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 107 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Home (again) · repeat | 7213 | 7 | 169.1 | 0.0 | 1037 | 421 | 4839 /reports/v3/collections?page_size=500; 4813 /reports/presets?report_key=collections; 446 /home/bundle?period=month |
