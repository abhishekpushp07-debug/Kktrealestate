
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5011 | 2 | 1.8 | 809.3 | 266 | 248 | 605 /auth/login-options; 276 /health |
| Home (after sign-in) | 12017 | 6 | 30.4 | 500.7 | 10309 | 3892 | 4352 /catalogues; 2803 /auth/login; 2056 /bootstrap |
| Bookings · first | 2531 | 2 | 9.9 | 108.3 | 1984 | 1001 | 1500 /projects?page_size=100&with_total=false; 1153 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 7189 | 1 | 0.8 | 1204.1 | 246 | 246 | 292 /bookings/401/bundle |
| Customers · first | 8512 | 6 | 13.2 | 26.3 | 11554 | 4430 | 4614 /customers?page_size=24&sort=-created_at&card_segment=attent; 3324 /customers/segments; 3079 /customers?page_size=1&with_total=true |
| Masters · first | 246 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 849 | 1 | 0.3 | 52.0 | 0 | 0 | 272 /universal/hub-figures |
| A v3 report (collections) · first | 3709 | 1 | 116.3 | 79.7 | 2378 | 2378 | 3092 /reports/v3/collections?page_size=500 |
| Universal · first | 19095 | 7 | 273.9 | 82.2 | 8878 | 4067 | 5683 /universal/run; 5205 /reports/presets?report_key=collections; 1282 /universal/meta |
| Home (again) · first | 6871 | 2 | 29.5 | 0.0 | 7167 | 6088 | 6365 /home/bundle?period=month; 1199 /bookings/agreement-desk/list?counts_only=true |
| Bookings · repeat | 1409 | 2 | 9.9 | 0.0 | 1609 | 814 | 1044 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1011 /projects?page_size=100&with_total=false |
| A booking · repeat | 308 | 1 | 0.8 | 0.0 | 100 | 100 | 194 /bookings/401/bundle |
| Customers · repeat | 4122 | 5 | 9.9 | 0.0 | 6851 | 2144 | 2205 /customers?page_size=24&sort=-created_at&card_segment=attent; 2059 /customers/segments; 1564 /customers?page_size=1&with_total=true |
| Masters · repeat | 25 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 7423 | 4 | 5.1 | 0.0 | 12976 | 7058 | 7126 /universal/hub-figures; 4212 /reports/data-quality; 1321 /notifications/unread-count |
| A v3 report (collections) · repeat | 44 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5525 | 2 | 116.9 | 0.0 | 2858 | 1725 | 4285 /reports/v3/collections?page_size=500; 4210 /reports/presets?report_key=collections |
| Home (again) · repeat | 10224 | 4 | 31.1 | 0.0 | 3260 | 2532 | 2768 /home/bundle?period=month; 723 /bookings/agreement-desk/list?counts_only=true; 352 /auth/me |
