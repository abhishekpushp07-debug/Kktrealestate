
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4801 | 2 | 1.8 | 683.1 | 314 | 191 | 335 /auth/login-options; 291 /health |
| Home (after sign-in) | 11038 | 7 | 59.3 | 500.7 | 17866 | 5845 | 6816 /catalogues; 3671 /home/bundle?period=month; 3592 /auth/login |
| Bookings · first | 2531 | 2 | 9.8 | 108.3 | 1394 | 923 | 1104 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 694 /projects?page_size=100&with_total=false |
| A booking · first | 8318 | 1 | 0.8 | 1204.1 | 722 | 722 | 1524 /bookings/401/bundle |
| Customers · first | 7107 | 5 | 12.5 | 26.3 | 14273 | 5417 | 5902 /customers?page_size=24&sort=-created_at&card_segment=attent; 4821 /customers/segments; 4535 /customers?page_size=1&with_total=true |
| Masters · first | 1138 | 1 | 0.7 | 5.5 | 538 | 538 | 941 /notifications/unread-count |
| Reports · first | 4539 | 1 | 1.3 | 52.0 | 3908 | 3908 | 3943 /universal/hub-figures |
| A v3 report (collections) · first | 3289 | 1 | 115.6 | 79.7 | 1959 | 1959 | 2629 /reports/v3/collections?page_size=500 |
| Universal · first | 5715 | 1 | 0.7 | 0.0 | 58 | 58 | 4972 /reports/presets?report_key=collections |
| Home (again) · first | 7889 | 5 | 31.5 | 0.0 | 6497 | 3056 | 3764 /home/bundle?period=month; 1610 /bookings/agreement-desk/list?counts_only=true; 1122 /notifications/unread-count |
| Bookings · repeat | 1064 | 2 | 6.8 | 0.0 | 1253 | 627 | 694 /projects?page_size=100&with_total=false; 649 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · repeat | 249 | 1 | 0.8 | 0.0 | 51 | 51 | 161 /bookings/401/bundle |
| Customers · repeat | 1347 | 4 | 4.0 | 0.0 | 3002 | 1190 | 1221 /customers?page_size=24&sort=-created_at&card_segment=attent; 866 /customers?page_size=1&with_total=true; 830 /customers/segments |
| Masters · repeat | 73 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 3540 | 2 | 3.1 | 0.0 | 4450 | 2749 | 3204 /reports/data-quality; 2237 /reports/activity?from_date=2026-04-01&to_date=2026-11-28 |
| A v3 report (collections) · repeat | 30 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 4934 | 2 | 116.4 | 0.0 | 4041 | 2291 | 4049 /reports/v3/collections?page_size=500; 4029 /reports/presets?report_key=collections |
| Home (again) · repeat | 10194 | 5 | 31.3 | 0.0 | 2405 | 939 | 1264 /auth/me; 1185 /bookings/agreement-desk/list?counts_only=true; 801 /catalogues |
