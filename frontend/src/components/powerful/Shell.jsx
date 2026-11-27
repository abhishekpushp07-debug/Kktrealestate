import { DateInput } from "@/components/common/DateInput";
import { GLYPH } from "./theme";

export const Html = ({ html, testid }) => (
  <div data-testid={testid} dangerouslySetInnerHTML={{ __html: html }} />
);

export function Crown({ r, asOf, onAsOf }) {
  return (
    <div className="pw-crown" data-testid="pw-crown">
      <div className="rc">{r.code} · Financials</div>
      <h1 data-testid="pw-report-title">{r.name}</h1>
      <div className="q">“{r.question}”</div>
      <div className="meta">
        <span className={`pw-seal ${r.ties_ok === false ? "bad" : ""}`} data-testid="pw-seal">
          {r.ties_ok === false ? "Does not tie to ledger ✗" : "Ties to ledger ✓"}
        </span>
        <span className="pw-asofl">As of</span>
        <DateInput
          className="pw-asof"
          value={asOf}
          max={r.today}
          required
          onChange={(e) => onAsOf(e.target.value)}
          data-testid="pw-asof"
        />
      </div>
    </div>
  );
}

export function Cubes({ list }) {
  return (
    <div className="pw-cubes">
      {list.map((k, i) => (
        <div key={k.id} className="pw-cube" style={{ "--i": i }} data-testid={`pw-kpi-${k.id}`}>
          <div className="l">
            {GLYPH[k.cls] || ""}
            {k.l}
          </div>
          <div className={`v ${k.cls || ""}`}>{k.v}</div>
          {k.s && <div className="s">{k.s}</div>}
          {k.d && <div className={`d ${k.d.dir}`}>{k.d.text}</div>}
        </div>
      ))}
    </div>
  );
}

export function Tabs({ tabs, on, onTab }) {
  return (
    <nav className="pw-tabs" data-testid="pw-tabs">
      {tabs.map(([k, l]) => (
        <button
          key={k}
          className="pw-tab"
          data-on={k === on}
          onClick={() => onTab(k)}
          data-testid={`pw-tab-${k}`}
        >
          {l}
        </button>
      ))}
    </nav>
  );
}

export function Panel({ title, sub, children, testid }) {
  return (
    <div className="pw-panel" data-testid={testid}>
      <h3>{title}</h3>
      {sub && <div className="sub">{sub}</div>}
      {children}
    </div>
  );
}

export function Seg({ opts, on, onPick, name }) {
  return (
    <div className="pw-seg" role="tablist">
      {opts.map(([k, l]) => (
        <button
          key={k}
          data-on={k === on}
          onClick={() => onPick(k)}
          data-testid={`pw-seg-${name}-${k}`}
        >
          {l}
        </button>
      ))}
    </div>
  );
}

export function Tells({ items }) {
  return (
    <div className="pw-tells" data-testid="pw-insights">
      <h3>What this tells you</h3>
      <ol>
        {items.map((t) => (
          <li key={t}>{t}</li>
        ))}
      </ol>
    </div>
  );
}
