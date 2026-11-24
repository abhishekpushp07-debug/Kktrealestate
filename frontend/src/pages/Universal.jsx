import { useEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { useSearchParams } from "react-router-dom";
import { toast } from "sonner";
import {
  BarChart3,
  Download,
  Eye,
  FileSpreadsheet,
  FileText,
  Save,
  Share2,
  Trash2,
} from "lucide-react";
import api, { BASE_PATH } from "@/lib/api";
import { useFetch } from "@/hooks/useList";
import { Input } from "@/components/ui/input";
import { NativeSelect } from "@/components/common/EliteInputs";
import { DateInput } from "@/components/common/DateInput";
import { Section, setScale } from "@/components/universal/Sections";
import { Report4, Ties } from "@/components/universal/Reports4";
import { LazyMount } from "@/components/universal/LazyMount";
import "@/styles/universal.css";
import { RoyalToggle, useRoyal, useRoyalClass } from "@/components/royal";
import { cn } from "@/lib/utils";

const REPORTS = [
  ["company-summary", "Company summary"],
  ["tower-complete", "Tower complete"],
  ["dues-list", "Payment dues list"],
  ["method-analysis", "Payment method analysis"],
];

function Filters({ meta, f, setF }) {
  const o = meta.options;
  const one = (k) => (e) => setF({ ...f, [k]: e.target.value ? [e.target.value] : undefined });
  const towers = o.towers.filter((t) => !f.projects?.length || f.projects.includes(t.project_id));
  return (
    <div className="grid gap-3 md:grid-cols-4 xl:grid-cols-9" data-testid="u-filters">
      <NativeSelect
        className="input"
        value={f.projects?.[0] || ""}
        onChange={one("projects")}
        data-testid="u-f-project"
      >
        <option value="">All projects</option>
        {o.projects.map((p) => (
          <option key={p.id} value={p.id}>
            {p.name}
          </option>
        ))}
      </NativeSelect>
      <NativeSelect
        className="input"
        value={f.towers?.[0] || ""}
        onChange={one("towers")}
        data-testid="u-f-tower"
      >
        <option value="">All towers</option>
        {towers.map((t) => (
          <option key={t.id} value={t.id}>
            {t.name}
          </option>
        ))}
      </NativeSelect>
      <NativeSelect
        className="input"
        value={f.customer_type?.[0] || ""}
        onChange={one("customer_type")}
        data-testid="u-f-type"
      >
        <option value="">Regular + Family</option>
        <option value="Regular">Regular only</option>
        <option value="Family">Family only</option>
      </NativeSelect>
      <NativeSelect
        className="input"
        value={f.flat_types?.[0] || ""}
        onChange={one("flat_types")}
        data-testid="u-f-flattype"
      >
        <option value="">Every flat type</option>
        {(o.flat_types || []).map((t) => (
          <option key={t}>{t}</option>
        ))}
      </NativeSelect>
      <NativeSelect
        className="input"
        value={f.methods?.[0] || ""}
        onChange={one("methods")}
        data-testid="u-f-method"
      >
        <option value="">Every method</option>
        {o.methods.map((m) => (
          <option key={m}>{m}</option>
        ))}
      </NativeSelect>
      <Input
        placeholder="Due above ₹"
        type="number"
        value={f.due_above || ""}
        onChange={(e) => setF({ ...f, due_above: e.target.value || undefined })}
        data-testid="u-f-due-above"
      />
      <Input
        placeholder="Overdue > days"
        type="number"
        value={f.overdue_days || ""}
        onChange={(e) => setF({ ...f, overdue_days: e.target.value || undefined })}
        data-testid="u-f-overdue"
      />
      <DateInput
        value={f.receipt_from || ""}
        onChange={(e) => setF({ ...f, receipt_from: e.target.value || undefined })}
      />
      <DateInput
        value={f.receipt_to || ""}
        onChange={(e) => setF({ ...f, receipt_to: e.target.value || undefined })}
      />
      <label className="flex items-center gap-2 text-sm">
        <input
          type="checkbox"
          checked={!!f.include_cancelled}
          onChange={(e) => setF({ ...f, include_cancelled: e.target.checked || undefined })}
          data-testid="u-f-cancelled"
        />
        Include cancelled
      </label>
    </div>
  );
}

const COMPARE = [
  ["", "No comparison"],
  ["last_month", "Last month"],
  ["last_quarter", "Last quarter"],
  ["last_fy", "Last FY"],
  ["custom", "Custom date"],
];
const SCALES = [
  ["", "Auto"],
  ["cr", "₹ Cr"],
  ["l", "₹ L"],
  ["exact", "Exact"],
];

function CompareScale({ f, setF }) {
  const put = (k, v) => setF({ ...f, [k]: v || undefined });
  return (
    <div className="flex flex-wrap items-center gap-2 text-sm" data-testid="u-compare-scale">
      <div
        className="u-seg mr-2"
        role="group"
        aria-label="This view or compared"
        data-testid="u-seg-compare"
      >
        <button
          type="button"
          data-on={!f.compare}
          onClick={() => setF({ ...f, compare: undefined, compare_date: undefined })}
          data-testid="u-seg-this"
        >
          <Eye className="h-3.5 w-3.5" /> This view
        </button>
        <button
          type="button"
          data-on={!!f.compare}
          onClick={() => setF({ ...f, compare: f.compare || "last_month" })}
          data-testid="u-seg-compared"
        >
          <BarChart3 className="h-3.5 w-3.5" /> Compared
        </button>
      </div>
      <span className="text-xs uppercase tracking-wider text-[var(--u-muted)]">Compare with</span>
      {COMPARE.map(([k, t]) => (
        <button
          key={k || "none"}
          type="button"
          className="u-chip"
          data-on={(f.compare || "") === k}
          onClick={() =>
            setF({
              ...f,
              compare: k || undefined,
              compare_date: k === "custom" ? f.compare_date : undefined,
            })
          }
          data-testid={`u-compare-${k || "none"}`}
        >
          {t}
        </button>
      ))}
      {f.compare === "custom" && (
        <DateInput
          value={f.compare_date || ""}
          onChange={(e) => put("compare_date", e.target.value)}
          data-testid="u-compare-date"
        />
      )}
      <span className="ml-4 text-xs uppercase tracking-wider text-[var(--u-muted)]">Amounts</span>
      {SCALES.map(([k, t]) => (
        <button
          key={k || "auto"}
          type="button"
          className="u-chip"
          data-on={(f.scale || "") === k}
          onClick={() => put("scale", k)}
          data-testid={`u-scale-${k || "auto"}`}
        >
          {t}
        </button>
      ))}
    </div>
  );
}

function BookButtons({ f, keys, preset, children }) {
  const [job, setJob] = useState(null);
  useEffect(() => {
    if (!job || job.status !== "running") return undefined;
    const t = setInterval(async () => {
      const { data } = await api.get(`/universal/books/${job.id}`);
      setJob(data);
      if (data.status === "stopped") toast.error(data.message);
    }, 1200);
    return () => clearInterval(t);
  }, [job]);
  const start = async (format) => {
    try {
      const { data } = await api.post("/universal/books", {
        filters: f,
        sections: keys,
        preset,
        format,
      });
      setJob(data);
    } catch (e) {
      toast.error(e?.response?.data?.detail || "Could not start the book");
    }
  };
  const share = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      toast.success("Link copied — it opens this report for anyone with access");
    } catch {
      toast.error("Could not copy the link");
    }
  };
  // a fresh signed 10-minute link each click (a plain href carries no Bearer token)
  const download = async () => {
    try {
      const { data } = await api.get(`/universal/books/${job.id}`);
      window.location.assign(`${BASE_PATH}${data.download_url}`);
    } catch {
      toast.error("The book has expired — build it again");
    }
  };
  return (
    <div className="space-y-2" data-testid="u-book">
      <div className="u-tiles">
        <button
          type="button"
          className="u-tile u-tile-primary"
          onClick={() => start("pdf")}
          data-testid="u-book-pdf"
        >
          <FileText className="h-6 w-6" />
          <span>
            Download PDF book<small>Print-ready, every chart and check</small>
          </span>
        </button>
        <button
          type="button"
          className="u-tile"
          onClick={() => start("xlsx")}
          data-testid="u-book-xlsx"
        >
          <FileSpreadsheet className="h-6 w-6" />
          <span>
            Download Excel<small>One sheet per section</small>
          </span>
        </button>
        <button type="button" className="u-tile" onClick={share} data-testid="u-share">
          <Share2 className="h-6 w-6" />
          <span>
            Share<small>Copy a link to this view</small>
          </span>
        </button>
        {children}
      </div>
      {job?.status === "running" && (
        <span className="text-sm" data-testid="u-book-progress">
          Building {job.title}… {job.progress}%
        </span>
      )}
      {job?.status === "done" && (
        <button
          type="button"
          className="u-chip inline-flex items-center gap-1 px-3 py-1"
          onClick={download}
          data-testid="u-book-download"
        >
          <Download className="h-3.5 w-3.5" /> {job.title} ·{" "}
          {job.pages ? `${job.pages} pages · ` : ""}
          {Math.round((job.bytes || 0) / 1024)} KB
        </button>
      )}
      {job?.status === "stopped" && (
        <span className="text-sm text-red-700">Build stopped — try again</span>
      )}
    </div>
  );
}

