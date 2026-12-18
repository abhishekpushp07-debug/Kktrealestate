
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 6936 | 2 | 1.8 | 989.0 | 1262 | 988 | 2201 /auth/login-options; 487 /health |
| Home (after sign-in) | 9599 | 11 | 60.6 | 181.3 | 21195 | 6877 | 7084 /home/bundle?period=month; 3596 /catalogues; 3032 /settings/company |
| Bookings · first | 3196 | 2 | 9.8 | 107.8 | 2777 | 1396 | 1518 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 1494 /projects?page_size=100&with_total=false |
| A booking · first | 7175 | 1 | 0.8 | 1203.9 | 195 | 195 | 270 /bookings/401/bundle |
| Customers · first | 5394 | 4 | 10.1 | 25.8 | 11154 | 4514 | 4885 /customers?page_size=24&sort=-created_at&card_segment=attent; 3743 /customers/segments; 3079 /customers?page_size=1&with_total=true |
| Masters · first | 795 | 1 | 2.5 | 5.5 | 249 | 249 | 319 /auth/me |
| Reports · first | 14250 | 4 | 2.5 | 51.3 | 7786 | 7357 | 7463 /universal/hub-figures; 5108 /universal/hub-figures; 519 /notifications/unread-count |
| A v3 report (collections) · first | 3894 | 1 | 115.9 | 79.2 | 1968 | 1968 | 3205 /reports/v3/collections?page_size=500 |
| Universal · first | 7080 | 1 | 0.7 | 0.0 | 724 | 724 | 5923 /reports/presets?report_key=collections |
| Home (again) · first | 4991 | 4 | 30.7 | 0.0 | 3275 | 926 | 1200 /home/bundle?period=month; 1093 /bookings/agreement-desk/list?counts_only=true; 926 /auth/me |
| Bookings · repeat | 2240 | 3 | 7.5 | 0.0 | 3762 | 1684 | 1815 /projects?page_size=100&with_total=false; 1773 /bookings?page=1&page_size=24&sort=-booking_date&status=Acti; 762 /notifications/unread-count |
| A booking · repeat | 1263 | 1 | 0.8 | 0.0 | 784 | 784 | 1161 /bookings/401/bundle |
| Customers · repeat | 486 | 4 | 1.4 | 0.0 | 0 | 0 | 357 /customers?page_size=24&sort=-created_at&card_segment=attent; 355 /customers/segments; 339 /customers?page_size=1&with_total=true |
| Masters · repeat | 3760 | 4 | 10.1 | 0.0 | 6853 | 3090 | 3191 /customers?page_size=24&sort=-created_at&card_segment=attent; 2044 /customers/segments; 1725 /customers?page_size=1&with_total=true |
| Reports · repeat | 10080 | 3 | 3.7 | 0.0 | 5842 | 2465 | 3109 /reports/data-quality; 2076 /reports/activity?from_date=2026-04-01&to_date=2026-11-26; 1613 /auth/me |
| A v3 report (collections) · repeat | 104 | 0 | 0.0 | 0.0 | 0 | 0 |  |
| Universal · repeat | 5867 | 4 | 5.1 | 82.2 | 4237 | 1909 | 2468 /catalogues; 1688 /universal/meta; 1166 /notifications/unread-count |
| Home (again) · repeat | 4044 | 2 | 29.5 | 0.0 | 4136 | 2153 | 3054 /home/bundle?period=month; 2266 /bookings/agreement-desk/list?counts_only=true |
