# Phase CW1: The Elite, KKT's customer website: look + Home + projects

- **CW1 PARKED by the owner 2026-12-19** (hold all website work; focus on the ERP and the app). WIP is on branch `cw1` only (tip 06f009bb: GAP 1+2 backend d2436e25 + the /site app WIP); nothing merged; resume notes in /root/HANDOFF_cw1.md.
- Version: phase-cw1. Builder: web_app_dev (React, /app/frontend + backend only if a gap is proven). Starts after release 12.2.3 (main 6a53ad9f; live = 12.2.2, and this fork owns the billpe.com deployment).
- Owner rulings (binding):
  - The order is "KKT first": ERP → app → R12b-K → **CW**. CW1 is look + Home + projects; CW2 is flat profiles, media, walkthroughs, brochure, enquiry → Leads; CW3 is SEO, speed, own domain.
  - **The owner has no content yet.** Build only on what the ERP holds (projects, towers, flats, photos, CMS site_settings/banners/testimonials/gallery/pages, /api/public/*). Every slot shows a tasteful empty state when empty. **No invented facts, prices, amenities, claims, testimonials, phone numbers or addresses. Never.**
  - Never re-implement a money or inventory rule: the site shows only what /api/public/* returns (prices only when `website.show_prices`, via the existing rules).

## Where the site lives (orchestrator decision)
- A separate app inside the existing React frontend: `src/apps/site/`, lazy-loaded (the ERP bundle must not grow by more than 5 KB gzip), under the path prefix **`/site`** for now. CW3 decides the domain and host switch. Do not add host routing in CW1.
- The site uses ONLY `/api/public/*` (no auth, no staff routes, no cookies). When `/api/public/site` answers 404 (surfaces parked), the `/site` routes show a plain "Coming soon" page (KKT logo + name only). That is what live shows, because live keeps `PUBLIC_SURFACES_ENABLED` off.
- **Preview switch-on, no .env edit:**
  - Never edit `PUBLIC_SURFACES_ENABLED` in backend/.env. A .env value could ship to live at the next Publish.
  - The orchestrator will ask the owner to save `PUBLIC_SURFACES_ENABLED` as a secret, **test = true, live = false**.
  - Until then, build and screenshot against a LAB backend (private mongod + preview copy, flag on in the lab process env only).
  - Report how the backend loads .env vs injected env (does an injected env var win over the .env line?), so we know the secret takes effect.
- KKT preview data is read-only. If no project is `website.is_published` on preview, the preview proves empty states, and a lab copy where you publish a project proves the full pages. Never publish on preview.

## Look
- The **Elite skin**: royal navy + gold, sapphire buttons, **Night/Day** (the ERP's existing tokens and fonts; reuse, don't fork the design system).
- Brand assets already in `frontend/public/brand/`: elite_gate, elite_tower, elite_diamond, kkt_logo_day/night. Premium real-estate feel, generous whitespace, real photos only.
- Mobile-first (360/390/412), then tablet (768) and desktop (1280/1440).
- Accessible: contrast AA, alt text from data, focus states, tap targets ≥ 44 px.
- English copy (simple, factual). Fixed UI words like "Projects", "Contact", "Coming soon", "Photos" are fine. Any marketing sentence must come from the CMS.

## Pages (CW1)
1. **Header/footer:**
   - Header: logo (Night/Day), Home, Projects, a Night/Day toggle, and a Call / WhatsApp button only if site_settings holds a phone/WhatsApp.
   - Footer: company name, address and RERA/registration only if they are in site_settings or project data; links to /privacy and /account-deletion (existing pages).
2. **Home `/site`:**
   - hero: CMS banner if any, else the Elite gate/tower photo with the company name from site_settings;
   - published projects as cards: cover photo, name, location, status, "starting from" only if the API gives it;
   - about text from CMS pages/site_settings if present;
   - testimonials only if the CMS has them;
   - a contact block from site_settings.
   - Each section is hidden or shows an empty state when there is no data.
3. **Projects `/site/projects`:** all published projects (cards), with simple filters only if the API supports them (status/location); an empty state.
4. **Project detail `/site/projects/:slug`:** name, location, status, description from CMS, towers, flat types (from the API), availability as the API exposes it, "starting from" price only when the API gives it, a photo gallery (cover + `show_on_website` construction photos via the public media proxy, with `?size=` thumbnails), and a tour embed only if the API gives an allow-listed one. An unknown slug → a friendly 404.
5. **404** page and **Coming soon** page.
- Not in CW1: enquiry form, brochure, flat profiles, visits, blog, SEO meta/sitemap work, domain (CW2/CW3).
- **Launch gate (CW3, orchestrator 2026-12-19):** before PUBLIC_SURFACES_ENABLED is ever true on live, the owner reviews the LIVE CMS item by item (site_settings phone/WhatsApp/address/tagline/stats, banners, gallery, pages, testimonials, project website tabs, embeds). Also: the public availability must never list test-lineage blocks. On the preview, SGH availability showed a tester block "tscheck-a6 Tower": filter test lineage out of /api/public/* when CW resumes. The preview CMS holds an old demo seed (Unsplash images, +91 612 2234567, "since 1998", "27+ years", the about page, YouTube embeds) that must never go live unconfirmed.
- Backend gaps approved (orchestrator, 2026-12-19): GAP 1 (`cover_url` + detail `photos[]` from projects.photos, unsigned proxy URLs, `?size`); GAP 2 (detail `site_photos[]` from show_on_website construction photos, with `taken_on` but NO staff caption).

## Rules
- Backend change only for a proven gap in /api/public/* (e.g. a field the page needs that is already public by rule). Each such change: tests through the harness, a privacy check (no customer data, no P5, no hidden prices, no unpublished project), and a note to the orchestrator BEFORE merging.
- Work on branch `cw1` in a worktree. main moves only through a gated release (12.2.4): full suite sa + rs, merge_check, P5/isolation scans, frontend build test, OB2. Main is what the owner's next Publish ships.
- Keep /api/openapi.json served. No secrets in git or chat.

## Functional requirements
- REQ-1796 [always] The customer site shall read data only from /api/public/* routes.
- REQ-1797 [event] When /api/public/site answers 404, the /site routes shall show the Coming soon page.
- REQ-1798 [always] The site shall show only text, numbers and photos that the public API returns or the brand assets.
- REQ-1799 [unwanted] If a CMS slot or field is empty, then the site shall hide that section or show an empty state.
- REQ-1800 [event] When a visitor opens a published project's page, the site shall show its name, location, status, towers, flat types and public photos.
- REQ-1801 [event] When the API gives no price for a project, the site shall show no price for it.
- REQ-1802 [event] When a visitor opens an unknown project slug, the site shall show a friendly 404 page.
- REQ-1803 [event] When the visitor toggles Night/Day, the site shall switch theme and remember the choice on that device.
- REQ-1804 [always] The ERP's main bundle shall not grow by more than 5 KB gzip because of the site.

## Quality requirements
```
Q-1704  Tag: Site.Speed
        Scale: Lighthouse mobile performance score on /site and a project page (lab, throttled 4G)
        Meter: Lighthouse CLI on the preview/lab build, 3 runs, median
        Must: >= 80
        Plan: >= 90
Q-1705  Tag: Site.A11y
        Scale: Lighthouse accessibility score; axe serious/critical issues
        Meter: Lighthouse + axe on the CW1 pages
        Must: >= 90; 0 critical
        Plan: >= 95; 0 serious
Q-1706  Tag: Site.Layout
        Scale: pages with overlap/cut-off text or horizontal scroll at 360/390/412/768/1280
        Meter: screenshot check
        Must: 0
        Plan: 0
Q-1707  Tag: Site.Privacy
        Scale: fields on any CW1 page not coming from /api/public/* or brand assets; customer data/P5/unpublished items shown
        Meter: network log + DOM scan on the lab with a published and an unpublished project
        Must: 0
        Plan: 0
Q-1708  Tag: ERP.Bundle
        Scale: KB gzip growth of the ERP main bundle
        Meter: build stats before/after
        Must: <= 5
        Plan: 0
```