function useViews(f, keys, preset) {
  const { data, reload } = useFetch("/universal/views");
  const [name, setName] = useState("");
  const save = async () => {
    await api.post("/universal/views", { name, filters: f, sections: keys, preset });
    setName("");
    reload();
    toast.success("View saved");
  };
  return { items: data?.items || [], reload, name, setName, save };
}

function Views({ v, load }) {
  return (
    <div className="flex flex-wrap items-center gap-2" data-testid="u-views">
      {v.items.map((x) => (
        <span key={x.id} className="u-chip inline-flex items-center gap-1 px-3 py-1">
          <button type="button" onClick={() => load(x)} data-testid={`u-view-${x.id}`}>
            {x.name}
          </button>
          <button
            type="button"
            aria-label="Delete view"
            onClick={async () => {
              await api.delete(`/universal/views/${x.id}`);
              v.reload();
            }}
            data-testid={`u-view-del-${x.id}`}
          >
            <Trash2 className="h-3 w-3" />
          </button>
        </span>
      ))}
      <Input
        className="w-56"
        placeholder="Name this view to save it…"
        value={v.name}
        onChange={(e) => v.setName(e.target.value)}
        data-testid="u-view-name"
      />
    </div>
  );
}

function SaveTile({ v }) {
  return (
    <button
      type="button"
      className="u-tile"
      disabled={!v.name.trim()}
      title={v.name.trim() ? "" : "Name the view first"}
      onClick={v.save}
      data-testid="u-view-save"
    >
      <Save className="h-6 w-6" />
      <span>
        Save view<small>{v.name.trim() ? `as “${v.name.trim()}”` : "Name it first, below"}</small>
      </span>
    </button>
  );
}

