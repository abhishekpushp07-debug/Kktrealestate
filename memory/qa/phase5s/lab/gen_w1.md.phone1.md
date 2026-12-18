
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 7376 | 2 | 1.8 | 1156.5 | 383 | 307 | 1198 /auth/login-options; 643 /health |
| Home (after sign-in) | 11477 | 8 | 712.3 | 30.8 | 14709 | 3274 | 6581 /bookings/agreement-desk/list; 5467 /catalogues; 3176 /bootstrap |
| Bookings · first | 4947 | 2 | 201.4 | 105.0 | 4396 | 2506 | 3600 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 2378 /projects?page_size=100&with_total=false |
| A booking · first | 7460 | 3 | 2.5 | 1198.0 | 617 | 210 | 328 /bookings/401; 299 /bookings/401/ledger; 293 /bookings/401/actions |
| Customers · first | 6618 | 6 | 58.3 | 25.8 | 10629 | 4003 | 4364 /customers?page_size=24&sort=-created_at&card_segment=attent; 2762 /customers/segments; 2703 /customers?page_size=1&with_total=true |
| Masters · first | 220 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 463 | 0 | 0.0 | 51.3 | 0 | 0 |  |
| A v3 report (collections) · first | 12748 | 2 | 421.5 | 79.2 | 2366 | 2250 | 6743 /reports/presets?report_key=collections; 4590 /reports/v3/collections?page_size=500 |
| Universal · first | 5483 | 5 | 8.2 | 81.4 | 121 | 76 | 195 /universal/meta; 187 /catalogues; 166 /notifications/unread-count |
| Home (again) · first | 7776 | 4 | 750.7 | 0.0 | 8768 | 6794 | 7615 /home/bundle?period=month; 4550 /bookings/agreement-desk/list; 485 /project-loans/reminders/home |
| Bookings · repeat | 3001 | 2 | 201.4 | 0.0 | 2410 | 1215 | 2643 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1730 /projects?page_size=100&with_total=false |
| A booking · repeat | 2439 | 4 | 3.1 | 0.0 | 1990 | 1100 | 1428 /auth/me; 639 /bookings/401; 623 /bookings/401/ledger |
| Customers · repeat | 4048 | 5 | 5.6 | 0.0 | 8802 | 3786 | 3977 /customers?page_size=24&sort=-created_at&card_segment=attent; 1984 /customers/segments; 1912 /customers?page_size=1&with_total=true |
| Masters · repeat | 36 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 14737 | 5 | 19.0 | 0.0 | 10005 | 5668 | 5812 /universal/hub-figures; 5352 /universal/hub-figures; 4281 /reports/v3 |
| A v3 report (collections) · repeat | 59 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 15299 | 8 | 1775.8 | 0.0 | 1404 | 903 | 7906 /universal/run; 4449 /reports/v3/collections?page_size=500; 4431 /reports/presets?report_key=collections |
| Home (again) · repeat | 7620 | 0 | 0.0 | 0.0 | 0 | 0 |  |
