
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4839 | 2 | 1.8 | 809.5 | 342 | 248 | 407 /auth/login-options; 396 /health |
| Home (after sign-in) | 2766 | 1 | 0.3 | 455.2 | 0 | 0 | 1088 /auth/login |
| Bookings · first | 419 | 1 | 0.6 | 0.0 | 38 | 38 | 232 /auth/login-options |
| A booking · first | 403 | 1 | 0.6 | 0.0 | 80 | 80 | 295 /auth/login-options |
| Customers · first | 260 | 1 | 0.6 | 0.0 | 13 | 13 | 162 /auth/login-options |
| Masters · first | 705 | 1 | 0.6 | 0.0 | 436 | 436 | 593 /auth/login-options |
| Reports · first | 251 | 1 | 0.3 | 0.0 | 0 | 0 | 157 /auth/login-options |
| A v3 report (collections) · first | 815 | 2 | 1.4 | 0.0 | 434 | 255 | 285 /auth/login-options; 255 /auth/login-options |
| Universal · first | 429 | 1 | 0.6 | 0.0 | 301 | 301 | 320 /auth/login-options |
| Home (again) · first | 587 | 1 | 0.6 | 0.0 | 401 | 401 | 477 /auth/login-options |
| Bookings · repeat | 401 | 1 | 0.6 | 0.0 | 164 | 164 | 298 /auth/login-options |
| A booking · repeat | 1271 | 1 | 0.6 | 0.0 | 844 | 844 | 1178 /auth/login-options |
| Customers · repeat | 1893 | 1 | 0.6 | 0.0 | 1017 | 1017 | 1780 /auth/login-options |
| Masters · repeat | 374 | 1 | 0.6 | 0.0 | 87 | 87 | 196 /auth/login-options |
| Reports · repeat | 700 | 1 | 0.6 | 0.0 | 525 | 525 | 597 /auth/login-options |
| A v3 report (collections) · repeat | 1816 | 1 | 0.6 | 0.0 | 1305 | 1305 | 1709 /auth/login-options |
| Universal · repeat | 441 | 1 | 0.6 | 0.0 | 267 | 267 | 325 /auth/login-options |
| Home (again) · repeat | 278 | 1 | 0.6 | 0.0 | 73 | 73 | 159 /auth/login-options |
