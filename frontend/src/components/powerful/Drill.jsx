import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "@/lib/api";
import { inr } from "@/lib/pwcharts";

// the booking rows behind a card / tower / project figure — the same rows the totals were summed from
export function Drill({ code, filters, target, onClose }) {
  const [d, setD] = useState(null);
  useEffect(() => {
    api
      .post(`/powerful/fin/${code}/drill`, { filters, by: target.by, id: target.id })
      .then((r) => setD(r.data));
  }, [code, filters, target]);
  return (
    <>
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
              {d.count} bookings
            </div>
            {d.rows.map((r) => (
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
            ))}
          </div>
        )}
      </div>
    </>
  );
}
