// royal table: desktop table (sticky head + first column, gold rules, zebra, totals band) · phone card rows (3 key figures)
export function RoyalTable({ cols, rows, total, keys, onRow, testid }) {
  const key3 = (keys || cols.slice(1, 4).map((c) => c.k)).map((k) => cols.find((c) => c.k === k));
  const cell = (c, r) => (c.f ? c.f(r[c.k], r) : (r[c.k] ?? ""));
  const phone = (c, r) => (c.pf ? c.pf(r[c.k], r) : cell(c, r));
  const rk = (r) => String(r.tower_id ?? r.project_id ?? r.booking_id ?? r.id ?? r[cols[0].k]);
  return (
    <div data-testid={testid}>
      <div className="pw-tdesk">
        <div className="pw-twrap">
          <table className="pw-rt">
            <thead>
              <tr>
                {cols.map((c) => (
                  <th key={c.k} className={c.r ? "r" : ""}>
                    {c.l}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((r, i) => (
                <tr key={rk(r)} onClick={() => onRow?.(r)} data-testid={`${testid}-row-${i}`}>
                  {cols.map((c) => (
                    <td key={c.k} className={`${c.r ? "r" : ""} ${c.cls || ""}`}>
                      {cell(c, r)}
                    </td>
                  ))}
                </tr>
              ))}
              {total && (
                <tr className="tot" data-testid={`${testid}-total`}>
                  {cols.map((c) => (
                    <td key={c.k} className={c.r ? "r" : ""}>
                      {cell(c, total)}
                    </td>
                  ))}
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
      <div className="pw-tphone pw-rrows">
        {[...rows.map((r) => [r, false]), ...(total ? [[total, true]] : [])].map(([r, t], i) => (
          <div
            key={t ? "total" : rk(r)}
            className={`pw-rrow ${t ? "tot" : ""}`}
            onClick={() => !t && onRow?.(r)}
            data-testid={`${testid}-card-${t ? "total" : i}`}
          >
            <div className="rh">{cell(cols[0], r)}</div>
            <div className="k3">
              {key3.map((c) => (
                <div key={c.k}>
                  <small>{c.l}</small>
                  <b className={c.cls || ""}>{phone(c, r)}</b>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
