# Royal jewel themes (Phase A gallery v3)

Source of truth: `backend/tools/lab/reports_mock_snapshot.py` (JEWELS, PROJECT_PICK, TOWER_ORDER, theme_map). Later this can become editable in Masters (not built).

## Fixed mapping rule
- Projects sorted by project code → PROJECT_PICK in order (Champagne-gold, Sapphire, Burgundy, Jade, then repeat).
- Towers sorted by (project code, block position, block name) → next unused theme in TOWER_ORDER that is not the tower's own project theme. Every tower is unique (12 themes ≥ 8 blocks).
- Meaning colours never change: Received #146c47 (✓), Due #c0392b (⚑), Not billed #8a93a3 (○); P5 / Account / Home-loan chips fixed (ink-gold / navy / plum); ▲ green ▼ red.

## Current mapping (preview)
| Project | Jewel | Towers |
|---|---|---|
| 2022-01 | Champagne-gold | Block A = Emerald, TOWER B = Amethyst |
| GGV | Sapphire | Villa Block P (Premium) = Topaz, Villa Block V = Royal Teal |
| SGH | Burgundy | Tower A = Ruby, Tower B = Indigo, Tower C = Copper |
| YE | Jade | Orion = Rose-gold |

## Contrast (WCAG ratio)
| Jewel | white on g1 | white on g2 | accent on tint | Due on tint | Received on tint |
|---|---|---|---|---|---|
| Emerald | 7.91 | 5.33 | 5.99 | 4.98 | 5.89 |
| Sapphire | 10.32 | 7.21 | 6.54 | 4.85 | 5.74 |
| Amethyst | 10.51 | 7.36 | 7.37 | 4.81 | 5.69 |
| Ruby | 9.1 | 7.01 | 7.11 | 4.89 | 5.78 |
| Topaz | 7.57 | 5.47 | 6.91 | 4.97 | 5.87 |
| Royal Teal | 7.94 | 5.6 | 5.76 | 4.94 | 5.84 |
| Rose-gold | 7.18 | 5.43 | 6.51 | 4.93 | 5.83 |
| Indigo | 12.03 | 8.67 | 8.46 | 4.8 | 5.68 |
| Copper | 9.07 | 6.76 | 8.13 | 4.87 | 5.76 |
| Jade | 7.67 | 5.62 | 6.01 | 4.99 | 5.9 |
| Burgundy | 13.87 | 11.09 | 9.97 | 4.83 | 5.72 |
| Champagne-gold | 8.25 | 5.96 | 7.69 | 5.07 | 5.99 |

Minimum of all checks: 4.8 (≥ 4.5 required).
