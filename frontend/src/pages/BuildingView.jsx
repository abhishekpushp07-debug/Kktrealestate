import "@/components/building/building.css";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useLocation, useSearchParams } from "react-router-dom";
import api from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { NativeSelect } from "@/components/common/EliteInputs";
import { Button } from "@/components/ui/button";
import { Tower } from "@/components/building/Tower";
import { StatusPanel } from "@/components/building/StatusPanel";
import { FlatCard } from "@/components/building/FlatCard";
import { buildLens, LENSES } from "@/components/building/lenses";

function useGrids(projectId) {
  const [state, setState] = useState({ loading: true, grids: [] });
  const load = useCallback(async () => {
    if (!projectId) return setState({ loading: false, grids: [] });
    const { data: p } = await api.get(`/projects/${projectId}`);
    const grids = await Promise.all(
      (p.blocks || []).map((b) => api.get(`/blocks/${b.id}/grid`).then((r) => r.data)),
    );
    setState({ loading: false, grids, project: p });
  }, [projectId]);
  useEffect(() => {
    setState((s) => ({ ...s, loading: true }));
    load().catch(() => setState({ loading: false, grids: [] }));
  }, [load]);
  return { ...state, reload: load };
}

function ProjectPicker({ value, onChange }) {
  const [items, setItems] = useState([]);
  useEffect(() => {
    api.get("/projects", { params: { page_size: 100 } }).then((r) => {
      const xs = r.data.items || r.data || [];
      setItems(xs);
      if (!value && xs[0]) onChange(xs[0].id);
    });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <NativeSelect
      className="input h-9 min-w-[220px]"
      value={value || ""}
      onChange={(e) => onChange(e.target.value)}
      data-testid="bv-project-picker"
    >
      {items.map((p) => (
        <option key={p.id} value={p.id}>
          {p.name}
        </option>
      ))}
    </NativeSelect>
  );
}

const SKY_KEYS = [
  ["Available", "a"],
  ["Hold", "h"],
  ["Booked", "b"],
  ["Sold", "s"],
];

// REQ-832: each skyline tower carries its own available / hold / booked / sold counts.
function TowerCounts({ grid }) {
  const n = {};
  grid.floors.forEach((fl) => fl.flats.forEach((f) => (n[f.status] = (n[f.status] || 0) + 1)));
  return (
    <em className="bv-mini-n" data-testid={`bv-skyline-counts-${grid.block.id}`}>
      {SKY_KEYS.map(([k, l]) => (
        <i key={k} title={k} data-k={l}>
          {n[k] || 0}
        </i>
      ))}
    </em>
  );
}

function Skyline({ grids, active, onPick }) {
  const max = Math.max(1, ...grids.map((g) => g.floors.length));
  return (
    <div className="bv-sky-strip" data-testid="bv-skyline">
      {grids.map((g, i) => (
        <button
          key={g.block.id}
          type="button"
          onClick={() => onPick(i)}
          className={`bv-mini${i === active ? " is-on" : ""}`}
          style={{ height: 20 + (70 * g.floors.length) / max }}
          aria-label={`Zoom to ${g.block.name}`}
          data-testid={`bv-skyline-${g.block.id}`}
        >
          <span>{g.block.name}</span>
          <TowerCounts grid={g} />
        </button>
      ))}
    </div>
  );
}

function Legend({ legend, counts, highlight, onHighlight }) {
  return (
    <div className="flex flex-wrap gap-1.5" data-testid="bv-legend">
      {legend
        .filter((l) => counts[l.key])
        .map((l) => (
          <button
            key={l.key}
            type="button"
            onClick={() => onHighlight(highlight === l.key ? null : l.key)}
            className={`bv-chip${highlight === l.key ? " is-on" : ""}`}
            data-testid={`bv-legend-${l.key.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`}
          >
            <i className="bv-dot" style={{ background: l.color }} /> {l.label}{" "}
            <b>{counts[l.key]}</b>
          </button>
        ))}
    </div>
  );
}

function FloorRail({ grid, selected, onPick }) {
  const toggle = (fl) => {
    const ids = fl.flats.map((f) => f.id);
    onPick(ids, !ids.every((id) => selected.has(id)));
  };
  return (
    <div className="sticky left-0 z-10 shrink-0 sm:hidden" style={{ background: "var(--sky2)" }}>
      <svg width="44" height={46 + grid.floors.length * 36}>
        {grid.floors.map((fl, i) => (
          <text
            key={fl.floor}
            x="36"
            y={46 + i * 36 + 19}
            textAnchor="end"
            className="bv-fl"
            onClick={() => toggle(fl)}
            data-testid={`bv-rail-floor-${fl.floor}`}
          >
            {fl.label}
          </text>
        ))}
      </svg>
    </div>
  );
}

export default function BuildingView({ projectId: fixed }) {
  const [sp, setSp] = useSearchParams();
  const { can } = useAuth();
  const projectId = fixed || sp.get("project");
  const { loading, grids, reload } = useGrids(projectId);
  const [active, setActive] = useState(0);
  const [all, setAll] = useState(() => window.innerWidth >= 1024);
  const [lensKey, setLensKey] = useState("status");
  const [highlight, setHighlight] = useState(null);
  const [selected, setSelected] = useState(() => new Set());
  const [panel, setPanel] = useState(false);
  const [card, setCard] = useState(null);
  const loc = useLocation();
  useEffect(() => setCard(null), [loc.key]); // A3-r2: the card is never part of history (Back never reopens it)
  const closeCard = useCallback(() => setCard(null), []);
  const touch = useRef(null);
  const g = grids[Math.min(active, grids.length - 1)];
  const flats = useMemo(() => grids.flatMap((x) => x.floors.flatMap((fl) => fl.flats)), [grids]);
  const privileged = grids.some((x) => x.privileged);
  const lenses = LENSES.filter(([k]) => k !== "price" || privileged);
  const lens = useMemo(() => buildLens(lensKey, flats), [lensKey, flats]);
  const shown = useMemo(() => (all ? grids : g ? [g] : []), [all, grids, g]);
  const towerFlats = useMemo(
    () => shown.flatMap((x) => x.floors.flatMap((fl) => fl.flats)),
    [shown],
  );
  const counts = useMemo(
    () =>
      towerFlats.reduce((c, f) => ({ ...c, [lens.of(f).key]: (c[lens.of(f).key] || 0) + 1 }), {}),
    [towerFlats, lens],
  );
  const onPick = useCallback(
    (ids, on) =>
      setSelected((s) => {
        const n = new Set(s);
        ids.forEach((id) => (on ? n.add(id) : n.delete(id)));
        return n;
      }),
    [],
  );
  const canChange =
    can("inventory.hold.create") || can("inventory.hold.release") || can("inventory.block.set");
  const picked =
    panel && panel !== true
      ? flats.filter((f) => f.id === panel)
      : flats.filter((f) => selected.has(f.id));
  const onOpen = useCallback((id, x, y) => setCard({ id, x, y }), []);
  const go = (d) => {
    setActive((a) => Math.max(0, Math.min(grids.length - 1, a + d)));
  };
  useEffect(() => {
    setActive(0);
    setSelected(new Set());
  }, [projectId]);
  return (
    <div className="bv space-y-4" data-testid="building-view">
      <div className="flex flex-wrap items-center gap-2">
        {!fixed && <ProjectPicker value={projectId} onChange={(id) => setSp({ project: id })} />}
        <div className="flex flex-wrap gap-1.5" role="tablist" aria-label="Lens">
          {lenses.map(([k, l]) => (
            <button
              key={k}
              type="button"
              role="tab"
              aria-selected={lensKey === k}
              onClick={() => {
                setLensKey(k);
                setHighlight(null);
              }}
              className={`bv-chip${lensKey === k ? " is-on" : ""}`}
              data-testid={`bv-lens-${k}`}
            >
              {l}
            </button>
          ))}
        </div>
      </div>
      {loading ? (
        <div className="bv-sky h-[420px] animate-pulse" data-testid="bv-loading" />
      ) : !g ? (
        <p className="text-sm text-txt-muted" data-testid="bv-empty">
          No towers in this project yet.
        </p>
      ) : (
        <>
          <div className="bv-sky">
            <Skyline
              grids={grids}
              active={all ? -1 : active}
              onPick={(i) => {
                setAll(false);
                setActive(i);
              }}
            />
            <div className="bv-ground" />
          </div>
          <Legend
            legend={lens.legend}
            counts={counts}
            highlight={highlight}
            onHighlight={setHighlight}
          />
          {all ? (
            <p className="text-sm font-semibold" data-testid="bv-active-tower">
              All {grids.length} towers · tap a tower in the skyline to zoom
            </p>
          ) : (
            <div className="flex items-center justify-between gap-2">
              <Button
                variant="outline"
                size="sm"
                why={active === 0 ? "This is the first tower" : undefined}
                disabled={active === 0}
                onClick={() => go(-1)}
                data-testid="bv-prev-tower"
              >
                ‹ Prev
              </Button>
              <span className="text-sm font-semibold" data-testid="bv-active-tower">
                {g.block.name} · {active + 1} of {grids.length}
              </span>
              <Button
                variant="outline"
                size="sm"
                why={active >= grids.length - 1 ? "This is the last tower" : undefined}
                disabled={active >= grids.length - 1}
                onClick={() => go(1)}
                data-testid="bv-next-tower"
              >
                Next ›
              </Button>
              {grids.length > 1 && (
                <Button
                  variant="outline"
                  size="sm"
                  className="hidden lg:inline-flex"
                  onClick={() => setAll(true)}
                  data-testid="bv-all-towers"
                >
                  All towers
                </Button>
              )}
            </div>
          )}
          <div
            className="bv-sky bv-scroll bv-enter flex py-4"
            key={all ? "all" : g.block.id}
            onTouchStart={(e) =>
              (touch.current = {
                x: e.touches[0].clientX,
                y: e.touches[0].clientY,
                sl: e.currentTarget.scrollLeft,
              })
            }
            onTouchEnd={(e) => {
              const t = touch.current;
              touch.current = null;
              if (!t || all) return;
              const el = e.currentTarget;
              const dx = e.changedTouches[0].clientX - t.x;
              const dy = e.changedTouches[0].clientY - t.y;
              const atEnd = t.sl + el.clientWidth >= el.scrollWidth - 4;
              // A3-r1: swipe flips towers once the elevation is already panned to that edge
              if (Math.abs(dx) > 60 && Math.abs(dx) > 1.5 * Math.abs(dy))
                if (dx < 0 && atEnd) go(1);
                else if (dx > 0 && t.sl <= 4) go(-1);
            }}
            data-testid="bv-elevation"
          >
            {!all && <FloorRail grid={g} selected={selected} onPick={onPick} />}
            <div className="mx-auto flex items-end gap-8 px-3">
              {shown.map((x) => (
                <Tower
                  key={x.block.id}
                  grid={x}
                  lens={lens}
                  selected={selected}
                  highlight={highlight}
                  onPick={onPick}
                  onOpen={onOpen}
                />
              ))}
            </div>
          </div>
        </>
      )}
      {selected.size > 0 && (
        <div
          className="sticky bottom-3 z-20 flex items-center justify-between gap-2 rounded-2xl bg-ink-950 px-4 py-3 text-white shadow-lg"
          data-testid="bv-selection-bar"
        >
          <span className="text-sm" data-testid="bv-selection-count">
            {selected.size} selected
          </span>
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              className="border-white/40 bg-white text-ink-950 hover:bg-white/90"
              onClick={() => setSelected(new Set())}
              data-testid="bv-clear-selection"
            >
              Clear
            </Button>
            {canChange && (
              <Button size="sm" onClick={() => setPanel(true)} data-testid="bv-change-status">
                Change status
              </Button>
            )}
          </div>
        </div>
      )}
      <FlatCard
        at={card}
        onClose={closeCard}
        selected={card ? selected.has(card.id) : false}
        canChange={canChange}
        onSelect={() => {
          onPick([card.id], !selected.has(card.id));
          setCard(null);
        }}
        onChange={() => {
          setPanel(card.id);
          setCard(null);
        }}
      />
      <StatusPanel
        flats={picked}
        open={panel}
        onClose={() => {
          if (panel === true) setSelected(new Set());
          setPanel(false);
        }}
        onDone={reload}
      />
    </div>
  );
}
