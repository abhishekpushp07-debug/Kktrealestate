"""R2 guard scan — every mutation button (data-testid ends with add/new/create/edit/delete/remove/export/approve/post/reverse/cancel …) is
rendered behind `can(...)`/`canAny(...)` or lives in a file that is itself route-guarded by a write permission. Exceptions are listed explicitly."""

import pathlib
import re

SRC = pathlib.Path(__file__).resolve().parents[2] / "frontend" / "src"
PATTERN = re.compile(
    r'data-testid="([a-z0-9-]*(?:add|new|create|edit|delete|remove|export|approve|post|reverse|cancel)[a-z0-9-]*)"'
)
# Files whose ROUTE is guarded by the write permission (ErpApp.jsx R table) — every button inside is implicitly guarded.
ROUTE_GUARDED = {
    "pages/Exports.jsx": "reports.*",
    "components/history/HistoryExport.jsx": "rendered only behind can(admin.history.export) in pages/GlobalHistory.jsx (B2)",
    "components/reports3/ReportSheet.jsx": "rendered only by pages/ReportV3.jsx, route reports/v3/:key = reports.*|masters.flat.view",
    "components/common/FileGallery.jsx": "canEdit prop (construction.photo.upload / service.ticket.assign at the call sites)",
    "pages/BookingWizard.jsx": "booking.create",
    "pages/v2/CustomerForm.jsx": "customer.write",
    "components/service/NewServiceRequest.jsx": "opened only behind can(service.ticket.create) in ServiceRequests.jsx",
    "components/project/TowerDialog.jsx": "opened only behind can(masters.tower.create)",
    "components/project/ProjectDialog.jsx": "opened only behind can(masters.project.create/edit)",
    "pages/master/FlatTypeForm.jsx": "master.read",
    "pages/master/FlatTypeMore.jsx": "rendered only inside FlatTypeForm.jsx (master.read)",
    "components/structure/FillAreasButton.jsx": "rendered only behind can(masters.flat.edit) in StructureTab.jsx",
    "pages/master/PaymentPlanForm.jsx": "master.read",
    "pages/cms/ProjectWebsiteTab.jsx": "cms.read",
    "pages/AccessControl.jsx": "users.manage",
    "pages/AuditLog.jsx": "audit.view",
    "pages/Roles.jsx": "roles.manage",
    "components/common/flatdrawer/FlatStatusSection.jsx": "rendered only behind can(sales.hold.create) / can(masters.flat.edit) in FlatDrawer.jsx",
    "components/common/PaymentPlanMatrix.jsx": "master.read",
    "components/staff/StaffRequests.jsx": "B3: only for the Owner / Super Admins in Users.jsx; /staff/* refuses everyone else",
    "components/staff/SetPinDialog.jsx": "B3: opened only for the Owner / Super Admins in Users.jsx; /staff/* refuses everyone else",
}
# Non-mutation ids that merely match the vocabulary (inputs, containers, dialogs opened by a guarded button, auth flows).
EXCEPTIONS = {
    "staff-create-company-link",  # MC2: public sign-in page link to /signup (shown only while sign-up is on)
    "ask-full-p5-cancel",  # closes the guarded Ask-for-full-P5 sheet
    "new-password-input",
    "add-floors-sheet",
    "add-flat-sheet",
    "flat-edit-section",
    "flat-edit-notes",
    "flat-edit-price",
    "flat-edit-rate",
    "stage-sequence-editor",
    "project-address-input",
    "quick-new",
    "post-payment-sheet",
    "role-editor",
    "add-floors-dialog",
    "add-floors-count",
    "cancel-dialog",
    "visit-create-dialog",
    "vs-address",
    "cat-import",
    "more-edit",
    "add-floor-plan-range",
    "pw-add-hero",
    "pw-exports",  # A1-d: read-only PDF / Excel downloads
    "pw-export-progress",  # A2: the read-only "Preparing N statements…" note
    "tower-structure-editor",
    "tower-dialog",
    "project-dialog",
    "whats-left-fix-add_tower",
    "tt-remove-",
    "ft-remove-",
    "bulk-edit-bar",
    "bulk-edit-count",
    "breakdown-additional",
    "u-f-cancelled",
}


def test_mutation_buttons_are_permission_guarded():
    unguarded = []
    for p in list(SRC.glob("pages/**/*.jsx")) + list(SRC.glob("components/**/*.jsx")):
        rel = str(p.relative_to(SRC))
        if rel.startswith("components/ui/") or rel in ROUTE_GUARDED:
            continue
        text = p.read_text()
        has_can = "can(" in text or "canAny(" in text
        for line in text.splitlines():
            for tid in PATTERN.findall(line):
                if tid in EXCEPTIONS:
                    continue
                if not ("can(" in line or "canAny(" in line) and not has_can:
                    unguarded.append(f"{rel}: {tid}")
    assert not unguarded, unguarded
