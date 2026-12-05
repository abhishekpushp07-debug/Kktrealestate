
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4989 | 2 | 1.8 | 809.5 | 332 | 247 | 379 /health; 326 /auth/login-options |
| Home (after sign-in) | 2773 | 1 | 0.3 | 455.3 | 0 | 0 | 1097 /auth/login |
| Bookings · first | 412 | 1 | 0.6 | 0.0 | 33 | 33 | 274 /auth/login-options |
| A booking · first | 400 | 1 | 0.6 | 0.0 | 79 | 79 | 288 /auth/login-options |
| Customers · first | 254 | 1 | 0.6 | 0.0 | 15 | 15 | 157 /auth/login-options |
| Masters · first | 699 | 1 | 0.6 | 0.0 | 435 | 435 | 581 /auth/login-options |
| Reports · first | 268 | 1 | 0.3 | 0.0 | 0 | 0 | 176 /auth/login-options |
| A v3 report (collections) · first | 766 | 2 | 1.4 | 0.0 | 385 | 252 | 277 /auth/login-options; 194 /auth/login-options |
| Universal · first | 422 | 1 | 0.6 | 0.0 | 278 | 278 | 314 /auth/login-options |
| Home (again) · first | 648 | 1 | 0.6 | 0.0 | 398 | 398 | 483 /auth/login-options |
| Bookings · repeat | 401 | 1 | 0.6 | 0.0 | 165 | 165 | 300 /auth/login-options |
| A booking · repeat | 1269 | 1 | 0.6 | 0.0 | 837 | 837 | 1173 /auth/login-options |
| Customers · repeat | 1863 | 1 | 0.6 | 0.0 | 977 | 977 | 1750 /auth/login-options |
| Masters · repeat | 269 | 1 | 0.6 | 0.0 | 28 | 28 | 167 /auth/login-options |
| Reports · repeat | 805 | 1 | 0.6 | 0.0 | 598 | 598 | 668 /auth/login-options |
| A v3 report (collections) · repeat | 1823 | 1 | 0.6 | 0.0 | 1323 | 1323 | 1714 /auth/login-options |
| Universal · repeat | 435 | 1 | 0.6 | 0.0 | 284 | 284 | 342 /auth/login-options |
| Home (again) · repeat | 329 | 1 | 0.6 | 0.0 | 28 | 28 | 161 /auth/login-options |
