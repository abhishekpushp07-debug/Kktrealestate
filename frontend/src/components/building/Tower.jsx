import { memo, useRef } from "react";
import { STATUS_META } from "./lenses";

export const TW = 40;
const TH = 30;
const GAP = 6;
const LABEL = 44;
const CROWN = 46;
const PLINTH = 40;

function tileAt(e) {
  const t = e.target.closest?.("[data-fid]");
  return t ? t.getAttribute("data-fid") : null;
}

// One SVG per tower; a single delegated pointer handler for every tile (Q-146).
// A3-r1: a tap opens the flat card; long-press (450 ms) or a drag across tiles selects.
function TowerSvg({ grid, lens, selected, highlight, onPick, onOpen }) {
  const drag = useRef(null);
  const b = grid.block;
  const pos = grid.positions;
  const floors = grid.floors;
  const w = LABEL + pos.length * (TW + GAP) + GAP + 12;
  const h = CROWN + floors.length * (TH + GAP) + PLINTH;
  const fy = (i) => CROWN + i * (TH + GAP);
  const fx = (p) => LABEL + GAP + (p - 1) * (TW + GAP);
  const down = (e) => {
    const fid = tileAt(e);
    const grp = e.target.closest?.("[data-sel]")?.getAttribute("data-sel");
    if (fid) {
      const d = {
        fid,
        mode: !selected.has(fid),
        seen: new Set([fid]),
        selecting: false,
        x: e.clientX,
        y: e.clientY,
      };
      d.timer = setTimeout(() => {
        d.selecting = true;
        onPick([fid], d.mode);
      }, 450);
      drag.current = d;
    } else if (grp) {
      const [kind, v] = grp.split(":");
      const ids = floors.flatMap((fl) =>
        fl.flats
          .filter(
            (f) =>
              kind === "tower" ||
              (kind === "floor" ? String(fl.floor) === v : String(f.position) === v),
          )
          .map((f) => f.id),
      );
      onPick(ids, !ids.every((id) => selected.has(id)));
    }
  };
  const over = (e) => {
    const d = drag.current;
    const fid = d && e.buttons ? tileAt(e) : null;
    if (fid && !d.seen.has(fid)) {
      clearTimeout(d.timer);
      if (!d.selecting) onPick([d.fid], d.mode);
      d.selecting = true;
      d.seen.add(fid);
      onPick([fid], d.mode);
    }
  };
  const up = (e) => {
    const d = drag.current;
    drag.current = null;
    if (!d) return;
    clearTimeout(d.timer);
    if (!d.selecting) onOpen?.(d.fid, e.clientX, e.clientY);
  };
  const cancel = () => {
    if (drag.current) clearTimeout(drag.current.timer);
    drag.current = null;
  };
  const total = floors.reduce((n, fl) => n + fl.flats.length, 0);
  const avail = floors.reduce(
    (n, fl) => n + fl.flats.filter((f) => f.status === "Available").length,
    0,
  );
  return (
    <svg
      viewBox={`0 0 ${w} ${h}`}
      width={w}
      height={h}
      className="bv-tower"
      role="group"
      aria-label={`${b.name} elevation`}
      onPointerDown={down}
      onPointerOver={over}
      onPointerUp={up}
      onPointerLeave={cancel}
      onPointerCancel={cancel}
      onContextMenu={(e) => e.preventDefault()}
      data-testid={`bv-tower-${b.id}`}
    >
      <rect
        className="bv-facade"
        x={LABEL}
        y={CROWN - 6}
        width={w - LABEL - 6}
        height={h - CROWN - PLINTH + 10}
        rx="4"
      />
      <path
        className="bv-crown"
        d={`M${LABEL - 4} ${CROWN - 6} L${LABEL + 14} 10 H${w - 24} L${w - 2} ${CROWN - 6} Z`}
      />
      <text
        x={(LABEL + w) / 2}
        y={CROWN - 14}
        className="bv-crown-t"
        textAnchor="middle"
        data-sel="tower:all"
      >
        {b.name}
      </text>
      {floors.map((fl, i) => (
        <g key={fl.floor}>
          <line
            className="bv-slab"
            x1={LABEL}
            x2={w - 6}
            y1={fy(i) + TH + GAP / 2}
            y2={fy(i) + TH + GAP / 2}
          />
          <text
            x={LABEL - 8}
            y={fy(i) + TH / 2 + 4}
            textAnchor="end"
            className="bv-fl"
            data-sel={`floor:${fl.floor}`}
            data-testid={`bv-floor-${b.id}-${fl.floor}`}
          >
            {fl.label}
          </text>
          {fl.kind !== "units" && (
            <g>
              <rect
                className={`bv-band bv-band-${fl.kind}`}
                x={LABEL + GAP}
                y={fy(i)}
                width={w - LABEL - 18}
                height={TH}
                rx="3"
              />
              <text
                x={(LABEL + w) / 2}
                y={fy(i) + TH / 2 + 4}
                textAnchor="middle"
                className="bv-band-t"
              >
                {fl.kind === "refuge" ? "Refuge floor" : "Podium"}
              </text>
            </g>
          )}
          {fl.flats.map((f) => {
            const { key, color } = lens.of(f);
            const sel = selected.has(f.id);
            const dim = highlight && highlight !== key;
            return (
              <g
                key={f.id}
                data-fid={f.id}
                className={`bv-tile${sel ? " is-sel" : ""}${dim ? " is-dim" : ""}`}
                data-testid={`bv-tile-${f.flat_number}`}
              >
                <title>{`${f.flat_number} · ${f.status}${f.flat_type_code ? ` · ${f.flat_type_code}` : ""}`}</title>
                <rect
                  x={fx(f.position)}
                  y={fy(i)}
                  width={TW}
                  height={TH}
                  rx="4"
                  fill={color}
                  className="bv-glass"
                />
                <rect
                  x={fx(f.position) + 3}
                  y={fy(i) + 3}
                  width={TW - 6}
                  height={6}
                  rx="2"
                  className="bv-shine"
                />
                <text
                  x={fx(f.position) + TW / 2}
                  y={fy(i) + 20}
                  textAnchor="middle"
                  className="bv-num"
                >
                  {STATUS_META[f.status]?.[1]} {String(f.flat_number).slice(-3)}
                </text>
              </g>
            );
          })}
        </g>
      ))}
      <rect
        className="bv-plinth"
        x={LABEL - 6}
        y={h - PLINTH + 4}
        width={w - LABEL}
        height={PLINTH - 8}
        rx="3"
      />
      {pos.map((p) => (
        <text
          key={p}
          x={fx(p) + TW / 2}
          y={h - PLINTH + 18}
          textAnchor="middle"
          className="bv-stack"
          data-sel={`stack:${p}`}
          data-testid={`bv-stack-${b.id}-${p}`}
        >
          {p}
        </text>
      ))}
      <text
        x={w - 10}
        y={h - 8}
        textAnchor="end"
        className="bv-plinth-t"
        data-testid={`bv-plinth-${b.id}`}
      >
        {avail} of {total} available
      </text>
    </svg>
  );
}

export const Tower = memo(TowerSvg);
