# Owner deploy note: 12.2.2 → 12.2.3

**What changes for staff:** pages are faster when someone signs in, and on the bookings list. Nothing looks different. No screen, button, report or number changes.

**What runs once:** nothing new. The first start after Publish does the usual version-bump re-runs, which make 0 changes (about 6 seconds). The next start runs none.

**Money:** the same numbers as 12.2.2 on every money screen (0 differences in the checks).

**How to deploy:** Publish as usual ("Replace Published Website", keep the existing database). Then open billpe.com. The health page should say version 12.2.3.

**If anything looks wrong:** tell the orchestrator. Going back to 12.2.2 is not possible from the Publish screen. (In the lab, 12.2.2 starts cleanly on data that 12.2.3 has touched.)
