
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4914 | 2 | 1.8 | 809.5 | 264 | 246 | 581 /auth/login-options; 285 /health |
| Home (after sign-in) | 12102 | 6 | 30.4 | 501.0 | 10778 | 3914 | 4375 /catalogues; 2791 /auth/login; 2072 /bookings/agreement-desk/list?counts_only=true |
| Bookings · first | 2583 | 2 | 9.9 | 108.3 | 1919 | 962 | 1482 /projects?page_size=100&with_total=false; 1136 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7238 | 1 | 0.8 | 1204.1 | 241 | 241 | 358 /bookings/401/bundle |
| Customers · first | 8513 | 6 | 13.2 | 26.3 | 11302 | 4440 | 4614 /customers?page_size=24&sort=-created_at&card_segment=attent; 3324 /customers/segments; 2866 /customers?page_size=1&with_total=true |
| Masters · first | 246 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 2021 | 1 | 1.3 | 52.0 | 1174 | 1174 | 1500 /universal/hub-figures |
| A v3 report (collections) · first | 856 | 1 | 0.3 | 79.7 | 0 | 0 | 242 /reports/v3/collections?page_size=500 |
| Universal · first | 10594 | 5 | 388.1 | 82.2 | 11659 | 6013 | 7535 /universal/run; 3300 /reports/v3/collections?page_size=500; 2347 /universal/meta |
| Home (again) · first | 4115 | 3 | 2.0 | 0.0 | 3924 | 1551 | 1731 /bookings/agreement-desk/list?counts_only=true; 1692 /notifications/unread-count; 1365 /auth/me |
| Bookings · repeat | 493 | 2 | 0.7 | 0.0 | 0 | 0 | 164 /projects?page_size=100&with_total=false; 157 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 1855 | 3 | 10.6 | 0.0 | 3206 | 1268 | 1324 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1310 /projects?page_size=100&with_total=false; 882 /bookings/401/bundle |
| Customers · repeat | 3762 | 4 | 9.3 | 0.0 | 7088 | 3514 | 3650 /customers?page_size=24&sort=-created_at&card_segment=attent; 2202 /customers/segments; 1357 /customers?page_size=1&with_total=true |
| Masters · repeat | 26 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3500 | 3 | 4.4 | 0.0 | 3228 | 1711 | 1734 /reports/data-quality; 1039 /universal/hub-figures; 526 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 36 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 7449 | 2 | 117.0 | 0.0 | 1777 | 1511 | 6235 /reports/v3/collections?page_size=500; 4999 /reports/presets?report_key=collections |
| Home (again) · repeat | 4721 | 7 | 299.6 | 0.0 | 7420 | 2319 | 3990 /universal/run; 2196 /home/bundle?period=month; 1202 /notifications/unread-count |
