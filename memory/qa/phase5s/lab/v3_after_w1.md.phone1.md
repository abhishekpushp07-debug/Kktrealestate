
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7804 | 2 | 1.8 | 1261.8 | 989 | 691 | 1776 /auth/login-options; 892 /health |
| Home (after sign-in) | 5391 | 9 | 162.7 | 30.2 | 10702 | 3772 | 3971 /home/bundle?period=month; 2909 /catalogues; 1891 /bookings/agreement-desk/list |
| Bookings · first | 1990 | 2 | 33.1 | 105.0 | 781 | 433 | 588 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 433 /projects?page_size=100&with_total=false |
| A booking · first | 7304 | 3 | 2.4 | 1198.0 | 1259 | 432 | 500 /bookings/401/actions; 447 /bookings/401/ledger; 444 /bookings/401 |
| Customers · first | 5040 | 4 | 10.1 | 25.8 | 9871 | 4340 | 4620 /customers?page_size=24&sort=-created_at&card_segment=attent; 3271 /customers/segments; 2549 /customers?page_size=1&with_total=true |
| Masters · first | 208 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7177 | 4 | 4.7 | 51.3 | 6631 | 6370 | 6651 /universal/hub-figures; 261 /notifications/unread-count; 197 /auth/me |
| A v3 report (collections) · first | 1774 | 1 | 115.8 | 79.2 | 461 | 461 | 1101 /reports/v3/collections?page_size=500 |
| Universal · first | 9852 | 1 | 0.7 | 0.0 | 209 | 209 | 5556 /reports/presets?report_key=collections |
| Home (again) · first | 5332 | 5 | 154.9 | 82.3 | 8130 | 4080 | 4205 /catalogues; 2253 /home/bundle?period=month; 1684 /bookings/agreement-desk/list |
| Bookings · repeat | 4130 | 4 | 34.7 | 0.0 | 5480 | 2204 | 2414 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1907 /projects?page_size=100&with_total=false; 804 /auth/me |
| A booking · repeat | 314 | 3 | 2.4 | 0.0 | 208 | 73 | 266 /bookings/401/actions; 247 /bookings/401; 187 /bookings/401/ledger |
| Customers · repeat | 3194 | 4 | 4.0 | 0.0 | 7710 | 2987 | 3086 /customers?page_size=24&sort=-created_at&card_segment=attent; 2278 /customers/segments; 2231 /customers?page_size=1&with_total=true |
| Masters · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8106 | 2 | 3.0 | 0.0 | 9033 | 7667 | 7790 /reports/data-quality; 1506 /reports/activity?from_date=2026-04-01&to_date=2026-11-24 |
| A v3 report (collections) · repeat | 59 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 6741 | 2 | 116.3 | 0.0 | 372 | 354 | 5344 /reports/v3/collections?page_size=500; 5317 /reports/presets?report_key=collections |
| Home (again) · repeat | 9491 | 7 | 156.3 | 0.0 | 578 | 273 | 1009 /bookings/agreement-desk/list; 525 /auth/me; 502 /catalogues |
