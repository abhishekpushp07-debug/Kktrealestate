
| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4898 | 2 | 1.8 | 809.4 | 347 | 247 | 340 /auth/login-options; 297 /health |
| Home (after sign-in) | 2759 | 1 | 0.3 | 455.2 | 0 | 0 | 990 /auth/login |
| Bookings · first | 308 | 1 | 0.6 | 0.0 | 32 | 32 | 165 /auth/login-options |
| A booking · first | 481 | 1 | 0.6 | 0.0 | 80 | 80 | 383 /auth/login-options |
| Customers · first | 293 | 1 | 0.6 | 0.0 | 17 | 17 | 194 /auth/login-options |
| Masters · first | 676 | 1 | 0.6 | 0.0 | 432 | 432 | 500 /auth/login-options |
| Reports · first | 231 | 1 | 0.3 | 0.0 | 0 | 0 | 159 /auth/login-options |
| A v3 report (collections) · first | 744 | 2 | 1.4 | 0.0 | 158 | 123 | 232 /auth/login-options; 164 /auth/login-options |
| Universal · first | 399 | 1 | 0.6 | 0.0 | 282 | 282 | 298 /auth/login-options |
| Home (again) · first | 603 | 1 | 0.6 | 0.0 | 473 | 473 | 491 /auth/login-options |
| Bookings · repeat | 468 | 1 | 0.6 | 0.0 | 287 | 287 | 387 /auth/login-options |
| A booking · repeat | 1709 | 1 | 0.6 | 0.0 | 1294 | 1294 | 1588 /auth/login-options |
| Customers · repeat | 1425 | 1 | 0.6 | 0.0 | 1007 | 1007 | 1333 /auth/login-options |
| Masters · repeat | 409 | 1 | 0.6 | 0.0 | 200 | 200 | 219 /auth/login-options |
| Reports · repeat | 902 | 1 | 0.6 | 0.0 | 679 | 679 | 794 /auth/login-options |
| A v3 report (collections) · repeat | 1546 | 1 | 0.6 | 0.0 | 1301 | 1301 | 1447 /auth/login-options |
| Universal · repeat | 463 | 1 | 0.6 | 0.0 | 182 | 182 | 298 /auth/login-options |
| Home (again) · repeat | 331 | 1 | 0.6 | 0.0 | 11 | 11 | 211 /auth/login-options |