function Rail({ steps }) {
  const rcNav = useRoyalClass();
  const [on, setOn] = useState(0);
  const ref = useRef(null);
  useEffect(() => {
    const els = steps.map((s) => document.querySelector(`[data-sec="${s.key}"]`)).filter(Boolean);
    if (!els.length) return undefined;
    const io = new IntersectionObserver(
      (es) => {
        const vis = es
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (vis[0]) setOn(steps.findIndex((s) => s.key === vis[0].target.dataset.sec));
      },
      { rootMargin: "-20% 0px -60% 0px" },
    );
    els.forEach((e) => io.observe(e));
    return () => io.disconnect();
  }, [steps]);
  useEffect(() => {
    ref.current
      ?.querySelector(`[data-on="true"]`)
      ?.scrollIntoView({ block: "nearest", inline: "center" });
  }, [on]);
  const [mobile, setMobile] = useState(() => window.matchMedia("(max-width: 767px)").matches);
  useEffect(() => {
    const mq = window.matchMedia("(max-width: 767px)");
    const fn = (e) => setMobile(e.matches);
    mq.addEventListener("change", fn);
    return () => mq.removeEventListener("change", fn);
  }, []);
  useEffect(() => {
    const el = document.querySelector('[data-testid="u-rail"]');
    if (!el) return undefined;
    const ro = new ResizeObserver(() =>
      document.documentElement.style.setProperty(
        "--u-rail-h",
        `${Math.ceil(el.getBoundingClientRect().height)}px`,
      ),
    );
    ro.observe(el);
    return () => ro.disconnect();
  }, [mobile, steps.length]);
  if (!steps.length) return null;
  const go = (i) => {
    setOn(i);
    document
      .querySelector(`[data-sec="${steps[i].key}"]`)
      ?.scrollIntoView({ behavior: "smooth", block: "start" });
  };
  const nav = (
    <nav className="u-rail" aria-label="Sections" data-testid="u-rail">
      <p className="u-eyebrow mb-2" data-testid="u-rail-progress">
        Universal · {on + 1} / {steps.length}
      </p>
      <ol ref={ref}>
        {steps.map((s, i) => (
          <li key={s.key}>
            <button
              type="button"
              className="u-step"
              data-on={i === on}
              aria-current={i === on ? "step" : undefined}
              onClick={() => go(i)}
              data-testid={`u-step-${s.key}`}
            >
              <i>{i + 1}</i> {s.label}
            </button>
          </li>
        ))}
      </ol>
    </nav>
  );
  // mobile: bottom-fixed, outside any transformed ancestor (a portal keeps it on the viewport)
  return mobile
    ? createPortal(<div className={cn("u-wrap", rcNav)}>{nav}</div>, document.body)
    : nav;
}

