// AP-BL (owner's call, 2026-12-16): P5 figures, P5-only bills and P5 entry show only for a person the server marks as
// seeing P5 (GET /catalog → person.p5, the P5 right). Everyone else gets the Account view, even where a booking route
// returns the split (WP5 parity on the website).
import { useSession } from "./session";

export const P5_KEYS = new Set(["p5", "total_p5"]);

export const useSeesP5 = (): boolean => !!useSession().inside.catalog?.person.p5;
