import { useMemo } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowRight,
  Banknote,
  BookOpen,
  Bookmark,
  Building2,
  CreditCard,
  Landmark,
  LayoutGrid,
  ListChecks,
  Sparkles,
  Users,
} from "lucide-react";
import "@/styles/universal.css";
import { useFetch } from "@/hooks/useList";
import { fmtDate, inrShort } from "@/lib/format";
import { Skeleton } from "@/components/v2";
import { useHeadlines } from "@/pages/Reports";
import { UNIVERSAL_READY } from "@/lib/flags";
import { RoyalToggle, useRoyal, useRoyalClass } from "@/components/royal";
import { cn } from "@/lib/utils";

function Tile({ t, head, nav }) {
  const to = t.live ? `/reports/v3/${t.key}` : t.legacy ? `/reports/${t.legacy}` : null;
  const fig = t.headline_paise != null ? inrShort(t.headline_paise / 100) : t.headline;
  const h = t.live ? { value: fig, caption: t.caption } : head;
  return (
    <button
      type="button"
      onClick={() => to && nav(to)}
      disabled={!to}
      title={to ? t.purpose : "Coming soon"}
      className={`e-rtile ${to ? "" : "opacity-60"}`}
      data-testid={`hub-tile-${t.key}`}
    >
      <b data-testid={`hub-figure-${t.key}`}>
        {!to ? "soon" : h === undefined ? "…" : h ? h.value : "—"}
      </b>
      <span className="e-rname">{t.title}</span>
      <small data-testid={`hub-caption-${t.key}`}>
        {!to
          ? t.purpose
          : h
            ? h.caption
            : h === null
              ? "figure unavailable · tap to open"
              : t.purpose}
      </small>
    </button>
  );
}

// R1-V: the nine Universal entry points as tiles — icon, title, one-line purpose and the report's headline figure
const UNI_TILES = [
  [
    "finance",
    "Finance book",
    "Money in, money due and where it came from",
    Banknote,
    "collections",
    "received this FY",
  ],
  [
    "inventory",
    "Inventory book",
    "Every flat by status, type and floor",
    LayoutGrid,
    "price-list",
    "unsold at list price",
  ],
  [
    "project",
    "Whole-project book",
    "One project, every section, one PDF",
    BookOpen,
    "booking-register",
    "booked value",
  ],
  [
    "company",
    "Whole-company book",
    "All projects together, for the owner",
    Landmark,
    "outstanding",
    "balance due incl. other charges",
  ],
  [
    "customer",
    "Customer book",
    "One page per customer: plan, bills, receipts",
    Users,
    "customer-status",
    "instalment dues",
  ],
  [
    "company-summary",
    "Company summary",
    "Towers, money from all sources and dues",
    Building2,
    "bills-vs-collection",
    "billed so far",
  ],
  [
    "tower-complete",
    "Tower complete",
    "One tower: stock, money, every customer",
    ListChecks,
    "stage-bills",
    "instalment dues",
  ],
  [
    "dues-list",
    "Payment dues list",
    "Who owes what, with phone, band and next due",
    CreditCard,
    "call-list",
    "balance due incl. other charges",
  ],
  [
    "method-analysis",
    "Payment method analysis",
    "Collections by project, month and method",
    Banknote,
    "collections",
    "this FY",
  ],
];

/** REQ-274: Customer status one click on top, 5 segments × 10 tiles, saved views, control room. */
export default function ReportsHubV3() {
  const royal = useRoyal();
  const rc = useRoyalClass("r-royal-bg");
  const nav = useNavigate();
  const { data, loading } = useFetch("/reports/v3");
  const { data: figs } = useFetch(UNIVERSAL_READY ? "/universal/hub-figures" : null);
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
      <section className="r3-universal u-wrap" data-testid="hub-powerful">
        <p className="e-grpcap">
          Powerful <span>new</span>
        </p>
        <Link
          to="/reports/powerful"
          className="r3-oneclick mb-4"
          data-testid="hub-powerful-financials"
        >
          Financials — Money Position, Collections, Dues, GST, Forecast →
        </Link>
      </section>
      {UNIVERSAL_READY && (
        <section className="r3-universal u-wrap" data-testid="hub-universal">
          <p className="e-grpcap">
            Universal <span>first</span>
          </p>
          <Link
            to="/reports/universal"
            className="r3-oneclick mb-4"
            data-testid="hub-universal-builder"
          >
            <Sparkles className="h-5 w-5" />
            <span className="flex-1 text-left">
              <b>Universal report builder</b>
              <small>Every figure, every tower, one book — PDF or Excel</small>
            </span>
            <ArrowRight className="h-5 w-5" />
          </Link>
          <div className="u-hubgrid">
            {UNI_TILES.map(([k, title, purpose, Icon]) => {
              const h = figs?.[k];
              const fig = h ? inrShort(h.amount_paise / 100) : null;
              return (
                <Link
                  key={k}
                  to={`/reports/universal?${k.includes("-") ? "report" : "preset"}=${k}`}
                  className="u-hubtile"
                  data-testid={k.includes("-") ? `hub-universal-${k}` : `hub-universal-preset-${k}`}
                >
                  <Icon className="h-5 w-5" />
                  <b>{title}</b>
                  <small>{purpose}</small>
                  {fig && (
                    <em className="tabular" data-testid={`hub-universal-fig-${k}`}>
                      {fig} <span>{h.label}</span>
                    </em>
                  )}
                </Link>
              );
            })}
          </div>
        </section>
      )}
      {one && (
        <button
          type="button"
          className="r3-oneclick"
          onClick={() => nav(`/reports/v3/${one.key}`)}
          data-testid="hub-one-click"
        >
          <Sparkles className="h-5 w-5" />
          <span className="flex-1 text-left">
            <b>Customer status · one click</b>
            <small>{one.caption}</small>
          </span>
          <em className="tabular">
            {one.headline_paise != null ? inrShort(one.headline_paise / 100) : one.headline}
          </em>
          <ArrowRight className="h-5 w-5" />
        </button>
      )}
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
                <Bookmark className="h-3 w-3" /> {v.name}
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
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-5">
            {s.tiles.map((t) => (
              <Tile key={t.key} t={t} head={heads[t.legacy]} nav={nav} />
            ))}
          </div>
        </section>
      ))}
      {data.control_room.length > 0 && (
        <section data-testid="hub-control-room">
          <p className="e-grpcap">Control room</p>
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-5">
            {data.control_room.map((t) => (
              <Tile key={t.key} t={t} head={heads[t.legacy]} nav={nav} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
