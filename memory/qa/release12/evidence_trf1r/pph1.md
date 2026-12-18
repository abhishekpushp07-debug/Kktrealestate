PPH1 after the owner saved ERP_PUBLIC_URL (test slot 2026-12-17 07:01:57 UTC; live slot unchanged), backend restarted once:
- log: "[3SB] site verified (self-check via kkt-realty--40ju7ct1.preview.emergentagent.com)", "[3SB] supabase switch-on: switched_on True"; served ERP_PUBLIC_URL = the current host.
- pph1_probe.py: SGH cover + photo 192a0040… → ok, 260548 bytes each (both were 503).
- website project photo signed URL (GET /api/projects/{SGH}/photos → /api/public/project-photo/…?s=…) → 200 image/jpeg 260548 bytes; the app's /present photo is the same route + signature.
- read-only document objects: files sb:kkt-docs/… → 43 B application/pdf; documents sb:kkt-docs/… → 40 B application/pdf.
- merge_check: build == HEAD (ae8b5d96), SERVED == FRESH, Expo preview 200, 0 5xx.
