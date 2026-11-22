import { useEffect, useState } from "react";
import { toast } from "sonner";
import api from "@/lib/api";
import {
  Card,
  CustTable,
  Kpis,
  LinesTable,
  Table,
  TowerTable,
  rs,
} from "@/components/universal/Sections";

export function Ties({ ties }) {
  if (!ties) return null;
  return (
    <Card id="checks" title="Data quality & checks">
      <Table
        id="ties"
        head={["Check", "Figure", "Compared with", "Result"]}
        rows={ties.map((t) => [t.check, String(t.a), String(t.b), t.ok ? "✓" : "✗"])}
      />
    </Card>
  );
}

function Grid({ grid }) {
  return grid.map((g) => (
    <div key={g.tower} className="mb-3">
      <p className="mb-1 text-sm font-semibold">{g.tower}</p>
      <div className="u-grid">
        {g.flats.map((f) => (
          <span
            key={f.flat}
            className="u-flat"
            title={`${f.flat} · ${f.status}`}
            style={{
              background:
                { Available: "#1F6F5C", Booked: "#14213D", Hold: "#D9A13B", Family: "#B8954A" }[
                  f.status
                ] || "#8A7A55",
            }}
          >
            {f.flat}
          </span>
        ))}
      </div>
    </div>
  ));
}

/** The four everyday reports (REQ-512…515): screen here, PDF / Excel through the same book engine. */
export function Report4({ k, f, title }) {
  const [d, setD] = useState(null);
  useEffect(() => {
    setD(null);
    api
      .post(`/universal/reports/${k}`, { filters: f })
      .then((r) => setD({ ...r.data, _k: k }))
      .catch(() => toast.error("Could not load the report"));
  }, [k, f]);
  if (!d || d._k !== k) return <div className="p-6 text-sm">Loading {title}…</div>;
  const head = (
    <p className="text-xs text-[var(--u-muted)]" data-testid="u-report-meta">
      {d.code} · {d.scope} · {d.ms} ms
    </p>
  );
  if (k === "company-summary")
    return (
      <div className="space-y-6" data-testid="u-report-company-summary">
        <Card
          id="cs"
          title="Company summary"
          extra={<b className="u-sparkle tabular">{rs(d.money_total)}</b>}
        >
          {head}
          <TowerTable x={d.towers} />
          <p className="mb-2 mt-5 text-sm font-semibold">Regular / Family / All</p>
          <LinesTable lines={d.lines} />
          <p className="mb-2 mt-5 text-sm font-semibold">Project-loan disbursements</p>
          <Table
            id="cs-disb"
            head={["Date", "Tower", "Amount"]}
            rows={d.disbursements.map((x) => [x.date, x.tower, x.amount])}
            money={[2]}
          />
        </Card>
        <Ties ties={d.ties} />
      </div>
    );
  if (k === "tower-complete")
    return (
      <div className="space-y-6" data-testid="u-report-tower-complete">
        <Card id="tc" title="Tower complete">
          {head}
          <Kpis kpis={d.kpis} f={f} />
          <div className="mt-5">
            <Grid grid={d.grid} />
          </div>
          <LinesTable lines={d.lines} />
          <p className="mb-2 mt-5 text-sm font-semibold">Regular customers</p>
          <CustTable rows={d.regular} id="tc-regular" />
          {d.family.length > 0 && (
            <>
              <p className="mb-2 mt-5 text-sm font-semibold">Family</p>
              <CustTable rows={d.family} id="tc-family" />
            </>
          )}
        </Card>
        <Ties ties={d.ties} />
      </div>
    );
  if (k === "dues-list")
    return (
      <div className="space-y-6" data-testid="u-report-dues-list">
        <Card
          id="dl"
          title="Payment dues list"
          extra={<b className="u-sparkle tabular">{rs(d.total)}</b>}
        >
          {head}
          {d.groups.map((g) => (
            <div key={`${g.project}-${g.tower}-${g.family}`} className="mt-4">
              <p className="mb-1 text-sm font-semibold">
                {g.family ? "Family · " : ""}
                {g.project} · {g.tower} · {rs(g.subtotal)}
              </p>
              <CustTable rows={g.rows} id={`dl-${g.tower}-${g.family ? "f" : "r"}`} />
            </div>
          ))}
        </Card>
      </div>
    );
  return (
    <div className="space-y-6" data-testid="u-report-method-analysis">
      <Card id="pm" title="Payment method analysis">
        {head}
        <Table
          id="pm-methods"
          head={["Method", "Receipts", "Amount"]}
          rows={d.methods.map((m) => [m.method, m.count, m.amount])}
          money={[2]}
        />
        <p className="mb-2 mt-5 text-sm font-semibold">Receipts</p>
        <Table
          id="pm-receipts"
          head={["Date", "Customer", "Flat", "Method", "Document", "Reference", "Amount"]}
          rows={d.receipts
            .slice(0, 500)
            .map((r) => [r.date, r.customer, r.flat, r.method, r.document, r.reference, r.amount])}
          money={[6]}
          links={d.receipts.slice(0, 500).map((r) => `/bookings/${r.booking_id}`)}
        />
      </Card>
    </div>
  );
}
