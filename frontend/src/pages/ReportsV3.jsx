import { useMemo } from "react";
import { Link } from "react-router-dom";
import { Bookmark as BookmarkIcon } from "lucide-react";
import "@/styles/universal.css";
import { Bookmark } from "@/components/rc/Bookmark";
import { photoFor } from "@/components/rc/photos";
import { useFetch } from "@/hooks/useList";
import { fmtDate, inrShort } from "@/lib/format";
import { Skeleton } from "@/components/v2";
import { useHeadlines } from "@/pages/Reports";
import { UNIVERSAL_READY } from "@/lib/flags";
import { RoyalToggle, useRoyal, useRoyalClass } from "@/components/royal";
import { cn } from "@/lib/utils";
import { useAuth } from "@/context/AuthContext";
import { pressSiteReports, useSiteReports } from "@/lib/siteReports";

// RC REQ-816: each Classic segment takes its section colour (reports_plan_v3.md); RC-r1 REQ-827: Universal is
// rose & gold (hero: deepest "royal" rose) and only the Booking register card takes amethyst & gold
const SEG_TONE = {
  Customers: "cus",
  Finance: "fin",
  Bookings: "book",
  "Project & inventory": "inv",
  Leads: "lead",
};

function Tile({ t, head, tone, label }) {
  const to = t.live ? `/reports/v3/${t.key}` : t.legacy ? `/reports/${t.legacy}` : null;
  const fig = t.headline_paise != null ? inrShort(t.headline_paise / 100) : t.headline;
  const h = t.live ? { value: fig, caption: t.caption } : head;
  return (
    <Bookmark
      to={to}
      tone={tone}
      photo={photoFor(t.key, label)}
      label={label}
      caption={t.purpose}
      head={t.title}
      title={to ? t.purpose : "Coming soon"}
      testid={`hub-tile-${t.key}`}
      foot={
        <>
          <b data-testid={`hub-figure-${t.key}`}>
            {!to ? "soon" : h === undefined ? "…" : h ? h.value : "—"}
          </b>
          <small data-testid={`hub-caption-${t.key}`}>
            {!to ? "coming soon" : h ? h.caption : h === null ? "figure unavailable" : ""}
          </small>
        </>
      }
    />
  );
}

// R1-V: the nine Universal entry points — title, one-line purpose and the report's headline figure
const UNI_TILES = [
  [
    "finance",
    "Finance book",
    "Money in, money due and where it came from",
    "collections",
    "received this FY",
  ],
  [
    "inventory",
    "Inventory book",
    "Every flat by status, type and floor",
    "price-list",
    "unsold at list price",
  ],
  [
    "project",
    "Whole-project book",
    "One project, every section, one PDF",
    "booking-register",
    "booked value",
  ],
  [
    "company",
    "Whole-company book",
    "All projects together, for the owner",
    "outstanding",
    "balance due incl. other charges",
  ],
  [
    "customer",
    "Customer book",
    "One page per customer: plan, bills, receipts",
    "customer-status",
    "instalment dues",
  ],
  [
    "company-summary",
    "Company summary",
    "Towers, money from all sources and dues",
    "bills-vs-collection",
    "billed so far",
  ],
  [
    "tower-complete",
    "Tower complete",
    "One tower: stock, money, every customer",
    "stage-bills",
    "instalment dues",
  ],
  [
    "dues-list",
    "Payment dues list",
    "Who owes what, with phone, band and next due",
    "call-list",
    "balance due incl. other charges",
  ],
  [
    "method-analysis",
    "Payment method analysis",
    "Collections by project, month and method",
    "collections",
    "this FY",
  ],
];

