// AP1 settings. AP-V (REQ-1465): the app variant is read here and only here, from EXPO_PUBLIC_APP_VARIANT
// (inlined at build time): "private" (the default: the "Hindu" deity cover, hidden PIN) or "store" ("KKT Owner").
export type Variant = "private" | "store";
export const VARIANT: Variant =
  process.env.EXPO_PUBLIC_APP_VARIANT === "store" ? "store" : "private";

// The website (Store: "Privacy policy" and "Delete my account" open <website>/privacy and /account-deletion).
export const WEBSITE = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";

export const API = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api/owner-app/v1`;

export const PIN_PAUSE_MS = 1500; // README §2: send 6+ digits after this pause (10 digits at once)
export const PIN_IDLE_CLEAR_MS = 5000; // fewer than 6 digits left alone this long are dropped silently
export const POLL_MS = 15000; // README §4: GET /link while waiting for the approval
export const LOCK_MS = 15000; // README §6: GET /lock-state while inside
export const BACKGROUND_PIN_MS = 30000; // AP1: the PIN again after more than 30 s in the background

// AP-UL (REQ-1813/1814/1818): the water hold-to-unlock. Hold this long → water flows in and fills the box → the
// hidden PIN (linked) or the link form (unlinked). A lift before full drains it; the next hold starts from 0.
export const HOLD_MS = 3000;
export const FILL_MS = 1500;
export const DRAIN_MS = 600; // from a full box (a part-filled box drains in its share of this)
export const PIN_OPEN_IDLE_MS = 20000; // the PIN entry open but untouched this long → keyboard closes, water drains
export const HOLD_CANCEL_DP = 12; // a sideways move beyond this cancels the hold (REQ-1820)
export const BOX_INCHES = 1.5; // the box height: 1.5 in at the platform's 160 dp per inch, clamped 200–260 dp
// AP-UL (REQ-1816): the link form asks company code + email + PIN (LE1, server 12.2.4). The old phone field only
// for the lab: true shows it instead of the email (never in a build for people).
export const LINK_BY_PHONE_LAB = false;

export type Deity = { name: string; image: number };

// README §2: Shiv ji, Vishnu ji, Krishna ji, Ram ji, Mata Durga (generated pictures, bundled WebP).
// REQ-1470: in a store build this condition is a build-time constant, so Metro's constant folding drops the
// image requires and the deity pictures never enter the bundle (proof: qa/apv/README.md).
export const DEITIES: Deity[] =
  process.env.EXPO_PUBLIC_APP_VARIANT === "store"
    ? []
    : [
  { name: "Mahadev", image: require("../assets/deities/shiv.webp") },
  { name: "Shri Vishnu", image: require("../assets/deities/vishnu.webp") },
  { name: "Shri Krishna", image: require("../assets/deities/krishna.webp") },
  { name: "Shri Ram", image: require("../assets/deities/ram.webp") },
  { name: "Maa Durga", image: require("../assets/deities/durga.webp") },
  // AP-UL (REQ-1819): recreated with image editing from the owner's screenshots (no text, no overlay)
  { name: "Shri Ram Darbar", image: require("../assets/deities/ram_darbar.webp") },
  { name: "Shri Hanuman", image: require("../assets/deities/hanuman.webp") },
      ];

// The day's picture: the phone's calendar day number mod 7 (AP-UL: 7 pictures) (the same on every phone that day).
export function todaysDeity(now: Date = new Date()): number {
  const day =
    Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 86_400_000;
  return DEITIES.length ? day % DEITIES.length : 0;
}
