# Phase 3SB: Journeys (acceptance criteria)

Logins: `/app/memory/test_credentials.md`.

- **JRN-295** Upload a project photo
  - steps: As admin upload a 6 MB project photo; watch progress; open the project gallery; open the photo.
  - expected: Progress bar; gallery shows the thumbnail quickly; the photo opens via a short-lived link; System Health shows Supabase usage grew by the original + variants; ledger row says Supabase `kkt-media`.
- **JRN-296** Upload a big PDF (resumable)
  - steps: Upload a 30 MB agreement PDF; drop the network briefly mid-upload; resume.
  - expected: Upload resumes and completes; file opens; stored once in `kkt-docs`.
- **JRN-297** KYC stays private
  - steps: Upload a PAN image; open it; copy the link and open it after 2 minutes; open as a user without KYC permission.
  - expected: Opens for the permitted user (view logged); the copied link has expired; the unpermitted user is refused.
- **JRN-298** Wrong file refused
  - steps: Upload an .exe renamed to .pdf; upload a file above the size limit.
  - expected: Both refused with clear reasons; nothing left in the bucket after the clean-up window.
- **JRN-299** Same file twice
  - steps: Upload the same PDF to two customers.
  - expected: Both show it; stored once.
- **JRN-300** Existing files moved
  - steps: Run the migration on preview; open old photos and documents.
  - expected: Report lists counts / bytes copied and verified; every old file opens from Supabase; none missing.
- **JRN-301** Supabase down
  - steps: Point the app at an unreachable Supabase; try an upload and an open.
  - expected: "Storage unavailable — try again" quickly; nothing written to Emergent storage; System Health shows the problem.
- **JRN-302** Nothing else moved
  - steps: Equivalence, tieout, full suite (0 real writes), bundle scan for the service key.
  - expected: 0 differences; 0 real writes from tests; service key not in the browser bundle.
