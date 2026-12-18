
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4899 | 2 | 1.8 | 809.4 | 871 | 846 | 1087 /health; 194 /auth/login-options |
| Home (after sign-in) | 7528 | 7 | 59.4 | 500.8 | 13312 | 3149 | 3835 /catalogues; 3511 /home/bundle?period=month; 3159 /bootstrap |
| Bookings · first | 2532 | 2 | 9.8 | 108.3 | 1660 | 971 | 1144 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 880 /projects?page_size=100&with_total=false |
| A booking · first | 7380 | 1 | 0.8 | 1204.1 | 446 | 446 | 572 /bookings/401/bundle |
| Customers · first | 6381 | 4 | 10.0 | 26.3 | 10874 | 5306 | 5952 /customers?page_size=24&sort=-created_at&card_segment=attent; 3358 /customers/segments; 2570 /customers?page_size=1&with_total=true |
| Masters · first | 282 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 5473 | 3 | 4.4 | 52.0 | 4946 | 4774 | 4886 /universal/hub-figures; 165 /auth/me; 163 /notifications/unread-count |
| A v3 report (collections) · first | 3047 | 1 | 116.0 | 79.7 | 1670 | 1670 | 2420 /reports/v3/collections?page_size=500 |
| Universal · first | 9396 | 1 | 0.7 | 0.0 | 438 | 438 | 5094 /reports/presets?report_key=collections |
| Home (again) · first | 6240 | 4 | 30.8 | 82.2 | 6414 | 3969 | 4362 /home/bundle?period=month; 1278 /bookings/agreement-desk/list?counts_only=true; 1057 /catalogues |
| Bookings · repeat | 1679 | 3 | 10.5 | 0.0 | 2117 | 958 | 1251 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 873 /projects?page_size=100&with_total=false; 481 /notifications/unread-count |
| A booking · repeat | 796 | 1 | 0.8 | 0.0 | 578 | 578 | 718 /bookings/401/bundle |
| Customers · repeat | 6357 | 4 | 9.3 | 0.0 | 13943 | 6057 | 6256 /customers?page_size=24&sort=-created_at&card_segment=attent; 4298 /customers/segments; 3824 /customers?page_size=1&with_total=true |
| Masters · repeat | 28 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 609 | 3 | 1.0 | 0.0 | 0 | 0 | 292 /reports/data-quality; 284 /reports/activity?from_date=2026-04-01&to_date=2026-11-28; 223 /universal/hub-figures |
| A v3 report (collections) · repeat | 8129 | 5 | 5.0 | 0.0 | 9980 | 5114 | 7536 /universal/hub-figures; 7517 /reports/activity?from_date=2026-04-01&to_date=2026-11-28; 7511 /reports/data-quality |
| Universal · repeat | 12840 | 8 | 410.0 | 0.0 | 13054 | 3904 | 5512 /universal/run; 4754 /catalogues; 3100 /reports/v3/collections?page_size=500 |
| Home (again) · repeat | 6939 | 2 | 29.5 | 0.0 | 6944 | 5886 | 6107 /home/bundle?period=month; 1173 /bookings/agreement-desk/list?counts_only=true |
