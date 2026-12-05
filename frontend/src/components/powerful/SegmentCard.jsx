import { GLYPH, jewelVars, pct } from "./theme";

function Ring({ value }) {
  const r = 23,
    c = 2 * Math.PI * r,
    v = Math.max(0, Math.min(100, value || 0));
  return (
    <svg className="pw-ring" viewBox="0 0 58 58" aria-label={`${Math.round(v)} %`}>
      <circle cx="29" cy="29" r={r} fill="none" stroke="rgba(255,255,255,.25)" strokeWidth="6" />
      <circle
        cx="29"
        cy="29"
        r={r}
        fill="none"
        stroke="var(--ring, var(--c2))"
        strokeWidth="6"
        strokeLinecap="round"
        strokeDasharray={`${(c * v) / 100} ${c}`}
        transform="rotate(-90 29 29)"
      />
      <text x="29" y="33" textAnchor="middle" fontSize="12.5" fontWeight="700" fill="#fff">
        {Math.round(v)}%
      </text>
    </svg>
  );
}

const BAR_GLYPH = { Received: "✓ ", Due: "⚑ ", "Not billed": "○ " };

// segment card: jewel crest + ring, 3 carved tiles, meaning bar, fixed-colour chips, "More" 2-column grid
export function SegmentCard({ c, i = 0, onOpen, testid }) {
  const tot = (c.bar || []).reduce((a, b) => a + Math.max(b[0], 0), 0) || 1;
  return (
    <div
      className="pw-card"
      style={{ "--i": i, ...jewelVars(c.j) }}
      data-testid={testid}
      role="button"
      tabIndex={0}
      onClick={onOpen}
      onKeyDown={(e) => e.key === "Enter" && onOpen?.()}
    >
      <header className="pw-crest">
        <div>
          {c.j && <div className="pw-jtag">◆ {c.j.name}</div>}
          <div className="ct">{c.title}</div>
          <div className="cs">{c.sub}</div>
        </div>
        {c.ring != null && <Ring value={c.ring} />}
      </header>
      <div className="pw-body">
        <div className="pw-tiles">
          {c.tiles.map(([l, v, cls]) => (
            <div className="pw-t3" key={l}>
              <div className="l">
                {GLYPH[cls] || ""}
                {l}
              </div>
              <div className={`v ${cls || ""}`}>{v}</div>
            </div>
          ))}
        </div>
        {c.bar && (
          <>
            <div className="pw-sbar">
              {c.bar.map(([v, col, l]) => (
                <i
                  key={l}
                  style={{ width: `${(Math.max(v, 0) * 100) / tot}%`, background: col }}
                  title={l}
                />
              ))}
            </div>
            <div className="pw-sbl">
              {c.bar.map(([v, , l]) => (
                <span key={l}>
                  {BAR_GLYPH[l] || ""}
                  {l} {pct(v, tot, 0)}
                </span>
              ))}
            </div>
          </>
        )}
        {c.chips && (
          <div className="pw-ch3">
            {c.chips.map(([l, v, cls]) => (
              <span key={l} className={cls}>
                <em>{l}</em>
                {v}
              </span>
            ))}
          </div>
        )}
        {c.more && (
          <details className="pw-more" onClick={(e) => e.stopPropagation()}>
            <summary data-testid={`${testid}-more`}>More · {c.more.length} measures</summary>
            <div className="pw-mg">
              {c.more.map(([l, v]) => (
                <div key={l}>
                  <small>{l}</small>
                  <b>{v}</b>
                </div>
              ))}
            </div>
          </details>
        )}
      </div>
    </div>
  );
}

export function ProjectBand({ j, name, n }) {
  return (
    <div className="pw-pband" style={jewelVars(j)} data-testid={`pw-project-band-${name}`}>
      <div>
        <div className="pw-jtag">◆ {j?.name} · project</div>
        <b>{name}</b>
      </div>
      <small>
        {n} tower{n > 1 ? "s" : ""}
      </small>
    </div>
  );
}

export function TotalBand({ title, items, j }) {
  return (
    <div
      className={j ? "pw-ptot" : "pw-totband"}
      style={jewelVars(j)}
      data-testid={j ? `pw-project-total-${title}` : "pw-total-band"}
    >
      <div className="tt">{title}</div>
      {items.map(([l, v]) => (
        <div key={l}>
          <small>
            {BAR_GLYPH[l] || ""}
            {l}
          </small>
          <b>{v}</b>
        </div>
      ))}
    </div>
  );
}
