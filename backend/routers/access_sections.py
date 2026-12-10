"""B1 section access: ONE mapping source. Sections → subsections → (Reports) groups → reports, each node with its See and
Can-change codes. A view over today's permission codes: it never changes how a code is enforced. Special powers are
never inside a node (Q-166); codes no node covers stay "advanced only" and are kept as they are on save (REQ-900/901)."""

from functools import lru_cache

from permissions import LABELS, LEGACY_EXPANSION, PERMISSION_GROUPS, PERMISSION_SET

SPECIALS = [
    ("p5_view", "P5 visibility", "Sees P5 figures everywhere: the cash vs account split, P5 shares and P5 words.",
     ["reports.cash_vs_account.view"]),
    ("p5_export", "P5 export", "Downloads the Cash vs account (P5) report.", ["reports.cash_vs_account.export"]),
    ("kyc_reveal", "KYC full number reveal", "Sees full KYC numbers (each reveal is audited).", ["sales.kyc.reveal"]),
    ("hold_any", "Change anyone's hold", "Releases or changes holds placed by other staff.",
     ["inventory.hold.release_any"]),
    ("real_status", "See real flat status", "Sees the real flat status behind the display status (unmasked).",
     ["inventory.real_status.view"]),
    ("waiver_approve", "Approve waivers", "Approves money being waived from a customer's dues.",
     ["finance.waiver.approve"]),
    ("refund_money", "Approve and pay refunds", "Approves and pays money back to customers.",
     ["finance.refund.approve", "finance.refund.pay"]),
    ("access_admin", "Change roles and access", "Changes what any role or user may see and do.",
     ["admin.role.create", "admin.role.edit", "admin.role.delete", "admin.access_control.manage"]),
    ("data_erase", "Erase or purge data", "Permanently erases customer data or purges records.",
     ["admin.data.erase", "admin.data.purge"]),
]  # fmt: skip
SPECIAL_CODES = {c for s in SPECIALS for c in s[3]}
NOT_A_CODE = [  # role-based powers: shown for clarity, never grantable by any tick
    ("Approve own waivers", "Super Admin only (role-based, not a permission code)."),
    ("Agreement with P5 still due", "Owner or Super Admin only (role-based, not a permission code)."),
]


def _n(id_, label, see=(), change=(), children=None, note=None):
    out = {"id": id_, "label": label, "see": list(see), "change": list(change)}
    if children is not None:
        out["children"] = children
    if note:
        out["note"] = note
    return out


def _feature(module: str, feature: str, label: str) -> dict:
    codes = [
        c
        for c in sorted(PERMISSION_SET)
        if c.startswith(f"{module}.{feature}.") and c not in SPECIAL_CODES and c not in LEGACY_EXPANSION
    ]  # legacy codes are re-mapped at runtime (rbac), so a tick only ever offers the code that is really enforced
    see = [c for c in codes if c.rsplit(".", 1)[1] in ("view", "view_masked")]
    return _n(f"{module}.{feature}", label, see, [c for c in codes if c not in see])


def _masters() -> list[dict]:
    feats = []
    for group, perms in PERMISSION_GROUPS:
        for code, _label in perms:
            m, f, _a = code.split(".", 2)
            if m == "masters" and (f, group) not in feats:
                feats.append((f, group))
    return [_feature("masters", f, f.replace("_", " ").capitalize()) for f, _g in feats]


def _reports() -> list[dict]:
    from reports_v3.registry import CONTROL_ROOM, REGISTRY, SEGMENTS
    from routers import powerful as pw
    from services.report_access import gate  # B1b REQ-908: the one report gate

    def rep(id_, label, rid, spec=None):
        shared, own = gate(rid, spec)
        if own is None:
            return _n(id_, label, note="Needs the Special power: P5 visibility")
        change, change_any = [], []
        if spec is not None:
            change = [own.rsplit(".", 1)[0] + ".export"]
            change_any = [c for c in (spec["export_permission"], *spec.get("export_any", ())) if c not in SPECIAL_CODES]
        out = _n(id_, label, [own], change)
        out["any"] = list(shared)  # B1b: today's shared code(s) — the report also opens with any of them
        if change_any:
            out["change_any"] = change_any
        return out

    def shared_leaf(code):
        exp = code.replace(".view", ".export")
        return _n(f"reports.shared.{code}", f"Shared: {LABELS.get(code, code)} — opens every report that uses it", [code],
                  [exp] if exp in PERMISSION_SET and exp not in SPECIAL_CODES else [])  # fmt: skip

    powerful = [
        _n(
            f"reports.powerful.{k}",
            name,
            children=[rep(f"reports.powerful.{r['code']}", f"{r['code']} {r['name']}", r["code"]) for r in rs],
        )  # fmt: skip
        for k, name, rs in pw.SECTIONS
    ]
    classic = [
        _n(
            f"reports.classic.{seg}",
            seg,
            children=[
                rep(f"reports.classic.{key}", spec["title"], key, spec)
                for key, spec in REGISTRY.items()
                if spec["segment"] == seg
            ],
        )  # fmt: skip
        for seg in SEGMENTS
    ]
    control = [_n(f"reports.control.{k}", t, [p]) for k, t, _d, _l, p in CONTROL_ROOM]
    leaves_ = [x for g in powerful + classic for x in g["children"]] + [rep("reports.universal", "Universal reports",
                                                                             "universal")]  # fmt: skip
    shared = sorted({c for x in leaves_ for c in x.get("any", [])} - SPECIAL_CODES)
    return [
        _n("reports.powerful", "Powerful reports", children=powerful),
        leaves_[-1],
        _n("reports.classic", "Classic reports", children=classic),
        _n("reports.control", "Control room", children=control),
        _n(
            "reports.shared",
            "Shared report codes (each opens a whole family, and older screens)",
            children=[shared_leaf(c) for c in shared],
        ),  # fmt: skip
    ]


