import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { Link } from "react-router-dom";
import api from "@/lib/api";
import { inr } from "@/lib/pwcharts";
import { SECTION, secOf, secVars } from "./theme";

// the booking rows behind a card / tower / project figure — the same rows the totals were summed from
export function Drill({ code, filters, target, onClose }) {
  const [d, setD] = useState(null);
  useEffect(() => {
    api
      .post(`/powerful/${secOf(code)}/${code}/drill`, { filters, by: target.by, id: target.id })
      .then((r) => setD(r.data));
  }, [code, filters, target]);
  return createPortal(
    <div className="pw pw-portal" style={secVars(SECTION[secOf(code)])}>
      <div className="pw-sheet-bg" onClick={onClose} />
      <div className="pw-drill" data-testid="pw-drill">
        <button className="pw-x" onClick={onClose} data-testid="pw-drill-close">
          Close
        </button>
        <h3 style={{ fontFamily: "var(--serif)", fontSize: 24, margin: "0 0 6px" }}>
          {target.title}
        </h3>
        {!d ? (
          <div className="sub">Loading…</div>
        ) : (
          <div className="pw-rrows">
            <div className="sub" data-testid="pw-drill-count">
              {d.count} {code === "FIN-1" ? "bookings" : "rows"}
            </div>
            {d.rows.map((r, i) =>
              r._d ? (
                <Link
                  key={[
                    r.id || r.booking_id,
                    r.number || r.customer_id,
                    r.bill || r.kind,
                    r.share,
                    r.due_date || r.day,
                    r.open,
                  ].join("|")}
                  to={r._d.link}
                  className="pw-rrow"
                  style={{ textDecoration: "none", color: "inherit" }}
                  data-testid={`pw-drill-row-${i}`}
                >
                  <div className="rh">
                    {r._d.title} <small style={{ color: "var(--ink3)" }}>{r._d.sub}</small>
                  </div>
                  <div className="k3">
                    {r._d.figs.map(([l, v, cls, kind]) => (
                      <div key={l}>
                        <small>{l}</small>
                        <b className={cls}>{kind === "n" ? v : inr(v)}</b>
                      </div>
                    ))}
                  </div>
                </Link>
              ) : (
                <Link
                  key={r.booking_id}
                  to={`/bookings/${r.booking_id}`}
                  className="pw-rrow"
                  style={{ textDecoration: "none", color: "inherit" }}
                  data-testid={`pw-drill-row-${r.booking}`}
                >
                  <div className="rh">
                    {r.customer} · {r.flat}{" "}
                    <small style={{ color: "var(--ink3)" }}>{r.booking}</small>
                  </div>
                  <div className="k3">
                    <div>
                      <small>Billed</small>
                      <b>{inr(r.billed)}</b>
                    </div>
                    <div>
                      <small>✓ Received</small>
                      <b className="pos">{inr(r.received)}</b>
                    </div>
                    <div>
                      <small>⚑ Due</small>
                      <b className="neg">{inr(r.due)}</b>
                    </div>
                  </div>
                </Link>
              ),
            )}
          </div>
        )}
      </div>
    </div>,
    document.body,
  );
}
