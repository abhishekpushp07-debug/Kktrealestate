
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7715 | 2 | 1.8 | 1261.8 | 696 | 414 | 1764 /auth/login-options; 978 /health |
| Home (after sign-in) | 5458 | 9 | 163.0 | 30.2 | 11240 | 3819 | 4003 /home/bundle?period=month; 2905 /catalogues; 2071 /bookings/agreement-desk/list |
| Bookings · first | 1707 | 2 | 33.1 | 105.0 | 356 | 178 | 385 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 282 /projects?page_size=100&with_total=false |
| A booking · first | 7457 | 3 | 2.4 | 1198.0 | 905 | 312 | 641 /bookings/401/actions; 588 /bookings/401/ledger; 563 /bookings/401 |
| Customers · first | 5119 | 4 | 10.1 | 25.8 | 11054 | 4450 | 4629 /customers?page_size=24&sort=-created_at&card_segment=attent; 3484 /customers/segments; 2885 /customers?page_size=1&with_total=true |
| Masters · first | 273 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 7195 | 4 | 4.8 | 51.3 | 6635 | 6173 | 6645 /universal/hub-figures; 324 /notifications/unread-count; 292 /auth/me |
| A v3 report (collections) · first | 1878 | 1 | 115.8 | 79.2 | 484 | 484 | 1184 /reports/v3/collections?page_size=500 |
| Universal · first | 16731 | 5 | 294.6 | 82.3 | 6636 | 4507 | 5660 /reports/presets?report_key=collections; 4890 /catalogues; 2911 /universal/run |
| Home (again) · first | 5550 | 6 | 134.9 | 0.0 | 8420 | 4896 | 5144 /home/bundle?period=month; 2081 /bookings/agreement-desk/list; 882 /notifications/unread-count |
| Bookings · repeat | 1689 | 2 | 33.4 | 0.0 | 2209 | 1118 | 1349 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1181 /projects?page_size=100&with_total=false |
| A booking · repeat | 299 | 3 | 2.4 | 0.0 | 253 | 90 | 211 /bookings/401/actions; 199 /bookings/401/ledger; 153 /bookings/401 |
| Customers · repeat | 2287 | 4 | 4.0 | 0.0 | 2576 | 2158 | 2178 /customers?page_size=24&sort=-created_at&card_segment=attent; 262 /customers?page_size=1&with_total=true; 259 /customers/segments |
| Masters · repeat | 72 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7791 | 3 | 4.4 | 0.0 | 14998 | 7222 | 7440 /universal/hub-figures; 6415 /reports/data-quality; 2317 /reports/activity?from_date=2026-04-01&to_date=2026-11-24 |
| A v3 report (collections) · repeat | 1830 | 2 | 2.2 | 0.0 | 446 | 319 | 529 /reports/activity?from_date=2026-04-01&to_date=2026-11-24; 214 /reports/data-quality |
| Universal · repeat | 17705 | 6 | 407.9 | 0.0 | 822 | 732 | 5212 /reports/v3/collections?page_size=500; 4102 /reports/presets?report_key=collections; 2179 /universal/run |
| Home (again) · repeat | 1098 | 4 | 133.6 | 0.0 | 311 | 194 | 865 /bookings/agreement-desk/list; 436 /home/bundle?period=month; 166 /reports/presets |