def pw_universal_perm() -> str:
    from routers.universal import PERM

    return PERM


@lru_cache(maxsize=1)
def tree() -> list[dict]:
    f = _feature
    return [
        _n("home", "Home", children=[_n("home.dashboard", "Home dashboard", ["masters.project.view"])]),
        _n(
            "projects",
            "Projects",
            children=[
                _n(
                    "projects.all",
                    "All projects and flats",
                    ["masters.project.view"],
                    ["masters.project.create", "masters.project.edit"],
                ),
                _n(
                    "projects.building",
                    "Building view and flat status",
                    ["masters.flat.view"],
                    [
                        "masters.flat.create",
                        "masters.flat.edit",
                        "inventory.block.set",
                        "inventory.category.set",
                        "inventory.display.set",
                        "inventory.hold.create",
                        "inventory.hold.release",
                    ],
                ),
            ],
        ),  # fmt: skip
        _n(
            "customers",
            "Customers",
            children=[
                f("sales", "customer", "Customers"),
                f("sales", "lead", "Leads"),
                f("sales", "site_visit", "Site visits"),
                f("sales", "kyc", "KYC (masked)"),
            ],
        ),  # fmt: skip
        _n(
            "bookings",
            "Bookings",
            children=[
                _n(
                    "bookings.all",
                    "All bookings",
                    ["sales.booking.view"],
                    [
                        "sales.booking.create",
                        "sales.booking.edit",
                        "sales.booking.cancel",
                        "sales.booking.transfer",
                        "sales.booking.export",
                        "sales.hold.create",
                        "sales.hold.release",
                    ],
                ),
                f("sales", "agreement", "Agreement desk"),
            ],
        ),  # fmt: skip
        _n(
            "payments",
            "Payments",
            children=[
                _n(
                    "payments.received",
                    "Received",
                    ["finance.payment.view", "finance.receipt.download"],
                    [
                        "finance.payment.create",
                        "finance.payment.reverse",
                        "finance.payment.export",
                        "finance.receipt.print",
                        "finance.cheque.bounce",
                        "finance.cheque.clear",
                    ],
                ),
                _n(
                    "payments.bills",
                    "Bills raised",
                    ["demands.register.view", "finance.demand.view"],
                    [
                        "demands.register.create",
                        "demands.register.print",
                        "demands.register.void",
                        "finance.demand.create",
                        "finance.demand.export",
                        "finance.demand.void",
                    ],
                ),
                f("finance", "roznamcha", "Roznamcha"),
                f("finance", "ledger", "Ledger"),
                f("finance", "refund", "Refunds"),
                f("finance", "waiver", "Waivers"),
            ],
        ),  # fmt: skip
        _n(
            "construction",
            "Construction",
            children=[
                f("construction", "update", "Construction updates"),
                f("construction", "stage", "Stages"),
                f("construction", "photo", "Photos"),
                f("construction", "notice", "Notices"),
            ],
        ),  # fmt: skip
        _n("documents", "Documents", children=[f("documents", "document", "Documents")]),
        _n("family", "Family", children=[f("finance", "family", "Family")]),
        _n("project_loans", "Project loans", children=[f("finance", "project_loan", "Project loans")]),
        _n("reports", "Reports", children=_reports()),
        _n("masters", "Masters", children=_masters()),
        _n(
            "admin",
            "Admin",
            children=[
                f("admin", "settings", "Settings"),
                f("admin", "user", "Users"),
                _n("admin.role", "Roles", ["admin.role.view"]),
                f("admin", "audit", "Audit log"),
                _n("admin.history", "Global history", ["admin.history.view"], ["admin.history.export"]),  # B2
                f("admin", "system_health", "System health"),
                f("admin", "definitions", "Definitions"),
                f("admin", "documentation", "Documentation"),
                f("messaging", "message", "Messaging"),
                _n(
                    "admin.service",
                    "Service requests",
                    ["service.ticket.view"],
                    [
                        c
                        for c in sorted(PERMISSION_SET)
                        if c.startswith("service.")
                        and c not in ("service.ticket.view", "service.portal.view", "service.portal.manage")
                    ],
                ),
                f("service", "portal", "Customer portal"),
                f("website", "cms", "Website"),
            ],
        ),  # fmt: skip
    ]


