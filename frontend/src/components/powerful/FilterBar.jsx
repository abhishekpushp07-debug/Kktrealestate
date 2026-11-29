import { useState } from "react";
import { createPortal } from "react-dom";
import { SECTION, secVars } from "./theme";

const COUNT = (f) => Object.values(f).filter((v) => Array.isArray(v) && v.length).length;

function Group({ label, opts, sel, onToggle, testid }) {
  return (
    <div className="pw-fg" data-testid={testid}>
      <b>{label} · multi-select</b>
      <div className="pw-opts">
        {opts.map((o) => (
          <button
            key={o.id}
            className="pw-opt"
            data-on={sel.includes(o.id)}
            onClick={() => onToggle(o.id)}
            data-testid={`${testid}-${o.id}`}
          >
            {o.name}
          </button>
        ))}
      </div>
    </div>
  );
}

// one Filters button + active chips; the sheet holds every multi-select with real options from /powerful/meta
export function FilterBar({
  meta,
  filters,
  onApply,
  saved,
  extra = [],
  scope = "All projects · all towers · live bookings",
  only = null,
}) {
  const [open, setOpen] = useState(false);
  const [draft, setDraft] = useState(filters);
  const all = [
    ["projects", "Project", meta.projects.map((p) => ({ id: p.id, name: p.name }))],
    [
      "towers",
      "Tower",
      meta.towers
        .filter((t) => !draft.projects.length || draft.projects.includes(t.project_id))
        .map((t) => ({ id: t.id, name: t.name })),
    ],
    ["flat_types", "Flat type / BHK", meta.flat_types.map((x) => ({ id: x, name: x }))],
    ["floor_bands", "Floor band", meta.floor_bands.map((x) => ({ id: x, name: x }))],
    ["facing", "Facing", meta.facing.map((x) => ({ id: x, name: x }))],
    ["customer_type", "Customer type", meta.customer_type.map((x) => ({ id: x, name: x }))],
    ["sales", "Sales person", meta.sales],
    ["statuses", "Booking status", meta.statuses.map((x) => ({ id: x, name: x }))],
  ];
  // A5: a section may keep only some of the shared groups (Inquiries: project + its own source / sales person)
  const groups = only
    ? [...all.filter(([k]) => only.includes(k) && !extra.some(([e]) => e === k)), ...extra]
    : [...all, ...extra];
  const toggle = (k) => (id) =>
    setDraft((d) => ({
      ...d,
      [k]: d[k].includes(id) ? d[k].filter((x) => x !== id) : [...d[k], id],
    }));
  const chips = groups.flatMap(([k, l, opts]) =>
    filters[k].map((id) => [k, id, `${l}: ${opts.find((o) => o.id === id)?.name || id}`]),
  );
  const n = COUNT(filters);
  return (
    <>
      <div className="pw-fl">
        <button
          className="pw-fbtn"
          onClick={() => {
            setDraft(filters);
            setOpen(true);
          }}
          data-testid="pw-filters-button"
        >
          Filters <i>{n ? `${n} active` : "all data"}</i>
        </button>
        <div className="pw-chips" data-testid="pw-active-chips">
          {chips.length ? (
            chips.map(([k, id, t]) => (
              <button
                key={k + id}
                className="pw-chip"
                onClick={() => onApply({ ...filters, [k]: filters[k].filter((x) => x !== id) })}
                data-testid={`pw-chip-${k}-${id}`}
              >
                {t} <b>×</b>
              </button>
            ))
          ) : (
            <span className="pw-chip">{scope}</span>
          )}
        </div>
        {saved}
      </div>
      {open &&
        createPortal(
          // on document.body: an ancestor with a transform (page-enter) would pin a fixed sheet to itself
          <div className="pw pw-portal" style={secVars(SECTION.fin)}>
            <div className="pw-sheet-bg" onClick={() => setOpen(false)} />
            <div className="pw-sheet" data-testid="pw-filter-sheet">
              <h3>Filters</h3>
              {groups.map(([k, l, opts]) => (
                <Group
                  key={k}
                  label={l}
                  opts={opts}
                  sel={draft[k]}
                  onToggle={toggle(k)}
                  testid={`pw-f-${k}`}
                />
              ))}
              <div className="pw-acts">
                <button
                  onClick={() =>
                    setDraft(
                      Object.fromEntries(
                        Object.entries(draft).map(([k, v]) => [k, Array.isArray(v) ? [] : v]),
                      ),
                    )
                  }
                  data-testid="pw-filters-clear"
                >
                  Clear all
                </button>
                <button
                  className="go"
                  onClick={() => {
                    onApply(draft);
                    setOpen(false);
                  }}
                  data-testid="pw-filters-apply"
                >
                  Apply · show results
                </button>
              </div>
            </div>
          </div>,
          document.body,
        )}
    </>
  );
}
