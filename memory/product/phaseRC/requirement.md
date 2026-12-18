# Phase RC: Royal Report Cards (the look of the report buttons only)

Version: phase-rc

## Goal
Every button that opens a report becomes a royal "bookmark card", in the style of the reference the owner sent (2026-11-28). The cards cover Financials, Customers, Universal and every Classic report button.

Some cards show a live figure as their big headline. The others show the report name. Universal gets the biggest and most royal card.

Only the look of the buttons changes. What a button opens and the reports themselves stay exactly the same.

## Owner words (2026-11-28)
- "Ye look se inspired me report ka click button sab publish kro, especially universal report and financials and customers. Phle mujhe pass krana." (Use this look for all the report click buttons, especially Universal, Financials and Customers. Show me first for approval.)
- On the samples: "Yes, but with changes; Universal ko royal and bda. Perfect aesthetic and beautiful." (Make Universal royal and bigger.)
- On the headline: "Live figure for some cards, name for the rest."
- On scope: "Financials + Customers + Universal; every report button, including Classic reports. Presentation hai ye, fir sabko solve krne mat chal jana. Universal ko best banao." (This is presentation only; don't go reworking everything. Make Universal the best.)
- "Be very, very sensitive to what we have already built … the world's lightest, most efficient … most powerful, ultra-capable platform … must be perfect."

## Reference
- The owner's screenshot shows three tall cards:
  - a notched folder-tab silhouette: a raised tab on the top edge and a matching one on the bottom edge;
  - a dark gradient body;
  - an inset panel with flowing 3D silk-ribbon line art;
  - a tiny top-right label ("— Studio");
  - a small caption;
  - a huge thin headline ("+190%", "One Call.");
  - three dots;
  - a hover lift with a spring.
- The approved AI drafts (look only; their text is not exact):
  - Financials: https://static.prod-images.emergentagent.com/jobs/29125d6a-bf9d-45bd-afc9-2cbd34ceff93/images/c236651acc5052af35aa2b916cc112baea2ccfab07e16a2210d305ad6ac2d9d5.jpeg
  - Customers: https://static.prod-images.emergentagent.com/jobs/29125d6a-bf9d-45bd-afc9-2cbd34ceff93/images/ba0218cf21f3502240e53a9b60546acafe5e4e49a6ae7db7f0a2bbbd652de9df.jpeg
  - Live figure: https://static.prod-images.emergentagent.com/jobs/29125d6a-bf9d-45bd-afc9-2cbd34ceff93/images/bff82d334d9fd1ed34cf398c889865dc3070265f5f9b9e0445eb4b742a277f5d.jpeg
  - Phone: https://static.prod-images.emergentagent.com/jobs/29125d6a-bf9d-45bd-afc9-2cbd34ceff93/images/230b7d8d89617701ff7175e42b1c5908dee94f230efebc0cfd13c987a0e02f03.jpeg

## Functional requirements
- REQ-815 [always] Every report-launch button on the Reports hub and the Powerful landing shall be a bookmark card. This covers each Financials, Customers, Universal and Classic report button. Each card has:
  - the notched tab silhouette;
  - a dark jewel gradient;
  - an inset ribbon-art panel;
  - a top-right section label ("— Financials");
  - a caption (the report's question);
  - a big headline;
  - three dots.
- REQ-816 [always] Card colours shall follow the section colours in `reports_plan_v3.md`. Universal uses royal amethyst and gold (interpreted). Each Classic report card takes the section colour of its Classic segment. (interpreted)
  - Financials: Emerald & gold.
  - Customers: Sapphire & silver.
- REQ-817 [always] The Universal card shall be the largest card on the hub: a full-width hero on desktop and the first full-width card on phone. Its finish is the most royal: richer gold detailing and the deepest gradient.
- REQ-818 [always] These cards shall show a live figure as the headline, with the report name as a small line under it (interpreted):

  | Card | Headline |
  |---|---|
  | FIN-1 | Balance due ₹ |
  | FIN-2 | Received this month ₹ |
  | FIN-3 | Overdue ₹ |
  | CUS-2 | On-time % |
  | CUS-3 | Customers to call now |
  | CUS-4 | KYC complete % |

  All other cards (FIN-4, FIN-5, CUS-1, CUS-5, Universal and every Classic report) shall show the report name as the headline.
- REQ-819 [always] A live figure shall equal what that report shows for the same user with no filters. It respects P5 visibility: an Account-only user sees the Account figure and no P5 word.
- REQ-820 [always] A card shall open exactly the report its button opens today. The route, permission check and order within its group stay the same. A user sees only the cards for reports they can open today.
- REQ-821 [unwanted] If a live figure is slow or fails, then the card shall show the report name. It must never show a wrong or stale number, a spinner that blocks the hub, or an error.
- REQ-822 [always] On hover or keyboard focus, a card shall lift with a soft glow and a gentle spring. With "reduce motion" on, the lift happens without motion.
- REQ-823 [always] On a phone (390 px), each group shall be a horizontally swipeable row with the next card peeking. There is no page-level sideways scroll, and each card is at least 44 px tall to tap.
- REQ-824 [always] Inside the reports nothing changes: no screen, figure, tab, filter, export or route.

## Owner changes after the first build (2026-11-28, RC-r1)
- Owner words:
  - "Universal report builder pura likha dikh nahi rha" (the full "Universal report builder" title is not visible);
  - "plus uska colour swap kro booking register se" (swap its colour with Booking register);
  - "ye kya random ray hai, kuch na smjh aaye toh hmara elite ka pic dalo … elite waise signup page pr hai wo image" (what are these random rays? Put our Elite picture instead, the image on the sign-in page);
  - Hide "P5" for staff who can't see P5: "Yes, hide it for them".
  - He will send screenshots.
- REQ-825 [always] The ribbon-line art shall be replaced by the owner's "The Elite" project photo. It is the image on the sign-in page (`/brand/elite_gate.webp`; `/brand/elite_tower.webp` may also be used).
  - Each card shows a crop of it in the inset panel, tinted into the card's jewel colour, so the groups stay distinct.
  - One small shared image file serves every card. It loads lazily and is cached once.
- REQ-826 [always] The full Universal title shall be readable on every screen size. It is never cut off: it wraps or scales to fit.
- REQ-827 [always] The Universal hero and every Universal group card shall use Rose & gold. Only the "Booking register" card (`booking-register`) shall use Amethyst & gold. The other nine Bookings cards stay Rose & gold. (Owner's choice, 2026-11-28: "Universal becomes rose and gold, and only the Booking register card becomes violet".)
- REQ-828 [always] A user without P5 permission shall not see the word "P5" (or "Cash") on any hub card text. This covers the Collections description and the Day book caption. The wording is rephrased for them only; users with P5 see today's text.
- Q-142 amended: photo bytes Must ≤ 80 KB in total (one shared derivative, served once), Plan ≤ 50 KB; CSS/JS still ≤ 20 KB.

## Owner changes, second round (2026-11-29, RC-r2)
- Owner words: "Jaise universal me the elite alag se dikhta hai na, sab me the elite lagane ki jarurat nahi, related pics lagao. Aur contrasting taki thoda dikhe, zyada nahi." The Elite stands out on Universal; it doesn't need to be on every card. Use related pictures, with contrast so they show a little, not too much.
- REQ-829 [always] Only the Universal hero keeps The Elite gate photo. Every other card shall show a picture related to its report's subject, chosen from the RC photo set below:
  - money;
  - ledger;
  - bank;
  - cheque;
  - hourglass (ageing);
  - forecast;
  - GST;
  - keys (bookings);
  - agreement;
  - price tag;
  - tower (inventory);
  - construction;
  - aerial (project or company);
  - family (customers);
  - KYC documents;
  - phone (calls and follow-ups);
  - medal (scores and performance);
  - refund (cancellations and refunds);
  - leads funnel;
  - site visit;
  - control room;
  - parking;
  - land (landowner);
  - service.
- REQ-830 [always] Photos shall show in natural colour, gently muted, with a light jewel-colour overlay, so they are clearly visible but never louder than the text. Card text stays on the gradient area, not on the photo. (interpreted: "thoda dikhe, zyada nahi")
- Q-142 amended again:
  - card code ≤ 20 KB gzip;
  - each card photo ≤ 25 KB webp, loaded lazily when near the screen;
  - photos in the first viewport Must ≤ 150 KB, Plan ≤ 100 KB;
  - the hero photo stays lazy and separate.

## Quality requirements
```
Q-142  Tag: Weight
       Scale: extra bytes shipped for the cards (CSS + SVG art + JS, gzip)
       Meter: production build size diff
       Must: ≤ 40 KB
       Plan: ≤ 20 KB, ribbon art as inline SVG/CSS, no raster images, no new library
Q-143  Tag: Speed.Hub
       Scale: hub first render p95 (cards with names) and live-figure endpoint p95 (warm), 1 user, volume DB
       Meter: lab phone profile + API timing, 30 trials
       Must: hub no worse than +10 % vs phase-a2-ready; figures ≤ 300 ms
       Plan: hub unchanged; figures ≤ 120 ms
Q-144  Tag: Readability
       Scale: WCAG contrast of headline, caption and label text on every card colour
       Meter: computed contrast
       Must: ≥ 4.5 : 1 for small text, ≥ 3 : 1 for headlines
Q-145  Tag: Regression
       Scale: differences in report outputs, harness, FIN golden, tie-out
       Meter: existing gates
       Must: 0
```
