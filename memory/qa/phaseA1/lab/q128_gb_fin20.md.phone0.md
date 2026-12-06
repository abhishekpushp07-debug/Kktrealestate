
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 5052 | 2 | 1.8 | 809.4 | 786 | 542 | 1083 /health; 681 /auth/login-options |
| Home (after sign-in) | 7701 | 7 | 59.0 | 501.0 | 10138 | 4614 | 5083 /home/bundle?period=month; 2150 /catalogues; 2009 /auth/login |
| Bookings · first | 2268 | 2 | 9.8 | 108.3 | 1515 | 760 | 1244 /projects?page_size=100&with_total=false; 816 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti |
| A booking · first | 8115 | 1 | 0.8 | 1204.1 | 757 | 757 | 1401 /bookings/401/bundle |
| Customers · first | 5187 | 4 | 10.0 | 26.3 | 9043 | 4628 | 4767 /customers?page_size=24&sort=-created_at&card_segment=attent; 2875 /customers/segments; 1476 /customers?page_size=1&with_total=true |
| Masters · first | 217 | 0 | 0.0 | 5.5 | 0 | 0 |  |
| Reports · first | 6868 | 3 | 4.0 | 52.0 | 7128 | 6070 | 6319 /reports/v3; 1132 /notifications/unread-count; 250 /auth/me |
| A v3 report (collections) · first | 2807 | 1 | 115.7 | 79.7 | 1474 | 1474 | 2110 /reports/v3/collections?page_size=500 |
| Universal · first | 9402 | 1 | 0.7 | 0.0 | 1290 | 1290 | 5111 /reports/presets?report_key=collections |
| Home (again) · first | 4499 | 5 | 31.5 | 82.2 | 4936 | 2087 | 3002 /home/bundle?period=month; 1079 /bookings/agreement-desk/list?counts_only=true; 841 /notifications/unread-count |
| Bookings · repeat | 2362 | 2 | 9.8 | 0.0 | 2714 | 1390 | 1842 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1687 /projects?page_size=100&with_total=false |
| A booking · repeat | 887 | 1 | 0.8 | 0.0 | 365 | 365 | 795 /bookings/401/bundle |
| Customers · repeat | 5307 | 4 | 4.0 | 0.0 | 11068 | 5073 | 5201 /customers?page_size=24&sort=-created_at&card_segment=attent; 3588 /customers/segments; 2348 /customers?page_size=1&with_total=true |
| Masters · repeat | 66 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Reports · repeat | 8374 | 6 | 9.2 | 0.0 | 10878 | 7089 | 7164 /reports/v3; 3494 /universal/hub-figures; 370 /reports/activity?from_date=2026-04-01&to_date=2026-11-27 |
| A v3 report (collections) · repeat | 36 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 15349 | 7 | 389.1 | 0.0 | 853 | 740 | 7551 /notifications/unread-count; 3456 /reports/v3/collections?page_size=500; 3428 /reports/presets?report_key=collections |
| Home (again) · repeat | 620 | 2 | 29.3 | 0.0 | 95 | 84 | 318 /home/bundle?period=month; 172 /bookings/agreement-desk/list?counts_only=true |