/** REQ-274: Customer status one click on top, 5 segments × 10 tiles, saved views, control room. */
export default function ReportsHubV3() {
  const royal = useRoyal();
  const rc = useRoyalClass("r-royal-bg");
  const { can } = useAuth();
  const site = useSiteReports();
  const universal =
    UNIVERSAL_READY &&
    can("reports.outstanding.view|reports.universal.view") &&
    can("reports.cash_vs_account.view"); // UB5: also needs the P5 right
  const { data: pws } = useFetch(can("reports.*") ? "/powerful/sections" : null);
  const pw = new Set(pws?.sections || []);
  const { data, loading } = useFetch("/reports/v3");
  const { data: figs } = useFetch(universal ? "/universal/hub-figures" : null);
  const legacyKeys = useMemo(() => {
    const keys = new Set();
    for (const s of data?.segments || [])
      for (const t of s.tiles) if (!t.live && t.legacy) keys.add(t.legacy);
    for (const t of data?.control_room || []) if (t.legacy) keys.add(t.legacy);
    return [...keys].map((key) => ({ key }));
  }, [data]);
  const heads = useHeadlines(legacyKeys);
  if (loading || !data) return <Skeleton className="h-96 w-full" />;
  const one = data.segments.flatMap((s) => s.tiles).find((t) => t.key === data.one_click);
  return (
    <div className={cn(rc, "space-y-9")} ref={royal} data-testid="reports-hub">
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="e-title" data-testid="page-title">
            reports.
          </h1>
          <p className="e-sub" data-testid="hub-subtitle">
            {data.count} reports · as of {fmtDate(data.as_of)} · India time
          </p>
        </div>
        <RoyalToggle />
      </header>
      {universal && (
        <section data-testid="hub-universal">
          <p className="rc-grpcap">Universal</p>
          <Bookmark
            to="/reports/universal"
            tone="royal"
            hero
            label="Universal"
            caption="Every figure, every tower, one book — PDF or Excel"
            head="Universal report builder"
            testid="hub-universal-builder"
          />
          <div className="rc-row">
            {UNI_TILES.map(([k, title, purpose]) => {
              const h = figs?.[k];
              const fig = h ? inrShort(h.amount_paise / 100) : null;
              return (
                <Bookmark
                  key={k}
                  to={`/reports/universal?${k.includes("-") ? "report" : "preset"}=${k}`}
                  tone="book"
                  photo={photoFor(`uni:${k}`, "Universal")}
                  label="Universal"
                  caption={purpose}
                  head={title}
                  testid={k.includes("-") ? `hub-universal-${k}` : `hub-universal-preset-${k}`}
                  foot={
                    fig && (
                      <span data-testid={`hub-universal-fig-${k}`}>
                        <b>{fig}</b>
                        {h.label}
                      </span>
                    )
                  }
                />
              );
            })}
          </div>
        </section>
      )}
      {site.allowed && (
        <section data-testid="hub-site-reports">
          <p className="rc-grpcap">SitePe</p>
          <div className="rc-row">
            <Bookmark
              to="/site-reports"
              onClick={pressSiteReports}
              tone="book"
              photo={{ src: "/brand/cards/construction.webp", wide: false }}
              label="SitePe"
              caption="Construction reports of KKT's sites, live and read only"
              head="Site Reports"
              testid="hub-site-reports-card"
            />
          </div>
        </section>
      )}
      <section data-testid="hub-powerful">
        <p className="rc-grpcap">Powerful</p>
        <div className="rc-row">
          {pw.has("fin") && (
            <Bookmark
              to="/reports/powerful"
              tone="fin"
              photo={photoFor("powerful-entry", "Financials")}
              label="Powerful"
              caption="Financials — Money Position, Collections, Dues, GST, Forecast"
              head="Powerful reports"
              testid="hub-powerful-financials"
            />
          )}
          {pw.has("inv") && (
            <Bookmark
              to="/reports/powerful?s=inv"
              tone="inv"
              photo={photoFor("powerful-inv", "Inventories")}
              label="Powerful"
              caption="Inventories — Status board, Unsold stock, Type mix, Holds, Parking"
              head="Powerful Inventories"
              testid="hub-powerful-inventories"
            />
          )}
          {pw.has("prj") && (
            <Bookmark
              to="/reports/powerful?s=prj"
              tone="prj"
              photo={photoFor("powerful-prj", "Projects")}
              label="Powerful"
              caption="Projects — Snapshot, Construction vs billing, Next demands, Comparison, Milestones"
              head="Powerful Projects"
              testid="hub-powerful-projects"
            />
          )}
          {pw.has("enq") && (
            <Bookmark
              to="/reports/powerful?s=enq"
              tone="enq"
              photo={photoFor("powerful-enq", "Inquiries")}
              label="Powerful"
              caption="Inquiries — Funnel, Sources, Follow-ups, Site visits, Team pipeline"
              head="Powerful Inquiries"
              testid="hub-powerful-inquiries"
            />
          )}
          {pw.has("sal") && (
            <Bookmark
              to="/reports/powerful?s=sal"
              tone="sal"
              photo={photoFor("powerful-sal", "Sales & Bookings")}
              label="Powerful"
              caption="Sales & Bookings — Register, Velocity, Discounts, Team, Health"
              head="Powerful Sales & Bookings"
              testid="hub-powerful-sales"
            />
          )}
          {one && (
            <Bookmark
              to={`/reports/v3/${one.key}`}
              tone="cus"
              photo={photoFor(one.key, "Customers")}
              label="One click"
              caption={one.caption}
              head="Customer status"
              testid="hub-one-click"
              foot={
                <b>
                  {one.headline_paise != null ? inrShort(one.headline_paise / 100) : one.headline}
                </b>
              }
            />
          )}
        </div>
      </section>
      {data.views.length > 0 && (
        <section data-testid="hub-views">
          <p className="e-grpcap">
            Saved views <span>{data.views.length}</span>
          </p>
          <div className="flex flex-wrap gap-2">
            {data.views.map((v) => (
              <Link
                key={v.id}
                to={`/reports/v3/${v.report_key}?${new URLSearchParams(v.filters || {})}`}
                className="r3-chip"
                data-testid={`hub-view-${v.id}`}
              >
                <BookmarkIcon className="h-3 w-3" /> {v.name}
              </Link>
            ))}
          </div>
        </section>
      )}
      {data.segments.map((s) => (
        <section
          key={s.segment}
          data-testid={`hub-segment-${s.segment.toLowerCase().replace(/[^a-z]+/g, "-")}`}
        >
          <p className="e-grpcap">
            {s.segment} <span>{s.tiles.length}</span>
            <small
              className="ml-2 font-normal normal-case tracking-normal text-txt-muted"
              data-testid={`hub-summary-${s.segment.toLowerCase().replace(/[^a-z]+/g, "-")}`}
            >
              {s.tiles.length} reports
              {s.figure ? ` · ${s.figure.label} ${inrShort(s.figure.amount_paise / 100)}` : ""}
            </small>
          </p>
          <div className="rc-row">
            {s.tiles.map((t) => (
              <Tile
                key={t.key}
                t={t}
                head={heads[t.legacy]}
                tone={t.key === "booking-register" ? "uni" : SEG_TONE[s.segment] || "ctrl"}
                label={s.segment}
              />
            ))}
          </div>
        </section>
      ))}
      {data.control_room.length > 0 && (
        <section data-testid="hub-control-room">
          <p className="e-grpcap">Control room</p>
          <div className="rc-row">
            {data.control_room.map((t) => (
              <Tile key={t.key} t={t} head={heads[t.legacy]} tone="ctrl" label="Control room" />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
