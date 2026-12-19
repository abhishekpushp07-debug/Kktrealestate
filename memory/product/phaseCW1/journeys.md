# Journeys: phase CW1 (The Elite: look + Home + projects)

- id: JRN-1168
  steps: with public surfaces OFF (live's state), open /site, /site/projects and /site/projects/anything
  expected: each shows the Coming soon page (KKT logo + name only); no API error text; the ERP at / and /login unchanged
- id: JRN-1169
  steps: with surfaces ON and at least one published project (lab), open /site on a 390 px phone
  expected: header (logo, Home, Projects, Night/Day); hero from a CMS banner or the Elite gate/tower photo; published project cards with cover, name, location, status; sections with no CMS data are hidden or show an empty state; nothing invented
- id: JRN-1170
  steps: open /site/projects, then tap a project card
  expected: the projects list shows only published projects; the card opens /site/projects/<slug> with name, location, status, towers, flat types, public photos (thumbnails load) and availability as the API gives it
- id: JRN-1171
  steps: open a published project whose website.show_prices is off, then one where it is on (lab)
  expected: no price anywhere on the first; the second shows exactly the API's "starting from" value
- id: JRN-1172
  steps: try to open an unpublished project's slug, and a made-up slug
  expected: both show the friendly 404; the unpublished project's name never appears
- id: JRN-1173
  steps: toggle Night/Day, reload
  expected: the theme switches and the choice is remembered on reload
- id: JRN-1174
  steps: open every CW1 page at 360, 390, 412, 768, 1280 px
  expected: no overlap, cut-off text or horizontal scroll; tap targets ≥ 44 px; images have alt text
- id: JRN-1175
  steps: watch the network log while browsing the site
  expected: only /api/public/* calls and static assets; no /api/auth, /api/bookings or other staff route; no cookie needed
- id: JRN-1176
  steps: with site_settings empty of phone/WhatsApp/address
  expected: no Call/WhatsApp button and no address block are shown (no placeholder number)
