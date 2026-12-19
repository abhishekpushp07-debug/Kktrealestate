# Owner deploy note: 12.2.3 → 12.2.4

**What changes for staff:** the Owner app can link a phone with **company code + email + PIN**, where the PIN is the person's own website staff PIN. The old company code + phone + PIN still works. On the website, Settings → Owner app → Pending shows which email (or phone) the person used. Nothing else looks different.

**Before someone links by email:** they need a website staff PIN. Anyone with Owner-app access but no PIN (for example admin@kkt.in on the preview) can't link until they set one.

**What runs once:** nothing new. The first start after Publish does the usual version-bump re-runs, which make 0 changes. The next start runs none.

**Money:** untouched. No report, payment or booking code changed.

**How to deploy:** Publish as usual ("Replace Published Website", keep the existing database). Then open billpe.com. The health page should say version 12.2.4.

**If anything looks wrong:** tell the orchestrator. Going back to 12.2.3 is not possible from the Publish screen.
