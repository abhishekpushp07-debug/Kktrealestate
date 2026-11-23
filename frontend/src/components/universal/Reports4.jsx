import { useEffect, useState } from "react";
import { toast } from "sonner";
import api from "@/lib/api";
import {
  Card,
  CsTowerTable,
  CustTable,
  DuesTable,
  Kpis,
  LinesTable,
  Table,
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
      {d.code} · {d.scope}
      {d.ties && (
        <span
          className={d.ties.every((t) => t.ok) ? "u-ties" : "text-red-700"}
          data-testid="u-report-ties"
        >
          {" "}
          ·{" "}
          {d.ties.every((t) => t.ok)
            ? "Ties to ledger ✓"
            : "A check does not tie — see Data quality"}
        </span>
      )}{" "}
      · {d.ms} ms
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
          <CsTowerTable x={d.towers} />
          <p className="mb-2 mt-5 text-sm font-semibold">Money from all sources</p>
          <Table
            id="cs-sources"
            head={["Source", "Amount"]}
            rows={(d.money_sources || []).map((m) => [m.source, m.value])}
            money={[1]}
            total={["Money from all sources", d.money_total]}
          />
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
              <DuesTable rows={g.rows} id={`dl-${g.tower}-${g.family ? "f" : "r"}`} />
            </div>
          ))}
        </Card>
      </div>
    );
  const order = d.method_order || [];
  const pmRows = d.groups.flatMap((g) => [
    ...g.months.map((m) => [g.project, m.month, ...order.map((k) => m[k] || 0), m.total]),
    [
      `${g.project} total`,
      "",
      ...order.map((k) => g.months.reduce((a, m) => a + (m[k] || 0), 0)),
      g.total,
    ],
  ]);
  return (
    <div className="space-y-6" data-testid="u-report-method-analysis">
      <Card
        id="pm"
        title="Payment method analysis"
        extra={<b className="u-sparkle tabular">{rs(d.total)}</b>}
      >
        {head}
        <p className="mb-2 text-sm font-semibold" data-testid="u-pm-period">
          {d.period?.from} to {d.period?.to} · project → month → method
        </p>
        <Table
          id="pm-tree"
          head={["Project", "Month", ...order, "Total"]}
          rows={pmRows}
          money={order.map((_, i) => i + 2).concat(order.length + 2)}
          total={[
            "All projects",
            "",
            ...order.map((k) => d.methods.find((m) => m.method === k)?.amount || 0),
            d.total,
          ]}
          sticky
        />
        <p className="mb-2 mt-5 text-sm font-semibold">By method</p>
        <Table
          id="pm-methods"
          head={["Method", "Receipts", "Amount"]}
          rows={d.methods.map((m) => [m.method, m.count, m.amount])}
          money={[2]}
        />
        <p className="mb-2 mt-5 text-sm font-semibold">Cheques &amp; DDs by state</p>
        <Table
          id="pm-cheques"
          head={["Cheque / DD", "Count", "Amount"]}
          rows={d.cheques.map((c) => [c.state, c.count, c.amount])}
          money={[2]}
        />
        <p className="mb-2 mt-5 text-sm font-semibold">Receipts</p>
        <Table
          id="pm-receipts"
          head={[
            "Receipt no.",
            "Document",
            "Date",
            "Customer",
            "Flat",
            "Method",
            "Reference",
            "Amount",
          ]}
          sticky
          rows={d.receipts
            .slice(0, 500)
            .map((r) => [
              r.receipt_number,
              r.document,
              r.date,
              r.customer,
              r.flat,
              r.method,
              r.reference,
              r.amount,
            ])}
          money={[7]}
          links={d.receipts.slice(0, 500).map((r) => `/bookings/${r.booking_id}`)}
        />
      </Card>
    </div>
  );
}