export default function Universal() {
  const royal = useRoyal();
  const rc = useRoyalClass("r-royal-bg");
  const [sp, setSp] = useSearchParams();
  const { data: meta } = useFetch("/universal/meta");
  const [f, setF] = useState({});
  const [preset, setPreset] = useState(sp.get("preset") || "project");
  const [keys, setKeys] = useState(null);
  const [out, setOut] = useState(null);
  const [busy, setBusy] = useState(false);
  const report = sp.get("report");
  const v = useViews(f, keys || meta?.presets?.[preset]?.sections || [], keys ? null : preset);
  const sel = useMemo(() => keys || meta?.presets?.[preset]?.sections || [], [keys, meta, preset]);
  useEffect(() => {
    if (!meta || report) return;
    setBusy(true);
    api
      .post("/universal/run", { filters: f, sections: sel, preset: keys ? null : preset })
      .then((r) => setOut(r.data))
      .catch(() => toast.error("Could not load the report"))
      .finally(() => setBusy(false));
  }, [meta, f, sel, report, keys, preset]);
  setScale(f.scale);
  if (!meta) return <div className="p-8 text-sm">Loading…</div>;
  const labels = Object.fromEntries(meta.sections.map((s) => [s.key, s.label]));
  const toggle = (k) => setKeys(sel.includes(k) ? sel.filter((x) => x !== k) : [...sel, k]);
  const allOk = out?.ties?.every((t) => t.ok);
  return (
    <div className={cn("u-wrap space-y-6", rc)} ref={royal} data-testid="universal-page">
      <header className="u-hero">
        <div className="flex items-center justify-between gap-3">
          <p className="text-xs uppercase tracking-[0.2em] text-[var(--u-muted)]">
            Universal reports
          </p>
          <RoyalToggle />
        </div>
        <h1 className="u-title" data-testid="page-title">
          The whole business, one book.
        </h1>
        <p className="mt-2 text-sm" data-testid="u-scope">
          {out?.code && !report && (
            <span className="u-code" data-testid="u-code">
              {out.code} ·{" "}
            </span>
          )}
          {out?.scope || (report ? "The same figures as the book, one report at a time" : "…")}{" "}
          {out && (
            <span className={allOk ? "u-ties" : "text-red-700"} data-testid="u-ties">
              · {allOk ? "Ties to ledger ✓" : "A check does not tie — see Data quality"}
            </span>
          )}
          {out?.ms != null && <span className="text-[var(--u-muted)]"> · {out.ms} ms</span>}
        </p>
        <div className="mt-5 flex flex-wrap gap-2" data-testid="u-tabs">
          <button
            type="button"
            className="u-chip"
            data-on={!report}
            onClick={() => setSp({})}
            data-testid="u-tab-builder"
          >
            Builder
          </button>
          {REPORTS.map(([k, t]) => (
            <button
              key={k}
              type="button"
              className="u-chip"
              data-on={report === k}
              onClick={() => setSp({ report: k })}
              data-testid={`u-tab-${k}`}
            >
              {t}
            </button>
          ))}
        </div>
      </header>
      <section className="u-card space-y-4" data-testid="u-builder">
        <Filters meta={meta} f={f} setF={setF} />
        <CompareScale f={f} setF={setF} />
        {!report && (
          <>
            <div className="flex flex-wrap gap-2" data-testid="u-presets">
              {Object.entries(meta.presets).map(([k, p]) => (
                <button
                  key={k}
                  type="button"
                  className="u-chip"
                  data-on={preset === k && !keys}
                  onClick={() => {
                    setPreset(k);
                    setKeys(null);
                  }}
                  data-testid={`u-preset-${k}`}
                >
                  {p.title}
                </button>
              ))}
            </div>
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <button
                type="button"
                className="u-chip"
                onClick={() => setKeys(meta.sections.map((s) => s.key))}
                data-testid="u-select-all"
              >
                Select all
              </button>
              <button
                type="button"
                className="u-chip"
                onClick={() => setKeys([])}
                data-testid="u-select-none"
              >
                Clear
              </button>
              <button
                type="button"
                className="u-chip"
                data-on
                onClick={() =>
                  document.getElementById("u-results")?.scrollIntoView({ behavior: "smooth" })
                }
                data-testid="u-open-on-screen"
              >
                Open on screen
              </button>
              <span className="text-[var(--u-muted)]">
                The sections below update as you choose.
              </span>
            </div>
            <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm" data-testid="u-sections">
              {meta.sections.map((s) => (
                <label key={s.key} className="flex items-center gap-1.5">
                  <input
                    type="checkbox"
                    checked={sel.includes(s.key)}
                    onChange={() => toggle(s.key)}
                    data-testid={`u-sec-${s.key}`}
                  />
                  {s.label}
                </label>
              ))}
            </div>
            <p className="text-xs text-[var(--u-muted)]">
              Not offered yet: {meta.not_offered.join(", ")}.{" "}
              {out?.estimate &&
                `Book ≈ ${out.estimate.pages} pages, about ${out.estimate.seconds} s.`}
            </p>
            <Views
              v={v}
              load={(x) => {
                setF(x.filters || {});
                if (x.preset) {
                  setPreset(x.preset);
                  setKeys(null);
                } else setKeys(x.sections);
              }}
            />
            <BookButtons f={f} keys={sel} preset={keys ? null : preset}>
              <SaveTile v={v} />
            </BookButtons>
          </>
        )}
      </section>
      {!report && out && (
        <Rail
          steps={meta.sections
            .filter((s) => (s.key === "checks" ? sel.includes("checks") : out.sections?.[s.key]))
            .map((s) => ({ key: s.key, label: labels[s.key] }))}
        />
      )}
      {report ? (
        <Report4 k={report} f={f} title={REPORTS.find((r) => r[0] === report)?.[1]} />
      ) : (
        <div
          id="u-results"
          className={`space-y-6 ${busy ? "opacity-60" : ""}`}
          data-testid="u-results"
        >
          {out &&
            meta.sections
              .filter((s) => (s.key === "checks" ? sel.includes("checks") : out.sections?.[s.key]))
              .map((s, i) =>
                s.key === "checks" ? (
                  <Ties key="checks" ties={out.ties} />
                ) : (
                  <LazyMount key={s.key} id={s.key} eager={i < 2}>
                    <Section k={s.key} x={out.sections[s.key]} label={labels[s.key]} f={f} />
                  </LazyMount>
                ),
              )}
        </div>
      )}
    </div>
  );
}
