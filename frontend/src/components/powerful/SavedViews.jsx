import { useEffect, useState } from "react";
import api from "@/lib/api";

// the viewer's own saved filter sets for one report
export function SavedViews({ report, filters, tab, onPick }) {
  const [views, setViews] = useState([]);
  const [open, setOpen] = useState(false);
  const load = () => api.get(`/powerful/views?report=${report}`).then((r) => setViews(r.data));
  useEffect(() => {
    load();
  }, [report]); // eslint-disable-line react-hooks/exhaustive-deps
  const save = async () => {
    const name = window.prompt("Name this view");
    if (!name) return;
    await api.post("/powerful/views", { report, name, filters, tab });
    load();
  };
  const del = async (id) => {
    await api.delete(`/powerful/views/${id}`);
    load();
  };
  return (
    <div style={{ position: "relative" }}>
      <button className="pw-fbtn" onClick={() => setOpen((o) => !o)} data-testid="pw-saved-views">
        ★ Views
      </button>
      {open && (
        <div
          className="pw-panel"
          style={{ position: "absolute", right: 0, top: 46, zIndex: 40, width: 260 }}
          data-testid="pw-saved-list"
        >
          {views.map((v) => (
            <div
              key={v.id}
              style={{ display: "flex", justifyContent: "space-between", padding: "6px 0" }}
            >
              <button
                className="pw-chip"
                onClick={() => {
                  onPick(v);
                  setOpen(false);
                }}
                data-testid={`pw-view-${v.id}`}
              >
                {v.name}
              </button>
              <button
                className="pw-x"
                onClick={() => del(v.id)}
                data-testid={`pw-view-del-${v.id}`}
              >
                ×
              </button>
            </div>
          ))}
          {!views.length && <div className="sub">No saved views yet.</div>}
          <button
            className="pw-fbtn"
            style={{ marginTop: 8, width: "100%" }}
            onClick={save}
            data-testid="pw-view-save"
          >
            Save current view
          </button>
        </div>
      )}
    </div>
  );
}
