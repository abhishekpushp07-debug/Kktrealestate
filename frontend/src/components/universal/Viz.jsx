// R1-V: Elite infographics on screen — hero figure, collection ring, waterfall, donut with centre total, sparkline.
import {
  Bar,
  BarChart,
  Cell,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export function Hero({ label, value, sub, id }) {
  return (
    <div className="u-herofig" data-testid={`u-hero-${id}`}>
      <small>{label}</small>
      <b className="u-sparkle">{value}</b>
      <span className="u-star" aria-hidden="true" />
      {sub && <p>{sub}</p>}
    </div>
  );
}

export function Spark({ vals }) {
  if (!vals || vals.length < 2) return null;
  const lo = Math.min(...vals);
  const span = Math.max(...vals) - lo || 1;
  const pts = vals.map((v, i) => `${(i * 60) / (vals.length - 1)},${18 - ((v - lo) / span) * 16}`);
  return (
    <svg className="u-spark" width="62" height="20" viewBox="0 0 62 20" aria-hidden="true">
      <polyline points={pts.join(" ")} fill="none" stroke="var(--u-emerald)" strokeWidth="1.4" />
      <circle
        cx={pts.at(-1).split(",")[0]}
        cy={pts.at(-1).split(",")[1]}
        r="2"
        fill="var(--u-emerald)"
      />
    </svg>
  );
}

export function Ring({ pct, label, lines, id }) {
  const r = 46;
  const c = 2 * Math.PI * r;
  const p = Math.max(0, Math.min(pct, 100));
  return (
    <div className="flex items-center gap-5" data-testid={`u-ring-${id}`}>
      <svg width="120" height="120" viewBox="0 0 120 120">
        <circle cx="60" cy="60" r={r} fill="none" stroke="var(--u-gold-soft)" strokeWidth="10" />
        <circle
          cx="60"
          cy="60"
          r={r}
          fill="none"
          stroke="var(--u-emerald)"
          strokeWidth="10"
          strokeDasharray={`${(c * p) / 100} ${c}`}
          transform="rotate(-90 60 60)"
          strokeLinecap="round"
        />
        <text x="60" y="62" textAnchor="middle" className="u-ring-v">
          {p.toFixed(1)} %
        </text>
        <text x="60" y="78" textAnchor="middle" className="u-ring-s">
          collected
        </text>
      </svg>
      <div className="text-sm">
        <div className="font-semibold">{label}</div>
        {lines.map((l) => (
          <div key={l} className="tabular text-[var(--u-muted)]">
            {l}
          </div>
        ))}
      </div>
    </div>
  );
}

const WF = ["#1F6F5C", "#B8954A", "#5B7DB1", "#D9C08A", "#8A7A55"];
export function Waterfall({ steps, total, label, fmt }) {
  let acc = 0;
  const data = steps.map((s) => {
    const row = { name: s.source, base: acc, value: Math.max(s.value, 0) };
    acc += row.value;
    return row;
  });
  data.push({ name: label, base: 0, value: total, last: true });
  return (
    <div data-testid="u-waterfall">
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={data} margin={{ top: 24, left: 8, right: 8 }}>
          <XAxis
            dataKey="name"
            tick={{ fontSize: 10.5 }}
            interval={0}
            angle={-28}
            textAnchor="end"
            height={64}
            tickFormatter={(s) =>
              s.replace("Customers · ", "").replace("Money from all sources", "Total")
            }
          />
          <YAxis tick={{ fontSize: 11 }} tickFormatter={fmt} width={74} />
          <Tooltip formatter={(v, n) => (n === "base" ? null : fmt(v))} />
          <Bar dataKey="base" stackId="w" fill="transparent" isAnimationActive={false} />
          <Bar dataKey="value" stackId="w" radius={[3, 3, 0, 0]}>
            {data.map((d, i) => (
              <Cell key={d.name} fill={d.last ? "var(--u-pill)" : WF[i % WF.length]} />
            ))}
            <LabelList dataKey="value" position="top" formatter={fmt} className="u-lbl" />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function DonutC({ items, centre, sub, colors, fmt, id }) {
  const tot = items.reduce((a, x) => a + x.value, 0) || 1;
  let a = 0;
  const R = 80;
  const r = 48;
  const arc = (from, to) => {
    const p = (t, rad) => [
      100 + rad * Math.sin(t * 2 * Math.PI),
      100 - rad * Math.cos(t * 2 * Math.PI),
    ];
    const big = to - from > 0.5 ? 1 : 0;
    const [x1, y1] = p(from, R);
    const [x2, y2] = p(to, R);
    const [x3, y3] = p(to, r);
    const [x4, y4] = p(from, r);
    return `M${x1},${y1} A${R},${R} 0 ${big} 1 ${x2},${y2} L${x3},${y3} A${r},${r} 0 ${big} 0 ${x4},${y4} Z`;
  };
  return (
    <div className="flex flex-wrap items-center gap-6" data-testid={`u-donut-${id}`}>
      <svg width="200" height="200" viewBox="0 0 200 200">
        {items.map((x, i) => {
          const from = a;
          a += x.value / tot;
          const to = Math.min(a, 0.9999);
          return x.value > 0 ? (
            <path
              key={x.name}
              d={arc(from, to)}
              fill={colors?.[x.name] || WF[i % WF.length]}
              stroke="var(--u-card)"
              strokeWidth="1.5"
            />
          ) : null;
        })}
        <text x="100" y="102" textAnchor="middle" className="u-ring-v">
          {centre}
        </text>
        <text x="100" y="120" textAnchor="middle" className="u-ring-s">
          {sub}
        </text>
      </svg>
      <ul className="u-legend" data-testid={`u-legend-${id}`}>
        {items.map((x, i) => (
          <li key={x.name}>
            <i style={{ background: colors?.[x.name] || WF[i % WF.length] }} />
            <span>{x.name}</span>
            <b className="tabular">{fmt ? fmt(x.value) : x.value.toLocaleString("en-IN")}</b>
            <em className="tabular">{((x.value * 100) / tot).toFixed(1)} %</em>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function HBars({ items, fmt, id }) {
  const hi = Math.max(1, ...items.map((x) => x.value));
  return (
    <ul className="u-hbars" data-testid={`u-hbars-${id}`}>
      {items.map((x, i) => (
        <li key={x.name}>
          <span className="truncate">{x.name}</span>
          <i
            style={{
              width: `${(x.value * 100) / hi}%`,
              background: i ? "var(--u-navy)" : "var(--u-gold)",
            }}
          />
          <b className="tabular">{fmt(x.value)}</b>
        </li>
      ))}
    </ul>
  );
}
