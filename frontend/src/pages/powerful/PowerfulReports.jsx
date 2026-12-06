import { useMemo, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import api from "@/lib/api";
import { businessToday } from "@/lib/businessDay";
import { useFetch } from "@/hooks/useList";
import "@/styles/powerful.css";
import { Crown, Tabs } from "@/components/powerful/Shell";
import { FilterBar } from "@/components/powerful/FilterBar";
import { SavedViews } from "@/components/powerful/SavedViews";
import { Drill } from "@/components/powerful/Drill";
import { Exports } from "@/components/powerful/Exports";
import { SECTION, SEC_NAME, makeJewels, secOf, secVars } from "@/components/powerful/theme";
import { Bookmark } from "@/components/rc/Bookmark";
import { photoFor } from "@/components/rc/photos";
import { inr } from "@/lib/pwcharts";
import { FIN1_TABS, Fin1 } from "./Fin1";
import { FIN2_TABS, Fin2 } from "./Fin2";
import { FIN3_TABS, Fin3 } from "./Fin3";
import { FIN4_TABS, FIN5_TABS, Fin4, Fin5 } from "./Fin45";
import { CUS1_TABS, Cus1 } from "./Cus1";
import { CUS2_TABS, Cus2 } from "./Cus2";
import { CUS3_TABS, Cus3 } from "./Cus3";
import { CUS4_TABS, CUS5_TABS, Cus4, Cus5 } from "./Cus45";
import {
  INV1_TABS,
  INV2_TABS,
  INV3_TABS,
  INV4_TABS,
  INV5_TABS,
  Inv1,
  Inv2,
  Inv3,
  Inv4,
  Inv5,
} from "./Inv";
import {
  PRJ1_TABS,
  PRJ2_TABS,
  PRJ3_TABS,
  PRJ4_TABS,
  PRJ5_TABS,
  Prj1,
  Prj2,
  Prj3,
  Prj4,
  Prj5,
} from "./Prj";
import {
  ENQ1_TABS,
  ENQ2_TABS,
  ENQ3_TABS,
  ENQ4_TABS,
  ENQ5_TABS,
  Enq1,
  Enq2,
  Enq3,
  Enq4,
  Enq5,
  EnqPeriod,
} from "./Enq";
import {
  SAL1_TABS,
  SAL2_TABS,
  SAL3_TABS,
  SAL3_TABS_AO,
  SAL4_TABS,
  SAL5_TABS,
  Sal1,
  Sal2,
  Sal3,
  Sal4,
  Sal5,
} from "./Sal";

const EMPTY = {
  projects: [],
  towers: [],
  flat_types: [],
  floor_bands: [],
  facing: [],
  customer_type: [],
  sales: [],
  statuses: [],
  modes: [],
  banks: [],
  clearing: [],
  received_by: [],
  sources: [],
  as_of: null,
  from_date: null,
  to_date: null,
};
const TABS = {
  "FIN-1": FIN1_TABS,
  "FIN-2": FIN2_TABS,
  "FIN-3": FIN3_TABS,
  "FIN-4": FIN4_TABS,
  "FIN-5": FIN5_TABS,
  "CUS-1": CUS1_TABS,
  "CUS-2": CUS2_TABS,
  "CUS-3": CUS3_TABS,
  "CUS-4": CUS4_TABS,
  "CUS-5": CUS5_TABS,
  "INV-1": INV1_TABS,
  "INV-2": INV2_TABS,
  "INV-3": INV3_TABS,
  "INV-4": INV4_TABS,
  "INV-5": INV5_TABS,
  "PRJ-1": PRJ1_TABS,
  "PRJ-2": PRJ2_TABS,
  "PRJ-3": PRJ3_TABS,
  "PRJ-4": PRJ4_TABS,
  "PRJ-5": PRJ5_TABS,
  "ENQ-1": ENQ1_TABS,
  "ENQ-2": ENQ2_TABS,
  "ENQ-3": ENQ3_TABS,
  "ENQ-4": ENQ4_TABS,
  "ENQ-5": ENQ5_TABS,
  "SAL-1": SAL1_TABS,
  "SAL-2": SAL2_TABS,
  "SAL-3": SAL3_TABS,
  "SAL-4": SAL4_TABS,
  "SAL-5": SAL5_TABS,
};
const VIEWS = {
  "FIN-1": Fin1,
  "FIN-2": Fin2,
  "FIN-3": Fin3,
  "FIN-4": Fin4,
  "FIN-5": Fin5,
  "CUS-1": Cus1,
  "CUS-2": Cus2,
  "CUS-3": Cus3,
  "CUS-4": Cus4,
  "CUS-5": Cus5,
  "INV-1": Inv1,
  "INV-2": Inv2,
  "INV-3": Inv3,
  "INV-4": Inv4,
  "INV-5": Inv5,
  "PRJ-1": Prj1,
  "PRJ-2": Prj2,
  "PRJ-3": Prj3,
  "PRJ-4": Prj4,
  "PRJ-5": Prj5,
  "ENQ-1": Enq1,
  "ENQ-2": Enq2,
  "ENQ-3": Enq3,
  "ENQ-4": Enq4,
  "ENQ-5": Enq5,
  "SAL-1": Sal1,
  "SAL-2": Sal2,
  "SAL-3": Sal3,
  "SAL-4": Sal4,
  "SAL-5": Sal5,
};
const HUB = {
  fin: ["Financials", "Where is our money, who owes it, and what comes next?"],
  cus: ["Customers", "Who are our customers, how do they pay, and whom do we call today?"],
  inv: ["Inventories", "What is sold, held and free, and what is the rest worth?"],
  prj: ["Projects", "How is each project doing, what is billed, and what comes next?"],
  enq: ["Inquiries", "How do inquiries turn into bookings, and who follows up on time?"],
  sal: [
    "Sales & Bookings",
    "What did we sell, at what price, by whom, and which bookings need care?",
  ],
};
const EXTRA = {
  "FIN-2": (m) => [
    ["modes", "Mode", m.modes],
    ["banks", "Bank", m.banks.map((x) => ({ id: x, name: x }))],
    ["clearing", "Cleared / in hand / bounced", m.clearing.map((x) => ({ id: x, name: x }))],
    ["received_by", "Received by", m.received_by],
  ],
};

function Sections({ meta, on, onPick }) {
  return (
    <nav className="pw-secs" data-testid="pw-sections">
      {meta.sections.map((s) => (
        <button
          key={s.key}
          className="pw-sec"
          data-on={s.key === on}
          style={secVars(SECTION[s.key])}
          onClick={() => onPick(s.key)}
          data-testid={`pw-section-${s.key}`}
        >
          {s.name}
        </button>
      ))}
    </nav>
  );
}

function Hub({ meta }) {
  const [sp, setSp] = useSearchParams();
  const secs = meta.sections || [{ key: "fin", name: "Financials", reports: meta.reports }];
  const sec = secs.find((s) => s.key === sp.get("s")) || secs[0];
  // RC REQ-818/821: names render at once; live figures fade in, and on a slow or failed call the name stays
  const hl = useQuery({
    queryKey: ["powerful", "headlines"],
    queryFn: () => api.get("/powerful/headlines", { timeout: 4000 }).then((r) => r.data.cards),
    staleTime: 30_000,
    retry: false,
  });
  const figOf = (c) => {
    const x = hl.data?.[c];
    if (!x) return null;
    if (c === "PRJ-2" && x.value === 0) return "All billed ✓"; // REQ-865: a 0 here is good news
    return x.kind === "money"
      ? inr(x.value)
      : x.kind === "percent"
        ? `${x.value} %`
        : x.value.toLocaleString("en-IN");
  };
  return (
    <div className="pw" style={secVars(SECTION[sec.key])} data-testid="pw-hub">
      <Sections meta={{ sections: secs }} on={sec.key} onPick={(k) => setSp({ s: k })} />
      <div className="pw-crown">
        <div className="rc">Reports · Powerful</div>
        <h1 data-testid="pw-hub-title">{HUB[sec.key][0]}</h1>
        <div className="q">“{HUB[sec.key][1]}”</div>
      </div>
      <div className="rc-row" style={{ marginTop: 14 }}>
        {sec.reports.map((r) => {
          const fig = r.ready && figOf(r.code);
          return (
            <Bookmark
              key={r.code}
              to={r.ready ? `/reports/powerful/${r.code}` : null}
              tone={sec.key}
              photo={photoFor(r.code, SEC_NAME[sec.key])}
              label={SEC_NAME[sec.key]}
              caption={r.question}
              head={r.name}
              fig={fig && <span data-testid={`pw-hub-fig-${r.code}`}>{fig}</span>}
              sub={fig ? `${hl.data[r.code].label} · ${r.code} ${r.name}` : r.code}
              testid={`pw-hub-${r.code}`}
            />
          );
        })}
      </div>
      <p className="sub" style={{ marginTop: 14 }}>
        <Link to="/reports" data-testid="pw-classic-link">
          Classic reports and Universal stay as they are →
        </Link>
      </p>
    </div>
  );
}

function Report({ code, meta }) {
  const [sp, setSp] = useSearchParams();
  const [filters, setFilters] = useState(EMPTY);
  const [drill, setDrill] = useState(null);
  // REQ-891: a no-P5 viewer sees only SAL-3's Price changes tab
  const tabs = (code === "SAL-3" && meta.account_only ? SAL3_TABS_AO : TABS[code]).filter(
    ([k]) => !(meta.account_only && k === "p5acc"),
  );
  const tab = tabs.some(([k]) => k === sp.get("tab")) ? sp.get("tab") : tabs[0][0];
  const J = useMemo(() => makeJewels(meta), [meta]);
  const sec = secOf(code);
  const q = useQuery({
    queryKey: ["powerful", code, filters],
    queryFn: () => api.post(`/powerful/${sec}/${code}`, { filters }).then((r) => r.data),
    staleTime: 30_000,
  });
  const r = q.data;
  const View = VIEWS[code];
  const lo = useFetch(sec === "enq" ? "/powerful/lead-options" : null).data;
  const extra =
    sec === "enq" && lo
      ? [
          ["sources", "Source", lo.source],
          ["sales", "Sales person", lo.owner],
        ]
      : EXTRA[code]?.(meta) || [];
  return (
    <div className="pw" style={secVars(SECTION[sec])} data-testid={`pw-report-${code}`}>
      <p className="sub" style={{ margin: "0 0 8px" }}>
        <Link
          to={sec === "fin" ? "/reports/powerful" : `/reports/powerful?s=${sec}`}
          data-testid="pw-back"
        >
          ← {SEC_NAME[sec]}
        </Link>
      </p>
      <Exports code={code} filters={filters} />
      {r ? (
        <Crown
          section={SEC_NAME[sec]}
          r={{ ...r, today: businessToday() }}
          asOf={filters.as_of || r.as_of}
          onAsOf={(v) =>
            setFilters(
              ["FIN-2", "FIN-4"].includes(code)
                ? {
                    ...filters,
                    to_date: v || null,
                    from_date: filters.from_date > v ? null : filters.from_date,
                  }
                : { ...filters, as_of: v || null },
            )
          }
        />
      ) : (
        <div className="pw-crown">
          <h1>Loading…</h1>
        </div>
      )}
      {meta.account_only && (
        <div className="pw-ao" data-testid="pw-account-only-banner">
          Account figures
        </div>
      )}
      <FilterBar
        meta={meta}
        extra={extra}
        scope={
          sec === "enq" ? "All projects · all sources · all sales people · all leads" : undefined
        }
        filters={filters}
        onApply={setFilters}
        saved={
          <SavedViews
            report={code}
            filters={filters}
            tab={tab}
            onPick={(v) => {
              setFilters({ ...EMPTY, ...v.filters });
              if (v.tab) setSp({ tab: v.tab });
            }}
          />
        }
      />
      {sec === "enq" && <EnqPeriod filters={filters} setFilters={setFilters} />}
      <Tabs tabs={tabs} on={tab} onTab={(k) => setSp({ tab: k })} />
      <div className="pw-pane" key={tab} data-testid={`pw-pane-${tab}`}>
        {q.isError ? (
          <div className="pw-panel" data-testid="pw-error">
            {sec === "fin"
              ? "Could not load this report."
              : "This report could not load — try again"}
          </div>
        ) : r ? (
          <View
            tab={tab}
            r={r}
            J={J}
            ao={r.account_only}
            onDrill={setDrill}
            filters={filters}
            setFilters={setFilters}
          />
        ) : (
          <div className="pw-panel">Loading…</div>
        )}
      </div>
      {drill && (
        <Drill code={code} filters={filters} target={drill} onClose={() => setDrill(null)} />
      )}
    </div>
  );
}

export default function PowerfulReports() {
  const { code } = useParams();
  const { data: meta, error } = useFetch("/powerful/meta");
  if (error)
    return (
      <div className="pw" data-testid="pw-denied">
        You do not have access to Powerful reports.
      </div>
    );
  if (!meta)
    return (
      <div className="pw" data-testid="pw-loading">
        Loading…
      </div>
    );
  const ok =
    code && TABS[code] && (meta.sections || []).some((s) => s.reports.some((x) => x.code === code));
  return ok ? <Report code={code} meta={meta} /> : <Hub meta={meta} />;
}