def leaves(nodes=None):
    for n in tree() if nodes is None else nodes:
        if "children" in n:
            yield from leaves(n["children"])
        else:
            yield n


def covered() -> set[str]:
    return {c for n in leaves() for c in n["see"] + n["change"]}


def advanced_only() -> list[str]:
    return sorted(PERMISSION_SET - covered() - SPECIAL_CODES)


def family() -> dict[str, list[str]]:
    """Code → labels of the report leaves it opens (own see codes and today's shared codes)."""
    out: dict[str, list[str]] = {}
    for n in leaves():
        if n["id"].startswith("reports.shared."):
            continue
        for c in n["see"] + n.get("any", []):
            out.setdefault(c, []).append(n["label"])
    return out


UNI_NOTE = {False: "Needs P5 report right — P5 report ka right bhi chahiye", True: "Needs the Cash report right too"}


def _uni_note(ns: list[dict], note: str) -> list[dict]:
    """UB5 (JRN-815): the Universal book line says it also needs the P5 right (a copy: tree() is cached; `note` stays
    for lines that cannot be ticked)."""
    return [
        {**n, "also_needs": note} if n["id"] == "reports.universal"
        else {**n, "children": _uni_note(n["children"], note)} if "children" in n else n
        for n in ns
    ]  # fmt: skip


def payload() -> dict:
    from services import wording

    fam = family()
    for n in leaves():
        n["shares"] = sorted({lbl for c in n["see"] + n.get("any", []) for lbl in fam.get(c, []) if lbl != n["label"]})
    return {
        "tree": _uni_note(tree(), UNI_NOTE[wording.is_standard()]),
        "specials": [{"id": i, "label": lbl, "warning": w, "codes": cs} for i, lbl, w, cs in SPECIALS],
        "not_a_code": [{"label": lbl, "why": w} for lbl, w in NOT_A_CODE],
        "advanced_only": advanced_only(),
        "code_labels": {c: LABELS.get(c, c) for n in leaves() for c in n.get("any", []) + n.get("change_any", [])},
    }


def words(added: set[str], removed: set[str]) -> dict:
    """The save summary in section words: each leaf gained / lost, by See or Can change; specials by name."""

    def path_of():
        out = {}

        def walk(ns, trail):
            for n in ns:
                t = [*trail, n["label"]]
                if "children" in n:
                    walk(n["children"], t)
                else:
                    out[n["id"]] = (" → ".join(t), n)

        walk(tree(), [])
        return out

    def side(codes):
        lines = []
        for path, n in path_of().values():
            for kind in ("see", "change"):
                hit = [c for c in n[kind] if c in codes]
                if hit:
                    lines.append(f"{path} ({'See' if kind == 'see' else 'Can change'}: {len(hit)} of {len(n[kind])})")
        fam = family()
        lines += [f"Shared access “{LABELS.get(c, c)}”: it opens {', '.join(fam[c][:6])}{' …' if len(fam[c]) > 6 else ''}"
                  for c in sorted(codes) if c in fam and len(fam[c]) > 1]  # fmt: skip
        lines += [f"Special power: {lbl}" for _i, lbl, _w, cs in SPECIALS if set(cs) & codes]
        lines += [f"Advanced: {c}" for c in sorted(codes & set(advanced_only()))]
        return lines

    out = {"adding": side(added), "removing": side(removed)}
    fam, notes = family(), []
    for c in sorted(removed):
        if c in fam and len(fam[c]) > 1 and added:
            kept = [n["label"] for _p, n in path_of().values() if c in n.get("any", []) and set(n["see"]) & added]
            gone = [x for x in fam[c] if x not in kept]
            notes.append(
                f"“{LABELS.get(c, c)}” was shared by {len(fam[c])} reports, so it is swapped: "
                f"{', '.join(kept) or 'none'} stay open with their own access; {', '.join(gone) or 'none'} close."
            )
    if notes:
        out["note"] = " ".join(notes)
    return out
